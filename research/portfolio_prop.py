"""Fixed-strategy portfolio, minute-level mark-to-market, hard account limits.
Notional 1000 USD per trade, 1x, initial 5000 USD. Fees 8bp each side.
Daily reference: prior minute equity at 00:00 MSK; total floor fixed 4500.
Breach terminates challenge, no restart within period. Funding optional separate data.
"""
from nw_volume_1m import load
from nw_chop_1m import colors
from strategy_refinement import st
import numpy as np
import pandas as pd
from numba import njit
from pathlib import Path
import json
import io,zipfile,requests
from concurrent.futures import ThreadPoolExecutor
SYMS=['BTCUSDT','ETHUSDT','BNBUSDT','XRPUSDT','LINKUSDT','SOLUSDT']

def funding(sym,T):
    # Binance public monthly funding history, use only exact timestamp/rate fields.
    months=pd.date_range(pd.to_datetime(T[0],unit='ms',utc=True).replace(day=1,hour=0,minute=0),pd.to_datetime(T[-1],unit='ms',utc=True),freq='MS')
    def get(m):
        date=m.strftime('%Y-%m');path=f'data/futures/um/monthly/fundingRate/{sym}/{sym}-fundingRate-{date}.zip'
        for host in ['https://data.binance.vision/','https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/']:
            try:
                r=requests.get(host+path,timeout=25);r.raise_for_status()
                with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                    f=pd.read_csv(z.open(z.namelist()[0]))
                if {'calc_time','last_funding_rate'}<=set(f.columns):
                    return f[['calc_time','last_funding_rate']]
            except Exception:pass
        return None
    with ThreadPoolExecutor(max_workers=6) as ex:parts=list(ex.map(get,months))
    out=np.zeros(len(T))
    for p in parts:
        if p is None:continue
        ts=pd.to_numeric(p.calc_time,errors='coerce').to_numpy();r=pd.to_numeric(p.last_funding_rate,errors='coerce').to_numpy()
        ii=np.searchsorted(T,ts);ok=(ii<len(T))&(ts>=T[0])&np.isfinite(r)
        for i,v in zip(ii[ok],r[ok]):out[i]+=v
    return out,sum(x is not None for x in parts),len(parts)

