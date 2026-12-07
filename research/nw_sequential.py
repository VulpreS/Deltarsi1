"""Sequential NW promotion 1m -> 3m -> 5m -> 15m.
Causal completed bars, next-open execution, minute protective stops.
Compare same entries, promotion types, grace, structural exits, downgrade and stop tightening.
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
def sim(ids,sides,O,H,L,C,N,A,col,confirm,structure,stopmode,mode,grace,tight,cap):
    n=len(ids);ret=np.empty(n);ends=np.empty(n,np.int64);stageout=np.zeros(n,np.int8);reach=np.full((n,3),-1,np.int32);duration=np.zeros(n);reason=np.zeros(n,np.int8)
    for k in range(n):
        i=ids[k];s=sides[k];e=O[i+1]
        risk=s*(e-(L[i] if s==1 else H[i])) if stopmode==0 else stopmode*A[0,i]
        if risk<=0 or not np.isfinite(risk):
            ret[k]=np.nan;ends[k]=i;continue
        sl=e-s*risk;stage=0;highest=0;since=i
        end=min(i+cap,len(C)-1);x=C[end];why=3
        for t in range(i+1,end+1):
            if s*(O[t]-sl)<=0:x=O[t];end=t;why=0;break
            if (L[t]<=sl if s==1 else H[t]>=sl):
                x=sl;end=t;why=0;break
            # At most one stage promotion per closed minute. Confirmations must be fresh.
            promoted=False
            if mode!=0 and stage<3 and s*confirm[stage,t]>0 and t>since:
                stage+=1;highest=max(highest,stage);since=t;promoted=True
                if reach[k,stage-1]<0:reach[k,stage-1]=t-i
                if tight:
                    cand=N[stage,t]-s*A[stage,t]
                    if np.isfinite(cand) and s*(C[t]-cand)>0:
                        sl=max(sl,cand) if s==1 else min(sl,cand)
            if not promoted:
                delta=s*col[0,t-1]==2 and s*col[0,t]==4
                broken=stage>0 and s*structure[stage-1,t]<=0
                # Initial exit may be deferred for a bounded confirmation window.
                if stage==0:
                    close=delta and t-i>=grace
                    # grace expiration alone does not force a close.
                elif mode==1:
                    close=broken
                elif mode==2:
                    close=broken and delta
                else:
                    close=False
                    if broken:
                        stage-=1;since=t
                        if stage==0 and delta:close=True
                if close and t+1<=end:x=O[t+1];end=t+1;why=1;break
        ret[k]=100*s*(x/e-1);ends[k]=end;stageout[k]=highest;duration[k]=end-i;reason[k]=why
    return ret,ends,stageout,reach,duration,reason

def study(d,sym):
    T=d.t.to_numpy(np.int64);O,H,L,C=[d[k].to_numpy(float) for k in ['o','h','l','c']]
    n=len(C);day=1440
    if np.unique(C[-90*day:]).size<2:raise ValueError('invalid data')
    bounds=[1500]+list(range(n-540*day,n,90*day))+[n]
    rows=[];stages=[]
    for sma in [6,18]:
        NN=[];AA=[];CC=[];fresh=[];cross=[];ES=[]
        for m in [1,3,5,15]:
            g=d.groupby(T//(m*60000)).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),n=('c','size'))
            g=g[g.n==m].reset_index()
            idx=np.searchsorted(T,(g.iloc[:,0].to_numpy(np.int64)+1)*m*60000)-1
            c=g.c;N,E,z,sig,col=indicators(c,sma)
            tr=pd.concat([g.h-g.l,(g.h-c.shift()).abs(),(g.l-c.shift()).abs()],axis=1).max(axis=1)
            a=tr.ewm(alpha=1/14,adjust=False).mean().to_numpy()
            j=np.searchsorted(idx,np.arange(n),side='right')-1;safe=np.maximum(j,0)
            NN.append(np.where(j>=0,N[safe],np.nan));AA.append(np.where(j>=0,a[safe],np.nan));CC.append(np.where(j>=0,col[safe],0).astype(np.int8))
            f=np.zeros(n,bool);f[idx]=True;fresh.append(f)
            q=np.zeros(n,np.int8);q[idx]=sig;cross.append(q)
            es=np.zeros(n,np.int8);es[idx]=np.where(sig*(N-E)>0,sig,0);ES.append(es)
        N=np.stack(NN);A=np.stack(AA);col=np.stack(CC);structure=N[:-1]-N[1:]
        ids=np.flatnonzero((ES[0]!=0)&(np.arange(n)<n-2));s=ES[0][ids]
        c=pd.Series(C);er=((c-c.shift(120)).abs()/c.diff().abs().rolling(120).sum().replace(0,np.nan)).to_numpy()
        co=col[0];pr=np.r_[0,co[:-1]]
        flips=pd.Series((np.sign(co)!=np.sign(pr))&(co!=0)&(pr!=0)).rolling(120).sum().to_numpy()
        xc=pd.Series(abs(cross[0])).rolling(120).sum().shift(1).to_numpy()
        strict=(flips<=3)&(xc<=8)&(er>=.15)
        masks={'base':np.ones(len(ids),bool),'delta3':flips[ids]<=3,'strict':strict[ids],'order3':s*structure[0,ids]>0,'strict_order3':strict[ids]&(s*structure[0,ids]>0)}
        for kind in ['price_cross','line_cross','aligned']:
            confirm=np.zeros((3,n),np.int8)
            for j in range(3):
                f=fresh[j+1];diff=structure[j];prev=np.r_[np.nan,diff[:-1]]
                if kind=='price_cross':confirm[j]=cross[j+1]
                elif kind=='line_cross':
                    # detect crossing between either updated constituent line, not just higher bar close
                    confirm[j]=np.where((diff>0)&(prev<=0),1,np.where((diff<0)&(prev>=0),-1,0))
                else:
                    # Evaluate state only on fresh higher bar closes. Slopes across completed native bars.
                    lowlag=[1,3,5][j];hilag=[3,5,15][j]
                    low=np.r_[np.full(lowlag,np.nan),N[j,:-lowlag]]
                    high=np.r_[np.full(hilag,np.nan),N[j+1,:-hilag]]
                    confirm[j]=np.where(f&(C>N[j+1])&(diff>0)&(N[j]>low)&(N[j+1]>high),1,np.where(f&(C<N[j+1])&(diff<0)&(N[j]<low)&(N[j+1]<high),-1,0))
            for stop in [0,1,2,3]:
                for mode in [0,1,2,3]:
                    if mode==0 and kind!='price_cross':continue
                    for grace in ([0] if mode==0 else [0,5,15,30]):
                        for tight in ([0] if mode==0 else [0,1]):
                            for cap in [360,1440]:
                                r,end,st,re,dur,why=sim(ids,s,O,H,L,C,N,A,col,confirm,structure,stop,mode,grace,tight,cap)
                                for name,mask in masks.items():
                                    for f,(lo,hi) in enumerate(zip(bounds[:-1],bounds[1:])):
                                        take=pick(ids,end,mask&np.isfinite(r)&(ids>=lo)&(end<hi))
                                        v=r[take];net=v-.16;eq=np.r_[0,np.cumsum(net)]
                                        rows.append([sym,sma,kind,stop,mode,grace,tight,cap,name,f,len(v),float(v.sum()),float((v-.08).sum()),float(net.sum()),float(net[net>0].sum()),float(-net[net<0].sum()),float(np.max(np.maximum.accumulate(eq)-eq)),float(dur[take].sum()),int((why[take]==0).sum()),*[(st[take]>=j).sum() for j in [1,2,3]]])
                                        for j in range(4):
                                            q=take[st[take]==j];vv=r[q]-.16
                                            stages.append([sym,sma,kind,stop,mode,grace,tight,cap,name,f,j,len(q),float(vv.sum()),float(dur[q].sum()),*[float(re[q,h][re[q,h]>=0].sum()) for h in range(3)]])
    cols=['symbol','sma','confirm','stop','mode','grace','tight','cap','filter','fold','n','gross','net08','net16','profit','loss','dd','duration_sum','stops','reach3','reach5','reach15']
    grid=pd.DataFrame(rows,columns=cols);p=Path('nw_sequential_results');p.mkdir(exist_ok=True)
    grid.to_csv(p/(sym+'_grid.csv'),index=False)
    pd.DataFrame(stages,columns=cols[:10]+['stage','n','net16','duration_sum','time3_sum','time5_sum','time15_sum']).to_csv(p/(sym+'_stages.csv'),index=False)
    key=cols[:9];metrics=cols[10:16];wide=grid.pivot(index=key,columns='fold',values=metrics);dec=[]
    for f in range(3,7):
        past=list(range(f));recent=past[-3:];nn=wide['n'][past].sum(axis=1);net=wide['net16'][past].sum(axis=1)
        score=(wide['net16'][recent]/wide['n'][recent].clip(lower=1)).min(axis=1)
        eligible=(nn>=100)&(net>0)&(wide['n'][recent].min(axis=1)>=15)&(wide['net16'][recent].min(axis=1)>0)
        score=score.where(eligible,-np.inf)
        if not np.isfinite(score.max()):dec.append(dict(fold=f,n=0,net16=0));continue
        k=score.idxmax();v=wide.loc[k];dec.append(dict(fold=f,**dict(zip(key,k)),**{a:float(v[(a,f)]) for a in metrics}))
    tr=grid[grid.fold==0].set_index(key);te=grid[grid.fold>0].groupby(key)[cols[10:]].sum()
    te['train_net16']=tr.net16;te['positive_folds']=grid[grid.fold>0].groupby(key).net16.apply(lambda x:int((x>0).sum()))
    robust=te[(te.n>=30)&(te.train_net16>0)&(te.net16>0)].sort_values('net16',ascending=False)
    print('SUMMARY',json.dumps(dict(symbol=sym,configs=len(te),positive16=int(((te.n>=30)&(te.net16>0)).sum()),robust16=len(robust),decisions=dec,robust=robust.reset_index().head(12).to_dict('records')),default=lambda x:x.item() if isinstance(x,np.generic) else str(x)),flush=True)
    z=grid[(grid.fold>0)&(grid.cap==1440)&(grid.tight==0)&(grid['filter'].isin(['base','strict']))]
    print('CONTROL_START',flush=True);print(z.groupby(['confirm','stop','mode','grace','filter'])[cols[10:]].sum().reset_index().to_csv(index=False),flush=True);print('CONTROL_END',flush=True)
if __name__=='__main__':study(load(sys.argv[1]),sys.argv[1])
