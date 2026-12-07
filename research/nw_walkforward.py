"""Walk-forward comparison of hourly setups and lower-timeframe execution.
Only closed candles; next-minute open execution; sequential nonoverlap.
"""
from nw_volume_1m import load
from nw_families import simulate,pick
import pandas as pd
import numpy as np
from pathlib import Path
from numba import njit
import sys,json

@njit
def entries(ids,sides,levels,A,C,L,H,ema,events,mode,wait):
    out=np.full(len(ids),-1,np.int64)
    for k in range(len(ids)):
        i=ids[k];s=sides[k]
        if mode==0:out[k]=i;continue
        touched=False
        for j in range(i+1,min(i+wait+1,len(C)-1)):
            if s*(C[j]-C[i]) < -A[k]:break
            if mode==1:
                if s*(C[j]-C[i])<=-.25*A[k]:touched=True
                if touched and events[j]==s:out[k]=j;break
            elif mode==2:
                if (L[j]<=levels[k]+.1*A[k] if s==1 else H[j]>=levels[k]-.1*A[k]):touched=True
                if touched and s*(C[j]-levels[k])>0 and events[j]==s:out[k]=j;break
            elif mode==3:
                if events[j]==s:out[k]=j;break
    return out

def study(d,sym):
    T=d.t.to_numpy(np.int64);O,H,L,C=[d[k].to_numpy(float) for k in ['o','h','l','c']]
    if len(np.unique(C[-129600:]))<2 or (C<=0).any():raise ValueError('invalid data')
    n=len(C);day=1440
    def agg(m):
        g=d.groupby(T//(m*60000)).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),q=('quote','sum'),buy=('buyquote','sum'),nt=('trades','sum'),n=('c','size'))
        g=g[g.n==m];i=np.searchsorted(T,(g.index.to_numpy()+1)*m*60000)-1
        tr=pd.concat([g.h-g.l,(g.h-g.c.shift()).abs(),(g.l-g.c.shift()).abs()],axis=1).max(axis=1)
        a=tr.ewm(alpha=1/14,adjust=False).mean()
        return g,i,a,tr
    g,i,a,tr=agg(60);c=g.c
    rv=g.q/g.q.shift(1).rolling(40).mean().replace(0,np.nan)
    rt=g.nt/g.nt.shift(1).rolling(40).mean().replace(0,np.nan)
    imb=(2*g.buy-g.q)/g.q.replace(0,np.nan)
    er=(c-c.shift(20)).abs()/c.diff().abs().rolling(20).sum().replace(0,np.nan)
    e21=c.ewm(span=21,adjust=False).mean();e50=c.ewm(span=50,adjust=False).mean()
    squeeze=(2*c.rolling(20).std()<1.5*tr.rolling(20).mean())
    narrow=(g.h.rolling(20).max()-g.l.rolling(20).min())/a<6
    comp=(squeeze|narrow).shift(1).rolling(5).max().fillna(0)>0
    setups=[]
    for w in [10,20,40]:
        hi=g.h.shift(1).rolling(w).max();lo=g.l.shift(1).rolling(w).min()
        for filt,mask in [('base',np.ones(len(c),bool)),('compression',comp),('volume',rv>=1.2)]:
            setups.append((f'break{w}_{filt}',(c>hi)&mask,(c<lo)&mask,hi,lo))
    for v in [1.5,2.5]:
        b=(rv>=v)&(rt>=1)&(imb>.1)&((c-g.o)/a>.5)
        s=(rv>=v)&(rt>=1)&(imb<-.1)&((c-g.o)/a<-.5)
        setups.append((f'volume{v}',b,s,g.o,g.o))
    for k in [1.5,2.5]:
        mean=c.rolling(20).mean();sd=c.rolling(20).std();dn=mean-k*sd;up=mean+k*sd
        setups.append((f'revert{k}',(er<.25)&(c>dn)&(c.shift(1)<=dn.shift(1)),(er<.25)&(c<up)&(c.shift(1)>=up.shift(1)),dn,up))
    # lower timeframe NW events, published only on close
    ev={};atr={}
    for m in [1,5,15]:
        x,j,b,_=agg(m);z=x.c
        w=np.exp(-.5*(np.arange(30)/10)**2);w/=w.sum()
        nw=np.convolve(z.rolling(6).mean().to_numpy(),w,'full')[:len(z)]
        diff=z.to_numpy()-nw
        s=np.zeros(len(z),np.int8);s[1:]=np.where((diff[1:]>0)&(diff[:-1]<=0),1,np.where((diff[1:]<0)&(diff[:-1]>=0),-1,0))
        event=np.zeros(n,np.int8);event[j]=s;ev[m]=event
        idx=np.searchsorted(j,np.arange(n),side='right')-1
        atr[m]=np.where(idx>=0,b.to_numpy()[np.maximum(idx,0)],np.nan)
    # expanding history + rolling validation window; last 90d is last fold.
    boundaries=list(range(n-540*day,n,90*day))+[n]
    configs=[];trade_sets=[]
    for name,b,s,hi,lo in setups:
        sign=np.where(b,1,np.where(s,-1,0));valid=(sign!=0)&(i>=200*60)&(i<n-1)&np.isfinite(a.to_numpy())&(a.to_numpy()>0)
        ids=i[valid];side=sign[valid];A=a.to_numpy()[valid];lev=np.where(side>0,np.asarray(hi)[valid],np.asarray(lo)[valid])
        for mode,m,wait in [(0,1,0)]+[(mode,m,wait) for mode in [1,2,3] for m in [1,5,15] for wait in [60,180]]:
            if mode==2 and not name.startswith('break'):continue
            ent=entries(ids,side,lev,A,C,L,H,C,ev[m],mode,wait)
            # Sort by execution time, stable deterministic ties; preserve causal setup ordering.
            ix=np.flatnonzero(ent>=0);ix=ix[np.argsort(ent[ix],kind='stable')]
            ii=ent[ix];ss=side[ix];aa=A[ix]
            if len(ii)==0:continue
            for stop,sl,rr in [('hour',1.5,3),('hour',2,2),('hour',2,4),('lower',2,3),('lower',3,4)]:
                dist=aa if stop=='hour' else atr[m][ii]
                ok=np.isfinite(dist)&(dist>0);jj=ii[ok];sss=ss[ok];dd=dist[ok]
                if not len(jj):continue
                for cap in [720,2160]:
                    for trail in [0,1]:
                        ret,end=simulate(jj,sss,dd,O,H,L,C,sl,rr,cap,trail,0.)
                        # Store non-overlapping trades per disjoint 90d slice, no boundary leakage.
                        periods=[]
                        for k,(left,right) in enumerate(zip([12000]+boundaries[:-1],boundaries)):
                            mask=(jj>=left)&(jj<right-cap-1)&(end<right)
                            take=pick(jj,end,mask);r=ret[take]
                            periods.append((len(r),float(r.sum()),float((r-.08).sum()),float((r-.16).sum())))
                        configs.append([name,mode,m,wait,stop,sl,rr,cap,trail,*[v for p in periods for v in p]])
                        trade_sets.append((jj,end,ret))
    p=Path('nw_walkforward_results');p.mkdir(exist_ok=True)
    cols=['setup','entry','tf','wait','stop_tf','sl','rr','cap','trail']+[f'p{i}_{k}' for i in range(len(boundaries)) for k in ['n','gross','net08','net16']]
    grid=pd.DataFrame(configs,columns=cols);grid.to_csv(p/(sym+'_grid.csv'),index=False)
    # Select before each fold using all previous periods; require 3 prior profitable periods when available,
    # recent 2 periods positive and minimum samples. Rank by worst recent mean net return.
    decisions=[];trades=[]
    for f in range(3,len(boundaries)):
        history=list(range(f));recent=history[-3:]
        count=grid[[f'p{k}_n' for k in history]].sum(axis=1)
        net=grid[[f'p{k}_net16' for k in history]].sum(axis=1)
        pos=(grid[[f'p{k}_net16' for k in history]]>0).sum(axis=1)
        eligible=(count>=80)&(net>0)&(pos>=max(2,len(history)-1))
        scores=[]
        for k in recent:
            eligible &= grid[f'p{k}_n']>=10
            eligible &= grid[f'p{k}_net16']>0
            scores.append(grid[f'p{k}_net16']/grid[f'p{k}_n'].replace(0,np.nan))
        score=pd.concat(scores,axis=1).min(axis=1).where(eligible,-np.inf)
        if not np.isfinite(score.max()):
            decisions.append(dict(fold=f,eligible=0,n=0,gross=0,net08=0,net16=0));continue
        k=int(score.idxmax());r=grid.iloc[k];jj,end,ret=trade_sets[k]
        left=boundaries[f-1];right=boundaries[f];take=pick(jj,end,(jj>=left)&(jj<right-int(r.cap)-1)&(end<right))
        v=ret[take];netv=v-.16;eq=np.r_[0,np.cumsum(netv)]
        row=dict(fold=f,eligible=int(eligible.sum()),**{c:r[c].item() if hasattr(r[c],'item') else r[c] for c in cols[:9]},n=len(v),gross=float(v.sum()),net08=float((v-.08).sum()),net16=float(netv.sum()),pf16=float(netv[netv>0].sum()/max(1e-9,-netv[netv<0].sum())),dd16=float(np.max(np.maximum.accumulate(eq)-eq)))
        decisions.append(row)
        for z in take:trades.append(dict(symbol=sym,fold=f,entry=int(T[jj[z]+1]),exit=int(T[end[z]]+60000),gross=float(ret[z]),net16=float(ret[z]-.16)))
    pd.DataFrame(decisions).to_csv(p/(sym+'_decisions.csv'),index=False)
    pd.DataFrame(trades).to_csv(p/(sym+'_trades.csv'),index=False)
    print('SUMMARY',json.dumps(dict(symbol=sym,configs=len(grid),boundaries=[int(T[min(x,n-1)]) for x in boundaries],decisions=decisions)),flush=True)
if __name__=='__main__':study(load(sys.argv[1]),sys.argv[1])
