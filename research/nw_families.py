"""Four independent entry families, fixed chronological selection, minute execution."""
from nw_volume_1m import load
import numpy as np
import pandas as pd
from numba import njit
from pathlib import Path
import sys,json

@njit
def simulate(ids,sides,atr,O,H,L,C,slm,rr,cap,trail,fee):
    n=len(ids);g=np.empty(n);ends=np.empty(n,np.int64)
    for k in range(n):
        i=ids[k];s=sides[k];e=O[i+1];dist=max(slm*atr[k],e*.0005)
        sl=e-s*dist;tp=e+s*rr*dist
        end=min(i+cap,len(C)-1);ex=C[end];peak=e
        for j in range(i+1,end+1):
            if s*(O[j]-sl)<=0:ex=O[j];end=j;break
            if s*(O[j]-tp)>=0:ex=O[j];end=j;break
            if (L[j]<=sl if s==1 else H[j]>=sl):ex=sl;end=j;break
            if (H[j]>=tp if s==1 else L[j]<=tp):ex=tp;end=j;break
            # trailing adjustment only for following candle
            if trail:
                peak=max(peak,H[j]) if s==1 else min(peak,L[j])
                if s*(peak-e)>=2*dist:
                    sl=max(sl,peak-dist) if s==1 else min(sl,peak+dist)
        g[k]=100*s*(ex/e-1)-fee;ends[k]=end
    return g,ends

@njit
def pick(ids,ends,mask):
    ix=np.empty(len(ids),np.int64);n=0;last=-1
    for k in range(len(ids)):
        if mask[k] and ids[k]+1>last:
            ix[n]=k;n+=1;last=ends[k]
    return ix[:n]

