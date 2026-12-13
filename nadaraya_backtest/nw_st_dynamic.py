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

    from sklearn.metrics import log_loss
    from numba import njit
    x['prev']=x.state.where(x.age==1).shift().where(x.age==1).ffill()
    for k in (1,3,6,12):
        x[f'gap_lag{k}']=x.gap.shift(k)
        x[f'abs_gap_change{k}']=x.gap.abs().diff(k)
        x[f'ret{k}']=x.close.pct_change(k)
    x['wick_up']=(base.high-pd.concat([base.open,base.close],axis=1).max(axis=1))/atr
    x['wick_down']=(pd.concat([base.open,base.close],axis=1).min(axis=1)-base.low)/atr
    x['body']=(base.close-base.open)/atr
    x['volume_rel']=base.volume/base.volume.rolling(48).mean() if 'volume' in base else 0.
    x['state_code']=x.state.map(dict(A=0,B=1,C=2,D=3))
    x['prev_code']=x.prev.map(dict(A=0,B=1,C=2,D=3))
    e=x.groupby('episode').agg(state=('state','first'),start=('state',lambda s:s.index[0]))
    x['next']=x.episode.map(e.state.shift(-1))
    x['next_time']=x.episode.map(e.start.shift(-1))
    features=[c for c in x.columns if c not in ['close','nw','st','state','episode','prev','next','next_time']]
    x[features]=x[features].replace([np.inf,-np.inf],np.nan)
    valcut=cut-pd.Timedelta(days=90)
    model=lambda:HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=15,min_samples_leaf=60,l2_regularization=2,random_state=42)
    rows=[]
    for state in 'ABCD':
        z=x[(x.state==state)&x['next'].notna()]
        tr=z[z.next_time<valcut];va=z[(z.index>=valcut)&(z.next_time<cut)];te=z[z.index>=cut]
        m=model();m.fit(tr[features],tr['next'])
        for split,g in [('val',va),('test',te)]:
            p=m.predict_proba(g[features]);pred=m.classes_[p.argmax(1)]
            for threshold in (.5,.6,.7,.75,.8,.85,.9,.95):
                mask=p.max(1)>=threshold
                rows.append(dict(state=state,split=split,threshold=threshold,n=int(mask.sum()),accuracy=np.mean(pred[mask]==g['next'].to_numpy()[mask]) if mask.any() else np.nan,baseline=(g['next']==tr['next'].mode()[0]).mean()))
    out=pd.DataFrame(rows);out.to_csv(f'dynamic_{ntf}.csv',index=False);print('DYNAMIC',ntf,out.to_string(index=False),flush=True)
    @njit
    def outcomes(o,h,l,c,barrier,horizon,side):
        n=len(c);y=np.full(n,np.nan);r=np.full(n,np.nan);duration=np.zeros(n,np.int64)
        for i in range(n-horizon-1):
            entry=o[i+1];take=entry*(1+side*barrier);stop=entry*(1-side*barrier)
            for j in range(i+1,i+horizon+1):
                hitstop=l[j]<=stop if side==1 else h[j]>=stop
                hittake=h[j]>=take if side==1 else l[j]<=take
                if hitstop or hittake:
                    y[i]=0 if hitstop else 1
                    r[i]=-barrier if hitstop else barrier
                    duration[i]=j-i;break
            if duration[i]==0:
                y[i]=0;r[i]=side*(c[i+horizon]/entry-1);duration[i]=horizon
        return y,r,duration
    b=base.reindex(x.index)
    results=[];predictions=[]
    for horizon in (12,48):
      for barrier in (.0025,.005,.01,.015):
       for side in (1,-1):
        y,ret,dur=outcomes(b.open.to_numpy(),b.high.to_numpy(),b.low.to_numpy(),b.close.to_numpy(),barrier,horizon,side)
        valid=np.isfinite(y)
        tr=(x.index<valcut-pd.Timedelta(minutes=5*horizon))&valid
        va=(x.index>=valcut)&(x.index<cut-pd.Timedelta(minutes=5*horizon))&valid
        te=(x.index>=cut)&valid
        m=model();m.fit(x.loc[tr,features],y[tr])
        pv=m.predict_proba(x.loc[va,features])[:,1];pt=m.predict_proba(x.loc[te,features])[:,1]
        def simulate(mask,p,threshold):
            ids=np.flatnonzero(mask);rr=[];last=-1
            for i,prob in zip(ids,p):
                if i<=last or prob<threshold:continue
                rr.append(ret[i]-.0019);last=i+dur[i]
            a=np.array(rr)
            return len(a),float(a.mean()) if len(a) else np.nan,float(a.sum()),float((a>0).mean()) if len(a) else np.nan
        thresholds=(.5,.6,.7,.75,.8,.85,.9,.95)
        choices=[]
        for t in thresholds:
            n,avg,total,win=simulate(va,pv,t)
            if n>=30 and avg>0:choices.append((total,t))
            results.append(dict(horizon=horizon,barrier=barrier,side=side,split='val',threshold=t,n=n,mean=avg,total=total,win=win,auc=roc_auc_score(y[va],pv)))
        if choices:
            t=max(choices)[1];n,avg,total,win=simulate(te,pt,t)
            results.append(dict(horizon=horizon,barrier=barrier,side=side,split='test_selected',threshold=t,n=n,mean=avg,total=total,win=win,auc=roc_auc_score(y[te],pt)))
        else:
            results.append(dict(horizon=horizon,barrier=barrier,side=side,split='test_no_signal',threshold=np.nan,n=0,mean=np.nan,total=0,win=np.nan,auc=roc_auc_score(y[te],pt)))
    out=pd.DataFrame(results);out.to_csv(f'barriers_{ntf}.csv',index=False);print('BARRIERS',ntf,out[out.split!='val'].to_string(index=False),flush=True)
