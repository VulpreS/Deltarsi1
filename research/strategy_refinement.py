"""Refine Supertrend and RSI-ATR; fixed baseline plus chronological selection."""
from nw_volume_1m import load
from nw_chop_1m import colors
import numpy as np
import pandas as pd
from numba import njit
from pathlib import Path
import sys,json

@njit
def st(h,l,c,a,m):
    up=(h+l)/2+m*a;dn=(h+l)/2-m*a
    s=np.zeros(len(c),np.int8)
    for i in range(1,len(c)):
        if not np.isfinite(a[i]):continue
        if s[i-1]==0:s[i]=1;continue
        if not (up[i]<up[i-1] or c[i-1]>up[i-1]):up[i]=up[i-1]
        if not (dn[i]>dn[i-1] or c[i-1]<dn[i-1]):dn[i]=dn[i-1]
        s[i]=s[i-1]
        if s[i-1]==1 and c[i]<dn[i]:s[i]=-1
        elif s[i-1]==-1 and c[i]>up[i]:s[i]=1
    return s

@njit
def sim(O,H,L,C,idx,sig,el,es,a,mask,col,slm,management,left,right):
    pnl=[];side=0;e=0.;sl=0.;risk=0.;peak=0.;part=0.;remaining=1.;k=0
    t=left
    while t<right:
        if side==0:
            while k<len(idx) and idx[k]+1<t:k+=1
            if k>=len(idx):break
            t=max(t,idx[k]+1)
            if t>=right:break
        # Existing stop at opening precedes signal exit.
        if side!=0 and side*(O[t]-sl)<=0:
            pnl.append(part+remaining*100*side*(O[t]/e-1));side=0
        while k<len(idx) and idx[k]+1<t:k+=1
        if k<len(idx) and idx[k]+1==t:
            j=k;k+=1
            de=j>0 and side*col[j-1]==2 and side*col[j]==4
            if side!=0 and ((side==1 and el[j]) or (side==-1 and es[j]) or sig[j]==-side or (management==3 and de)):
                pnl.append(part+remaining*100*side*(O[t]/e-1));side=0
            if side==0 and mask[j] and sig[j]!=0:
                side=sig[j];e=O[t];risk=slm*a[j];sl=e-side*risk;peak=e;part=0.;remaining=1.
        if side!=0:
            if (L[t]<=sl if side==1 else H[t]>=sl):
                pnl.append(part+remaining*100*side*(sl/e-1));side=0
            else:
                peak=max(peak,H[t]) if side==1 else min(peak,L[t])
                move=side*(peak-e)
                if management==2 and remaining==1. and move>=2*risk:
                    part=100*risk/e;remaining=.5
                if management in (1,2) and move>=risk:
                    sl=max(sl,e) if side==1 else min(sl,e)
                if management==2 and move>=3*risk:
                    sl=max(sl,peak-risk) if side==1 else min(sl,peak+risk)
        t+=1
    if side!=0:pnl.append(part+remaining*100*side*(C[right-1]/e-1))
    return np.array(pnl)

