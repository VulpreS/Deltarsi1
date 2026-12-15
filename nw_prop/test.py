import pandas as pd,numpy as np,glob,sys
def load(s):
 d=pd.concat([pd.read_csv(f,header=None,skiprows=1 if b'open_time' in __import__('zipfile').ZipFile(f).open(f.split('/')[-1][:-4]+'.csv').read(100) else 0,usecols=range(5)) for f in sorted(glob.glob('data/'+s+'*.zip'))])
 d.index=pd.to_datetime(d.pop(0),unit='ms')
 d.columns=list('ohlc')
 assert d.index.equals(pd.date_range('2022-01-01','2026-01-01',freq='h',inclusive='left')),s
 assert (d.l<=d[['o','c']].min(axis=1)).all() and (d.h>=d[['o','c']].max(axis=1)).all()
 return d
def signals(d,tf,mode):
 x=d.resample(str(tf)+'h').agg(dict(o='first',h='max',l='min',c='last'))
 c=x.c
 w=np.exp(-.5*(np.arange(30)/10)**2)
 nw=c.rolling(6).mean().rolling(30).apply(lambda a:a@w[::-1]/w.sum(),raw=True)
 a=c.diff()
 sm=lambda v:v.ewm(alpha=1/27,adjust=False).mean()
 r=100*sm(a.clip(lower=0))/sm(a.abs())
 z=r-r.ewm(span=7,adjust=False).mean()
 atr=(np.maximum(x.h,c.shift())-np.minimum(x.l,c.shift())).ewm(alpha=1/14,adjust=False).mean()
 side=np.sign(c-nw)
 trend=np.sign(nw-c.ewm(span=100,adjust=False).mean())
 cross=side.ne(side.shift())
 if mode=='cross':sig=side*cross
 elif mode=='fade':sig=side*((side==trend)&(side*z<0)&(side*z.diff()>0)&(side*z.shift().diff()<=0))
 elif mode=='break':sig=trend*(((trend>0)&(c>x.h.shift().rolling(24).max()))|((trend<0)&(c<x.l.shift().rolling(24).min())))
 else:sig=side*(cross&(side==trend))
 if mode=='ridge':
  # At bar open, use only completed candles. Predict next 24h open/open return.
  H=24//tf
  features=pd.concat([(c-nw)/atr,nw.diff(3)/atr,z,z.diff(),r,atr/c,
                      c.pct_change(H),c.pct_change(7*H),
                      (x.h-c)/(x.h-x.l),(c-x.l)/(x.h-x.l)],axis=1).shift()
  target=x.o.shift(-H)/x.o-1
  pred=pd.Series(0.,index=x.index)
  for date in pd.date_range('2024-01','2025-12',freq='MS'):
   train=(x.index>=date-pd.DateOffset(months=18)) & (x.index<date-pd.Timedelta(hours=24)) & features.notna().all(axis=1)
   test=(x.index>=date)&(x.index<date+pd.DateOffset(months=1))
   f=features.loc[train]
   assert len(f)>1000 and f.index[-1]+pd.Timedelta(hours=24)<date
   norm=((features-f.mean())/f.std().clip(lower=1e-8)).clip(-5,5).fillna(0)
   A=norm.loc[train].values
   y=target.loc[train].values
   coef=np.linalg.solve(A.T@A+len(y)*.1*np.eye(A.shape[1]),A.T@(y-y.mean()))
   pred.loc[test]=norm.loc[test].values@coef+y.mean()
  direction=side.shift()
  entry=direction*((direction==trend.shift())&(direction*pred>.003))
  return pd.DataFrame(dict(sig=entry,atr=atr.shift(),side=direction)).reindex(d.index).ffill()
 return pd.DataFrame(dict(sig=sig,atr=atr,side=side)).shift().reindex(d.index).ffill()
