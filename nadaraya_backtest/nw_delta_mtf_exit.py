from nw_regime_walkforward import load,regime
from nw_btc_backtest import bars
from nw_grid import metrics
import numpy as np
import pandas as pd
from numba import njit
from itertools import product

def delta(c):
    ch=c.diff()
    def rma(x):
        y=x.copy(); y.iloc[:27]=np.nan
        y.iloc[27]=x.iloc[1:28].mean()
        return y.ewm(alpha=1/27,adjust=False).mean()
    a=rma(ch.clip(lower=0));b=rma(-ch.clip(upper=0))
    r=100*a/(a+b)
    return r-r.ewm(span=7,adjust=False).mean()

@njit
def sim(O,H,L,C,entry,Z,F,A,lo,hi,be,style,depth,confirm,sidefilter):
    n=hi-lo
    ret=np.empty(n);sides=np.empty(n,np.int8);why=np.empty(n,np.int8);stageout=np.empty(n,np.int8);ix=np.empty(n,np.int64);dur=np.empty(n,np.int64)
    k=0;d=0;e=0.;sl=-.5;mfe=0.;stage=0;opened=0
    for i in range(lo,hi):
        p=O[i];reason=-1
        if d!=0:
            # decide on new closed bar of the active timeframe; no promotion on stale fade events
            if F[stage,i]:
                z=d*Z[stage,i];prev=d*A[stage,i]
                fade=(z>0 and z<prev) if style==0 else (z>0 and z<prev and F[stage,i] and d*A[stage,i]>0)
                # style 1 requires two consecutive declines, encoded by F value 2
                if style==1:fade=fade and F[stage,i]==2
                exitnow=fade or z<=0
                if exitnow:
                    nxt=stage+1
                    if stage<depth and d*Z[nxt,i]>0 and (confirm==0 or d*Z[nxt,i]>d*A[nxt,i]):
                        stage=nxt
                    else:reason=1
            if reason<0 and i-opened>=2880:reason=3
            if reason>=0:
                ret[k]=100*d*(p/e-1);sides[k]=d;why[k]=reason;stageout[k]=stage;ix[k]=i;dur[k]=i-opened;k+=1;d=0
        if d==0 and entry[i]!=0 and (sidefilter==0 or sidefilter==entry[i]):
            d=entry[i];e=p;sl=-.5;mfe=0.;stage=0;opened=i
        if d==0:continue
        stop=e*(1+d*sl/100)
        if d*((L[i] if d==1 else H[i])-stop)<=0:
            p=min(O[i],stop) if d==1 else max(O[i],stop)
            ret[k]=100*d*(p/e-1);sides[k]=d;why[k]=0 if sl<0 else 2;stageout[k]=stage;ix[k]=i;dur[k]=i-opened;k+=1;d=0;continue
        mfe=max(mfe,100*d*((H[i] if d==1 else L[i])/e-1))
        if be>0 and mfe>=be:sl=max(sl,0.)
    if d!=0:
        ret[k]=100*d*(C[hi-1]/e-1);sides[k]=d;why[k]=4;stageout[k]=stage;ix[k]=hi-1;dur[k]=hi-opened;k+=1
    return ret[:k],sides[:k],why[:k],stageout[:k],ix[:k],dur[:k]

def main():
    df=load()
    b3=bars(df,3,18,8,18);b15=bars(df,15,18,8,18)
    x=b3.close-b15.nw.reindex(b3.index,method='ffill')
    entry=pd.Series(np.where((x>0)&(x.shift()<=0),1,np.where((x<0)&(x.shift()>=0),-1,0)),index=x.index).reindex(df.index,fill_value=0).to_numpy(np.int8)
    Z=[];A=[];F=[]
    for tf in [15,30,60,240]:
        b=bars(df,tf,18,8,18);z=delta(b.close);a=z.shift()
        two=(np.sign(z)==np.sign(a))&(np.sign(a)==np.sign(z.shift(2)))&(z.abs()<a.abs())&(a.abs()<z.shift(2).abs())
        Z.append(z.reindex(df.index,method='ffill').to_numpy())
        A.append(a.reindex(df.index,method='ffill').to_numpy())
        F.append(pd.Series(np.where(two,2,1),index=b.index).reindex(df.index,fill_value=0).to_numpy(np.int8))
    args=tuple(df[x].to_numpy(float) for x in ['open','high','low','close'])+(entry,np.stack(Z),np.stack(F),np.stack(A))
    rows=[];detail=[];day=1440
    # fixed configurations evaluated on three years after warmup and nine disjoint 90d periods
    periods=[('all',30*day,len(df))]+[(str(k),i,i+90*day) for k,i in enumerate(range(210*day,len(df)-90*day+1,90*day))]
    for be,style,depth,confirm,sidefilter in product([0.,.15,.2,.3],[0,1],[0,1,2,3],[0,1],[0,1,-1]):
        if depth==0 and confirm==1:continue
        for name,lo,hi in periods:
            r,s,w,st,ix,dur=sim(*args,lo,hi,be,style,depth,confirm,sidefilter)
            for side in ([0,1,-1] if sidefilter==0 else [sidefilter]):
                msk=np.ones(len(r),bool) if side==0 else s==side
                rr=r[msk];ww=w[msk];ss=st[msk]
                m=metrics(rr,ww)
                rows.append(dict(period=name,be=be,fade_bars=style+1,depth=depth,confirm=confirm,book=sidefilter,side=side,**m,net04=rr.sum()-.04*len(rr),net08=rr.sum()-.08*len(rr),net16=rr.sum()-.16*len(rr),median_minutes=np.median(dur[msk]) if len(rr) else 0,promoted=int((ss>0).sum()),stage15=int((ss==0).sum()),stage30=int((ss==1).sum()),stage60=int((ss==2).sum()),stage240=int((ss==3).sum())))
    out=pd.DataFrame(rows);out.to_csv('delta_mtf_grid.csv',index=False)
    keys=['be','fade_bars','depth','confirm','book','side','trades','pnl','dd','pf','avg','net04','net08','promoted','median_minutes','max_loss_skip_be_pct']
    all_=out[out.period=='all']
    for (book,side),g in all_.groupby(['book','side']):
        print('TOP',book,side,g.nlargest(5,'pnl')[keys].to_string(index=False),flush=True)
        print('TOP_NET08',book,side,g.nlargest(3,'net08')[keys].to_string(index=False),flush=True)
    print('BASE_VS_DEPTH',all_[(all_.book==0)&(all_.side==0)&(all_.be==.2)&(all_.fade_bars==1)&(all_.confirm==0)][keys].to_string(index=False),flush=True)
    # walk-forward choose configurations based only on prior 90-day fold; evaluate next fold
    f=out[(out.period!='all')&(out.book==0)&(out.side==0)].copy();f['period']=f.period.astype(int)
    wf=[]
    for cost in ['pnl','net04','net08']:
        for k in range(1,9):
            train=f[f.period==k-1];best=train.loc[train[cost].idxmax()]
            test=f[(f.period==k)&(f.be==best.be)&(f.fade_bars==best.fade_bars)&(f.depth==best.depth)&(f.confirm==best.confirm)].iloc[0]
            wf.append(dict(cost=cost,fold=k,be=best.be,fade_bars=best.fade_bars,depth=best.depth,confirm=best.confirm,trades=test.trades,result=test[cost]))
    wf=pd.DataFrame(wf);wf.to_csv('delta_mtf_walkforward.csv',index=False);print('WF',wf.groupby('cost')[['trades','result']].sum().to_string(),flush=True)
if __name__=='__main__':main()
