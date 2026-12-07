from nw_chop_1m import load,colors
import numpy as np
import pandas as pd
from pathlib import Path
import sys

def study(d,sym):
    c=d.c;C=c.to_numpy();O=d.o.to_numpy();H=d.h.to_numpy();L=d.l.to_numpy()
    T=d.t.to_numpy(np.int64);split=np.searchsorted(T,T[-1]+60000-90*86400000)
    if c.iloc[split:].nunique()<2:raise ValueError('Invalid OOS')
    dt=pd.to_datetime(T+60000,unit='ms',utc=True).tz_convert('Europe/Moscow')
    hour=dt.hour.to_numpy();dow=dt.dayofweek.to_numpy()
    atr=pd.concat([d.h-d.l,(d.h-c.shift()).abs(),(d.l-c.shift()).abs()],axis=1).max(axis=1).ewm(alpha=1/14,adjust=False).mean()
    ema={n:c.ewm(span=n,adjust=False).mean() for n in [9,21,50,100,200]}
    # Independent price-only flat labels: low directional efficiency and limited range relative to starting ATR.
    W=60
    path=c.diff().abs().rolling(W).sum()
    er=(c-c.shift(W)).abs()/path.replace(0,np.nan)
    rng=(d.h.rolling(W).max()-d.l.rolling(W).min())/atr.shift(W)
    flat=(er<=.20)&(rng<=8)
    valid=er.notna()&rng.notna()
    future=flat.shift(-W,fill_value=False).to_numpy()
    fv=valid.shift(-W,fill_value=False).to_numpy()
    past=flat.to_numpy();pv=valid.to_numpy()
    # No future label crossing the train/test boundary.
    train=(np.arange(len(c))>=1000)&(np.arange(len(c))<split-W)&fv
    test=(np.arange(len(c))>=split)&(np.arange(len(c))<len(c)-W)&fv
    rows=[];spells=[];times=[];trades=[]
    masks={'base':np.ones(len(c),bool)}
    for name,series in {'9_21':(ema[9]-ema[21]).abs(),'21_50':(ema[21]-ema[50]).abs(),'50_100':(ema[50]-ema[100]).abs(),'100_200':(ema[100]-ema[200]).abs(),'9_21_50':pd.concat([ema[n] for n in [9,21,50]],axis=1).max(axis=1)-pd.concat([ema[n] for n in [9,21,50]],axis=1).min(axis=1),'21_50_100_200':pd.concat([ema[n] for n in [21,50,100,200]],axis=1).max(axis=1)-pd.concat([ema[n] for n in [21,50,100,200]],axis=1).min(axis=1)}.items():
        gap=(series/atr.replace(0,np.nan)).to_numpy()
        for quant in [.1,.2,.3]:
            th=np.nanquantile(gap[train],quant);tight=gap<=th
            starts=np.flatnonzero(tight&~np.r_[False,tight[:-1]])
            ends=np.flatnonzero(tight&~np.r_[tight[1:],False])+1
            age=np.zeros(len(c),np.int32)
            for a,b in zip(starts,ends):age[a:b]=np.arange(1,b-a+1)
            for period,mask in [('train',train),('test',test)]:
                lo,hi=(1000,split-W) if period=='train' else (split,len(c)-W)
                durations=(ends-starts)[(starts>=lo)&(ends<=hi)]
                if len(durations):spells.append(dict(symbol=sym,period=period,pair=name,q=quant,threshold=th,n=len(durations),median=np.median(durations),p75=np.quantile(durations,.75),p90=np.quantile(durations,.9),mean=durations.mean()))
                for minage in [1,5,15,30,60]:
                    hit=mask&(age>=minage);n=hit.sum()
                    if n:rows.append(dict(symbol=sym,period=period,pair=name,q=quant,age=minage,n=n,coverage=n/mask.sum(),past_flat=past[hit].mean(),future_flat=future[hit].mean(),base_future=future[mask].mean(),base_past=past[mask].mean()))
            if quant==.2:
                for age0 in [1,15,30]:masks[f'avoid_{name}_{age0}']=age<age0
        # Duration of convergence: consecutive minutes of falling smoothed gap.
        sm=pd.Series(gap).ewm(span=5,adjust=False).mean().to_numpy()
        conv=sm<np.r_[np.nan,sm[:-1]]
        starts=np.flatnonzero(conv&~np.r_[False,conv[:-1]])
        ends=np.flatnonzero(conv&~np.r_[conv[1:],False])+1
        age=np.zeros(len(c),np.int32)
        for a,b in zip(starts,ends):age[a:b]=np.arange(1,b-a+1)
        for period,mask in [('train',train),('test',test)]:
            lo,hi=(1000,split-W) if period=='train' else (split,len(c)-W)
            durations=(ends-starts)[(starts>=lo)&(ends<=hi)]
            if len(durations):spells.append(dict(symbol=sym,period=period,pair=name,q=-2,threshold=np.nan,n=len(durations),median=np.median(durations),p75=np.quantile(durations,.75),p90=np.quantile(durations,.9),mean=durations.mean()))
            for minage in [1,5,15,30,60]:
                hit=mask&(age>=minage);n=hit.sum()
                if n:rows.append(dict(symbol=sym,period=period,pair=name,q=-2,age=minage,n=n,coverage=n/mask.sum(),past_flat=past[hit].mean(),future_flat=future[hit].mean(),base_future=future[mask].mean(),base_past=past[mask].mean()))
        # shrinking spread over 15 minutes, separate from low absolute spread
        shrinking=gap<np.r_[np.full(15,np.nan),gap[:-15]]
        for period,mask in [('train',train),('test',test)]:
            hit=mask&shrinking
            rows.append(dict(symbol=sym,period=period,pair=name,q=-1,age=15,n=hit.sum(),coverage=hit.sum()/mask.sum(),past_flat=past[hit].mean(),future_flat=future[hit].mean(),base_future=future[mask].mean(),base_past=past[mask].mean()))
    for period,mask in [('train',train),('test',test)]:
        for day in [-1,*range(7)]:
            for h in range(24):
                hit=mask&(hour==h)&((dow==day) if day>=0 else True)
                if hit.any():times.append(dict(symbol=sym,period=period,day=day,hour=h,n=hit.sum(),flat=future[hit].mean(),past_flat=past[hit].mean()))
    # Learn most flat-prone hours using train only, separately per symbol.
    rates=np.array([future[train&(hour==h)].mean() for h in range(24)])
    for k in [3,6]:
        bad=np.argsort(rates)[-k:];masks[f'avoid_hours{k}']=~np.isin(hour,bad)
        print('HOURS',sym,k,','.join(map(str,sorted(bad))),flush=True)
    rates2=np.array([future[train&(dow==day)&(hour==h)].mean() for day in range(7) for h in range(24)])
    masks['avoid_weekhour25']=~np.isin(dow*24+hour,np.argsort(rates2)[-42:])
    col=colors(c,1)
    flips=pd.Series((np.sign(col)!=np.sign(np.r_[0,col[:-1]]))&(col!=0)&(np.r_[0,col[:-1]]!=0)).rolling(120).sum().to_numpy()
    for sma in [6,18]:
        n,h=(30,10) if sma==6 else (18,8);w=np.exp(-.5*(np.arange(n)/h)**2);w/=w.sum()
        N=np.convolve(c.rolling(sma).mean().to_numpy(),w,'full')[:len(c)]
        z=C-N;sig=np.zeros(len(c),np.int8);sig[1:]=np.where((z[1:]>0)&(z[:-1]<=0),1,np.where((z[1:]<0)&(z[:-1]>=0),-1,0))
        ids=np.flatnonzero((sig!=0)&(sig*(N-ema[100].to_numpy())>0))
        for period,lo,hi in [('train',1000,split),('test',split,len(c))]:
            candidates=[]
            for i in ids[(ids>=lo)&(ids<hi-1)]:
                s=int(sig[i]);e=C[i];sl=L[i] if s==1 else H[i]
                if s*(e-sl)<=0:continue
                j=hi-1;ex=C[j];stop=0
                for t in range(i+1,hi):
                    if s*(O[t]-sl)<=0:j=t;ex=O[t];stop=1;break
                    if (L[t]<=sl if s==1 else H[t]>=sl):j=t;ex=sl;stop=1;break
                    if s*col[t-1]==2 and s*col[t]==4:j=t;ex=C[t];break
                candidates.append((i,j,100*s*(ex/e-1),stop))
            for name,mask in {**masks,'delta3':flips<=3,'delta3_hours6':(flips<=3)&masks['avoid_hours6']}.items():
                last=lo-1;v=[]
                for i,j,g,stop in candidates:
                    if i<=last or not mask[i]:continue
                    v.append((g,stop));last=j
                if v:
                    a=np.array(v);g=a[:,0];trades.append(dict(symbol=sym,period=period,sma=sma,filter=name,n=len(g),mean=g.mean(),total=g.sum(),profit=g[g>0].sum(),loss=-g[g<0].sum(),stop=a[:,1].mean()))
    return {'FLAT':pd.DataFrame(rows),'SPELLS':pd.DataFrame(spells),'TIME':pd.DataFrame(times),'TRADES':pd.DataFrame(trades)}
if __name__=='__main__':
    sym=sys.argv[1];out=study(load(sym),sym);p=Path('ema_flat_results');p.mkdir(exist_ok=True)
    for name,r in out.items():
        r.to_csv(p/(sym+'_'+name+'.csv'),index=False)
        print(name+'_START',flush=True);print(r.to_csv(index=False),flush=True);print(name+'_END',flush=True)
