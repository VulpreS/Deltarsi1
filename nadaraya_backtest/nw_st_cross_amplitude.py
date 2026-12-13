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
base=bars(df,5,30,10,6)
x=base[['open','high','low','close']].copy()
x['st']=st(base)
for tf in (5,15):
    x[f'nw{tf}']=bars(df,tf,30,10,6).nw.reindex(x.index,method='ffill')
x=x.dropna()
cut=x.index[-1]-pd.Timedelta(days=90)
rows=[]
def study(name,signal):
    s=signal.to_numpy()
    o,h,l,c=[x[k].to_numpy() for k in ('open','high','low','close')]
    ids=np.flatnonzero(s)
    for k,i in enumerate(ids):
        if i+1>=len(x):continue
        side=s[i];entry=o[i+1]
        opposite=ids[k+1:][s[ids[k+1:]]==-side]
        end=int(opposite[0]) if len(opposite) else len(x)-1
        for horizon in (3,6,12,24,48,0):
            j=min(i+horizon,len(x)-1) if horizon else end
            if (horizon and i+horizon>=len(x)) or (not horizon and not len(opposite)):continue
            fav=100*((h[i+1:j+1]/entry-1) if side==1 else (1-l[i+1:j+1]/entry))
            adv=100*((1-l[i+1:j+1]/entry) if side==1 else (h[i+1:j+1]/entry-1))
            if not len(fav):continue
            row=dict(event=name,time=x.index[i],split='test' if x.index[i]>=cut else 'history',side=side,horizon=horizon*5 if horizon else 'opposite',mfe=max(0,fav.max()),mae=max(0,adv.max()),ret=100*side*(c[j]/entry-1),duration=(j-i)*5)
            for p in (.1,.2,.3,.5,.75,1,1.5,2,3):
                hits=np.flatnonzero(fav>=p)
                row[f'hit_{p}']=int(len(hits)>0)
                row[f'time_{p}']=(hits[0]+1)*5 if len(hits) else np.nan
                row[f'adverse_{p}']=max(0,adv[:hits[0]+1].max()) if len(hits) else np.nan
            rows.append(row)
def cross(a,b):
    above=a>=b
    return above.astype(int).diff().fillna(0)
for line in ('nw5','nw15','st'):
    study('price_'+line,cross(x.close,x[line]))
for line in ('nw5','nw15'):
    study(line+'_st',cross(x[line],x.st))
    state=pd.Series(np.select([(x.close>=x[line])&(x.close>=x.st),(x.close<x[line])&(x.close>=x.st),(x.close<x[line])&(x.close<x.st)],['A','B','C'],default='D'),index=x.index)
    ep=state[state.ne(state.shift())]
    for seq in ('ABA','ABC','CDC','CDA'):
        hits=ep.eq(seq[2])&ep.shift().eq(seq[1])&ep.shift(2).eq(seq[0])
        sig=pd.Series(0,index=x.index);sig.loc[ep.index[hits]]=1 if seq[-1]=='A' else -1
        # opposite exit for confirmed sequence is next entry into opposite agreed state
        other=ep.eq('C' if seq[-1]=='A' else 'A')
        sig.loc[ep.index[other]]=-1 if seq[-1]=='A' else 1
        # use separate event direction filter in summary
        study(line+'_'+seq,sig)
r=pd.DataFrame(rows)
r=r[~((r.event.str.endswith(('ABA','CDA')))&(r.side==-1)) & ~((r.event.str.endswith(('ABC','CDC')))&(r.side==1))]
r.to_csv('cross_events.csv.gz',index=False,compression='gzip')
g=r.groupby(['event','split','side','horizon'])
summary=g.agg(n=('mfe','size'),mfe_mean=('mfe','mean'),mfe_median=('mfe','median'),mfe_p10=('mfe',lambda s:s.quantile(.1)),mfe_p25=('mfe',lambda s:s.quantile(.25)),mfe_p75=('mfe',lambda s:s.quantile(.75)),mfe_p90=('mfe',lambda s:s.quantile(.9)),mae_median=('mae','median'),ret_mean=('ret','mean'),duration_median=('duration','median'))
for p in (.1,.2,.3,.5,.75,1,1.5,2,3):
    summary[f'hit_{p}']=g[f'hit_{p}'].mean()
    summary[f'time_{p}']=g[f'time_{p}'].median()
    summary[f'adverse_{p}']=g[f'adverse_{p}'].median()
summary.to_csv('cross_summary.csv')
print(summary.reset_index().query("split == 'test'").to_string(index=False),flush=True)
