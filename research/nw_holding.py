"""NW structural holding: closed bars, next-open signal fills, minute stops.
Matched entry candidates and nonoverlapping positions; fixed controls and walk-forward.
"""
from nw_volume_1m import load
from nw_mtf_1m import indicators
from nw_families import pick
import numpy as np
import pandas as pd
from numba import njit
from pathlib import Path
import sys,json

@njit
def paths(ids,side,O,H,L,C,N,HT,atr,col,stopmode,exitmode,cap):
    n=len(ids);ret=np.empty(n);ends=np.empty(n,np.int64);dur=np.empty(n);why=np.empty(n,np.int8);mfe=np.empty(n);mae=np.empty(n)
    for k in range(n):
        i=ids[k];s=side[k];e=O[i+1];risk=s*(e-(L[i] if s==1 else H[i])) if stopmode==0 else stopmode*atr[i]
        if risk<=0 or not np.isfinite(risk):
            ret[k]=np.nan;ends[k]=i;dur[k]=0;why[k]=-1;mfe[k]=0;mae[k]=0;continue
        sl=e-s*risk;end=min(i+cap,len(C)-1);x=C[end];reason=3
        peak=max(0.,s*(N[i]-HT[i]));armed=peak>0;fav=0.;adv=0.
        for t in range(i+1,end+1):
            if s*(O[t]-sl)<=0:x=O[t];end=t;reason=0;break
            if (L[t]<=sl if s==1 else H[t]>=sl):
                x=sl;end=t;reason=0;adv=max(adv,100*risk/e);break
            fav=max(fav,100*s*((H[t] if s==1 else L[t])/e-1))
            adv=max(adv,-100*s*((L[t] if s==1 else H[t])/e-1))
            gap=s*(N[t]-HT[t]);prev=s*(N[t-1]-HT[t-1])
            delta=s*col[t-1]==2 and s*col[t]==4
            if gap>0:armed=True
            peak=max(peak,gap)
            close=False
            if exitmode==0:close=delta
            elif exitmode==1:close=armed and gap<=0
            elif exitmode in (2,3,4):
                frac=.25 if exitmode==2 else (.5 if exitmode==3 else .75)
                # Require positive peak of at least one initial ATR before structural trailing.
                close=(armed and gap<=0) or (peak>=atr[i] and gap<=peak*(1-frac))
            elif exitmode==5:close=delta and gap<=0
            elif exitmode==6:close=armed and prev>0 and gap<=0
            if close and t+1<=end:
                x=O[t+1];end=t+1;reason=1;break
        ret[k]=100*s*(x/e-1);ends[k]=end;dur[k]=end-i;why[k]=reason;mfe[k]=fav;mae[k]=adv
    return ret,ends,dur,why,mfe,mae

@njit
def potential(ids,side,O,H,L,C,horizon):
    out=np.empty((len(ids),3))
    for k in range(len(ids)):
        i=ids[k];s=side[k];e=O[i+1];j=min(i+horizon,len(C)-1);f=0.;a=0.
        for t in range(i+1,j+1):
            f=max(f,100*s*((H[t] if s==1 else L[t])/e-1))
            a=max(a,-100*s*((L[t] if s==1 else H[t])/e-1))
        out[k,0]=100*s*(C[j]/e-1);out[k,1]=f;out[k,2]=a
    return out

