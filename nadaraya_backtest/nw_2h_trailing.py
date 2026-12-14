import numpy as np
import pandas as pd
from numba import njit
from nw_regime_walkforward import load
from nw_btc_backtest import bars
@njit
def sim(o,h,l,c,signal,sl,triggers,locks):
    pos=0;entry=0.;start=0;lock=0.;out=[]
    for i in range(len(c)):
        if pos==0 and signal[i]!=0:
            pos=signal[i];entry=o[i];start=i;lock=-sl
        if pos==0:continue
        stop=entry*(1+pos*lock);take=entry*(1+pos*.03)
        hs=l[i]<=stop if pos==1 else h[i]>=stop
        ht=h[i]>=take if pos==1 else l[i]<=take
        if hs or ht:
            p=(min(o[i],stop) if pos==1 else max(o[i],stop)) if hs else take
            out.append((start,i,pos*(p/entry-1)-.0019, (1 if lock<0 else 5) if hs else 2));pos=0
            continue
        mfe=(h[i]/entry-1) if pos==1 else (1-l[i]/entry)
        for k in range(len(triggers)):
            if mfe>=triggers[k]:lock=max(lock,locks[k])
    if pos!=0:out.append((start,len(c)-1,pos*(c[-1]/entry-1)-.0019,4))
    return out
df=load()
end=df.index[-1]+pd.Timedelta(minutes=1);cut=end-pd.Timedelta(days=90);val=cut-pd.Timedelta(days=90)
plans=[('control',[],[])]
for t in (.0025,.005,.0075,.01,.0125,.015,.02):
 for lock in (0,.0019):plans.append((f'BE_{t}_{lock}',[t],[lock]))
plans.append(('steps',[.0075,.015,.02,.025],[.0019,.005,.01,.015]))
rows=[]
for sma,length,bw in [(18,18,2),(6,30,10)]:
 b=bars(df,120,length,bw,sma).dropna();sig=(b.close>=b.nw).astype(int).diff().fillna(0).astype(int)
 for split,a,z in [('history',df.index[0],val),('validation',val,cut),('test',cut,end)]:
  x=df.loc[(df.index>=a)&(df.index<z)];signals=sig.reindex(x.index).fillna(0).to_numpy()
  o,h,l,c=[x[k].to_numpy() for k in ('open','high','low','close')]
  for sl in (.015,.02):
   for name,triggers,locks in plans:
    t=np.array(sim(o,h,l,c,signals,sl,np.array(triggers,dtype=float),np.array(locks,dtype=float)))
    if not len(t):continue
    r=t[:,2];eq=np.r_[0,np.cumsum(r)]
    rows.append(dict(sma=sma,sl=sl,plan=name,split=split,n=len(r),win=(r>1e-9).mean(),be=(abs(r)<=1e-9).sum(),mean=r.mean(),total=r.sum(),pf=r[r>0].sum()/max(1e-12,-r[r<0].sum()),dd=(np.maximum.accumulate(eq)-eq).max(),tp_hits=(t[:,3]==2).sum(),initial_sl=(t[:,3]==1).sum(),moved_sl=(t[:,3]==5).sum()))
q=pd.DataFrame(rows);q.to_csv('nw_2h_trailing.csv',index=False)
v=q[(q.split=='validation')&(q.n>=20)].sort_values('total',ascending=False).head(12)
print('VALIDATION SELECTED',v.to_string(index=False),flush=True)
print('TEST SELECTED',q[q.split=='test'].merge(v[['sma','sl','plan']],on=['sma','sl','plan']).to_string(index=False),flush=True)
print('CONTROLS',q[q.plan=='control'].to_string(index=False),flush=True)
