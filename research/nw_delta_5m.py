import pandas as pd
import numpy as np
import requests, time
from pathlib import Path
from datetime import datetime, timezone
def load(sym):
    import io, zipfile, calendar
    from concurrent.futures import ThreadPoolExecutor
    today=pd.Timestamp.now(tz='UTC').normalize()
    end=today.replace(day=1)-pd.Timedelta(days=1)
    start=(end-pd.DateOffset(years=3)+pd.Timedelta(days=1)).replace(day=1)
    months=pd.date_range(start,end,freq='MS')
    def month(m):
        date=m.strftime('%Y-%m')
        p=f'data/futures/um/monthly/klines/{sym}/5m/{sym}-5m-{date}.zip'
        for base in ['https://data.binance.vision/','https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/']:
            for attempt in range(3):
                try:
                    r=requests.get(base+p,timeout=45)
                    if r.status_code==404: break
                    r.raise_for_status()
                    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                        with z.open(next(n for n in z.namelist() if n.endswith('.csv'))) as f:
                            x=pd.read_csv(f,header=None,usecols=range(6),names=['t','o','h','l','c','v'])
                    x=x.apply(pd.to_numeric,errors='coerce').dropna()
                    print(sym,date,len(x),flush=True)
                    return x
                except Exception as e:
                    print(sym,date,str(e),flush=True)
                    time.sleep(attempt+1)
        return None
    with ThreadPoolExecutor(max_workers=4) as pool:
        parts=list(pool.map(month,months))
    first=next((i for i,x in enumerate(parts) if x is not None),None)
    if first is None or any(x is None for x in parts[first:]):raise RuntimeError('Missing archive '+sym)
    d=pd.concat(parts[first:]).drop_duplicates('t').sort_values('t').reset_index(drop=True)
    if len(d)<20000 or (d.t.diff().dropna()!=300000).any():raise RuntimeError('Discontinuous data '+sym)
    print('SOURCE Binance Vision USD-M monthly 5m',sym,flush=True)
    return d
def study(d,sym):
    c=d.c; diff=c.diff(); up=diff.clip(lower=0); dn=-diff.clip(upper=0)
    def rma(x):
        y=x.copy(); y.iloc[:27]=np.nan; y.iloc[27]=x.iloc[1:28].mean()
        return y.ewm(alpha=1/27,adjust=False).mean()
    a,b=rma(up),rma(dn); rsi=100*a/(a+b); delta=rsi-rsi.ewm(span=7,adjust=False).mean()
    atr=pd.concat([d.h-d.l,(d.h-c.shift()).abs(),(d.l-c.shift()).abs()],axis=1).max(axis=1).ewm(alpha=1/14,adjust=False).mean()
    out=[]
    cut=d.t.iloc[-1]-90*86400000
    for sma,L,h in [(18,18,8),(6,30,10)]:
        w=np.exp(-.5*(np.arange(L)/h)**2); w/=w.sum()
        nw=c.rolling(sma).mean().rolling(L).apply(lambda x: x@w[::-1],raw=True)
        for side in [1,-1]:
            z=side*(c-nw); q=side*delta
            cross=(z>0)&(z.shift()<=0)
            fade=(q.shift()<0)&(q>q.shift())
            peaks=(q.shift(1)<q.shift(2))&(q.shift(1)<q)&(q.shift(1)<0)
            two=peaks.rolling(24).sum()>=2
            signals={'cross':cross,'fade':cross&fade,'two':cross&fade&two}
            ret=np.zeros(len(d),bool)
            for i in np.flatnonzero(cross):
                impulse=False
                for j in range(i+1,min(i+25,len(d)-1)):
                    if z.iloc[j]<=0: break
                    impulse=impulse or (z.iloc[j]>.5*atr.iloc[j] and q.iloc[j]>0)
                    touch=(d.l.iloc[j]<=nw.iloc[j]+.1*atr.iloc[j]) if side==1 else (d.h.iloc[j]>=nw.iloc[j]-.1*atr.iloc[j])
                    if impulse and touch and q.iloc[j]<q.iloc[j-1]:
                        ret[j]=True;break
            signals['retest']=ret
            O,H,Lo,C,Z,A,T=[np.asarray(x) for x in [d.o,d.h,d.l,c,z,atr,d.t]]
            for mode,sig in signals.items():
                for tp in [0,.003,.005,.0075,.01,.015,.02]:
                    trades=[]; last=-1
                    for i in np.flatnonzero(sig):
                        if i<100 or i<=last or i+1>=len(d):continue
                        e=O[i+1]; look=3 if mode=='retest' else 12
                        sl=(min(Lo[i-look+1:i+1])-.1*A[i]) if side==1 else (max(H[i-look+1:i+1])+.1*A[i])
                        if side*(e-sl)<=0:continue
                        for j in range(i+1,min(i+577,len(d))):
                            if side*(O[j]-sl)<=0: exit=O[j];break
                            if (Lo[j]<=sl if side==1 else H[j]>=sl):exit=sl;break
                            if tp and (H[j]>=e*(1+tp) if side==1 else Lo[j]<=e*(1-tp)):exit=e*(1+side*tp);break
                            if not tp and Z[j]<=0 and j+1<len(d):j+=1;exit=O[j];break
                            exit=C[j]
                        last=j
                        gross=side*(exit/e-1)
                        if T[i]<cut<=T[j]:continue
                        trades.append((T[i]>=cut,gross-.0008*(1+exit/e)-.0004))
                    for test in [False,True]:
                        x=np.array([v for t,v in trades if t==test])
                        if not len(x):continue
                        out.append(dict(symbol=sym,sma=sma,length=L,h=h,side=side,mode=mode,tp=tp,oos=test,n=len(x),mean_pct=100*x.mean(),win_pct=100*(x>0).mean(),pf=x[x>0].sum()/max(1e-12,-x[x<0].sum())))
    return out
if __name__=='__main__':
    import sys
    sym=sys.argv[1]
    d=load(sym)
    print(sym,len(d),pd.to_datetime(d.t.iloc[0],unit='ms'),pd.to_datetime(d.t.iloc[-1],unit='ms'),flush=True)
    out=pd.DataFrame(study(d,sym))
    Path('nw_results').mkdir(exist_ok=True)
    out.to_csv('nw_results/'+sym+'.csv',index=False)
    print(out.sort_values('mean_pct',ascending=False).head(20).to_string(index=False))
