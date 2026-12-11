"""Offline BTC replay. No exchange credentials or order placement."""
import argparse, os, json, base64, io, math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from nw_regime_walkforward import load
from nw_btc_backtest import bars,stats
from nw_delta_mtf_exit import delta

TFS=[3,5,15,30,60,240]
FEE=.0008
def chart(B,t):
    fig,axs=plt.subplots(3,2,figsize=(12,8),layout='constrained')
    for ax,(tf,b) in zip(axs.flat,B.items()):
        v=b.loc[:t].tail(64)
        for j,(_,r) in enumerate(v.iterrows()):
            col='#168755' if r.close>=r.open else '#c54242'
            ax.vlines(j,r.low,r.high,color=col,linewidth=.8)
            ax.bar(j,max(abs(r.close-r.open),1e-8),bottom=min(r.close,r.open),width=.65,color=col)
        for other in [tf,15,60]:
            a=B[other].nw.reindex(v.index,method='ffill')
            ax.plot(np.arange(len(v)),a,label=f'NW {other}',linewidth=.9)
        ax.set_title(f'{tf}m');ax.legend(fontsize=6);ax.set_xticks([])
        ax2=ax.twinx();ax2.bar(np.arange(len(v)),v.delta,alpha=.13,color='gray');ax2.set_ylim(-max(1,abs(v.delta).max())*4,max(1,abs(v.delta).max())*4);ax2.set_yticks([])
    buf=io.BytesIO();fig.savefig(buf,format='png',dpi=100);plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()

def snapshot(B,t,p,eq):
    out={}
    for tf,b in B.items():
        v=b.loc[:t].tail(12)
        out[str(tf)]=v[['open','high','low','close','volume','nw','delta']].round(5).to_dict('records')
    return {'bars_oldest_first':out,'position':p,'equity':eq,'risk_limits':{'max_stop_pct':1.0,'max_notional_equity':1.0,'fee_roundtrip_pct':.08,'daily_loss_limit_pct':5,'total_loss_limit_pct':10}}

