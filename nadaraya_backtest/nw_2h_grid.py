import numpy as np
import pandas as pd
from numba import njit
from nw_regime_walkforward import load
from nw_btc_backtest import bars
@njit
def sim(o,h,l,c,signal,tp,sl,reverse):
    pos=0;entry=0.;start=0;out=[]
    for i in range(len(c)):
        d=signal[i]
        if pos!=0 and reverse and d==-pos:
            out.append((start,i, pos*(o[i]/entry-1)-.0019,3));pos=0
        if pos==0 and d!=0:
            pos=d;entry=o[i];start=i
        if pos==0:continue
        stop=entry*(1-pos*sl);take=entry*(1+pos*tp)
        hs=sl>0 and (l[i]<=stop if pos==1 else h[i]>=stop)
        ht=tp>0 and (h[i]>=take if pos==1 else l[i]<=take)
        if hs or ht:
            p=(min(o[i],stop) if pos==1 else max(o[i],stop)) if hs else take
            out.append((start,i,pos*(p/entry-1)-.0019,1 if hs else 2));pos=0
    if pos!=0:out.append((start,len(c)-1,pos*(c[-1]/entry-1)-.0019,4))
    return out
df=load()
end=df.index[-1]+pd.Timedelta(minutes=1)
cut=end-pd.Timedelta(days=90);val=cut-pd.Timedelta(days=90)
rows=[]
for sma,length,bw in [(18,18,2),(6,30,10)]:
 b=bars(df,120,length,bw,sma).dropna()
 side=(b.close>=b.nw).astype(int)
 sig=side.diff().fillna(0).astype(int)
 # right-labeled closed 2h bar signal executes at minute open at same timestamp
 for split,a,z in [('history',df.index[0],val),('validation',val,cut),('test',cut,end)]:
  x=df.loc[(df.index>=a)&(df.index<z)]
  signals=sig.reindex(x.index).fillna(0).to_numpy()
  o,h,l,c=[x[k].to_numpy() for k in ('open','high','low','close')]
  for tp in (0,.01,.015,.02,.025,.03,.04,.05):
   for sl in (0,.0025,.005,.0075,.01,.015,.02):
    for rev in (True,False):
     if not rev and (tp==0 or sl==0):continue
     trades=sim(o,h,l,c,signals,tp,sl,rev)
     if not len(trades):continue
     t=np.array(trades);r=t[:,2];eq=np.r_[0,np.cumsum(r)]
     rows.append(dict(sma=sma,length=length,bw=bw,split=split,tp=tp,sl=sl,reverse=rev,n=len(r),win=(r>0).mean(),mean=r.mean(),total=r.sum(),pf=r[r>0].sum()/max(1e-12,-r[r<0].sum()),dd=(np.maximum.accumulate(eq)-eq).max(),median_minutes=np.median(t[:,1]-t[:,0]),tp_hits=(t[:,3]==2).sum(),sl_hits=(t[:,3]==1).sum()))
q=pd.DataFrame(rows);q.to_csv('nw_2h_grid.csv',index=False)
v=q[(q.split=='validation')&(q.n>=20)].sort_values('total',ascending=False).head(15)
print('VALIDATION SELECTED',v.to_string(index=False),flush=True)
print('TEST SELECTED',q[q.split=='test'].merge(v[['sma','length','bw','tp','sl','reverse']],on=['sma','length','bw','tp','sl','reverse']).to_string(index=False),flush=True)
