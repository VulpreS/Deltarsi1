"""NW relative ordering ablation, closed higher timeframe bars, next minute execution."""
from nw_volume_1m import load
from nw_mtf_1m import indicators
from nw_families import pick
import numpy as np
import pandas as pd
from numba import njit
from pathlib import Path
import sys,json

@njit
def trades(ids,sig,col,O,H,L,C):
    ret=np.empty(len(ids));end=np.empty(len(ids),np.int64)
    for k in range(len(ids)):
        i=ids[k];s=sig[i];e=O[i+1];sl=L[i] if s==1 else H[i]
        j=min(i+1440,len(C)-1);x=C[j]
        if s*(e-sl)<=0:
            ret[k]=np.nan;end[k]=i;continue
        for t in range(i+1,j+1):
            if s*(O[t]-sl)<=0:x=O[t];j=t;break
            if (L[t]<=sl if s==1 else H[t]>=sl):x=sl;j=t;break
            if s*col[t-1]==2 and s*col[t]==4 and t+1<len(C):
                x=O[t+1];j=t+1;break
        ret[k]=100*s*(x/e-1);end[k]=j
    return ret,end

def study(d,sym):
    T=d.t.to_numpy(np.int64);O,H,L,C=[d[k].to_numpy(float) for k in ['o','h','l','c']]
    n=len(C);day=1440
    if np.unique(C[-90*day:]).size<2:raise ValueError('invalid prices')
    bounds=[1500]+list(range(n-540*day,n,90*day))+[n]
    c=d.c.reset_index(drop=True)
    tr=pd.concat([d.h-d.l,(d.h-d.c.shift()).abs(),(d.l-d.c.shift()).abs()],axis=1).max(axis=1)
    atr=tr.ewm(alpha=1/14,adjust=False).mean().to_numpy()
    er=((c-c.shift(120)).abs()/c.diff().abs().rolling(120).sum().replace(0,np.nan)).to_numpy()
    rows=[]
    for sma in [6,18]:
        nw,ema,z,sig,col=indicators(c,sma)
        prev=np.r_[0,col[:-1]]
        flips=pd.Series((np.sign(col)!=np.sign(prev))&(col!=0)&(prev!=0)).rolling(120).sum().to_numpy()
        xc=pd.Series(abs(sig)).rolling(120).sum().shift(1).to_numpy()
        ids=np.flatnonzero((sig!=0)&(sig*(nw-ema)>0)&(np.arange(n)<n-2))
        ret,end=trades(ids,sig,col,O,H,L,C)
        s=sig[ids];a=atr[ids];N=nw[ids];tf={}
        for m in [3,5,15,30,60]:
            g=d.groupby(T//(m*60000)).agg(c=('c','last'),n=('c','size'))
            g=g[g.n==m]
            nn,_,_,_,_=indicators(g.c.reset_index(drop=True),sma)
            close=(g.index.to_numpy()+1)*m*60000
            j=np.searchsorted(close,T[ids]+60000,side='right')-1
            old=np.searchsorted(close,T[ids]+60000-5*60000,side='right')-1
            tf[m]=(np.where(j>=0,nn[np.maximum(j,0)],np.nan),np.where(old>=0,nn[np.maximum(old,0)],np.nan))
        filters={'base':np.ones(len(ids),bool)}
        for m,(v,old) in tf.items():
            diff=s*(N-v)
            filters[f'order{m}']=diff>0
            filters[f'inverse{m}']=diff<0
            for k in [.25,.5,1,2]:
                filters[f'order{m}_gap{k}']=diff>=k*a
            lag=np.maximum(ids-5,0)
            filters[f'order{m}_expand']=(diff>0)&(diff>s*(nw[lag]-old))
        for ms in [(3,5),(5,15),(3,5,15),(5,15,30),(15,30,60)]:
            v=N;ok=np.ones(len(ids),bool)
            for m in ms:
                nxt=tf[m][0];ok&=s*(v-nxt)>0;v=nxt
            filters['chain'+'_'.join(map(str,ms))]=ok
        strict=(flips[ids]<=3)&(xc[ids]<=8)&(er[ids]>=.15)
        for name,mask in filters.items():
            for extra,ex in [('none',np.ones(len(ids),bool)),('delta3',flips[ids]<=3),('strict',strict)]:
                mask2=mask&ex&np.isfinite(ret)
                for f,(lo,hi) in enumerate(zip(bounds[:-1],bounds[1:])):
                    ix=pick(ids,end,mask2&(ids>=lo)&(end<hi)&(ids<hi-1))
                    r=ret[ix];net=r-.16
                    rows.append(dict(symbol=sym,sma=sma,filter=name,extra=extra,fold=f,n=len(r),gross=float(r.sum()),net08=float((r-.08).sum()),net16=float(net.sum()),profit=float(net[net>0].sum()),loss=float(-net[net<0].sum()),dd=float(np.max(np.maximum.accumulate(np.r_[0,np.cumsum(net)])-np.r_[0,np.cumsum(net)]))))
    g=pd.DataFrame(rows);p=Path('nw_order_results');p.mkdir(exist_ok=True);g.to_csv(p/(sym+'_grid.csv'),index=False)
    print('GRID_START',flush=True);print(g.to_csv(index=False),flush=True);print('GRID_END',flush=True)
if __name__=='__main__':study(load(sys.argv[1]),sys.argv[1])
