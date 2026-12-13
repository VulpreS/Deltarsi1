import numpy as np
import pandas as pd
from itertools import combinations
from nw_regime_walkforward import load
from nw_btc_backtest import bars

def st(b):
    h,l,c=b.high.to_numpy(),b.low.to_numpy(),b.close.to_numpy()
    p=np.r_[c[0],c[:-1]]
    tr=np.maximum(h-l,np.maximum(abs(h-p),abs(l-p)))
    a=np.full(len(c),np.nan); a[15]=tr[:16].mean()
    for i in range(16,len(c)): a[i]=(15*a[i-1]+tr[i])/16
    u=(h+l)/2+3*a; d=(h+l)/2-3*a
    s=np.full(len(c),np.nan); down=True;s[15]=u[15]
    for i in range(16,len(c)):
        if not (u[i]<u[i-1] or c[i-1]>u[i-1]):u[i]=u[i-1]
        if not (d[i]>d[i-1] or c[i-1]<d[i-1]):d[i]=d[i-1]
        down=not(c[i]>u[i]) if down else c[i]<d[i]
        s[i]=u[i] if down else d[i]
    return pd.Series(s,index=b.index)



df=load()
base=bars(df,5,18,2,18)
for shift in (0,1):
 x=base.copy()
 x['slow']=base.nw.shift(shift)
 x['fast']=bars(df,5,30,10,6).nw.shift(shift)
 x['nw15']=bars(df,15,30,10,6).nw.shift(shift).reindex(x.index,method='ffill')
 x['st']=st(base)
 x=x.dropna()
 cut=x.index[-1]-pd.Timedelta(days=90)
 side=np.where(x.close>=x.st,1,-1)
 flips=np.flatnonzero(np.r_[False,side[1:]!=side[:-1]])
 rows=[]
 for i,j in zip(flips[:-1],flips[1:]):
  d=side[i]
  if j<=i+1:continue
  signals={'ST':i}
  for name in ('slow','fast','nw15'):
   v=(x.close-x[name]).to_numpy()*d
   g=np.flatnonzero((v[i:j]>=0)&(v[i-1:j-1]<0))
   if len(g):signals[name+'_price']=i+g[0]
   v=(x[name]-x.st).to_numpy()*d
   g=np.flatnonzero((v[i:j]>=0)&(v[i-1:j-1]<0))
   if len(g):signals[name+'_line']=i+g[0]
   v=x[name].diff().to_numpy()*d
   g=np.flatnonzero((v[i:j]>0)&(v[i-1:j-1]<=0))
   if len(g):signals[name+'_slope']=i+g[0]
  for name,k in signals.items():
   if k+1>=j:continue
   p=x.open.iloc[k+1];z=x.iloc[k+1:j]
   mfe=100*(z.high.max()/p-1 if d==1 else 1-z.low.min()/p)
   mae=100*(1-z.low.min()/p if d==1 else z.high.max()/p-1)
   rows.append(dict(time=x.index[k],split='test' if x.index[i]>=cut else 'history',signal=name,side=d,lag=(k-i)*5,duration=(j-k)*5,mfe=mfe,mae=mae,aligned15=d*(x.close.iloc[k]-x.nw15.iloc[k])>=0,ret=100*d*(x.close.iloc[j-1]/p-1)))
 q=pd.DataFrame(rows)
 for t in (.5,.7,1,1.5,2):q['hit'+str(t)]=q.mfe>=t
 q.to_csv(f'control_{shift}.csv',index=False)
 print('SHIFT',shift,q.groupby(['split','signal','side']).agg(n=('mfe','size'),mean=('mfe','mean'),median=('mfe','median'),p75=('mfe',lambda a:a.quantile(.75)),p90=('mfe',lambda a:a.quantile(.9)),hit07=('hit0.7','mean'),hit1=('hit1','mean'),hit15=('hit1.5','mean'),lag=('lag','median'),duration=('duration','median'),mae=('mae','median'),ret=('ret','mean')).to_string(),flush=True)