def signals(d,T,m,kind):
    g=d.groupby(T//(m*60000)).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),n=('c','size'))
    g=g[g.n==m];idx=np.searchsorted(T,(g.index.to_numpy()+1)*m*60000)
    c=g.c;tr=pd.concat([g.h-g.l,(g.h-c.shift()).abs(),(g.l-c.shift()).abs()],axis=1).max(axis=1)
    a=tr.ewm(alpha=1/(14 if kind=='rsi' else 10),adjust=False,min_periods=14 if kind=='rsi' else 10).mean().to_numpy()
    if kind=='rsi':
        r=c.diff();u=r.clip(lower=0).ewm(alpha=1/14,adjust=False,min_periods=14).mean();v=(-r.clip(upper=0)).ewm(alpha=1/14,adjust=False,min_periods=14).mean();rsi=100*u/(u+v)
        f=c.rolling(100).mean();s=c.rolling(200).mean()
        sig=np.where((rsi>70)&(rsi.shift(1)<=70)&(f>s),1,np.where((rsi<30)&(rsi.shift(1)>=30)&(f<s),-1,0))
        el=np.asarray(f<s);es=np.asarray(f>s);dist=1.5*a
    else:
        direction=st(g.h.to_numpy(),g.l.to_numpy(),c.to_numpy(),a,3.)
        col=colors(c.reset_index(drop=True),1);prev=np.r_[0,col[:-1]]
        flip=pd.Series((np.sign(col)!=np.sign(prev))&(col!=0)&(prev!=0)).rolling(24).sum().to_numpy()
        er=((c-c.shift(24)).abs()/c.diff().abs().rolling(24).sum().replace(0,np.nan)).to_numpy()
        sig=np.where(flip<=3,direction,0) if kind=='delta' else np.where(er>=.15,direction,0)
        el=direction==-1;es=direction==1;dist=3*a
    sig=np.asarray(sig,np.int8);sig[(np.arange(len(c))<800)|~np.isfinite(dist)|(dist<=0)]=0
    out=np.zeros((4,len(T)),np.float32);ok=idx<len(T);j=idx[ok]
    out[0,j]=sig[ok];out[1,j]=el[ok];out[2,j]=es[ok];out[3,j]=dist[ok]
    return out

@njit
def sim(P,F,S,asset,enabled,T,left,right,limit,usefund):
    # P asset x OHLC x time; S strategy x signal channels x time
    cash=5000.;dayref=5000.;prev=5000.;peak=5000.;dd=0.;dailydd=0.;minEq=5000.;fees=0.;fund=0.;count=0;wins=0;gain=0.;loss=0.;reason=0;last=left
    ns=len(asset);side=np.zeros(ns,np.int8);entry=np.zeros(ns);qty=np.zeros(ns);stop=np.zeros(ns);cost=np.zeros(ns);facc=np.zeros(ns)
    prevday=(T[left]+10800000)//86400000
    eqlog=np.empty(right-left);entries=np.zeros(ns,np.int64)
    for t in range(left,right):
        last=t
        day=(T[t]+10800000)//86400000
        if day!=prevday:dayref=prev;prevday=day
        # At funding timestamp, positions carried into that instant pay/receive on open mark.
        for k in range(ns):
            if side[k]!=0 and usefund:
                j=asset[k];f=-side[k]*qty[k]*P[j,0,t]*F[j,t];cash+=f;fund+=f;facc[k]+=f
        # Existing gaps and exit signals, before allocating new positions.
        for k in range(ns):
            if side[k]==0:continue
            j=asset[k];o=P[j,0,t]
            if side[k]*(o-stop[k])<=0 or (side[k]==1 and S[k,1,t]>0) or (side[k]==-1 and S[k,2,t]>0):
                fee=qty[k]*o*.0008;v=side[k]*qty[k]*(o-entry[k]);cash+=v-fee;fees+=fee
                net=v-fee-cost[k]+facc[k];count+=1;wins+=net>0;gain+=max(net,0.);loss+=max(-net,0.);side[k]=0
        eq=cash;used=0.
        for k in range(ns):
            if side[k]!=0:
                eq+=side[k]*qty[k]*(P[asset[k],0,t]-entry[k]);used+=1000.
        # no same-asset stacking, deterministic priority based on array order.
        if eq>4500 and eq>dayref*.94:
            for k in range(ns):
                if not enabled[k] or side[k]!=0 or S[k,0,t]==0 or used+1000.8>eq:continue
                conflict=False
                for z in range(ns):
                    if side[z]!=0 and asset[z]==asset[k]:conflict=True
                if conflict:continue
                j=asset[k];o=P[j,0,t];dist=S[k,3,t]
                if dist<=0 or o<=0:continue
                side[k]=int(S[k,0,t]);entry[k]=o;qty[k]=1000./o;stop[k]=o-side[k]*dist;cost[k]=.8;facc[k]=0.;cash-=.8;fees+=.8;used+=1000.;eq-=.8;entries[k]+=1
        # Stops executed within minute; risk check uses conservative adverse extremes,
        # bounded by stop when touched (not a simultaneous observed portfolio price).
        worst=cash
        for k in range(ns):
            if side[k]==0:continue
            j=asset[k];o=P[j,0,t];x=P[j,2,t] if side[k]==1 else P[j,1,t]
            if side[k]*(x-stop[k])<=0:x=min(o,stop[k]) if side[k]==1 else max(o,stop[k])
            worst+=side[k]*qty[k]*(x-entry[k])-qty[k]*x*.0008
        dailydd=max(dailydd,100*(dayref-worst)/dayref)
        minEq=min(minEq,worst)
        if worst<=4500 or worst<=dayref*.94:
            reason=2 if worst<=4500 else 1
            # Conservative liquidation at per-asset adverse minute price, capped at stop.
            for k in range(ns):
                if side[k]==0:continue
                j=asset[k];o=P[j,0,t];x=P[j,2,t] if side[k]==1 else P[j,1,t]
                if side[k]*(x-stop[k])<=0:x=min(o,stop[k]) if side[k]==1 else max(o,stop[k])
                fee=qty[k]*x*.0008;v=side[k]*qty[k]*(x-entry[k]);cash+=v-fee;fees+=fee
                net=v-fee-cost[k]+facc[k];count+=1;wins+=net>0;gain+=max(net,0.);loss+=max(-net,0.);side[k]=0
            prev=cash;eqlog[t-left]=cash;dd=max(dd,100*(peak-worst)/peak);break
        for k in range(ns):
            if side[k]==0:continue
            j=asset[k];o=P[j,0,t];x=P[j,2,t] if side[k]==1 else P[j,1,t]
            if side[k]*(x-stop[k])<=0:
                x=min(o,stop[k]) if side[k]==1 else max(o,stop[k]);fee=qty[k]*x*.0008;v=side[k]*qty[k]*(x-entry[k]);cash+=v-fee;fees+=fee
                net=v-fee-cost[k]+facc[k];count+=1;wins+=net>0;gain+=max(net,0.);loss+=max(-net,0.);side[k]=0
        eq=cash
        for k in range(ns):
            if side[k]!=0:eq+=side[k]*qty[k]*(P[asset[k],3,t]-entry[k])
        peak=max(peak,eq);dd=max(dd,100*(peak-worst)/peak);prev=eq;eqlog[t-left]=eq
    if reason==0:
        for k in range(ns):
            if side[k]!=0:
                x=P[asset[k],3,last];fee=qty[k]*x*.0008;v=side[k]*qty[k]*(x-entry[k]);cash+=v-fee;fees+=fee
                net=v-fee-cost[k]+facc[k];count+=1;wins+=net>0;gain+=max(net,0.);loss+=max(-net,0.)
        eqlog[last-left]=cash
    return cash,dd,dailydd,minEq,fees,fund,count,wins,gain,loss,reason,last,entries,eqlog[:last-left+1]

def main():
    pp=[];ff=[];ss=[];coverage={};T=None
    for sym in SYMS:
        d=load(sym);t=d.t.to_numpy(np.int64)
        if T is None:T=t
        if not np.array_equal(T,t):raise ValueError('unaligned data '+sym)
        pp.append(d[['o','h','l','c']].to_numpy(np.float64).T.copy())
        f,a,b=funding(sym,T);ff.append(f);coverage[sym]=[a,b,int(np.count_nonzero(f))]
        ss.append(signals(d,T,240,'rsi'))
        if sym=='XRPUSDT':delta=signals(d,T,30,'delta');er=signals(d,T,30,'er')
    P=np.stack(pp);F=np.stack(ff);S=np.stack(ss+[delta,er]);asset=np.array([0,1,2,3,4,5,3,3])
    del pp,ff,ss
    print('FUNDING_COVERAGE',json.dumps(coverage),flush=True)
    complete=all(v[0]==v[1] for v in coverage.values())
    scenarios={'eth_rsi':[1],'xrp_delta':[6],'xrp_er':[7],'two_candidates':[1,6],'all_rsi':list(range(6)),'all_rsi_plus_delta':list(range(7))}
    n=len(T);day=1440;periods={'3y':(0,n),'540d':(n-540*day,n),'360d':(n-360*day,n),'90d':(n-90*day,n)}
    for k in range(6):periods['fold'+str(k+1)]=(n-(6-k)*90*day,n-(5-k)*90*day)
    p=Path('portfolio_prop_results');p.mkdir(exist_ok=True);rows=[]
    for name,inds in scenarios.items():
        enabled=np.array([i in inds for i in range(len(asset))])
        for per,(lo,hi) in periods.items():
            for usefund in ([False,True] if complete else [False]):
                cash,dd,ddday,mineq,fees,fund,cnt,wins,gain,loss,why,last,ent,eq=sim(P,F,S,asset,enabled,T,lo,hi,1,usefund)
                row=dict(scenario=name,period=per,funding=bool(usefund),initial=5000,final=float(cash),return_pct=float((cash/5000-1)*100),max_dd=float(dd),max_daily_loss=float(ddday),min_equity=float(mineq),fees=float(fees),funding_pnl=float(fund),trades=int(cnt),wins=int(wins),pf=float(gain/max(loss,1e-9)),breach=int(why),end=str(pd.to_datetime(T[last],unit='ms',utc=True)),entries=ent.tolist())
                rows.append(row)
                if per in ['3y','540d','360d','90d']:
                    print('RESULT',json.dumps(row),flush=True)
                if per=='540d':pd.DataFrame({'time':T[lo:lo+len(eq):60],'equity':eq[::60]}).to_csv(p/(name+'_fund'+str(usefund)+'_equity.csv'),index=False)
    pd.DataFrame(rows).to_csv(p/'summary.csv',index=False)
    print('ALL_RESULTS',json.dumps(rows),flush=True)
if __name__=='__main__':main()
