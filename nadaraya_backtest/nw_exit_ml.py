from nw_regime_walkforward import load,regime
from nw_btc_backtest import bars
from nw_delta_mtf_exit import delta
import numpy as np
import pandas as pd
from numba import njit
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance

@njit
def paths(O,H,L,C,E,ids,PL,PH,feat,grid,st,be):
    # Each potential entry follows a common protective structural stop.
    # Record decision states only while position survives, before current minute.
    m=len(ids); cap=193
    times=np.full((m,cap),-1,np.int32); states=np.zeros((m,cap,6),np.float32)
    end=np.full(m,-1,np.int32); pnl=np.full(m,np.nan)
    for k in range(m):
        i=ids[k];d=E[i];e=O[i];sl=PL[st,i] if d==1 else PH[st,i]
        risk=100*d*(e-sl)/e
        if not np.isfinite(risk) or risk<=0 or risk>3:continue
        mf=0.;ma=0.;j=0
        for t in range(i,min(i+2880,len(O)-1)+1):
            o=O[t];p=o
            if d*(o-sl)<=0 or t==min(i+2880,len(O)-1):
                end[k]=t;pnl[k]=100*d*(p/e-1);break
            if t>i and t%15==0:
                now=100*d*(o/e-1)
                times[k,j]=t;states[k,j,0]=now;states[k,j,1]=mf;states[k,j,2]=ma;states[k,j,3]=t-i;states[k,j,4]=100*d*(o-sl)/e;states[k,j,5]=risk;j+=1
            v=PL[2,t] if d==1 else PH[2,t]
            if np.isfinite(v) and d*(o-v)>0 and d*(v-sl)>0:sl=v
            a=L[t] if d==1 else H[t];f=H[t] if d==1 else L[t]
            if d*(a-sl)<=0:
                p=min(o,sl) if d==1 else max(o,sl);end[k]=t;pnl[k]=100*d*(p/e-1);break
            mf=max(mf,100*d*(f/e-1));ma=min(ma,100*d*(a/e-1))
            if be>0 and mf>=be and d*(e-sl)>0:sl=e
    return times,states,end,pnl

