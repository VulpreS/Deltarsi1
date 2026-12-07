"""BTC ETH: higher Delta fade entry, mirror exits and chronological fade order.
Zero fees; closed native candles; next minute open; protective candle stops.
"""
from nw_volume_1m import load
from nw_mtf_1m import indicators
import numpy as np
import pandas as pd
from numba import njit
from pathlib import Path
import sys,json

@njit
def simulate(O,H,L,C,entry,cross,delta,low,high,mirror,left,right,stopmode,exitmode,maxstage):
    rows=[];side=0;e=0.;sl=0.;stage=0;start=0;armed=False
    for t in range(max(left,2),right):
        i=t-1
        if side!=0 and side*(O[t]-sl)<=0:
            rows.append((start,t,side,100*side*(O[t]/e-1),stage,0));side=0
        if side!=0:
            promoted=False
            if stopmode!=0 and stage<maxstage and side*cross[stage+1,i]>0:
                cand=low[stage+1,i] if side==1 else high[stage+1,i]
                if np.isfinite(cand):
                    stage+=1;promoted=True
                    if stopmode==1:sl=cand
                    else:sl=max(sl,cand) if side==1 else min(sl,cand)
            close=False
            if exitmode==0:
                close=not promoted and side*delta[stage,i-1]==2 and side*delta[stage,i]==4
            else:
                hits=mirror[0,i] if side==1 else mirror[1,i]
                if hits>0:armed=True
                if exitmode in (1,2,3):close=hits>0
                elif exitmode==4:close=armed and side*cross[0,i]<0
                elif exitmode==5:close=armed and side*cross[2,i]<0
            if side*(O[t]-sl)<=0:
                rows.append((start,t,side,100*side*(O[t]/e-1),stage,0));side=0
            elif close:
                rows.append((start,t,side,100*side*(O[t]/e-1),stage,1));side=0
        if side==0 and i>=left and entry[i]!=0:
            s=entry[i];cand=low[0,i] if s==1 else high[0,i]
            if s*(O[t]-cand)>0:
                side=s;e=O[t];sl=cand;stage=0;start=t;armed=False
        if side!=0 and (L[t]<=sl if side==1 else H[t]>=sl):
            rows.append((start,t,side,100*side*(sl/e-1),stage,0));side=0
    if side!=0:rows.append((start,right-1,side,100*side*(C[right-1]/e-1),stage,2))
    return rows