def study(d,sym):
    T=d.t.to_numpy(np.int64);O,H,L,C=[d[k].to_numpy(float) for k in ['o','h','l','c']]
    n=len(C);day=1440
    if np.unique(C[-90*day:]).size<2:raise ValueError('invalid data')
    bounds=[0]+list(range(n-540*day,n,90*day))+[n]
    rows=[]
    for m in [30,60,240]:
        g=d.groupby(T//(m*60000)).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),q=('quote','sum'),buy=('buyquote','sum'),nt=('trades','sum'),n=('c','size'))
        g=g[g.n==m];idx=np.searchsorted(T,(g.index.to_numpy()+1)*m*60000)-1;c=g.c
        tr=pd.concat([g.h-g.l,(g.h-c.shift()).abs(),(g.l-c.shift()).abs()],axis=1).max(axis=1)
        def atr(w):return tr.ewm(alpha=1/w,adjust=False,min_periods=w).mean().to_numpy()
        col=colors(c.reset_index(drop=True),1);prev=np.r_[0,col[:-1]]
        flip=pd.Series((np.sign(col)!=np.sign(prev))&(col!=0)&(prev!=0)).rolling(24).sum().to_numpy()
        er=((c-c.shift(24)).abs()/c.diff().abs().rolling(24).sum().replace(0,np.nan)).to_numpy()
        rt=(g.nt.rolling(4).mean()/g.nt.shift(4).rolling(24).mean().replace(0,np.nan)).to_numpy()
        rv=(g.q.rolling(4).mean()/g.q.shift(4).rolling(24).mean().replace(0,np.nan)).to_numpy()
        specs=[]
        for w in [7,10,14]:
            a=atr(w)
            for mult in [2.,3.,4.]:
                s=st(g.h.to_numpy(),g.l.to_numpy(),c.to_numpy(),a,mult)
                for entry in ['state','flip']:
                    sig=s if entry=='state' else np.where(s!=np.r_[0,s[:-1]],s,0)
                    specs.append(('st',w,mult,entry,sig,s==-1,s==1,a))
        for w in [14,21]:
            r=c.diff();u=r.clip(lower=0).ewm(alpha=1/w,adjust=False,min_periods=w).mean();v=(-r.clip(upper=0)).ewm(alpha=1/w,adjust=False,min_periods=w).mean();rsi=100*u/(u+v)
            for level in [60,65,70]:
                for ma in [50,100]:
                    f=c.rolling(ma).mean();s=c.rolling(2*ma).mean()
                    sig=np.where((rsi>level)&(rsi.shift(1)<=level)&(f>s),1,np.where((rsi<100-level)&(rsi.shift(1)>=100-level)&(f<s),-1,0))
                    specs.append(('rsi',w,level,str(ma),sig,f<s,f>s,atr(14)))
        for family,w,param,entry,sig,el,es,a in specs:
            sig=np.asarray(sig,np.int8);el=np.asarray(el,np.bool_);es=np.asarray(es,np.bool_)
            base=(np.arange(len(c))>=800)&np.isfinite(a)&(a>0)
            masks={'base':base,'delta':base&(flip<=3),'er':base&(er>=.15),'trades':base&(rt>=1.2),'delta_er':base&(flip<=3)&(er>=.15),'delta_volume':base&(flip<=3)&(rv>=1.2)}
            for name,mask in masks.items():
                for sl in [1.5,2.,3.]:
                    for management in [0,1,2,3]:
                        out=[]
                        for left,right in zip(bounds[:-1],bounds[1:]):
                            lo=np.searchsorted(idx+1,left);hi=np.searchsorted(idx+1,right)
                            p=sim(O,H,L,C,idx[lo:hi],sig[lo:hi],el[lo:hi],es[lo:hi],a[lo:hi],mask[lo:hi],col[lo:hi],sl,management,left,right)
                            net=p-.16;eq=np.r_[0,np.cumsum(net)]
                            out.extend([len(p),float(p.sum()),float(net.sum()),float(net[net>0].sum()),float(-net[net<0].sum()),float(np.max(np.maximum.accumulate(eq)-eq))])
                        rows.append([sym,m,family,w,param,entry,name,sl,management,*out])
    cols=['symbol','tf','family','period','param','entry','filter','sl','management']+[f'p{i}_{k}' for i in range(7) for k in ['n','gross','net','profit','loss','dd']]
    grid=pd.DataFrame(rows,columns=cols);p=Path('strategy_refinement_results');p.mkdir(exist_ok=True);grid.to_csv(p/(sym+'_grid.csv'),index=False)
    decisions=[]
    for family in ['st','rsi']:
        x=grid[grid.family==family]
        for f in range(3,7):
            hist=list(range(f));recent=hist[-3:]
            count=x[[f'p{k}_n' for k in hist]].sum(axis=1)
            net=x[[f'p{k}_net' for k in hist]].sum(axis=1)
            pos=(x[[f'p{k}_net' for k in hist]]>0).sum(axis=1)
            eligible=(count>= (80 if family=='st' else 15))&(net>0)&(pos>=len(hist)-1)
            score=pd.concat([x[f'p{k}_net']/x[f'p{k}_dd'].clip(lower=1) for k in recent],axis=1).median(axis=1).where(eligible,-np.inf)
            if not np.isfinite(score.max()):decisions.append(dict(family=family,fold=f,n=0,net=0));continue
            r=x.loc[score.idxmax()]
            decisions.append(dict(family=family,fold=f,eligible=int(eligible.sum()),**{k:r[k].item() if hasattr(r[k],'item') else r[k] for k in cols[1:9] if k!='family'},**{k:float(r[f'p{f}_{k}']) for k in ['n','gross','net','profit','loss','dd']}))
    # Exact baseline controls, and fixed variant summaries by entry type.
    base=grid[((grid.family=='st')&(grid.tf==30)&(grid.period==10)&(grid.param==3)&(grid.sl==3)&(grid.management==0)&grid['filter'].isin(['base','delta','er']))|((grid.family=='rsi')&(grid.tf==240)&(grid.period==14)&(grid.param==70)&(grid.entry=='100')&(grid.sl==1.5)&(grid.management==0)&(grid['filter']=='base'))]
    print('BASE_START',flush=True);print(base.to_csv(index=False),flush=True);print('BASE_END',flush=True)
    print('SUMMARY',json.dumps(dict(symbol=sym,configs=len(grid),decisions=decisions)),flush=True)
if __name__=='__main__':study(load(sys.argv[1]),sys.argv[1])
