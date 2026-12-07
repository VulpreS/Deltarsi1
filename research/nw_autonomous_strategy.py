"""Autonomous NW strategy selection: chronological train/validation/reused holdout.
All features known at signal close; entry next open. Gross selection, cost stress only.
"""
from nw_volume_1m import load
from nw_chop_1m import colors
import numpy as np
import pandas as pd
from pathlib import Path
from numba import njit
from xgboost import XGBRegressor
import sys,json

@njit
def outcomes(ids,sides,O,H,L,C,atr,col,N,mode,slmult,tp,cap,stopfloor):
    n=len(ids);ret=np.zeros(n);end=np.zeros(n,np.int64);risk=np.zeros(n)
    for k in range(n):
        i=ids[k];s=sides[k];e=O[i+1]
        dist=max(stopfloor*e,slmult*atr[i]) if slmult>0 else max(stopfloor*e,s*(e-(L[i] if s==1 else H[i])))
        sl=e-s*dist;target=e+s*tp*dist
        j=min(i+cap,len(C)-1);ex=C[j]
        for t in range(i+1,j+1):
            if s*(O[t]-sl)<=0:ex=O[t];j=t;break
            if tp>0 and s*(O[t]-target)>=0:ex=O[t];j=t;break
            if (L[t]<=sl if s==1 else H[t]>=sl):ex=sl;j=t;break
            if tp>0 and (H[t]>=target if s==1 else L[t]<=target):ex=target;j=t;break
            exitnow=(mode==0 and s*col[t-1]==2 and s*col[t]==4) or (mode==1 and s*(C[t]-N[t])<0)
            if exitnow and t+1<len(C):j=t+1;ex=O[j];break
        ret[k]=s*(ex/e-1)*100;end[k]=j;risk[k]=dist/e*100
    return ret,end,risk

@njit
def select(ids,end,mask):
    ix=np.empty(len(ids),np.int64);n=0;last=-1
    for k in range(len(ids)):
        if mask[k] and ids[k]+1>last:ix[n]=k;n+=1;last=end[k]
    return ix[:n]