def study(d,sym):
    T=d.t.to_numpy(np.int64);O,H,L,C=[d[k].to_numpy(float) for k in ['o','h','l','c']]
    n=len(C);day=1440
    assert np.unique(C[-90*day:]).size>1
    bounds=[1500]+list(range(n-540*day,n,90*day))+[n]
    out=[];tfs=[1,3,5,15,30,60]
    groups=[(3,5,15)]
    for sma in [6,18]:
        cross=np.zeros((6,n),np.int8);delta=np.zeros((6,n),np.int8);low=np.full((6,n),np.nan);high=low.copy()
        states={};ema={}
        for j,m in enumerate(tfs):
            g=d.groupby(T//(m*60000)).agg(c=('c','last'),h=('h','max'),l=('l','min'),n=('c','size'))
            g=g[g.n==m];idx=np.searchsorted(T,(g.index.to_numpy()+1)*m*60000)-1
            c=g.c.reset_index(drop=True);N,E,z,S,D=indicators(c,sma)
            k=np.searchsorted(idx,np.arange(n),side='right')-1;safe=np.maximum(k,0)
            cross[j,idx]=S;delta[j]=np.where(k>=0,D[safe],0);low[j,idx]=g.l.to_numpy();high[j,idx]=g.h.to_numpy()
            prev=np.r_[0,D[:-1]]
            fade=np.where(np.isin(abs(prev),[1,3])&np.isin(abs(D),[2,4])&(np.sign(prev)==np.sign(D)),np.sign(D),0)
            weak=np.where((abs(prev)==2)&(abs(D)==4)&(np.sign(prev)==np.sign(D)),np.sign(D),0)
            ss={}
            for typ,events in [('fade',fade),('weak',weak)]:
                last=np.maximum.accumulate(np.where(events!=0,np.arange(len(D)),-100000))
                v=events[np.maximum(last[safe],0)]
                age=safe-last[safe]
                ts=idx[np.maximum(last[safe],0)]
                valid=(k>=0)&(age>=0)&np.isin(abs(delta[j]),[2,4])&(np.sign(delta[j])==v)
                ss[typ]=(v,age,ts,valid)
            states[m]=ss
            if m==1:
                for span in [50,100]:
                    ema[span]=np.where(k>=0,N[safe]-c.ewm(span=span,adjust=False).mean().to_numpy()[safe],np.nan)
        ids=np.flatnonzero(cross[0]!=0);side=cross[0,ids];one=np.ones(len(ids),bool)
        em={'none':one,'ema50':side*ema[50][ids]>0,'ema100':side*ema[100][ids]>0}
        for ms in groups:
            label='_'.join(map(str,ms))
            for typ in ['fade']:
                # mirror states require same sign and still fading; all/any/strict majority.
                for window in [2,4]:
                    ev=[states[m][typ] for m in ms]
                    val=[v & (a<window) for _,a,_,v in ev]
                    pos=np.sum([v&(x[0]>0) for x,v in zip(ev,val)],axis=0)
                    neg=np.sum([v&(x[0]<0) for x,v in zip(ev,val)],axis=0)
                    need=len(ms)
                    masks={'all':np.where(side==1,neg[ids]>=need,pos[ids]>=need)}
                    if len(ms)>1 and typ=='fade' and window in [2,4]:
                        times=[x[2][ids] for x in ev]
                        # strict chronology, no ties counted; native signal close times.
                        masks['small_first']=masks['all']&np.logical_and.reduce([times[j]<times[j+1] for j in range(len(ms)-1)])
                        masks['large_first']=masks['all']&np.logical_and.reduce([times[j]>times[j+1] for j in range(len(ms)-1)])
                    mirrors={}
                    for ex,threshold in [(1,need),(2,1),(3,need//2+1),(4,need),(5,need)]:
                        mirrors[ex]=np.stack([pos>=threshold,neg>=threshold]).astype(np.int8)
                    mirrors[0]=mirrors[1]
                    for order,mask in masks.items():
                        if not ((window==2 and order=='all') or (window==4 and order=='large_first')):continue
                        for en,ee in [('none',em['none'])]:
                            entry=np.zeros(n,np.int8);entry[ids[mask&ee]]=side[mask&ee]
                            # baseline promotion with exact SL; compare mirrored exits;
                            # expanded stage and tighten-only tested for control/all/NW1m exits.
                            settings=[(1,0,3),(1,1,3),(2,0,3)]
                            
                            for stopmode,ex,maxstage in settings:
                                for f,(lo,hi) in enumerate(zip(bounds[:-1],bounds[1:])):
                                    a=np.asarray(simulate(O,H,L,C,entry,cross,delta,low,high,mirrors[ex],lo,hi,stopmode,ex,maxstage),dtype=float).reshape(-1,6)
                                    g=a[:,3];eq=np.r_[0,np.cumsum(g)]
                                    out.append(dict(symbol=sym,sma=sma,group=label,fade=typ,window=window,order=order,ema=en,stopmode=stopmode,exit=ex,maxstage=maxstage,fold=f,n=len(g),wins=int((g>0).sum()),losses=int((g<0).sum()),flat=int((g==0).sum()),gross=float(g.sum()),profit=float(g[g>0].sum()),loss=float(-g[g<0].sum()),dd=float(np.max(np.maximum.accumulate(eq)-eq)),duration=float((a[:,1]-a[:,0]).sum()),stops=int((a[:,5]==0).sum()),reach3=int((a[:,4]>=1).sum()),reach5=int((a[:,4]>=2).sum()),reach15=int((a[:,4]>=3).sum()),reach30=int((a[:,4]>=4).sum()),reach60=int((a[:,4]>=5).sum())))
    grid=pd.DataFrame(out);p=Path('nw_winrate_results');p.mkdir(exist_ok=True)
    grid.to_csv(p/(sym+'_grid.csv'),index=False)
    print('WINRATE_START',flush=True);print(grid.to_csv(index=False),flush=True);print('WINRATE_END',flush=True)
if __name__=='__main__':study(load(sys.argv[1]),sys.argv[1])
