"""NW 1m entry, sequential fresh price/NW crosses 3m/5m/15m.
On promotion replace stop with confirmed native signal candle extreme.
Compare exact replacement vs tighten-only and original fixed 1m control.
All signals at close, fills at next minute open, no time cap.
"""
from nw_volume_1m import load
from nw_mtf_1m import indicators
import numpy as np
import pandas as pd
from numba import njit
from pathlib import Path
import sys,json

@njit
def run(O,H,L,C,entry,cross,delta,low,high,left,right,mode):
    # result rows: entry index, exit index, side, gross %, highest stage, reason,
    # number of transfers, loosens, risk above original, break-even transfers, profit locks
    rows=[];side=0;e=0.;sl=0.;initial=0.;stage=0;start=0;transfers=0;loosen=0;above=0;be=0;lock=0
    for t in range(max(left,1),right):
        # existing stop at open takes priority over queued close signals
        if side!=0 and side*(O[t]-sl)<=0:
            rows.append((start,t,side,100*side*(O[t]/e-1),stage,0,transfers,loosen,above,be,lock));side=0
        if side!=0:
            i=t-1;promoted=False
            if mode!=0 and stage<3 and side*cross[stage+1,i]>0:
                cand=low[stage+1,i] if side==1 else high[stage+1,i]
                if np.isfinite(cand):
                    stage+=1;transfers+=1;promoted=True
                    if side*(cand-sl)<0:loosen+=1
                    if side*(cand-initial)<0:above+=1
                    if mode==1:sl=cand
                    else:sl=max(sl,cand) if side==1 else min(sl,cand)
                    if side*(sl-e)>=0:be+=1
                    if side*(sl-e)>0:lock+=1
            if side*(O[t]-sl)<=0:
                rows.append((start,t,side,100*side*(O[t]/e-1),stage,0,transfers,loosen,above,be,lock));side=0
            elif not promoted and side*delta[stage,i-1]==2 and side*delta[stage,i]==4 and i>0:
                rows.append((start,t,side,100*side*(O[t]/e-1),stage,1,transfers,loosen,above,be,lock));side=0
        if side==0 and t-1>=left and entry[t-1]!=0:
            s=entry[t-1];candidate=low[0,t-1] if s==1 else high[0,t-1]
            if s*(O[t]-candidate)>0:
                side=s;e=O[t];sl=candidate;initial=sl;stage=0;start=t;transfers=0;loosen=0;above=0;be=0;lock=0
        if side!=0 and (L[t]<=sl if side==1 else H[t]>=sl):
            rows.append((start,t,side,100*side*(sl/e-1),stage,0,transfers,loosen,above,be,lock));side=0
    if side!=0:rows.append((start,right-1,side,100*side*(C[right-1]/e-1),stage,2,transfers,loosen,above,be,lock))
    return rows

def study(d,sym):
    T=d.t.to_numpy(np.int64);O,H,L,C=[d[k].to_numpy(float) for k in ['o','h','l','c']]
    n=len(C);day=1440
    if np.unique(C[-90*day:]).size<2:raise ValueError('invalid data')
    bounds=[1500]+list(range(n-540*day,n,90*day))+[n]
    out=[];stages=[]
    p=Path('nw_transfer_results');p.mkdir(exist_ok=True)
    for sma in [6,18]:
        cross=np.zeros((4,n),np.int8);delta=np.zeros((4,n),np.int8);low=np.full((4,n),np.nan);high=low.copy();entry=np.zeros(n,np.int8)
        for j,m in enumerate([1,3,5,15]):
            g=d.groupby(T//(m*60000)).agg(c=('c','last'),h=('h','max'),l=('l','min'),n=('c','size'))
            g=g[g.n==m];idx=np.searchsorted(T,(g.index.to_numpy()+1)*m*60000)-1
            N,E,z,S,D=indicators(g.c.reset_index(drop=True),sma)
            cross[j,idx]=S;low[j,idx]=g.l.to_numpy();high[j,idx]=g.h.to_numpy()
            k=np.searchsorted(idx,np.arange(n),side='right')-1
            delta[j]=np.where(k>=0,D[np.maximum(k,0)],0)
            if j==0:entry[idx]=np.where(S*(N-E)>0,S,0)
        for mode in [0,1,2]:
            for f,(lo,hi) in enumerate(zip(bounds[:-1],bounds[1:])):
                rr=run(O,H,L,C,entry,cross,delta,low,high,lo,hi,mode)
                a=np.asarray(rr,dtype=float).reshape(-1,11)
                g=a[:,3];net=g-.16;eq=np.r_[0,np.cumsum(net)]
                row=dict(symbol=sym,sma=sma,mode=mode,fold=f,n=len(g),gross=float(g.sum()),net08=float((g-.08).sum()),net16=float(net.sum()),profit=float(net[net>0].sum()),loss=float(-net[net<0].sum()),dd=float(np.max(np.maximum.accumulate(eq)-eq)),duration=float((a[:,1]-a[:,0]).sum()),stops=int((a[:,5]==0).sum()),transfers=int(a[:,6].sum()),loosen=int(a[:,7].sum()),above_initial=int(a[:,8].sum()),be=int(a[:,9].sum()),lock=int(a[:,10].sum()),reach3=int((a[:,4]>=1).sum()),reach5=int((a[:,4]>=2).sum()),reach15=int((a[:,4]>=3).sum()))
                out.append(row)
                for j in range(4):
                    v=a[a[:,4]==j];q=v[:,3]-.16
                    stages.append(dict(symbol=sym,sma=sma,mode=mode,fold=f,stage=j,n=len(v),net16=float(q.sum()),gross=float(v[:,3].sum()),duration=float((v[:,1]-v[:,0]).sum()),profit=float(q[q>0].sum()),loss=float(-q[q<0].sum())))
    pd.DataFrame(out).to_csv(p/(sym+'_grid.csv'),index=False)
    pd.DataFrame(stages).to_csv(p/(sym+'_stages.csv'),index=False)
    print('GRID_START',flush=True);print(pd.DataFrame(out).to_csv(index=False),flush=True);print('GRID_END',flush=True)
    print('STAGE_START',flush=True);print(pd.DataFrame(stages).to_csv(index=False),flush=True);print('STAGE_END',flush=True)
if __name__=='__main__':study(load(sys.argv[1]),sys.argv[1])
