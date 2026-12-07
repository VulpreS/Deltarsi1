from nw_delta_5m import load
from nw_ema100_filter_5m import colors
import numpy as np
import pandas as pd
from pathlib import Path
import sys

def run(d,sym):
    d=d.sort_values('t').reset_index(drop=True)
    C,O,H,L=[d[k].to_numpy(float) for k in ['c','o','h','l']]
    T=pd.to_datetime(d.t.astype('int64'),unit='ms',utc=True)
    split=int(T.searchsorted(T.iloc[-1]+pd.Timedelta(minutes=5)-pd.Timedelta(days=90)))
    assert 500<split<len(d)-1000,(split,len(d))
    print('SPLIT',sym,split,len(d)-split,T.iloc[split],flush=True)
    c=d.c; ema=c.ewm(span=100,adjust=False).mean()
    atr=pd.concat([d.h-d.l,(d.h-c.shift()).abs(),(d.l-c.shift()).abs()],axis=1).max(axis=1).ewm(alpha=1/14,adjust=False).mean()
    col=colors(c); out=[]; details=[]; bins=[]
    for sma,n,h in [(18,18,8),(6,30,10)]:
        w=np.exp(-.5*(np.arange(n)/h)**2);w/=w.sum()
        nw=c.rolling(sma).mean().rolling(n).apply(lambda x:x@w[::-1],raw=True)
        z=(c-nw).to_numpy();sig=np.zeros(len(c),dtype=np.int8)
        sig[1:]=np.where((z[1:]>0)&(z[:-1]<=0),1,np.where((z[1:]<0)&(z[:-1]>=0),-1,0))
        cross=pd.Series(abs(sig))
        x12=cross.rolling(12).sum().shift(1);x24=cross.rolling(24).sum().shift(1);x48=cross.rolling(48).sum().shift(1)
        er=(c-c.shift(24)).abs()/c.diff().abs().rolling(24).sum().replace(0,np.nan)
        slope=(nw-nw.shift(12))/atr
        gap=(nw-ema).abs()/atr
        masks={'base':np.ones(len(c),bool)}
        for k,x in [(12,x12),(24,x24),(48,x48)]:
            for v in [1,2,3,4,5]:masks[f'cross{k}<={v}']=(x<=v).to_numpy()
        for v in [.15,.25,.35,.45]:masks[f'ER24>={v}']=(er>=v).to_numpy()
        for v in [.25,.5,1,2]:masks[f'gapATR>={v}']=(gap>=v).to_numpy()
        for v in [.25,.5,1]:masks[f'slopeATR>={v}']=(sig*slope>=v).to_numpy()
        for v in [2,3,4]:masks[f'cross24<={v}+ER>=.25']=((x24<=v)&(er>=.25)).to_numpy()
        ids=np.flatnonzero((sig!=0)&(sig*(nw-ema).to_numpy()>0))
        for test,lo,hi in [(False,500,split),(True,split,len(c))]:
            candidates=[]
            for i in ids[(ids>=lo)&(ids<hi-1)]:
                s=int(sig[i]);e=C[i];sl=L[i] if s==1 else H[i]
                if s*(e-sl)<=0:continue
                reason='boundary';ex=C[hi-1];j=hi-1
                for k in range(i+1,hi):
                    if s*(O[k]-sl)<=0:j=k;ex=O[k];reason='stop';break
                    if (L[k]<=sl if s==1 else H[k]>=sl):j=k;ex=sl;reason='stop';break
                    if s*col[k-1]==2 and s*col[k]==4:j=k;ex=C[k];reason='delta';break
                candidates.append((i,j,100*s*(ex/e-1),reason))
            assert candidates,(sym,sma,test)
            for name,mask in masks.items():
                trades=[];last=lo-1
                for i,j,g,reason in candidates:
                    if i<=last or not mask[i]:continue
                    trades.append((i,j,g,reason));last=j
                if not trades:continue
                a=np.array([t[2] for t in trades])
                out.append(dict(symbol=sym,sma=sma,oos=test,filter=name,n=len(a),mean=a.mean(),total=a.sum(),win=100*(a>0).mean(),stop=100*np.mean([t[3]=='stop' for t in trades])))
                if name=='base':
                    for i,j,g,reason in trades:
                        details.append(dict(symbol=sym,sma=sma,oos=test,entry=T.iloc[i],exit=T.iloc[j],side=int(sig[i]),gross_pct=g,reason=reason,cross12=x12.iloc[i],cross24=x24.iloc[i],cross48=x48.iloc[i],er24=er.iloc[i],gap_atr=gap.iloc[i],slope_atr=sig[i]*slope.iloc[i]))
    r=pd.DataFrame(out);t=pd.DataFrame(details)
    t['bucket']=pd.cut(t.cross24,[-1,1,3,5,7,np.inf],labels=['0-1','2-3','4-5','6-7','8+'])
    b=t.groupby(['sma','oos','bucket'],observed=True).gross_pct.agg(['size','mean','sum']).reset_index()
    print('BUCKETS',sym,flush=True);print(b.to_csv(index=False),flush=True)
    print('GRID',sym,flush=True);print(r.to_csv(index=False),flush=True)
    print('SELECTED',sym,flush=True)
    for sma in [6,18]:
        a=r[(r.sma==sma)&(~r.oos)];base=a[a['filter']=='base'].iloc[0]
        eligible=a[(a.n>=.25*base.n)&(a['filter']!='base')]
        if len(eligible):
            best=eligible.sort_values('mean',ascending=False).iloc[0]
            print(r[(r.sma==sma)&r['filter'].isin(['base',best['filter']])].to_csv(index=False),flush=True)
    p=Path('nw_chop_results');p.mkdir(exist_ok=True)
    r.to_csv(p/(sym+'_grid.csv'),index=False);t.to_csv(p/(sym+'_trades.csv'),index=False);b.to_csv(p/(sym+'_buckets.csv'),index=False)
if __name__=='__main__':
    sym=sys.argv[1];run(load(sym),sym)