def study(d,sym):
    c=d.c;C,O,H,L=[d[x].to_numpy(float) for x in ['c','o','h','l']]
    T=d.t.to_numpy(np.int64);n=len(c);cut=np.searchsorted(T,T[-1]+60000-90*86400000);val=np.searchsorted(T,T[cut]-180*86400000)
    if c.iloc[cut:].nunique()<2 or (d.quote<0).any() or (d.buyquote>d.quote+1e-6).any():raise ValueError('invalid data')
    def ratio(a,b):return a/b.replace(0,np.nan)
    tr=pd.concat([d.h-d.l,(d.h-c.shift()).abs(),(d.l-c.shift()).abs()],axis=1).max(axis=1)
    atr=tr.ewm(alpha=1/14,adjust=False).mean();A=atr.to_numpy()
    q=d.quote;nt=d.trades;delta=2*d.buyquote-q
    ema={w:c.ewm(span=w,adjust=False).mean() for w in [9,21,50,100,200]}
    col=colors(c,1);flip=pd.Series((np.sign(col)!=np.sign(np.r_[0,col[:-1]]))&(col!=0)&(np.r_[0,col[:-1]]!=0))
    dt=pd.to_datetime(T+60000,unit='ms',utc=True);hour=dt.hour.to_numpy();day=dt.dayofweek.to_numpy()
    f={};directional={}
    f['atr_pct']=atr/c
    for w in [5,15,30,60,120]:
        f[f'er{w}']=ratio((c-c.shift(w)).abs(),c.diff().abs().rolling(w).sum())
        f[f'flip{w}']=flip.rolling(w).sum()
        f[f'rvol{w}']=ratio(q.rolling(w).mean(),q.shift(w).rolling(120).mean())
        f[f'rtrades{w}']=ratio(nt.rolling(w).mean(),nt.shift(w).rolling(120).mean())
        f[f've{w}']=ratio((c-c.shift(w)).abs()/atr,f[f'rvol{w}'])
        directional[f'imb{w}']=ratio(delta.rolling(w).sum(),q.rolling(w).sum())
        directional[f'ret{w}']=(c-c.shift(w))/atr
        directional[f'cvd_div{w}']=directional[f'imb{w}']-ratio(c-c.shift(w),c.diff().abs().rolling(w).sum())
    for a,b in [(9,21),(21,50),(50,100),(100,200)]:
        g=(ema[a]-ema[b]).abs()/atr;f[f'gap{a}_{b}']=g;f[f'expand{a}_{b}']=g-g.shift(5)
        directional[f'order{a}_{b}']=(ema[a]-ema[b])/atr
    for w in [14,30,60]:
        ran=d.h.rolling(w).max()-d.l.rolling(w).min()
        f[f'chop{w}']=100*np.log10(ratio(tr.rolling(w).sum(),ran))/np.log10(w)
        f[f'bbwidth{w}']=c.rolling(w).std()*4/c.rolling(w).mean()
    up=d.h.diff();dn=-d.l.diff()
    plus=100*ratio(up.where((up>dn)&(up>0),0).ewm(alpha=1/14,adjust=False).mean(),atr)
    minus=100*ratio(dn.where((dn>up)&(dn>0),0).ewm(alpha=1/14,adjust=False).mean(),atr)
    f['adx']= (100*ratio((plus-minus).abs(),plus+minus)).ewm(alpha=1/14,adjust=False).mean()
    directional['di']=plus-minus
    f['squeeze']= (2*c.rolling(20).std()<1.5*tr.rolling(20).mean()).astype(float)
    directional['vwap']=(c-ratio(q.rolling(60).sum(),d.v.rolling(60).sum()))/atr
    # Historical hour-of-week volume baseline only (fit on train).
    slot=day*24+hour
    base=pd.Series(q.iloc[:val].to_numpy()).groupby(slot[:val]).mean()
    f['rvat']=q.rolling(15).mean()/pd.Series(base.reindex(slot).to_numpy())
    f['hour_sin']=np.sin(2*np.pi*hour/24);f['hour_cos']=np.cos(2*np.pi*hour/24);f['weekend']=(day>=5).astype(float)
    for m in [3,5,15]:
        bucket=T//(m*60000);g=d.groupby(bucket).agg(c=('c','last'),o=('o','first'),h=('h','max'),l=('l','min'),n=('c','size'))
        g=g[g.n==m];close=(g.index.to_numpy()+1)*m*60000
        idx=np.searchsorted(close,T+60000,side='right')-1;safe=np.maximum(idx,0)
        def align(x):return np.where(idx>=0,np.asarray(x)[safe],np.nan)
        cc=g.c;gtr=pd.concat([g.h-g.l,(g.h-cc.shift()).abs(),(g.l-cc.shift()).abs()],axis=1).max(axis=1);ga=gtr.ewm(alpha=1/14,adjust=False).mean()
        f[f'er_tf{m}']=align(ratio((cc-cc.shift(20)).abs(),cc.diff().abs().rolling(20).sum()))
        directional[f'mtf{m}']=align(ratio(cc-cc.ewm(span=21,adjust=False).mean(),ga))
        f[f'atr_tf{m}']=align(ga)/A/np.sqrt(m)
    # Evaluate on chronological validation; no holdout used in selection.
    configs=[];saved=[];p=Path('autonomous_nw_results');p.mkdir(exist_ok=True)
    for sma,nn,h in [(6,30,10),(18,18,8)]:
        w=np.exp(-.5*(np.arange(nn)/h)**2);w/=w.sum()
        N=np.convolve(c.rolling(sma).mean().to_numpy(),w,'full')[:n]
        z=C-N;sig=np.zeros(n,np.int8);sig[1:]=np.where((z[1:]>0)&(z[:-1]<=0),1,np.where((z[1:]<0)&(z[:-1]>=0),-1,0))
        ids=np.flatnonzero((sig!=0)&(sig*(N-ema[100].to_numpy())>0)&(np.arange(n)>=1000)&(np.arange(n)<n-121))
        sides=sig[ids]
        X=pd.DataFrame({k:np.asarray(v)[ids] for k,v in f.items()})
        for k,v in directional.items():X[k]=np.asarray(v)[ids]*sides
        X['nw_slope']=(N[ids]-N[ids-5])/A[ids]*sides
        X['nw_ema']=(N[ids]-ema[100].to_numpy()[ids])/A[ids]*sides
        X['cross120']=pd.Series(abs(sig)).rolling(120).sum().shift(1).to_numpy()[ids]
        X['side']=sides;X=X.replace([np.inf,-np.inf],np.nan).astype('float32')
        strict=(X.flip120<=3)&(X.cross120<=8)&(X.er120>=.15)
        train=ids<val-121;valid=(ids>=val)&(ids<cut-121);test=ids>=cut
        # Stop and exit variants. Minimum 0.05% stop, max 120 min.
        for mode,sl,tp,cap in [(0,0,0,60),(0,1,0,60),(0,2,0,120),(1,1.5,0,120),(2,1.5,3,120),(2,2,4,120),(0,1.5,3,120)]:
            ret,end,risk=outcomes(ids,sides,O,H,L,C,A,col,N,mode,sl,tp,cap,.0005)
            model=XGBRegressor(n_estimators=220,max_depth=3,learning_rate=.035,subsample=.8,colsample_bytree=.8,n_jobs=2,random_state=42,objective='reg:squarederror')
            model.fit(X.loc[train],np.clip(ret[train],-3,3))
            pred=model.predict(X)
            masks={'base':np.ones(len(ids),bool),'delta':(X.flip120<=3).to_numpy(),'strict':strict.to_numpy()}
            for qv in [.7,.85,.93,.97,.99]:
                threshold=float(np.quantile(pred[train],qv))
                masks[f'ml{qv}']=pred>=threshold
            for name,mask in masks.items():
                def calc(period):
                    ix=select(ids,end,mask&period);g=ret[ix]
                    if len(g)==0:return dict(n=0,mean=0,pf=0,total=0,dd=0,net08=0,net16=0,win=0)
                    equity=np.r_[0,np.cumsum(g)];dd=np.max(np.maximum.accumulate(equity)-equity)
                    return dict(n=len(g),mean=float(g.mean()),pf=float(g[g>0].sum()/max(1e-9,-g[g<0].sum())),total=float(g.sum()),dd=float(dd),net08=float((g-.08).sum()),net16=float((g-.16).sum()),win=float((g>0).mean()))
                v=calc(valid)
                row=dict(symbol=sym,sma=sma,mode=mode,sl=sl,tp=tp,cap=cap,filter=name,**{'val_'+k:x for k,x in v.items()})
                # Gross validation selection with a sample floor; penalize drawdown and tiny samples.
                score=v['mean']*np.sqrt(v['n']) if v['n']>=100 and v['pf']>1 else -1e9
                configs.append((score,row,calc(test),model if name.startswith('ml') else None,float(np.quantile(pred[train],float(name[2:]))) if name.startswith('ml') else None,list(X.columns),ids,end,ret,mask,test,risk))
        # Keep only the chosen model globally after both NW variants.
    best=max(configs,key=lambda x:x[0]);score,row,te,model,threshold,cols,ids,end,ret,mask,test,risk=best
    if score<=-1e9:row['approved']=False
    else:row['approved']=False # research only; reused holdout and no fresh forward validation
    row.update({'test_'+k:v for k,v in te.items()});row['threshold']=threshold;row['features']=cols;row['rvat_baseline']=base.to_dict()
    if model is not None:model.save_model(str(p/(sym+'_model.json')))
    (p/(sym+'_strategy.json')).write_text(json.dumps(row,indent=2))
    grid=pd.DataFrame([dict(x[1],**{'test_'+k:v for k,v in x[2].items()}) for x in configs]);grid.to_csv(p/(sym+'_grid.csv'),index=False)
    ix=select(ids,end,mask&test);pd.DataFrame(dict(entry=T[ids[ix]+1],exit=T[end[ix]],gross=ret[ix],risk=risk[ix])).to_csv(p/(sym+'_trades.csv'),index=False)
    print('SELECTED',json.dumps(row),flush=True)
    print('GRID_START',flush=True);print(grid.drop(columns=['features'],errors='ignore').to_csv(index=False),flush=True);print('GRID_END',flush=True)
if __name__=='__main__':study(load(sys.argv[1]),sys.argv[1])