D=[load(s) for s in ['BTC','ETH']]
def run(tf,mode,start,end,cost,k):
 arr=[d.join(signals(d,tf,mode)).loc[start:end].to_numpy() for d in D]
 idx=D[0].loc[start:end].index
 eq=peak=1.;pos={};curve=[];n=0;dd=dayloss=0
 for i,t in enumerate(idx):
  if t.hour==0:base=eq
  worst=eq
  for j,b in enumerate(arr):
   o,h,l,c,s,a,side=b[i]
   if j in pos:
    q,e,st,prev,born=pos[j]
    eq+=q*(o-prev)
    if q*side<0 or i-born>=48 or q*(o-st)<=0 or i==len(idx)-1:
     eq-=abs(q)*o*cost;del pos[j];continue
   elif s and i%tf==0 and i<len(idx)-1:
    q=s*min(base*.003/(k*a+2*cost*o),base/o)
    e=o;st=e-s*k*a;born=i;eq-=abs(q)*o*cost;n+=1
   else:continue
   adverse=l if q>0 else h
   hit=q*(adverse-st)<=0
   worst+=q*((st if hit else adverse)-o)-abs(q)*o*cost*2
   if hit:
    eq+=q*(st-o)-abs(q)*st*cost;pos.pop(j,None)
   else:
    eq+=q*(c-o)
    if q*(c/e-1)>abs(q)*.01:st=e
    pos[j]=(q,e,st,c,born)
  peak=max(peak,eq);dd=min(dd,min(eq,worst)/peak-1);dayloss=min(dayloss,min(eq,worst)/base-1);curve.append(eq)
 m=pd.Series(curve,index=idx).resample('ME').last()
 m=m/m.shift(fill_value=1)-1
 return [tf,mode,start,k,cost,n,100*(eq-1),100*m.median(),100*m.min(),sum(m>=.05),sum(m>0),100*dd,100*dayloss],m
rows=[];months={}
for tf in [2,4]:
 for mode in ['cross','filter','fade','break']:
  for start,end in [('2022-04','2023'),('2024','2025')]:
   for k,cost in [(2,.001),(1.5,.001),(2.5,.001),(2,.0015)]:
    row,m=run(tf,mode,start,end,cost,k);rows.append(row);months[str(row[:5])]=m
pd.DataFrame(rows,columns='hours mode start ATR cost trades total_pct median_pct worst_month_pct months_ge5 positive_months drawdown_pct daily_low_pct'.split()).round(4).to_csv('results.csv',index=False)
pd.DataFrame(months).to_csv('months.csv')

# Re-select quarterly using only prior monthly returns, stress costs included.
M=pd.DataFrame({(h,mode,c):pd.concat([months[str([h,mode,start,2,c])] for start in ['2022-04','2024']])
  for h in (2,4) for mode in ('cross','filter','fade','break') for c in (.001,.0015)})
assert not M.isna().any().any()
wf=[]
for i in range(21,len(M),3):
 history=M.iloc[i-18:i].xs(.0015,axis=1,level=2)
 score=history.mean()-0.25*history.std()
 h,mode=score.idxmax()
 active=score.max()>0
 for t,v in M.iloc[i:i+3].iterrows():
  wf.append([t,h,mode if active else 'cash',v[h,mode,.001] if active else 0,v[h,mode,.0015] if active else 0])
out=pd.DataFrame(wf,columns=['month','hours','mode','base','stress'])
assert len(out)==24
out.to_csv('quarterly.csv',index=False)
for col in ['base','stress']:
 print(col,'compounded', (1+out[col]).prod()-1,'months >= 5%',sum(out[col]>=.05))

# Evaluate pre-specified model, with risk screens as research flags only.
ml=[]
for tf in [2,4]:
 for k in [1.5,2,2.5]:
  for cost in [.001,.0015]:
   row,m=run(tf,'ridge','2024','2025',cost,k)
   assert len(m)==24 and np.isfinite(row[5:]).all()
   ml.append(row+[row[-2]>-7 and row[-1]>-3 and row[9]==24])
   m.to_csv(f'ridge_{tf}_{k}_{cost}.csv')
report=pd.DataFrame(ml,columns='hours mode start ATR cost trades total_pct median_pct worst_month_pct months_ge5 positive_months drawdown_pct daily_low_pct meets_screen'.split()).round(4)
report.to_csv('ridge.csv',index=False)
print(report.to_string(index=False))
import os
if os.getenv('GITHUB_STEP_SUMMARY'):
 with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as summary:
  print('### BTC + ETH | 2024–25 | monthly ridge refit, no funding, approximate intraday lows\n```\n'+report.to_string(index=False)+'\n```',file=summary)
