"""Published signal rules, common execution and ablation of our filters.
Sources: xy3293/crypto-strategy-backtest README; paulcpk/freqtrade-strategies-that-work.
Not a reproduction of the original portfolio engines.
"""
from nw_volume_1m import load
from nw_chop_1m import colors
import numpy as np
import pandas as pd
from numba import njit
from pathlib import Path
import sys,json

@njit
def supertrend(h,l,c,a):
    n=len(c);up=(h+l)/2+3*a;dn=(h+l)/2-3*a;s=np.zeros(n,np.int8)
    for i in range(1,n):
        if i<10:continue
        if i==10:s[i]=1;continue
        if not (up[i]<up[i-1] or c[i-1]>up[i-1]):up[i]=up[i-1]
        if not (dn[i]>dn[i-1] or c[i-1]<dn[i-1]):dn[i]=dn[i-1]
        s[i]=s[i-1]
        if s[i-1]==1 and c[i]<dn[i]:s[i]=-1
        elif s[i-1]==-1 and c[i]>up[i]:s[i]=1
    return s

@njit
def run(O,H,L,C,idx,entry,exitlong,exitshort,atr,mask,stopatr,stoppercent,trail,left,right):
    pnl=[];times=[];side=0;e=0.;sl=0.;peak=0.;start=0;signal=0
    for t in range(left,right):
        while signal<len(idx) and idx[signal]+1<t:signal+=1
        if signal<len(idx) and idx[signal]+1==t:
            k=signal;signal+=1
            if side!=0 and ((side==1 and exitlong[k]) or (side==-1 and exitshort[k]) or entry[k]==-side):
                pnl.append(100*side*(O[t]/e-1));times.append(start);side=0
            if side==0 and mask[k] and entry[k]!=0:
                side=entry[k];e=O[t];start=t;peak=e
                dist=e*stoppercent if stoppercent>0 else atr[k]*stopatr
                sl=e-side*dist
        if side!=0:
            hit=L[t]<=sl if side==1 else H[t]>=sl
            if hit:
                ex=min(O[t],sl) if side==1 else max(O[t],sl)
                pnl.append(100*side*(ex/e-1));times.append(start);side=0
            elif trail:
                peak=max(peak,H[t]);sl=max(sl,peak*(1-stoppercent))
    if side!=0:pnl.append(100*side*(C[right-1]/e-1));times.append(start)
    return np.array(pnl),np.array(times)