def study(d,sym):
    T=d.t.to_numpy(np.int64);O,H,L,C=[d[k].to_numpy(float) for k in ['o','h','l','c']]
    cut=np.searchsorted(T,T[-1]+60000-90*86400000)
    val=np.searchsorted(T,T[cut]-180*86400000)
    if len(np.unique(C[cut:]))<2 or (C<=0).any():raise ValueError('invalid price')
    rows=[];best=None;bestscore=-np.inf
    for m in [1,3,5,15,30,60]:
        g=d.groupby(T//(m*60000)).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),q=('quote','sum'),buy=('buyquote','sum'),nt=('trades','sum'),n=('c','size'))
        g=g[g.n==m];i=np.searchsorted(T,(g.index.to_numpy()+1)*m*60000)-1
        c=g.c;h=g.h;l=g.l
        tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
        a=tr.ewm(alpha=1/14,adjust=False).mean();e9=c.ewm(span=9,adjust=False).mean();e21=c.ewm(span=21,adjust=False).mean();e50=c.ewm(span=50,adjust=False).mean();e100=c.ewm(span=100,adjust=False).mean()
        er=(c-c.shift(20)).abs()/c.diff().abs().rolling(20).sum().replace(0,np.nan)
        rv=g.q/g.q.shift(1).rolling(40).mean().replace(0,np.nan)
        rt=g.nt/g.nt.shift(1).rolling(40).mean().replace(0,np.nan)
        imb=(2*g.buy-g.q)/g.q.replace(0,np.nan)
        mean=c.rolling(20).mean();sd=c.rolling(20).std()
        squeeze=(2*sd<1.5*tr.rolling(20).mean())
        narrow=((h.rolling(20).max()-l.rolling(20).min())/a<6)
        body=(c-g.o)/a
        trend=(e21>e50)&(e50>e100);down=(e21<e50)&(e50<e100)
        signals={}
        for w in [10,20,40]:
            hi=h.shift(1).rolling(w).max();lo=l.shift(1).rolling(w).min()
            b=(c>hi);s=(c<lo)
            signals[f'breakout{w}']=(b,s)
            compressed=(squeeze|narrow).shift(1).rolling(5).max().fillna(0)>0
            signals[f'breakout{w}_compression']=(b&compressed,s&compressed)
        signals['pullback9']=(trend&(c>e9)&(c.shift(1)<=e9.shift(1)),down&(c<e9)&(c.shift(1)>=e9.shift(1)))
        signals['pullback21']=(trend&(c>e21)&(c.shift(1)<=e21.shift(1)),down&(c<e21)&(c.shift(1)>=e21.shift(1)))
        for k in [1.5,2.5]:
            signals[f'volume{k}']=((rv>=k)&(rt>=1)&(imb>.1)&(body>.5),(rv>=k)&(rt>=1)&(imb<-.1)&(body<-.5))
            up=mean+k*sd;dn=mean-k*sd
            signals[f'revert{k}']=((er<.25)&(c>dn)&(c.shift(1)<=dn.shift(1)),(er<.25)&(c<up)&(c.shift(1)>=up.shift(1)))
        for family,(buy,sell) in signals.items():
            sig=np.where(buy,1,np.where(sell,-1,0));ok=(sig!=0)&(i>=1000)&(i<len(C)-1)&np.isfinite(a.to_numpy())&(a.to_numpy()>0)
            ids=i[ok];side=sig[ok];A=a.to_numpy()[ok]
            if len(ids)==0:continue
            filters={'base':np.ones(len(ids),bool),'volume':rv.to_numpy()[ok]>=1.2,'trend':np.where(side>0,trend.to_numpy()[ok],down.to_numpy()[ok]),'er':er.to_numpy()[ok]>=.25,'imb':side*imb.to_numpy()[ok]>=.1}
            for sl,rr in [(1,2),(1.5,3),(2,2),(2,4),(3,2)]:
                for cap in [max(30,12*m),max(60,36*m)]:
                    for trail in [False,True]:
                        ret,end=simulate(ids,side,A,O,H,L,C,sl,rr,cap,trail,0.)
                        for f,mask in filters.items():
                            def stats(lo,hi):
                                ix=pick(ids,end,mask&(ids>=lo)&(end<hi)&(ids<hi-cap-1));r=ret[ix];n=len(r)
                                if not n:return (0,0.,0.,0.,0.,0.,0.)
                                net=r-.08;eq=np.r_[0,np.cumsum(net)]
                                dd=np.max(np.maximum.accumulate(eq)-eq)
                                return (n,float(r.mean()),float(r.sum()),float(net.sum()),float((r-.16).sum()),float(net[net>0].sum()/max(1e-9,-net[net<0].sum())),float(dd))
                            v=stats(val,cut);t=stats(cut,len(C));a0=stats(1000,val)
                            row=[sym,m,family,f,sl,rr,cap,int(trail),*a0,*v,*t];rows.append(row)
                            score=v[3]/max(1.,v[6]) if v[0]>=50 and a0[3]>0 and v[3]>0 else -np.inf
                            if score>bestscore:bestscore=score;best=row
    cols=['symbol','tf','family','filter','sl','rr','cap','trail']+[p+'_'+k for p in ['train','val','test'] for k in ['n','mean','gross','net08','net16','pf08','dd08']]
    out=pd.DataFrame(rows,columns=cols);p=Path('nw_families_results');p.mkdir(exist_ok=True);out.to_csv(p/(sym+'_grid.csv'),index=False)
    print('GRID_START',flush=True)
    # Print compact validation-selected candidates plus family summaries; full grid artifact.
    eligible=out[(out.val_n>=50)&(out.train_net08>0)&(out.val_net08>0)].copy()
    eligible['score']=eligible.val_net08/eligible.val_dd08.clip(lower=1)
    selected=eligible.sort_values('score',ascending=False).head(20)
    print(selected.to_csv(index=False),flush=True);print('GRID_END',flush=True)
    print('SUMMARY',json.dumps(dict(symbol=sym,configs=len(out),eligible=len(eligible),both08=int((eligible.test_net08>0).sum()),both16=int(((eligible.train_net16>0)&(eligible.val_net16>0)&(eligible.test_net16>0)).sum()),best=dict(zip(cols,best)) if best is not None else None)),flush=True)
    for family,sub in out.groupby('family'):
        e=sub[(sub.val_n>=50)&(sub.train_net08>0)&(sub.val_net08>0)]
        print('FAMILY',family,len(e),int((e.test_net08>0).sum()),flush=True)
if __name__=='__main__':study(load(sys.argv[1]),sys.argv[1])