def decide(mode,client,model,s,B,t):
    if mode=='baseline':
        # deterministic plumbing control, not an LLM result
        x=B[3].loc[:t].tail(2);a=B[15].nw.reindex(x.index,method='ffill');d=x.close-a
        cross=1 if d.iloc[-2]<=0<d.iloc[-1] else -1 if d.iloc[-2]>=0>d.iloc[-1] else 0
        if s['position']:return {'action':'close' if cross==-s['position']['side'] else 'hold','reason':'baseline reverse cross'}
        if cross:
            return {'action':'long' if cross==1 else 'short','stop_pct':.5,'take_pct':1.5,'reason':'baseline cross'}
        return {'action':'hold','reason':'baseline no cross'}
    prompt='You are a research trader in a blind historical BTC simulation. Use only the supplied candles and chart, no outside knowledge or dates. Choose long, short, hold, close, or tighten. One position only. stop_pct and take_pct are positive percentages relative to entry for new positions. For tighten return stop_price absolute, never loosen risk. JSON only with action, reason, stop_pct, take_pct, stop_price. Do not force trades. Study candle wicks, structure, NW MTF and DeltaRSI. No future candles are available.'
    inp=[{'type':'input_text','text':prompt+'\n'+json.dumps(s,allow_nan=False)}]
    if mode=='vision':inp.append({'type':'input_image','image_url':'data:image/png;base64,'+chart(B,t)})
    res=client.responses.create(model=model,input=[{'role':'user','content':inp}])
    txt=res.output_text.strip()
    if txt.startswith('```'):txt=txt.split('\n',1)[1].rsplit('```',1)[0]
    a=json.loads(txt)
    if not isinstance(a,dict):raise ValueError('decision must be object')
    return a

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--mode',choices=['baseline','text','vision'],default='baseline');ap.add_argument('--days',type=int,default=1);ap.add_argument('--stride',type=int,default=15);ap.add_argument('--max-calls',type=int,default=100);ap.add_argument('--model',default=os.getenv('OPENAI_MODEL',''));args=ap.parse_args()
    client=None
    if args.mode!='baseline':
        if not os.getenv('OPENAI_API_KEY') or not args.model:raise SystemExit('LLM mode requires OPENAI_API_KEY and OPENAI_MODEL')
        from openai import OpenAI
        client=OpenAI(timeout=45,max_retries=1)
    df=load();B={tf:bars(df,tf,18,8,18) for tf in TFS}
    for b in B.values():b['delta']=delta(b.close)
    end=len(df);start=end-args.days*1440
    if start<60*1440:raise ValueError('insufficient warmup')
    p=None;eq=1.;dayeq=eq;day=None;halt=False;calls=0;tr=[];journal=[]
    def close(t,price,why):
        nonlocal p,eq
        gross=p['side']*(price/p['entry']-1);net=gross-FEE
        eq*=1+net
        tr.append(dict(entry_time=p['time'],exit_time=str(t),side=p['side'],entry=p['entry'],exit=price,pnl_pct=100*net,gross_pct=100*gross,reason=why))
        p=None
    for i in range(start,end):
        t=df.index[i];r=df.iloc[i];o,h,l,c=map(float,[r.open,r.high,r.low,r.close])
        if t.date()!=day:day=t.date();dayeq=eq
        # Gap stops execute before the agent receives the current opening price.
        if p and p['side']*(o-p['stop'])<=0:close(t,o,'gap_stop')
        mark=eq*(1+p['side']*(o/p['entry']-1)-FEE) if p else eq
        if mark<=.9:halt=True
        blocked=halt or mark<=dayeq*.95
        if blocked and p:close(t,o,'risk_limit')
        if i%args.stride==0 and calls<args.max_calls and not blocked:
            state=snapshot(B,t,p,eq)
            try:a=decide(args.mode,client,args.model,state,B,t)
            except Exception as e:a={'action':'hold','reason':'decision_error:'+type(e).__name__};print(a,flush=True)
            calls+=1;action=a.get('action','hold');status='ignored'
            if p and action=='close':close(t,o,'agent_close');status='accepted'
            elif p and action=='tighten':
                try:
                    v=float(a['stop_price'])
                    if math.isfinite(v) and p['side']*(v-p['stop'])>0 and p['side']*(o-v)>0:p['stop']=v;status='accepted'
                except (ValueError,TypeError,KeyError):pass
            elif not p and action in ('long','short'):
                try:
                    sl=float(a['stop_pct']);tp=float(a['take_pct'])
                    if .05<=sl<=1 and .1<=tp<=10:
                        d=1 if action=='long' else -1
                        p=dict(side=d,entry=o,stop=o*(1-d*sl/100),target=o*(1+d*tp/100),time=str(t));status='accepted'
                except (ValueError,TypeError,KeyError):pass
            journal.append(dict(time=str(t),decision=a,status=status,equity=eq))
        if p:
            d=p['side'];adv=l if d==1 else h;fav=h if d==1 else l
            # Conservative intrabar ordering: protective stop before target.
            if d*(adv-p['stop'])<=0:close(t,min(o,p['stop']) if d==1 else max(o,p['stop']),'stop')
            elif d*(fav-p['target'])>=0:close(t,p['target'],'target')
    if p:close(df.index[-1],float(df.close.iloc[-1]),'end')
    pd.DataFrame(journal).to_json('llm_decisions.jsonl',orient='records',lines=True)
    trades=pd.DataFrame(tr,columns=['entry_time','exit_time','side','entry','exit','pnl_pct','gross_pct','reason']);trades.to_csv('llm_trades.csv',index=False)
    print('MODE',args.mode,'CALLS',calls,'EQUITY',eq,flush=True)
    if len(trades):print('NET_STATS',stats(trades),flush=True)
    else:print('NO TRADES',flush=True)
if __name__=='__main__':main()
