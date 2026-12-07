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
                            x=pd.read_csv(f,header=None,usecols=[0,1,2,3,4,5,7,8,10],names=['t','o','h','l','c','v','quote','trades','buyquote'])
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

from nw_chop_1m import colors
import sys
def study(d,sym):
    c=d.c;C,O,H,L=[d[x].to_numpy(float) for x in ['c','o','h','l']]
    T=d.t.to_numpy(np.int64);split=np.searchsorted(T,T[-1]+60000-90*86400000)
    if c.iloc[split:].nunique()<2 or (d.buyquote>d.quote+1e-6).any() or (d.quote<0).any():raise ValueError('Invalid data')
    print('VOLUME_CHECK',sym,len(d),d.quote.min(),d.quote.max(),d.buyquote.sum()/d.quote.sum(),flush=True)
    q=d.quote;buy=d.buyquote;nt=d.trades
    def ratio(a,b):return a/b.replace(0,np.nan)
    tr=pd.concat([d.h-d.l,(d.h-c.shift()).abs(),(d.l-c.shift()).abs()],axis=1).max(axis=1)
    atr=tr.ewm(alpha=1/14,adjust=False).mean()
    features={}
    for w in [1,5,15,30,60]:
        v=q.rolling(w).mean()
        features[f'rvol{w}']=ratio(v,q.shift(w).rolling(120).mean())
        features[f'rtrades{w}']=ratio(nt.rolling(w).mean(),nt.shift(w).rolling(120).mean())
        features[f'imb{w}']=ratio((2*buy-q).rolling(w).sum(),q.rolling(w).sum())
        if w>1:
            features[f'v_eff{w}']=ratio((c-c.shift(w)).abs()/atr,features[f'rvol{w}'])
            features[f'absorb{w}']=ratio(features[f'rvol{w}'],(c-c.shift(w)).abs()/atr+.1)
    # Volume weighted price, relative to recent price volatility.
    vw=ratio((c*q).rolling(60).sum(),q.rolling(60).sum())
    features['vwapdist']=(c-vw)/atr
    ema=c.ewm(span=100,adjust=False).mean().to_numpy();col=colors(c,1)
    flips=pd.Series((np.sign(col)!=np.sign(np.r_[0,col[:-1]]))&(col!=0)&(np.r_[0,col[:-1]]!=0)).rolling(120).sum().to_numpy()
    er=ratio((c-c.shift(120)).abs(),c.diff().abs().rolling(120).sum()).to_numpy()
    rows=[];bins=[]
    for sma,n,h in [(6,30,10),(18,18,8)]:
        w=np.exp(-.5*(np.arange(n)/h)**2);w/=w.sum()
        N=np.convolve(c.rolling(sma).mean().to_numpy(),w,'full')[:len(c)]
        z=C-N;sig=np.zeros(len(C),np.int8);sig[1:]=np.where((z[1:]>0)&(z[:-1]<=0),1,np.where((z[1:]<0)&(z[:-1]>=0),-1,0))
        ids=np.flatnonzero((sig!=0)&(sig*(N-ema)>0)&(np.arange(len(c))>=1000)&(np.arange(len(c))<len(c)-1))
        ids=ids[np.where(sig[ids]>0,C[ids]>L[ids],C[ids]<H[ids])]
        cross=pd.Series(abs(sig)).rolling(120).sum().shift(1).to_numpy()
        p=flips[ids]<=3;strict=p&(cross[ids]<=8)&(er[ids]>=.15)
        train=ids<split
        masks={'base':np.ones(len(ids),bool),'delta3':p,'strict':strict}
        for name,f in features.items():
            x=f.to_numpy()[ids]
            if name.startswith('imb') or name=='vwapdist':x=x*sig[ids]
            valid=np.isfinite(x);fit=x[train&valid]
            if len(fit)==0:continue
            th=np.quantile(fit,[.2,.4,.6,.8])
            for k,t in enumerate(th):
                for direction,mask in [('lo',valid&(x<=t)),('hi',valid&(x>=t))]:
                    if k not in [0,1,2,3]:continue
                    masks[f'{name}_{direction}{(k+1)*20}']=mask
                    if k in [0,3]:
                        masks[f'delta3_{name}_{direction}{(k+1)*20}']=mask&p
                        masks[f'strict_{name}_{direction}{(k+1)*20}']=mask&strict
        for period,lo,hi in [('train',1000,split),('test',split,len(c))]:
            candidates=[]
            for k in np.flatnonzero((ids>=lo)&(ids<hi-1)):
                i=ids[k];s=int(sig[i]);e=C[i];sl=L[i] if s==1 else H[i]
                j=hi-1;ex=C[j];stop=0
                for t in range(i+1,hi):
                    if s*(O[t]-sl)<=0:j=t;ex=O[t];stop=1;break
                    if (L[t]<=sl if s==1 else H[t]>=sl):j=t;ex=sl;stop=1;break
                    if s*col[t-1]==2 and s*col[t]==4:j=t;ex=C[t];break
                candidates.append((k,i,j,100*s*(ex/e-1),stop))
            a=np.array(candidates);ki=a[:,0].astype(int)
            for name,mask in masks.items():
                last=lo-1;v=[]
                for k,i,j,g,stop in a[mask[ki]]:
                    if i<=last:continue
                    v.append((g,stop));last=j
                if v:
                    b=np.array(v);g=b[:,0]
                    rows.append(dict(symbol=sym,sma=sma,period=period,filter=name,n=len(g),mean=g.mean(),total=g.sum(),profit=g[g>0].sum(),loss=-g[g<0].sum(),stop=b[:,1].mean()))
    return pd.DataFrame(rows)
if __name__=='__main__':
    sym=sys.argv[1];r=study(load(sym),sym);p=Path('nw_volume_results');p.mkdir(exist_ok=True)
    r.to_csv(p/(sym+'.csv'),index=False)
    print('GRID_START',flush=True);print(r.to_csv(index=False),flush=True);print('GRID_END',flush=True)
