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

df=load(); end=df.index[-1]+pd.Timedelta(minutes=1); start=end-pd.Timedelta(days=90)
df=df.loc[df.index>=start-pd.Timedelta(days=7)]
b=bars(df,5,18,8,18); x=pd.DataFrame({'close':b.close},index=b.index)
for tf in (5,15):
    z=bars(df,tf,18,8,18)
    x[f'ST{tf}']=st(z).reindex(x.index,method='ffill')
    for length,bw,sma in [(18,8,18),(30,10,6),(18,2,18)]:
        z=bars(df,tf,length,bw,sma)
        x[f'NW{tf}_{length}_{bw}_{sma}']=z.nw.reindex(x.index,method='ffill')
x=x.loc[(x.index>start)&(x.index<=end)].dropna()
assert len(x)==25920,len(x)
rows=[]
for a,b in combinations(x.columns[1:],2):
    p,q=x[a],x[b]; dist=100*(p-q).abs()/x.close
    sa=np.sign(x.close-p);sb=np.sign(x.close-q)
    ca=sa.diff();cb=sb.diff()
    ia=np.flatnonzero(ca.fillna(0).to_numpy()!=0);ib=np.flatnonzero(cb.fillna(0).to_numpy()!=0)
    lag=[]
    for i in ia:
        cand=ib[(abs(ib-i)<=12)&(np.sign(cb.iloc[ib].to_numpy())==np.sign(ca.iloc[i]))]
        if len(cand):lag.append(int(cand[np.argmin(abs(cand-i))]-i)*5)
    rows.append(dict(a=a,b=b,n=len(x),level_corr=p.corr(q),change_corr=p.diff().corr(q.diff()),mean_usd=(p-q).abs().mean(),median_usd=(p-q).abs().median(),mean_pct=dist.mean(),median_pct=dist.median(),p95_pct=dist.quantile(.95),side_agree=(sa==sb).mean(),cross_a=len(ia),cross_b=len(ib),matched=len(lag),median_signed_lag_min=np.median(lag) if lag else np.nan,median_abs_lag_min=np.median(np.abs(lag)) if lag else np.nan))
r=pd.DataFrame(rows);r.to_csv('comparison.csv',index=False);x.to_csv('lines.csv')
print(start,end,len(x));print(r.to_string(index=False))