def study(d,sym):
    T=d.t.to_numpy(np.int64);O,H,L,C=[d[k].to_numpy(float) for k in ['o','h','l','c']]
    n=len(C);day=1440
    if np.unique(C[-90*day:]).size<2:raise ValueError('invalid data')
    bounds=[1500]+list(range(n-540*day,n,90*day))+[n]
    rows=[];pots=[]
    for sma in [6,18]:
        tf={}
        for m in [1,3,5,15,30,60]:
            g=d.groupby(T//(m*60000)).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),n=('c','size'))
            g=g[g.n==m];g=g.reset_index()
            idx=np.searchsorted(T,(g.iloc[:,0].to_numpy(np.int64)+1)*m*60000)-1
            c=g.c;N,E,z,sig,col=indicators(c,sma)
            tr=pd.concat([g.h-g.l,(g.h-c.shift()).abs(),(g.l-c.shift()).abs()],axis=1).max(axis=1)
            a=tr.ewm(alpha=1/14,adjust=False).mean().to_numpy()
            j=np.searchsorted(idx,np.arange(n),side='right')-1;safe=np.maximum(j,0)
            fullN=np.where(j>=0,N[safe],np.nan);fullA=np.where(j>=0,a[safe],np.nan);fullcol=np.where(j>=0,col[safe],0).astype(np.int8)
            fullsig=np.zeros(n,np.int8);fullsig[idx]=np.where(sig*(N-E)>0,sig,0)
            flips=pd.Series((np.sign(col)!=np.sign(np.r_[0,col[:-1]]))&(col!=0)&(np.r_[0,col[:-1]]!=0)).rolling(120).sum().to_numpy()
            xc=pd.Series(abs(sig)).rolling(120).sum().shift(1).to_numpy()
            er=((c-c.shift(120)).abs()/c.diff().abs().rolling(120).sum().replace(0,np.nan)).to_numpy()
            strict=np.zeros(n,bool);strict[idx]=(flips<=3)&(xc<=8)&(er>=.15)
            # candle-extreme stop must be based on signal timeframe, not final constituent minute
            ll=np.full(n,np.nan);hh=np.full(n,np.nan);ll[idx]=g.l.to_numpy();hh[idx]=g.h.to_numpy()
            tf[m]=(fullN,fullA,fullcol,fullsig,strict,ll,hh,idx)
        for m,hts in [(1,[3,5,15]),(3,[5,15,30]),(5,[15,30,60])]:
            N,A,col,sig,strict,ll,hh,idx=tf[m]
            ids=np.flatnonzero((sig!=0)&(np.arange(n)<n-2));s=sig[ids]
            # use actual signal bar extremes only for initial stop, minute OHLC for execution.
            for ht in hts:
                HT=tf[ht][0];gap=s*(N[ids]-HT[ids]);old=s*(N[np.maximum(ids-5*m,0)]-HT[np.maximum(ids-5*m,0)])
                masks={'base':np.ones(len(ids),bool),'order':gap>0,'gap1':gap>=A[ids],'expand':(gap>0)&(gap>old),'inverse':gap<0,'strict_order':strict[ids]&(gap>0),'strict':strict[ids]}
                # structural line crossing itself, at confirmed lower bar closes
                cross=np.zeros(n,np.int8);diff=N-HT;ii=idx[idx>0]
                cross[ii]=np.where((diff[ii]>0)&(diff[ii-1]<=0),1,np.where((diff[ii]<0)&(diff[ii-1]>=0),-1,0))
                # Include both price-cross candidates and actual NW-cross candidates.
                for source in ['price','lines']:
                    if source=='lines':
                        ix=np.flatnonzero((cross!=0)&(np.arange(n)<n-2));ss=cross[ix]
                        local={'base':np.ones(len(ix),bool)}
                    else:ix=ids;ss=s;local=masks
                    # diagnostic fixed horizon independently of stop/exit, all candidates (overlap allowed)
                    for horizon in [15,60,180,720]:
                        q=potential(ix,ss,O,H,L,C,horizon)
                        for name,mask in local.items():
                            for f,(lo,hi) in enumerate(zip(bounds[:-1],bounds[1:])):
                                use=mask&(ix>=lo)&(ix+horizon<hi)
                                v=q[use]
                                if len(v):pots.append([sym,sma,m,ht,source,name,horizon,f,len(v),*v.mean(axis=0),float((v[:,1]>=.5).mean()),float((v[:,1]>=1.).mean())])
                    # Avoid copying OHLC; for m>1 use ATR stops only (separate candle stop control on 1m).
                    for stop in ([0,1,2,3] if m==1 else [1,2,3]):
                        for mode in [0,1,2,3,4,5]:
                            if mode in [1,2,3,4] and source=='price':
                                # Structural exits require aligned entry; still test inverse via mode 5.
                                eligible_names=['order','gap1','expand','strict_order']
                            else:eligible_names=list(local)
                            for cap in [360,1440]:
                                union=np.zeros(len(ix),bool)
                                for name in eligible_names:
                                    if name in local:union|=local[name]
                                sub=np.flatnonzero(union)
                                if not len(sub):continue
                                rr,ee,dd,ww,ff,aa=paths(ix[sub],ss[sub],O,H,L,C,N,HT,A,col,stop,mode,cap)
                                r=np.full(len(ix),np.nan);end=ix.copy();dur=np.zeros(len(ix));why=np.zeros(len(ix),np.int8);mfe=np.zeros(len(ix));mae=np.zeros(len(ix))
                                r[sub]=rr;end[sub]=ee;dur[sub]=dd;why[sub]=ww;mfe[sub]=ff;mae[sub]=aa
                                for name in eligible_names:
                                    if name not in local:continue
                                    mask=local[name]&np.isfinite(r)
                                    for f,(lo,hi) in enumerate(zip(bounds[:-1],bounds[1:])):
                                        take=pick(ix,end,mask&(ix>=lo)&(end<hi)&(ix<hi-1))
                                        v=r[take];net=v-.16;eq=np.r_[0,np.cumsum(net)]
                                        rows.append([sym,sma,m,ht,source,name,stop,mode,cap,f,len(v),float(v.sum()),float((v-.08).sum()),float(net.sum()),float(net[net>0].sum()),float(-net[net<0].sum()),float(np.max(np.maximum.accumulate(eq)-eq)),float(dur[take].mean()) if len(v) else 0.,float((why[take]==0).mean()) if len(v) else 0.,float(mfe[take].mean()) if len(v) else 0.,float(mae[take].mean()) if len(v) else 0.])
    cols=['symbol','sma','tf','ht','source','filter','stop','exit','cap','fold','n','gross','net08','net16','profit','loss','dd','duration','stoprate','mfe','mae']
    grid=pd.DataFrame(rows,columns=cols);p=Path('nw_holding_results');p.mkdir(exist_ok=True);grid.to_csv(p/(sym+'_grid.csv'),index=False)
    pot=pd.DataFrame(pots,columns=['symbol','sma','tf','ht','source','filter','horizon','fold','n','forward','mfe','mae','hit05','hit1']);pot.to_csv(p/(sym+'_potential.csv'),index=False)
    key=cols[:9];metrics=['n','gross','net08','net16','profit','loss']
    wide=grid.pivot(index=key,columns='fold',values=metrics)
    decisions=[]
    for f in range(3,7):
        past=list(range(f));recent=past[-3:]
        nn=wide['n'][past].sum(axis=1);net=wide['net16'][past].sum(axis=1);pos=(wide['net16'][past]>0).sum(axis=1)
        score=(wide['net16'][recent]/wide['n'][recent].clip(lower=1)).min(axis=1)
        score=score.where((nn>=100)&(net>0)&(pos>=len(past)-1)&(wide['n'][recent].min(axis=1)>=15)&(wide['net16'][recent].min(axis=1)>0),-np.inf)
        if not np.isfinite(score.max()):decisions.append(dict(fold=f,n=0,net16=0));continue
        k=score.idxmax();v=wide.loc[k]
        decisions.append(dict(fold=f,**dict(zip(key,k)),**{a:float(v[(a,f)]) for a in metrics}))
    train=grid[grid.fold==0].set_index(key);test=grid[grid.fold>0].groupby(key)[metrics].sum()
    test['positive_folds']=grid[grid.fold>0].groupby(key).net16.apply(lambda x:int((x>0).sum()))
    test['train_net16']=train.net16;test['train_n']=train.n
    test['mean']=test.gross/test.n.clip(lower=1)
    robust=test[(test.n>=30)&(test.train_net16>0)&(test.net16>0)].sort_values('net16',ascending=False)
    print('SUMMARY',json.dumps(dict(symbol=sym,configs=len(test),positive16=int(((test.n>=30)&(test.net16>0)).sum()),robust16=len(robust),decisions=decisions,robust=robust.reset_index().head(12).to_dict('records')),default=lambda x:x.item() if isinstance(x,np.generic) else str(x)),flush=True)
    # compact aggregate matched controls and potential summaries
    g=grid[(grid.source=='price')&(grid['filter']=='order')&(grid.cap==1440)&(grid.fold>0)]
    print('CONTROL_START',flush=True);print(g.groupby(['tf','ht','stop','exit'])[metrics].sum().reset_index().to_csv(index=False),flush=True);print('CONTROL_END',flush=True)
    z=pot[pot.fold>0].copy()
    for k in ['forward','mfe','mae','hit05','hit1']:z[k]*=z.n
    print('POT_START',flush=True);print(z.groupby(['tf','ht','source','filter','horizon'])[['n','forward','mfe','mae','hit05','hit1']].sum().reset_index().to_csv(index=False),flush=True);print('POT_END',flush=True)
if __name__=='__main__':study(load(sys.argv[1]),sys.argv[1])