def study(d,sym):
    T=d.t.to_numpy(np.int64);O,H,L,C=[d[x].to_numpy(float) for x in ['o','h','l','c']]
    n=len(C);day=1440
    if np.unique(C[-90*day:]).size<2:raise ValueError('invalid data')
    bounds=[0]+list(range(n-540*day,n,90*day))+[n]
    rows=[]
    for m in [15,30,60,240]:
        g=d.groupby(T//(m*60000)).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),q=('quote','sum'),buy=('buyquote','sum'),nt=('trades','sum'),n=('c','size'))
        g=g[g.n==m];idx=np.searchsorted(T,(g.index.to_numpy()+1)*m*60000)-1
        c=g.c;h=g.h;l=g.l
        tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
        def atr(w):return tr.ewm(alpha=1/w,adjust=False,min_periods=w).mean()
        def ema(w):return c.ewm(span=w,adjust=False,min_periods=w).mean()
        def cross(a,b):return (a>b)&(a.shift(1)<= (b.shift(1) if hasattr(b,'shift') else b))
        def below(a,b):return (a<b)&(a.shift(1)>= (b.shift(1) if hasattr(b,'shift') else b))
        a=atr(14);e35=ema(35);ak=atr(17);up=e35+2*ak;dn=e35-2*ak
        r=c.diff();u=r.clip(lower=0).ewm(alpha=1/14,adjust=False,min_periods=14).mean();v=(-r.clip(upper=0)).ewm(alpha=1/14,adjust=False,min_periods=14).mean();rsi=100*u/(u+v)
        fast=c.rolling(100).mean();slow=c.rolling(200).mean()
        st=supertrend(h.to_numpy(),l.to_numpy(),c.to_numpy(),atr(10).fillna(0).to_numpy())
        e800=ema(800);e9=ema(9);e21=ema(21);e200=ema(200)
        strategies=[
          ('keltner',np.where(c>up,1,np.where(c<dn,-1,0)),c<e35,c>e35,ak,2,0,False),
          ('rsi_atr',np.where(cross(rsi,70)&(fast>slow),1,np.where(below(rsi,30)&(fast<slow),-1,0)),fast<slow,fast>slow,a,1.5,0,False),
          ('supertrend',st,st==-1,st==1,atr(10),3,0,False),
          ('ema800',np.where(cross(c,e800)&(g.q>0),1,0),below(c,e800*.99),np.zeros(len(c),bool),a,0,.15,True),
          ('double_ema',np.where(cross(e9,e21)&(l>e200)&(g.q>0),1,0),below(e9,e21)|(l<e200),np.zeros(len(c),bool),a,0,.20,False)]
        col=colors(c.reset_index(drop=True),1);flip=pd.Series((np.sign(col)!=np.sign(np.r_[0,col[:-1]]))&(col!=0)&(np.r_[0,col[:-1]]!=0)).rolling(24).sum().to_numpy()
        er=((c-c.shift(24)).abs()/c.diff().abs().rolling(24).sum().replace(0,np.nan)).to_numpy()
        rv=(g.q.rolling(4).mean()/g.q.shift(4).rolling(24).mean().replace(0,np.nan)).to_numpy()
        rt=(g.nt.rolling(4).mean()/g.nt.shift(4).rolling(24).mean().replace(0,np.nan)).to_numpy()
        imb=((2*g.buy-g.q).rolling(4).sum()/g.q.rolling(4).sum().replace(0,np.nan)).to_numpy()
        ve=((c-c.shift(4)).abs()/a).to_numpy()/np.maximum(rv,1e-9)
        w=np.exp(-.5*(np.arange(30)/10)**2);w/=w.sum();nw=np.convolve(c.rolling(6).mean().to_numpy(),w,'full')[:len(c)]
        # fixed training thresholds; evaluated on later 90-day folds
        train=idx<bounds[1]
        vth=np.nanquantile(ve[train],.2)
        for name,s,el,es,A,sa,sp,trail in strategies:
            s=np.asarray(s,dtype=np.int8);A=A.to_numpy();base=np.isfinite(A)&(A>0)&(np.arange(len(c))>=800)
            masks={'base':base,'delta_direction':base&(s*col>0),'delta_stable':base&(flip<=3),'er':base&(er>=.15),'volume':base&(rv>=1.2),'trades':base&(rt>=1.2),'imbalance':base&(s*imb>=.05),'low_ve':base&(ve<=vth),'nw':base&(s*(c.to_numpy()-nw)>0),'delta_volume':base&(flip<=3)&(rv>=1.2),'delta_ve':base&(flip<=3)&(ve<=vth),'delta_er_nw':base&(flip<=3)&(er>=.15)&(s*(c.to_numpy()-nw)>0)}
            for f,mask in masks.items():
                for k,(left,right) in enumerate(zip(bounds[:-1],bounds[1:])):
                    # slice signal arrays before simulation for efficiency
                    lo=np.searchsorted(idx+1,left);hi=np.searchsorted(idx+1,right)
                    p,t=run(O,H,L,C,idx[lo:hi],s[lo:hi],np.asarray(el,dtype=np.bool_)[lo:hi],np.asarray(es,dtype=np.bool_)[lo:hi],A[lo:hi],mask[lo:hi],sa,sp,trail,left,right)
                    net=p-.16;eq=np.r_[0,np.cumsum(net)]
                    rows.append(dict(symbol=sym,tf=m,strategy=name,filter=f,fold=k,n=len(p),gross=float(p.sum()),net08=float((p-.08).sum()),net16=float(net.sum()),profit=float(net[net>0].sum()),loss=float(-net[net<0].sum()),dd=float(np.max(np.maximum.accumulate(eq)-eq))))
    out=pd.DataFrame(rows);p=Path('external_strategy_results');p.mkdir(exist_ok=True);out.to_csv(p/(sym+'_grid.csv'),index=False)
    print('GRID_START',flush=True);print(out.to_csv(index=False),flush=True);print('GRID_END',flush=True)
if __name__=='__main__':study(load(sys.argv[1]),sys.argv[1])
