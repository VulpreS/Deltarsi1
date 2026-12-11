from nw_regime_walkforward import load
from nw_btc_backtest import bars
from nw_grid import metrics
from nw_delta_mtf_exit import delta
import numpy as np
import pandas as pd
from numba import njit
from itertools import product

@njit
def sim(O,H,L,C,E,PL,PH,CL,F,lo,hi,st,ex,mode,buf,be,sidefilter):
    n=hi-lo; r=np.empty(n);s=np.empty(n,np.int8);w=np.empty(n,np.int8);dur=np.empty(n);risk=np.empty(n)
    k=0;d=0;e=0.;sl=0.;opened=0;initial=0.
    for i in range(lo,hi):
        o=O[i];reason=-1;p=o
        if d!=0:
            if d*(o-sl)<=0:reason=0
            elif mode==0 and E[i]==-d:reason=1
            elif mode>=1:
                level=PL[ex,i] if d==1 else PH[ex,i]
                broken=np.isfinite(level) and d*(CL[ex,i]-level)<0
                if broken and (mode!=3 or F[i]==d):reason=1
            if reason<0 and i-opened>=2880:reason=3
            if reason>=0:
                r[k]=100*d*(p/e-1);s[k]=d;w[k]=reason;dur[k]=i-opened;risk[k]=initial;k+=1;d=0
        if d==0 and E[i]!=0 and (sidefilter==0 or E[i]==sidefilter):
            q=E[i];v=PL[st,i] if q==1 else PH[st,i]
            candidate=v*(1-q*buf/100)
            dist=100*q*(o-candidate)/o
            if np.isfinite(dist) and dist>0 and dist<=3:
                d=q;e=o;sl=candidate;opened=i;initial=dist
        if d==0:continue
        if mode==2 or mode==3:
            v=PL[ex,i] if d==1 else PH[ex,i]
            candidate=v*(1-d*buf/100)
            if np.isfinite(candidate) and d*(o-candidate)>0 and d*(candidate-sl)>0:sl=candidate
        if d*((L[i] if d==1 else H[i])-sl)<=0:
            p=min(o,sl) if d==1 else max(o,sl)
            r[k]=100*d*(p/e-1);s[k]=d;w[k]=0;dur[k]=i-opened;risk[k]=initial;k+=1;d=0;continue
        if be>0 and 100*d*((H[i] if d==1 else L[i])/e-1)>=be:
            if d*(e-sl)>0:sl=e
    if d!=0:
        r[k]=100*d*(C[hi-1]/e-1);s[k]=d;w[k]=4;dur[k]=hi-opened;risk[k]=initial;k+=1
    return r[:k],s[:k],w[:k],dur[:k],risk[:k]

def main():
    df=load();b3=bars(df,3,18,8,18);b15=bars(df,15,18,8,18)
    x=b3.close-b15.nw.reindex(b3.index,method='ffill')
    E=pd.Series(np.where((x>0)&(x.shift()<=0),1,np.where((x<0)&(x.shift()>=0),-1,0)),index=x.index).reindex(df.index,fill_value=0).to_numpy(np.int8)
    z=delta(b15.close);fade=np.where((z>0)&(z<z.shift()),1,np.where((z<0)&(z>z.shift()),-1,0))
    F=pd.Series(fade,index=b15.index).reindex(df.index,method='ffill').to_numpy()
    PL=[];PH=[];CL=[]
    for tf,n in product([3,5,15],[2,3,5]):
        b=bars(df,tf,18,8,18)
        low=b.low.shift(n);high=b.high.shift(n)
        # pivot only published after n right-hand bars close
        pl=low.where(low==b.low.rolling(2*n+1).min()).ffill()
        ph=high.where(high==b.high.rolling(2*n+1).max()).ffill()
        PL.append(pl.reindex(df.index,method='ffill').to_numpy())
        PH.append(ph.reindex(df.index,method='ffill').to_numpy())
        CL.append(b.close.reindex(df.index,method='ffill').to_numpy())
    args=tuple(df[c].to_numpy(float) for c in ['open','high','low','close'])+(E,np.stack(PL),np.stack(PH),np.stack(CL),F)
    day=1440;periods=[('all',30*day,len(df))]+[(str(k),i,i+90*day) for k,i in enumerate(range(210*day,len(df)-90*day+1,90*day))]
    configs=[]
    for st,mode,buf,be in product(range(9),range(4),[0.,.05,.1],[0.,.2,.5]):
        # compare exit on same timeframe and 15m; for trailing compare both
        for ex in ([st] if mode==0 else sorted(set([st,6+st%3]))):
            configs.append((st,ex,mode,buf,be))
    rows=[]
    for ci,(st,ex,mode,buf,be) in enumerate(configs):
        for period,lo,hi in periods:
            for book in [0,1,-1]:
                r,s,w,dur,risk=sim(*args,lo,hi,st,ex,mode,buf,be,book)
                for side in ([0,1,-1] if book==0 else [book]):
                    m=np.ones(len(r),bool) if side==0 else s==side
                    rr=r[m];ww=w[m];a=metrics(rr,ww)
                    rows.append(dict(config=ci,period=period,stop_tf=[3,5,15][st//3],pivot=[2,3,5][st%3],exit_tf=[3,5,15][ex//3],mode=mode,buffer=buf,be=be,book=book,side=side,**a,net04=rr.sum()-.04*len(rr),net08=rr.sum()-.08*len(rr),net16=rr.sum()-.16*len(rr),median_risk=np.median(risk[m]) if len(rr) else 0,median_minutes=np.median(dur[m]) if len(rr) else 0,over1=int((rr>=1).sum()),over3=int((rr>=3).sum()),over5=int((rr>=5).sum())))
        if ci%50==0:print('CONFIG',ci,len(configs),flush=True)
    out=pd.DataFrame(rows);out.to_csv('structure_grid.csv',index=False)
    cols=['config','stop_tf','pivot','exit_tf','mode','buffer','be','book','side','trades','pnl','dd','pf','avg','net04','net08','median_risk','median_minutes','over3','over5','max_loss_skip_be_pct']
    a=out[out.period=='all']
    for (book,side),g in a.groupby(['book','side']):
        print('TOP',book,side,g.nlargest(5,'pnl')[cols].to_string(index=False),flush=True)
        print('TOP_NET08',book,side,g.nlargest(3,'net08')[cols].to_string(index=False),flush=True)
    f=out[(out.period!='all')&(out.book==0)&(out.side==0)].copy();f['period']=f.period.astype(int)
    wf=[]
    for cost in ['pnl','net04','net08','net16']:
        for k in range(2,9):
            train=f[f.period.isin([k-2,k-1])].groupby('config')[cost].sum()
            best=int(train.idxmax());q=f[(f.period==k)&(f.config==best)].iloc[0]
            wf.append(dict(cost=cost,fold=k,config=best,trades=q.trades,result=q[cost]))
    wf=pd.DataFrame(wf);wf.to_csv('structure_wf.csv',index=False);print('WF',wf.groupby('cost')[['trades','result']].sum().to_string(),flush=True)
if __name__=='__main__':main()
