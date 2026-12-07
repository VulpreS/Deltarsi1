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
        p=f'data/futures/um/monthly/klines/{sym}/1m/{sym}-1m-{date}.zip'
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
    if len(d)<20000 or (d.t.diff().dropna()!=60000).any():raise RuntimeError('Discontinuous data '+sym)
    print('SOURCE Binance Vision USD-M monthly 1m',sym,flush=True)
    return d

import sys
def colors(c,k):
    ch=c.rolling(21*k).mean().diff()
    def rma(x):
        v=x.copy(); first=x.first_valid_index(); seed=first+12*k-1
        v.iloc[:seed]=np.nan;v.iloc[seed]=x.iloc[first:seed+1].mean()
        return v.ewm(alpha=1/(12*k),adjust=False).mean()
    a,b=rma(ch.clip(lower=0)),rma(-ch.clip(upper=0))
    rsi=(100*a/(a+b)).mask(b==0,100).mask((a==0)&(b!=0),0)
    ema=rsi.ewm(span=7*k,adjust=False).mean()
    m=np.minimum(rsi,100-rsi);em=np.minimum(ema,100-ema)
    with np.errstate(divide='ignore',invalid='ignore'):
        delta=np.where(rsi>ema,1,-1)*np.abs(100*np.log(m/em))
    delta=np.where(np.isfinite(delta),delta,np.nan)
    mag=np.abs(delta);prev=np.r_[np.nan,mag[:-1]]
    lev=np.select([(mag>60)&(mag>prev),(mag>60)&(mag<prev),(mag<=60)&(mag>prev),(mag<=60)&(mag<prev)],[1,2,3,4],default=0)
    return np.where(delta>0,lev,np.where(delta<0,-lev,0))
def study(d,sym):
    C,O,H,L=[d[x].to_numpy(float) for x in ['c','o','h','l']]
    T=d.t.to_numpy(dtype=np.int64);split=np.searchsorted(T,T[-1]+60000-90*86400000)
    assert len(T)-split==129600
    print('COVERAGE',sym,len(T),pd.to_datetime(T[0],unit='ms'),pd.to_datetime(T[-1],unit='ms'),flush=True)
    c=d.c;rows=[]
    for k in [1,5]:
        ema=c.ewm(span=100*k,adjust=False).mean().to_numpy()
        atr=pd.concat([d.h-d.l,(d.h-c.shift()).abs(),(d.l-c.shift()).abs()],axis=1).max(axis=1).ewm(alpha=1/(14*k),adjust=False).mean().to_numpy()
        col=colors(c,k)
        def nw(s,n,h):
            w=np.exp(-.5*(np.arange(n*k)/(h*k))**2);w/=w.sum()
            return np.convolve(c.rolling(s*k).mean().to_numpy(),w,mode='full')[:len(c)]
        a,b=nw(6,30,10),nw(18,18,8)
        gap=np.abs(a-b)/np.where(atr>0,atr,np.nan)
        flips=pd.Series((np.sign(col)!=np.sign(np.r_[0,col[:-1]]))&(col!=0)&(np.r_[0,col[:-1]]!=0))
        for sma,N in [(6,a),(18,b)]:
            z=C-N;sig=np.zeros(len(C),np.int8)
            sig[1:]=np.where((z[1:]>0)&(z[:-1]<=0),1,np.where((z[1:]<0)&(z[:-1]>=0),-1,0))
            ids=np.flatnonzero((sig!=0)&(sig*(N-ema)>0))
            masks={'base':np.ones(len(c),bool)}
            for win in sorted(set([24*k,120])):
                dc=flips.rolling(win).sum().to_numpy()
                xc=pd.Series(abs(sig)).rolling(win).sum().shift(1).to_numpy()
                er=((c-c.shift(win)).abs()/c.diff().abs().rolling(win).sum().replace(0,np.nan)).to_numpy()
                for lim in [1,2,3,5]:masks[f'delta{win}<={lim}']=dc<=lim
                for lim in [4,8,12,20]:masks[f'cross{win}<={lim}']=xc<=lim
                masks[f'ER{win}>=.15']=er>=.15
                p,q,r=dc<=1,xc<=4,gap>=.25
                votes=p.astype(int)+q.astype(int)+r.astype(int)
                masks[f'strict{win}']=votes==3
                masks[f'moderate{win}']=votes>=2
            for v in [.25,.5,1]:masks[f'gap>={v}']=gap>=v
            for oos,lo,hi in [(False,500*k,split),(True,split,len(C))]:
                candidates=[]
                for i in ids[(ids>=lo)&(ids<hi-1)]:
                    s=int(sig[i]);e=C[i];sl=L[i] if s==1 else H[i]
                    if s*(e-sl)<=0:continue
                    j=hi-1;ex=C[j];reason=2
                    for t in range(i+1,hi):
                        if s*(O[t]-sl)<=0:j=t;ex=O[t];reason=0;break
                        if (L[t]<=sl if s==1 else H[t]>=sl):j=t;ex=sl;reason=0;break
                        if s*col[t-1]==2 and s*col[t]==4:j=t;ex=C[t];reason=1;break
                    candidates.append((i,j,100*s*(ex/e-1),reason))
                if not candidates:print('NO_SIGNALS',sym,k,sma,oos,flush=True)
                for name,mask in masks.items():
                    last=lo-1;tr=[]
                    for i,j,g,r in candidates:
                        if i<=last or not mask[i]:continue
                        tr.append((g,r,j-i));last=j
                    if not tr:continue
                    x=np.array(tr);g=x[:,0]
                    rows.append(dict(symbol=sym,scale=k,sma=sma,oos=oos,filter=name,n=len(g),mean=g.mean(),total=g.sum(),win=100*(g>0).mean(),stop=100*(x[:,1]==0).mean(),pf=g[g>0].sum()/max(1e-12,-g[g<0].sum()),median_minutes=np.median(x[:,2])))
    if not rows:raise RuntimeError('No signals')
    return pd.DataFrame(rows)
if __name__=='__main__':
    sym=sys.argv[1];r=study(load(sym),sym);p=Path('nw_chop_1m_results');p.mkdir(exist_ok=True)
    r.to_csv(p/(sym+'.csv'),index=False)
    print('GRID',sym,flush=True);print(r.to_csv(index=False),flush=True)
    print('SELECTED',sym,flush=True)
    for (k,sma),a in r[~r.oos].groupby(['scale','sma']):
        base=a[a['filter']=='base'].iloc[0]
        b=a[(a.n>=.25*base.n)&(a['filter']!='base')]
        if len(b):
            f=b.sort_values('mean',ascending=False).iloc[0]['filter']
            print(r[(r.scale==k)&(r.sma==sma)&r['filter'].isin(['base',f])].to_csv(index=False),flush=True)
