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


from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, brier_score_loss
from nw_delta_mtf_exit import delta

df=load()
end=df.index[-1]+pd.Timedelta(minutes=1)
cut=end-pd.Timedelta(days=90)
base=bars(df,5,30,10,6)
for ntf in (5,15):
    x=pd.DataFrame(index=base.index)
    x['close']=base.close
    x['nw']=bars(df,ntf,30,10,6).nw.reindex(x.index,method='ffill')
    x['st']=st(base)
    tr=pd.concat([base.high-base.low,(base.high-base.close.shift()).abs(),(base.low-base.close.shift()).abs()],axis=1).max(axis=1)
    atr=tr.ewm(alpha=1/16,adjust=False).mean()
    x['gap']=(x.nw-x.st)/atr
    x['gap_change']=x.gap.diff()
    x['nw_dist']=(x.close-x.nw)/atr
    x['st_dist']=(x.close-x.st)/atr
    x['st_jump']=x.st.diff()/atr
    x['nw_slope']=x.nw.diff()/atr
    x['atr_pct']=atr/x.close
    for tf in (1,3,5,15):
        z=bars(df,tf,30,10,6)
        d=delta(z.close)
        x[f'delta{tf}']=d.reindex(x.index,method='ffill')
        x[f'delta_change{tf}']=d.diff().reindex(x.index,method='ffill')
    x=x.dropna().copy()
    x['state']=np.select([(x.close>=x.nw)&(x.close>=x.st),(x.close<x.nw)&(x.close>=x.st),(x.close<x.nw)&(x.close<x.st)],['A','B','C'],default='D')
    x['episode']=(x.state!=x.state.shift()).cumsum()
    x['age']=x.groupby('episode').cumcount()+1
    e=x.groupby('episode').agg(state=('state','first'),start=('state',lambda s:s.index[0]),duration=('state','size'))
    e['prev']=e.state.shift();e['next']=e.state.shift(-1);e['next_time']=e.start.shift(-1)
    e=e.dropna()
    e['split']=np.where(e.next_time<cut,'train',np.where(e.start>=cut,'test','boundary'))
    e=e[e.split!='boundary']
    trans=e.groupby(['split','prev','state','next']).duration.agg(['size','median','mean']).reset_index()
    trans['prob']=trans['size']/trans.groupby(['split','prev','state'])['size'].transform('sum')
    trans.to_csv(f'transitions_{ntf}.csv',index=False)
    print('NW',ntf,'TRANSITIONS',trans[trans.split=='test'].to_string(index=False),flush=True)
    feats=['gap','gap_change','nw_dist','st_dist','st_jump','nw_slope','atr_pct','age']+[f'{p}{tf}' for tf in (1,3,5,15) for p in ('delta','delta_change')]
    x['next']=x.episode.map(e['next']);x['prev']=x.episode.map(e['prev']);x['next_time']=x.episode.map(e['next_time'])
    rows=[]
    for h in (5,15,30,60,120,240):
        k=h//5
        ret=100*(x.close.shift(-k)/x.close-1)
        # future window excludes current candle
        hi=base.high.shift(-1).iloc[::-1].rolling(k).max().iloc[::-1].reindex(x.index)
        lo=base.low.shift(-1).iloc[::-1].rolling(k).min().iloc[::-1].reindex(x.index)
        z=pd.DataFrame({'state':x.state,'ret':ret,'up':(ret>0).where(ret.notna()),'mfe':100*(hi/x.close-1),'mae':100*(1-lo/x.close)})
        for split,mask in [('train',x.index<cut-pd.Timedelta(minutes=h)),('test',x.index>=cut)]:
            for state,g in z.loc[mask].dropna().groupby('state'):
                rows.append(dict(split=split,state=state,horizon=h,n=len(g),up=g.up.mean(),mean=g.ret.mean(),median=g.ret.median(),mfe=g.mfe.mean(),mae=g.mae.mean()))
    r=pd.DataFrame(rows);r.to_csv(f'forward_{ntf}.csv',index=False)
    print('FORWARD',ntf,r[r.split=='test'].to_string(index=False),flush=True)
    scores=[]
    # One observation per episode, at entry; target is next state A versus C.
    for state in ('B','D'):
        z=x[(x.state==state)&(x.age==1)&x['next'].isin(['A','C'])].copy()
        tr=z[z.next_time<cut];te=z[z.index>=cut]
        y=(tr['next']=='A').astype(int);v=(te['next']=='A').astype(int)
        for name,f in [('geometry',feats[:8]),('delta',feats[8:]),('combined',feats)]:
            if len(y.unique())<2 or len(v.unique())<2:continue
            m=HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=15,min_samples_leaf=40,l2_regularization=2,random_state=42)
            m.fit(tr[f],y);p=m.predict_proba(te[f])[:,1]
            scores.append(dict(state=state,model=name,n_train=len(tr),n_test=len(te),auc=roc_auc_score(v,p),brier=brier_score_loss(v,p),baseline_brier=np.mean((v-y.mean())**2),accuracy=np.mean((p>=.5)==v),base_accuracy=np.mean((y.mean()>=.5)==v)))
    s=pd.DataFrame(scores);s.to_csv(f'prediction_{ntf}.csv',index=False);print('PREDICTION',ntf,s.to_string(index=False),flush=True)
    x.to_csv(f'states_{ntf}.csv.gz',compression='gzip')
