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
b=bars(df,5,30,10,6)
x=b[['open','high','low','close']].copy()
x['ST']=st(b)
x['fast']=b.nw
x['slow']=bars(df,5,18,2,18).nw
x['NW15']=bars(df,15,30,10,6).nw.reindex(x.index,method='ffill')
x=x.dropna()
cut=x.index[-1]-pd.Timedelta(days=90)
names=['ST','fast','slow','NW15']
cross={n:(x.close>=x[n]).astype(int).diff().fillna(0).to_numpy() for n in names}
c=x.close.to_numpy();o=x.open.to_numpy();h=x.high.to_numpy();l=x.low.to_numpy()
rows=[]
for a,b in combinations(names,2):
 for side in (1,-1):
  aa=np.flatnonzero(cross[a]==side);bb=np.flatnonzero(cross[b]==side)
  # one-to-one chronological nearest matching within 60 minutes
  candidates=[]
  for i in aa:
   for j in bb[np.searchsorted(bb,i-12):np.searchsorted(bb,i+12,side='right')]:
    candidates.append((abs(j-i),i,j))
  useda=set();usedb=set()
  for _,i,j in sorted(candidates):
   if i in useda or j in usedb:continue
   useda.add(i);usedb.add(j)
   k=max(i,j)
   if k+48>=len(x):continue
   entry=o[k+1]
   fav=100*((h[k+1:k+49].max()/entry-1) if side==1 else (1-l[k+1:k+49].min()/entry))
   adv=100*((1-l[k+1:k+49].min()/entry) if side==1 else (h[k+1:k+49].max()/entry-1))
   rows.append(dict(a=a,b=b,side=side,time=x.index[k],split='test' if x.index[min(i,j)]>=cut else 'history',lag=(j-i)*5,move_before=100*side*(c[k]/c[min(i,j)]-1),mfe=fav,mae=adv,ret=100*side*(c[k+48]/entry-1)))
  print('MATCH',a,b,side,'all',len(aa),len(bb),'matched',len(useda),flush=True)
r=pd.DataFrame(rows);r.to_csv('pair_lags.csv',index=False)
r['a_first']=r.lag>0;r['b_first']=r.lag<0;r['same']=r.lag==0
print('LAGS',r.groupby(['split','a','b','side']).agg(n=('lag','size'),a_first=('a_first','mean'),b_first=('b_first','mean'),same=('same','mean'),lag=('lag','median'),move_before=('move_before','median'),mfe=('mfe','median'),mae=('mae','median'),ret=('ret','mean')).to_string(),flush=True)
# causal ST confirmation: first slow crossing after ST, before opposite ST, within 60 min
events=[]
for i in np.flatnonzero(cross['ST']):
 side=cross['ST'][i]
 if i+60>=len(x):continue
 stop=np.flatnonzero(cross['ST'][i+1:i+13]==-side)
 limit=i+1+stop[0] if len(stop) else i+13
 js=np.flatnonzero(cross['slow'][i:limit]==side)
 j=i+js[0] if len(js) else -1
 for mode,k in [('ST',i),('confirmed',j)]:
  if k<0:continue
  entry=o[k+1];fav=100*((h[k+1:k+49].max()/entry-1) if side==1 else (1-l[k+1:k+49].min()/entry))
  adv=100*((1-l[k+1:k+49].min()/entry) if side==1 else (h[k+1:k+49].max()/entry-1))
  events.append(dict(mode=mode,split='test' if x.index[i]>=cut else 'history',side=side,confirmed=j>=0,lag=(j-i)*5 if j>=0 else np.nan,aligned15=(c[k]>=x.NW15.iloc[k])==(side==1),mfe=fav,mae=adv,ret=100*side*(c[k+48]/entry-1)))
e=pd.DataFrame(events);e.to_csv('confirmation.csv',index=False)
print('CONFIRM',e.groupby(['split','mode','side','confirmed','aligned15']).agg(n=('mfe','size'),lag=('lag','median'),mfe=('mfe','median'),mae=('mae','median'),ret=('ret','mean')).to_string(),flush=True)
state=sum((x.close>=x[n]).astype(int)*2**k for k,n in enumerate(names))
z=pd.DataFrame({'state':state,'next':state.shift(-1),'split':np.where(x.index>=cut,'test','history')})
for k in (3,12,48):z[f'ret{k}']=100*(x.close.shift(-k)/x.close-1)
for a,b in combinations(names,2):
 gap=(x[a]-x[b])/x.close
 z[a+'_'+b+'_gap']=gap
 z[a+'_'+b+'_convergence']=gap.abs().diff()
z.to_csv('four_states.csv.gz',compression='gzip')
print('STATES',z.groupby(['split','state'])[['ret3','ret12','ret48']].agg(['size','mean','median']).to_string(),flush=True)
z.groupby(['split','state','next']).size().to_csv('state_transitions.csv')