def main():
    df=load();n=len(df);day=1440
    B={tf:bars(df,tf,18,8,18) for tf in [3,5,15,30,60,240]}
    b3=B[3];b15=B[15];x=b3.close-b15.nw.reindex(b3.index,method='ffill')
    E=pd.Series(np.where((x>0)&(x.shift()<=0),1,np.where((x<0)&(x.shift()>=0),-1,0)),index=x.index).reindex(df.index,fill_value=0).to_numpy(np.int8)
    ids=np.flatnonzero((E!=0)&(np.arange(n)>=30*day)&(np.arange(n)<n-2880))
    # Features at common 15m decision grid, all closed bars.
    grid=np.arange(0,n,15);idx=df.index[grid];features={'phase':regime(df)[grid]}
    PL=[];PH=[];fade={};zdir={}
    def full(a):return a.reindex(df.index,method='ffill').to_numpy()
    def take(a):return a.reindex(idx,method='ffill').to_numpy()
    for tf,b in B.items():
        c=b.close;z=delta(c);atr=pd.concat([b.high-b.low,(b.high-c.shift()).abs(),(b.low-c.shift()).abs()],axis=1).max(axis=1).ewm(alpha=1/14,adjust=False).mean();rg=(b.high-b.low).replace(0,np.nan)
        for key,v in {'delta':z,'delta_change':z.diff(),'delta_change3':z.diff(3),'nw_slope':(b.nw-b.nw.shift(3))/atr,'price_nw':(c-b.nw)/atr,'atr_pct':100*atr/c,'body':(c-b.open)/rg,'upper_wick':(b.high-pd.concat([c,b.open],axis=1).max(axis=1))/rg,'lower_wick':(pd.concat([c,b.open],axis=1).min(axis=1)-b.low)/rg,'volume':b.volume/b.volume.rolling(20).mean(),'ema50':(c-c.ewm(span=50,adjust=False).mean())/atr}.items():features[f'{tf}m_{key}']=take(v)
        fade[tf]=take(pd.Series(np.where((z>0)&(z<z.shift()),1,np.where((z<0)&(z>z.shift()),-1,0)),index=b.index));zdir[tf]=take(z)
        if tf in [3,5,15]:
            p=3 if tf!=15 else 5
            l=b.low.shift(p);h=b.high.shift(p)
            pl=l.where(l==b.low.rolling(2*p+1).min()).ffill();ph=h.where(h==b.high.rolling(2*p+1).max()).ffill()
            PL.append(full(pl));PH.append(full(ph))
            features[f'{tf}m_low_dist']=take((c-pl)/atr);features[f'{tf}m_high_dist']=take((ph-c)/atr)
    market=pd.DataFrame(features).replace([np.inf,-np.inf],np.nan).to_numpy(np.float32)
    names=list(features)+['side','current_pnl','mfe','mae','minutes','stop_distance','initial_risk']
    O,H,L,C=[df[c].to_numpy(float) for c in ['open','high','low','close']]
    rows=[];deals=[];imps=[]
    for st in [1,2]:
      for be in [0.,.5]:
        times,states,end,pnl=paths(O,H,L,C,E,ids,np.stack(PL),np.stack(PH),market,grid,st,be)
        k,j=np.where(times>=0);t=times[k,j];d=E[ids[k]]
        X=np.column_stack([market[t//15],d,states[k,j]]).astype(np.float32)
        # label: incremental return of continuing the SAME structural policy to terminal stop vs exit now.
        y=pnl[k]-states[k,j,0]
        # avoid overweighting long trades during training
        count=np.maximum(1,(times>=0).sum(axis=1));weight=1/count[k]
        print('DATA',st,be,len(ids),len(y),flush=True)
        for fold,cut in enumerate(range(390*day,n-90*day+1,90*day)):
            train=(ids[k]>=cut-360*day)&(end[k]<cut)&(ids[k]<cut-2880)
            test=(ids[k]>=cut)&(ids[k]<cut+90*day-2880)
            model=HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=12,min_samples_leaf=100,l2_regularization=10,learning_rate=.05,random_state=42)
            model.fit(X[train],y[train],sample_weight=weight[train]*100)
            pred=np.full(times.shape,np.nan,np.float32);pred[k[test],j[test]]=model.predict(X[test])
            if st==1 and be==0:
                sel=np.flatnonzero(test)[::10]
                if len(sel)>100:
                    imp=permutation_importance(model,X[sel],y[sel],n_repeats=2,random_state=42,scoring='neg_mean_squared_error',n_jobs=2)
                    imps.extend(dict(fold=fold,feature=name,importance=v) for name,v in zip(names,imp.importances_mean))
            eligible=np.flatnonzero((ids>=cut)&(ids<cut+90*day-2880)&(end>=0))
            for policy in ['structure','fade15','fade30','fade60','fade30_confirm60','fade30_and60','ml0','ml_minus005','ml_minus010','ml_profit_only']:
                last=-1
                for a in eligible:
                    if ids[a]<=last:continue
                    side=E[ids[a]];exit_t=end[a];r=pnl[a]
                    for b,t0 in enumerate(times[a]):
                        if t0<0:break
                        g=t0//15;now=states[a,b,0];p=pred[a,b];close=False
                        # Require aligned impulse before fade; no sign-only forced exit.
                        if policy=='fade15':close=fade[15][g]==side
                        elif policy=='fade30':close=t0%30==0 and fade[30][g]==side
                        elif policy=='fade60':close=t0%60==0 and fade[60][g]==side
                        elif policy=='fade30_confirm60':close=t0%30==0 and fade[30][g]==side and side*zdir[60][g]<=0
                        elif policy=='fade30_and60':close=t0%30==0 and fade[30][g]==side and fade[60][g]==side
                        elif policy=='ml0':close=p<0
                        elif policy=='ml_minus005':close=p<-.05
                        elif policy=='ml_minus010':close=p<-.10
                        elif policy=='ml_profit_only':close=now>0 and p<0
                        if close:exit_t=t0;r=now;break
                    last=exit_t
                    deals.append(dict(stop_tf=[3,5,15][st],be=be,fold=fold,policy=policy,entry=int(ids[a]),exit=int(exit_t),side=int(side),gross=float(r),minutes=int(exit_t-ids[a])))
            print('FOLD',st,be,fold,flush=True)
    out=pd.DataFrame(deals);out['entry_time']=df.index[out.entry];out['exit_time']=df.index[out.exit];out.to_csv('exit_ml_trades.csv',index=False)
    for (st,be,pol),g in out.groupby(['stop_tf','be','policy']):
        g=g.sort_values('entry');r=g.gross.to_numpy()
        for cost in [0.,.04,.08,.16]:
            z=r-cost;eq=np.r_[1.,np.cumprod(1+z/100)]
            rows.append(dict(stop_tf=st,be=be,policy=pol,cost=cost,trades=len(z),pnl=z.sum(),dd=100*np.max(1-eq/np.maximum.accumulate(eq)),pf=z[z>0].sum()/max(1e-12,-z[z<0].sum()),avg=z.mean(),win=(z>0).mean(),long_pnl=z[g.side.to_numpy()==1].sum(),short_pnl=z[g.side.to_numpy()==-1].sum(),median_minutes=g.minutes.median(),over3=(r>=3).sum(),over5=(r>=5).sum()))
    q=pd.DataFrame(rows);q.to_csv('exit_ml_summary.csv',index=False)
    print('OOS_GROSS',q[q.cost==0].sort_values('pnl',ascending=False).to_string(index=False),flush=True)
    print('OOS_NET04',q[q.cost==.04].sort_values('pnl',ascending=False).head(15).to_string(index=False),flush=True)
    print('OOS_NET08',q[q.cost==.08].sort_values('pnl',ascending=False).head(10).to_string(index=False),flush=True)
    imp=pd.DataFrame(imps);imp.to_csv('exit_ml_importance.csv',index=False)
    print('IMPORTANCE',imp.groupby('feature').importance.mean().sort_values(ascending=False).head(20).to_string(),flush=True)
if __name__=='__main__':main()
