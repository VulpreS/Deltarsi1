"""Trade-level ML: independent counterfactual labels, purged chronological training, executable one-position OOS."""
from nw_regime_walkforward import load,regime
from nw_btc_backtest import bars
from nw_delta_mtf_exit import delta
from nw_grid import metrics
import numpy as np
import pandas as pd
from numba import njit
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance

@njit
def labels(O,H,L,C,E,ids,PL,PH,F,CL,configs):
    m=len(ids);n=len(configs)
    R=np.full((m,n),np.nan);X=np.full((m,n),-1,np.int64);MFE=np.full((m,n),np.nan);MAE=MFE.copy();Risk=MFE.copy()
    for k in range(m):
        i=ids[k];d=E[i];e=O[i]
        for j in range(n):
            st,ex,mode,be=configs[j];st=int(st);ex=int(ex);mode=int(mode)
            sl=PL[st,i] if d==1 else PH[st,i]
            risk=100*d*(e-sl)/e
            if not np.isfinite(risk) or risk<=0 or risk>3:continue
            Risk[k,j]=risk;mf=0.;ma=0.;end=min(i+2880,len(C)-1);p=O[end]
            for t in range(i,end+1):
                o=O[t];p=o;reason=False
                if d*(o-sl)<=0:reason=True
                elif t>i:
                    if mode==0 and E[t]==-d:reason=True
                    elif mode!=0:
                        v=PL[ex,t] if d==1 else PH[ex,t]
                        if np.isfinite(v) and d*(CL[ex,t]-v)<0 and (mode!=3 or F[t]==d):reason=True
                if reason or t==end:
                    R[k,j]=100*d*(p/e-1);X[k,j]=t;break
                if mode>=2:
                    v=PL[ex,t] if d==1 else PH[ex,t]
                    if np.isfinite(v) and d*(o-v)>0 and d*(v-sl)>0:sl=v
                adverse=L[t] if d==1 else H[t];fav=H[t] if d==1 else L[t]
                if d*(adverse-sl)<=0:
                    p=min(o,sl) if d==1 else max(o,sl)
                    ma=min(ma,100*d*(p/e-1));R[k,j]=100*d*(p/e-1);X[k,j]=t;break
                mf=max(mf,100*d*(fav/e-1));ma=min(ma,100*d*(adverse/e-1))
                if be>0 and mf>=be and d*(e-sl)>0:sl=e
            MFE[k,j]=mf;MAE[k,j]=ma
    return R,X,MFE,MAE,Risk

