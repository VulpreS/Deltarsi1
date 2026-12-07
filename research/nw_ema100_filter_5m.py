from nw_delta_5m import load
import numpy as np
import pandas as pd
from pathlib import Path
import sys

def colors(c):
    # Exact default Pine Delta: SMA21, RSI12 Wilder, EMA7, mirrored log.
    ch=c.rolling(21).mean().diff()
    def rma(x):
        v=x.copy()
        k=x.first_valid_index()
        seed=k+11
        v.iloc[:seed]=np.nan
        v.iloc[seed]=x.iloc[k:seed+1].mean()
        return v.ewm(alpha=1/12,adjust=False).mean()
    a,b=rma(ch.clip(lower=0)),rma(-ch.clip(upper=0))
    rsi=(100*a/(a+b)).mask(b==0,100).mask((a==0)&(b!=0),0)
    ema=rsi.ewm(span=7,adjust=False).mean()
    m=np.minimum(rsi,100-rsi); em=np.minimum(ema,100-ema)
    with np.errstate(divide='ignore',invalid='ignore'):
        delta=np.where(rsi>ema,1,-1)*np.abs(100*np.log(m/em))
    delta=np.where(np.isfinite(delta),delta,np.nan)
    mag=np.abs(delta); prev=np.r_[np.nan,mag[:-1]]
    level=np.select([(mag>60)&(mag>prev),(mag>60)&(mag<prev),
                     (mag<=60)&(mag>prev),(mag<=60)&(mag<prev)],
                    [1,2,3,4],default=0)
    return np.where(delta>0,level,np.where(delta<0,-level,0))

def study(d,sym):
    C,O,H,L,T=[d[k].to_numpy() for k in ['c','o','h','l','t']]
    ema=d.c.ewm(span=100,adjust=False).mean().to_numpy()
    col=colors(d.c)
    cut=T[-1]+300000-90*86400000
    split=np.searchsorted(T,cut)
    rows=[]
    modes=[('fixed',x) for x in [.005,.0075,.01,.0125,.015]]+[(x,0) for x in ['reverse','bright_medium','medium_weak','either']]
    for sma,n,h in [(18,18,8),(6,30,10)]:
        w=np.exp(-.5*(np.arange(n)/h)**2);w/=w.sum()
        N=d.c.rolling(sma).mean().rolling(n).apply(lambda x:x@w[::-1],raw=True).to_numpy()
        z=C-N
        sig=np.zeros(len(C),dtype=np.int8)
        sig[1:]=np.where((z[1:]>0)&(z[:-1]<=0),1,np.where((z[1:]<0)&(z[:-1]>=0),-1,0))
        for filt in [True,False]:
            ids=np.flatnonzero((sig!=0)&((sig*(N-ema)>0) if filt else True))
            for mode,tp in modes:
                for test,lo,hi in [(False,500,split),(True,max(500,split),len(C))]:
                    trades=[];last=lo-1;forced=0
                    for i in ids[(ids>=lo)&(ids<hi-1)]:
                        if i<=last:continue
                        s=int(sig[i]);e=C[i]
                        stop=min(O[i],L[i]) if s==1 else max(O[i],H[i])
                        if s*(e-stop)<=0:continue
                        target=e*(1+s*tp)
                        for j in range(i+1,hi):
                            if s*(O[j]-stop)<=0:ex=O[j];reason='stop';break
                            if tp and s*(O[j]-target)>=0:ex=O[j];reason='tp';break
                            if (L[j]<=stop if s==1 else H[j]>=stop):ex=stop;reason='stop';break
                            if tp and (H[j]>=target if s==1 else L[j]<=target):ex=target;reason='tp';break
                            a,b=s*col[j-1],s*col[j]
                            bm=(a==1 and b==2)
                            mw=(a==2 and b==4)
                            if (mode=='reverse' and sig[j]==-s) or (mode=='bright_medium' and bm) or (mode=='medium_weak' and mw) or (mode=='either' and (bm or mw)):
                                ex=C[j];reason='signal';break
                        else:
                            j=hi-1;ex=C[j];reason='boundary';forced+=1
                        last=j
                        gross=s*(ex/e-1);net=gross-.0008*(1+ex/e)-.0004
                        trades.append((s,gross,net,j-i,reason))
                    for side in [0,1,-1]:
                        ts=[t for t in trades if side==0 or t[0]==side]
                        if not ts:continue
                        g=np.array([t[1] for t in ts]);x=np.array([t[2] for t in ts]);eq=np.r_[0,np.cumsum(x)]
                        rows.append(dict(symbol=sym,sma=sma,length=n,h=h,ema_filter=filt,exit_mode=mode,tp_pct=100*tp,oos=test,side=side,n=len(x),gross_mean_pct=100*g.mean(),net_mean_pct=100*x.mean(),net_sum_pct=100*x.sum(),win_pct=100*(x>0).mean(),pf=x[x>0].sum()/max(1e-12,-x[x<0].sum()),stop_pct=100*np.mean([t[4]=='stop' for t in ts]),boundary_n=sum(t[4]=='boundary' for t in ts),median_bars=np.median([t[3] for t in ts]),additive_dd_pct=100*max(np.maximum.accumulate(eq)-eq)))
    return pd.DataFrame(rows)

if __name__=='__main__':
    sym=sys.argv[1];d=load(sym)
    print('COVERAGE',sym,len(d),pd.to_datetime(d.t.iloc[0],unit='ms'),pd.to_datetime(d.t.iloc[-1],unit='ms'),flush=True)
    r=study(d,sym);p=Path('nw_ema100_results');p.mkdir(exist_ok=True)
    r.to_csv(p/(sym+'.csv'),index=False)
    print('OOS_GRID',sym,flush=True)
    print(r[r.oos & (r.side==0)].to_csv(index=False),flush=True)
    print('TRAIN_SELECTED',sym,flush=True)
    for sma in [6,18]:
        for filt in [True,False]:
            a=r[(~r.oos)&(r.side==0)&(r.sma==sma)&(r.ema_filter==filt)&(r.n>=100)]
            if len(a):
                b=a.sort_values('net_mean_pct',ascending=False).iloc[0]
                print(r[(r.side==0)&(r.sma==sma)&(r.ema_filter==filt)&(r.exit_mode==b.exit_mode)&(r.tp_pct==b.tp_pct)].to_csv(index=False),flush=True)
