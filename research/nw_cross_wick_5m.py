from nw_delta_5m import load
import pandas as pd
import numpy as np
from pathlib import Path
import sys

def study(d,sym):
    C,O,H,L,T=[d[k].to_numpy() for k in ['c','o','h','l','t']]
    cut=T[-1]-90*86400000
    rows=[]
    for sma,n,h in [(18,18,8),(6,30,10)]:
        w=np.exp(-.5*(np.arange(n)/h)**2);w/=w.sum()
        N=d.c.rolling(sma).mean().rolling(n).apply(lambda x:x@w[::-1],raw=True).to_numpy()
        z=C-N
        signals=np.zeros(len(C),dtype=np.int8)
        signals[1:]=np.where((z[1:]>0)&(z[:-1]<=0),1,np.where((z[1:]<0)&(z[:-1]>=0),-1,0))
        idx=np.flatnonzero(signals)
        for mode in ['reverse','wick']:
            for tp in [.005,.0075,.01,.0125,.015]:
                trades=[]
                last=0
                for i in idx:
                    if i<100 or i<last or i+1>=len(C):continue
                    s=int(signals[i]); e=O[i+1]; target=e*(1+s*tp)
                    stop=L[i] if s==1 else H[i]
                    if mode=='wick' and s*(e-stop)<=0:continue
                    exit=None;reason='end'
                    for j in range(i+1,len(C)):
                        if mode=='wick' and s*(O[j]-stop)<=0:
                            exit=O[j];reason='stop';break
                        if s*(O[j]-target)>=0:
                            exit=O[j];reason='tp';break
                        if mode=='wick' and (L[j]<=stop if s==1 else H[j]>=stop):
                            exit=stop;reason='stop';break
                        if (H[j]>=target if s==1 else L[j]<=target):
                            exit=target;reason='tp';break
                        if mode=='reverse' and s*(C[j]-N[j])<=0 and j+1<len(C):
                            j+=1;exit=O[j];reason='stop';break
                    if exit is None:break
                    last=j
                    if T[i]<cut<=T[j]:continue
                    gross=s*(exit/e-1)
                    net=gross-.0008*(1+exit/e)-.0004
                    trades.append((T[i]>=cut,s,gross,net,j-i,reason))
                for test in [False,True]:
                    for side in [0,1,-1]:
                        ts=[t for t in trades if t[0]==test and (side==0 or t[1]==side)]
                        if not ts:continue
                        g=np.array([t[2] for t in ts]);x=np.array([t[3] for t in ts])
                        eq=np.r_[0,np.cumsum(x)]
                        rows.append(dict(symbol=sym,sma=sma,length=n,h=h,stop_mode=mode,tp_pct=100*tp,oos=test,side=side,n=len(x),gross_mean_pct=100*g.mean(),net_mean_pct=100*x.mean(),net_sum_pct=100*x.sum(),win_pct=100*(x>0).mean(),pf=x[x>0].sum()/max(1e-12,-x[x<0].sum()),tp_hit_pct=100*np.mean([t[5]=='tp' for t in ts]),avg_stop_loss_pct=100*np.mean([t[2] for t in ts if t[5]=='stop']) if any(t[5]=='stop' for t in ts) else np.nan,median_bars=np.median([t[4] for t in ts]),additive_dd_pct=100*max(np.maximum.accumulate(eq)-eq)))
    return pd.DataFrame(rows)
if __name__=='__main__':
    sym=sys.argv[1];d=load(sym)
    print('COVERAGE',sym,len(d),pd.to_datetime(d.t.iloc[0],unit='ms'),pd.to_datetime(d.t.iloc[-1],unit='ms'),flush=True)
    r=study(d,sym);p=Path('nw_cross_wick_results');p.mkdir(exist_ok=True)
    r.to_csv(p/(sym+'.csv'),index=False)
    print('GRID',sym,flush=True)
    print(r[(r.oos)&(r.side==0)].to_string(index=False),flush=True)
    print('TRAIN_SELECTED',sym,flush=True)
    for sma in (6,18):
        a=r[(~r.oos)&(r.side==0)&(r.sma==sma)]
        if len(a):
            b=a.sort_values('net_mean_pct',ascending=False).iloc[0]
            print(r[(r.side==0)&(r.sma==sma)&(r.stop_mode==b.stop_mode)&(r.tp_pct==b.tp_pct)].to_string(index=False),flush=True)