def main():
    df=load();n=len(df);day=1440
    B={tf:bars(df,tf,18,8,18) for tf in [1,3,5,15,30,60,240]}
    b3=B[3];b15=B[15];x=b3.close-b15.nw.reindex(b3.index,method='ffill')
    cross=pd.Series(np.where((x>0)&(x.shift()<=0),1,np.where((x<0)&(x.shift()>=0),-1,0)),index=x.index)
    E=cross.reindex(df.index,fill_value=0).to_numpy(np.int8)
    ids=np.flatnonzero((E!=0)&(np.arange(n)>=30*day)&(np.arange(n)<n-2880))
    idx=df.index[ids];s=E[ids];features={'side':s,'phase':regime(df)[ids],'hour_sin':np.sin(2*np.pi*idx.hour/24),'hour_cos':np.cos(2*np.pi*idx.hour/24),'weekday':idx.dayofweek}
    PL=[];PH=[];CL=[];nw={}
    def take(a):return a.reindex(idx,method='ffill').to_numpy()
    def full(a):return a.reindex(df.index,method='ffill').to_numpy()
    for tf,b in B.items():
        c=b.close;atr=pd.concat([b.high-b.low,(b.high-c.shift()).abs(),(b.low-c.shift()).abs()],axis=1).max(axis=1).ewm(alpha=1/14,adjust=False).mean()
        z=delta(c);rg=(b.high-b.low).replace(0,np.nan);prefix=f'{tf}m_'
        f={'nw_slope':(b.nw-b.nw.shift(3))/atr,'price_nw':(c-b.nw)/atr,'atr_pct':atr/c*100,'atr_change':atr/atr.shift(5)-1,'body':(c-b.open)/rg,'upper_wick':(b.high-pd.concat([c,b.open],axis=1).max(axis=1))/rg,'lower_wick':(pd.concat([c,b.open],axis=1).min(axis=1)-b.low)/rg,'close_location':(c-b.low)/rg,'range_atr':rg/atr,'delta':z,'delta_change':z.diff(),'delta_change3':z.diff(3),'volume_ratio':b.volume/b.volume.rolling(20).mean(),'return3':c.pct_change(3),'return10':c.pct_change(10)}
        for span in [50,100,200]:
            ema=c.ewm(span=span,adjust=False).mean();f['ema'+str(span)]=(c-ema)/atr
        for key,val in f.items():features[prefix+key]=take(val)
        nw[tf]=take(b.nw)
        if tf in [3,5,15]:
            for p in [3,5]:
                l=b.low.shift(p);h=b.high.shift(p);pl=l.where(l==b.low.rolling(2*p+1).min()).ffill();ph=h.where(h==b.high.rolling(2*p+1).max()).ffill()
                PL.append(full(pl));PH.append(full(ph));CL.append(full(c))
                features[prefix+f'low_dist{p}']=take((c-pl)/atr);features[prefix+f'high_dist{p}']=take((ph-c)/atr)
                features[prefix+f'swing_low_change{p}']=take(pl.diff(10)/atr);features[prefix+f'swing_high_change{p}']=take(ph.diff(10)/atr)
    for tf in [1,3,5,30,60,240]:features[f'nw_gap_{tf}_15']=100*(nw[tf]/nw[15]-1)
    for m in [20,80]:features[f'cross_count_{m}']=take(cross.abs().rolling(m).sum())
    Z=delta(b15.close);F=full(pd.Series(np.where((Z>0)&(Z<Z.shift()),1,np.where((Z<0)&(Z>Z.shift()),-1,0)),index=b15.index))
    # fixed menu of structural exits; chosen before ML fits, previous grid informed the menu.
    configs=np.array([[2,4,3,.5],[2,4,2,.5],[0,4,3,.5],[2,4,2,0],[5,5,2,0],[5,5,1,0],[0,0,2,.5],[2,2,0,0]],float)
    R,T,MFE,MAE,Risk=labels(*(df[c].to_numpy(float) for c in ['open','high','low','close']),E,ids,np.stack(PL),np.stack(PH),F,np.stack(CL),configs)
    X=pd.DataFrame(features,index=idx).replace([np.inf,-np.inf],np.nan)
    for j in range(len(configs)):X[f'risk_{j}']=Risk[:,j]
    dataset=X.copy();dataset['entry_minute']=ids
    for j in range(len(configs)):
        dataset[f'ret_{j}']=R[:,j];dataset[f'exit_minute_{j}']=T[:,j];dataset[f'mfe_{j}']=MFE[:,j];dataset[f'mae_{j}']=MAE[:,j]
    dataset.to_csv('ml_trade_dataset.csv.gz',compression='gzip')
    print('SIGNALS',len(ids),'FEATURES',X.shape[1],flush=True)
    arr=X.to_numpy();rows=[];predrows=[];imp=[];bins=[];deals=[]
    def evaluate(test,choice,allowed,fold,policy,cost):
        last=-1;rets=[];sides=[]
        for k,j,ok in zip(test,choice,allowed):
            if not ok or ids[k]<last or T[k,j]<0:continue
            last=T[k,j]+1;ret=R[k,j]-cost;rets.append(ret);sides.append(s[k])
            deals.append(dict(fold=fold,policy=policy,cost=cost,entry=str(idx[k]),exit=str(df.index[T[k,j]]),side=s[k],config=j,gross=R[k,j],net=ret))
        r=np.array(rets);eq=np.r_[1.,np.cumprod(1+r/100)];dd=100*np.max(1-eq/np.maximum.accumulate(eq))
        rows.append(dict(fold=fold,policy=policy,cost=cost,trades=len(r),pnl=r.sum(),dd=dd,pf=r[r>0].sum()/max(1e-12,-r[r<0].sum()),win=(r>0).mean() if len(r) else 0,long_pnl=r[np.array(sides)==1].sum(),short_pnl=r[np.array(sides)==-1].sum()))
    for fold,cut in enumerate(range(390*day,n-90*day+1,90*day)):
        # 360 days rolling training; 48h purge and embargo labels that cross cutoff
        train=np.flatnonzero((ids>=cut-360*day)&(ids<cut-2880));test=np.flatnonzero((ids>=cut)&(ids<cut+90*day-2880))
        P=np.full((len(test),len(configs)),-np.inf)
        for j in range(len(configs)):
            tr=train[np.isfinite(R[train,j])&(T[train,j]<cut)];te=np.isfinite(R[test,j])
            if len(tr)<100:continue
            model=HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=12,min_samples_leaf=60,l2_regularization=10,learning_rate=.05,random_state=42)
            model.fit(arr[tr],R[tr,j]);P[te,j]=model.predict(arr[test[te]])
            if j==0 and te.sum()>100:
                pp=permutation_importance(model,arr[test[te]],R[test[te],j],n_repeats=2,random_state=42,scoring='neg_mean_squared_error',n_jobs=2)
                imp.extend(dict(fold=fold,feature=name,importance=v) for name,v in zip(X.columns,pp.importances_mean))
        choice=P.argmax(axis=1);score=P.max(axis=1);valid=np.isfinite(score)
        for cost in [0.,.04,.08,.16]:
            evaluate(test,np.zeros(len(test),int),np.ones(len(test),bool),fold,'baseline_302',cost)
            evaluate(test,np.zeros(len(test),int),P[:,0]>cost,fold,'ml_filter_302',cost)
            evaluate(test,choice,valid&(score>cost),fold,'ml_adaptive',cost)
            evaluate(test,choice,valid&(score>cost+.03),fold,'ml_adaptive_strict',cost)
        for a in range(len(test)):
            k=test[a];j=choice[a]
            if valid[a]:
                predrows.append(dict(fold=fold,entry=str(idx[k]),side=s[k],score=score[a],config=j,realized=R[k,j],mfe=MFE[k,j],mae=MAE[k,j]))
        print('FOLD',fold,str(df.index[cut]),len(train),len(test),flush=True)
    out=pd.DataFrame(rows);out.to_csv('ml_fold_results.csv',index=False)
    pd.DataFrame(deals).to_csv('ml_executed.csv',index=False)
    p=pd.DataFrame(predrows);p.to_csv('ml_predictions.csv',index=False)
    q=pd.DataFrame(imp);q.to_csv('ml_importance.csv',index=False)
    print('OOS',out.groupby(['cost','policy'])[['trades','pnl','long_pnl','short_pnl']].sum().to_string(),flush=True)
    print('IMPORTANCE',q.groupby('feature').importance.mean().sort_values(ascending=False).head(25).to_string(),flush=True)
    p['bin']=pd.cut(p.score,[-np.inf,0,.04,.08,.12,.2,np.inf]);print('SCORE_BINS',p.groupby('bin',observed=True).realized.agg(['size','mean','sum']).to_string(),flush=True)
    print('CONFIGS',configs.tolist(),flush=True)
if __name__=='__main__':main()
