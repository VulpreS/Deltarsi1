"""BTC ETH: higher Delta fade entry, mirror exits and chronological fade order.
Zero fees; closed native candles; next minute open; protective candle stops.
"""
from nw_volume_1m import load
from nw_mtf_1m import indicators
import numpy as np
import pandas as pd
from numba import njit
from pathlib import Path
import sys,json

@njit
def simulate(O,H,L,C,entry,cross,delta,low,high,mirror,left,right,stopmode,exitmode,maxstage):
    rows=[];side=0;e=0.;sl=0.;stage=0;start=0;armed=False
    for t in range(max(left,2),right):
        i=t-1
        if side!=0 and side*(O[t]-sl)<=0:
            rows.append((start,t,side,100*side*(O[t]/e-1),stage,0));side=0
        if side!=0:
            promoted=False
            if stopmode!=0 and stage<maxstage and side*cross[stage+1,i]>0:
                cand=low[stage+1,i] if side==1 else high[stage+1,i]
                if np.isfinite(cand):
                    stage+=1;promoted=True
                    if stopmode==1:sl=cand
                    else:sl=max(sl,cand) if side==1 else min(sl,cand)
            close=False
            if exitmode==0:
                close=not promoted and side*delta[stage,i-1]==2 and side*delta[stage,i]==4
            else:
                hits=mirror[0,i] if side==1 else mirror[1,i]
                if hits>0:armed=True
                if exitmode in (1,2,3):close=hits>0
                elif exitmode==4:close=armed and side*cross[0,i]<0
                elif exitmode==5:close=armed and side*cross[2,i]<0
            if side*(O[t]-sl)<=0:
                rows.append((start,t,side,100*side*(O[t]/e-1),stage,0));side=0
            elif close:
                rows.append((start,t,side,100*side*(O[t]/e-1),stage,1));side=0
        if side==0 and i>=left and entry[i]!=0:
            s=entry[i];cand=low[0,i] if s==1 else high[0,i]
            if s*(O[t]-cand)>0:
                side=s;e=O[t];sl=cand;stage=0;start=t;armed=False
        if side!=0 and (L[t]<=sl if side==1 else H[t]>=sl):
            rows.append((start,t,side,100*side*(sl/e-1),stage,0));side=0
    if side!=0:rows.append((start,right-1,side,100*side*(C[right-1]/e-1),stage,2))
    return rows

def study(d,sym):
    T=d.t.to_numpy(np.int64);O,H,L,C=[d[k].to_numpy(float) for k in ['o','h','l','c']]
    n=len(C);day=1440
    assert np.unique(C[-90*day:]).size>1
    bounds=[1500]+list(range(n-540*day,n,90*day))+[n]
    out=[];tfs=[1,3,5,15,30,60]
    groups=[(3,5),(5,15),(3,5,15),(15,30),(15,30,60),(30,60),(30,),(60,),(15,),(3,5,15,30,60)]
    for sma in [6,18]:
        cross=np.zeros((6,n),np.int8);delta=np.zeros((6,n),np.int8);low=np.full((6,n),np.nan);high=low.copy()
        states={};ema={}
        for j,m in enumerate(tfs):
            g=d.groupby(T//(m*60000)).agg(c=('c','last'),h=('h','max'),l=('l','min'),n=('c','size'))
            g=g[g.n==m];idx=np.searchsorted(T,(g.index.to_numpy()+1)*m*60000)-1
            c=g.c.reset_index(drop=True);N,E,z,S,D=indicators(c,sma)
            k=np.searchsorted(idx,np.arange(n),side='right')-1;safe=np.maximum(k,0)
            cross[j,idx]=S;delta[j]=np.where(k>=0,D[safe],0);low[j,idx]=g.l.to_numpy();high[j,idx]=g.h.to_numpy()
            prev=np.r_[0,D[:-1]]
            fade=np.where(np.isin(abs(prev),[1,3])&np.isin(abs(D),[2,4])&(np.sign(prev)==np.sign(D)),np.sign(D),0)
            weak=np.where((abs(prev)==2)&(abs(D)==4)&(np.sign(prev)==np.sign(D)),np.sign(D),0)
            ss={}
            for typ,events in [('fade',fade),('weak',weak)]:
                last=np.maximum.accumulate(np.where(events!=0,np.arange(len(D)),-100000))
                v=events[np.maximum(last[safe],0)]
                age=safe-last[safe]
                ts=idx[np.maximum(last[safe],0)]
                valid=(k>=0)&(age>=0)&np.isin(abs(delta[j]),[2,4])&(np.sign(delta[j])==v)
                ss[typ]=(v,age,ts,valid)
            states[m]=ss
            if m==1:
                for span in [50,100]:
                    ema[span]=np.where(k>=0,N[safe]-c.ewm(span=span,adjust=False).mean().to_numpy()[safe],np.nan)
        ids=np.flatnonzero(cross[0]!=0);side=cross[0,ids];one=np.ones(len(ids),bool)
        em={'none':one,'ema50':side*ema[50][ids]>0,'ema100':side*ema[100][ids]>0}
        for ms in groups:
            label='_'.join(map(str,ms))
            for typ in ['fade','weak']:
                # mirror states require same sign and still fading; all/any/strict majority.
                for window in [1,2,4]:
                    ev=[states[m][typ] for m in ms]
                    val=[v & (a<window) for _,a,_,v in ev]
                    pos=np.sum([v&(x[0]>0) for x,v in zip(ev,val)],axis=0)
                    neg=np.sum([v&(x[0]<0) for x,v in zip(ev,val)],axis=0)
                    need=len(ms)
                    masks={'all':np.where(side==1,neg[ids]>=need,pos[ids]>=need)}
                    if len(ms)>1 and typ=='fade' and window in [2,4]:
                        times=[x[2][ids] for x in ev]
                        # strict chronology, no ties counted; native signal close times.
                        masks['small_first']=masks['all']&np.logical_and.reduce([times[j]<times[j+1] for j in range(len(ms)-1)])
                        masks['large_first']=masks['all']&np.logical_and.reduce([times[j]>times[j+1] for j in range(len(ms)-1)])
                    mirrors={}
                    for ex,threshold in [(1,need),(2,1),(3,need//2+1),(4,need),(5,need)]:
                        mirrors[ex]=np.stack([pos>=threshold,neg>=threshold]).astype(np.int8)
                    mirrors[0]=mirrors[1]
                    for order,mask in masks.items():
                        for en,ee in em.items():
                            entry=np.zeros(n,np.int8);entry[ids[mask&ee]]=side[mask&ee]
                            # baseline promotion with exact SL; compare mirrored exits;
                            # expanded stage and tighten-only tested for control/all/NW1m exits.
                            settings=[(1,x,3) for x in range(6)]
                            settings += [(1,x,5) for x in [0,1,4]]+[(2,x,3) for x in [0,1,4]]
                            for stopmode,ex,maxstage in settings:
                                for f,(lo,hi) in enumerate(zip(bounds[:-1],bounds[1:])):
                                    a=np.asarray(simulate(O,H,L,C,entry,cross,delta,low,high,mirrors[ex],lo,hi,stopmode,ex,maxstage),dtype=float).reshape(-1,6)
                                    g=a[:,3];eq=np.r_[0,np.cumsum(g)]
                                    out.append(dict(symbol=sym,sma=sma,group=label,fade=typ,window=window,order=order,ema=en,stopmode=stopmode,exit=ex,maxstage=maxstage,fold=f,n=len(g),gross=float(g.sum()),profit=float(g[g>0].sum()),loss=float(-g[g<0].sum()),dd=float(np.max(np.maximum.accumulate(eq)-eq)),duration=float((a[:,1]-a[:,0]).sum()),stops=int((a[:,5]==0).sum()),reach3=int((a[:,4]>=1).sum()),reach5=int((a[:,4]>=2).sum()),reach15=int((a[:,4]>=3).sum()),reach30=int((a[:,4]>=4).sum()),reach60=int((a[:,4]>=5).sum())))
    grid=pd.DataFrame(out);p=Path('nw_mirror_results');p.mkdir(exist_ok=True)
    grid.to_csv(p/(sym+'_grid.csv'),index=False)
    key=['symbol','sma','group','fade','window','order','ema','stopmode','exit','maxstage']
    metrics=['n','gross','profit','loss','duration','reach3','reach5','reach15','reach30','reach60']
    wide=grid.pivot(index=key,columns='fold',values=metrics);dec=[]
    for f in range(3,7):
        past=list(range(f));recent=past[-3:];nn=wide['n'][past].sum(axis=1)
        score=(wide['gross'][recent]/wide['n'][recent].clip(lower=1)).min(axis=1)
        score=score.where((nn>=100)&(wide['gross'][past].sum(axis=1)>0)&(wide['n'][recent].min(axis=1)>=15)&(wide['gross'][recent].min(axis=1)>0),-np.inf)
        if not np.isfinite(score.max()):dec.append(dict(fold=f,n=0,gross=0));continue
        k=score.idxmax();r=wide.loc[k];dec.append(dict(fold=f,**dict(zip(key,k)),**{a:float(r[(a,f)]) for a in metrics}))
    tr=grid[grid.fold==0].set_index(key);te=grid[grid.fold>0].groupby(key)[metrics].sum()
    te['train_gross']=tr.gross;te['positive_folds']=grid[grid.fold>0].groupby(key).gross.apply(lambda x:int((x>0).sum()))
    te['mean']=te.gross/te.n.clip(lower=1);te['pf']=te.profit/te.loss.replace(0,np.nan)
    good=te[(te.n>=100)&(te.train_gross>0)&(te.gross>0)]
    z=good.reset_index()
    by_exit=z.sort_values('mean',ascending=False).groupby('exit').head(5)
    by_group=z.sort_values('mean',ascending=False).groupby('group').head(3)
    print('SUMMARY',json.dumps(dict(symbol=sym,configs=len(te),robust=len(good),walk=dec,top_total=z.sort_values('gross',ascending=False).head(15).to_dict('records'),top_mean=z.sort_values('mean',ascending=False).head(15).to_dict('records'),by_exit=by_exit.to_dict('records'),by_group=by_group.to_dict('records')),default=lambda x:x.item() if isinstance(x,np.generic) else str(x)),flush=True)
    # compact matched controls, no output truncation risk from full grid
    q=grid[(grid.fold>0)&(grid.ema=='none')&(grid.stopmode==1)&(grid.maxstage==3)&(grid.window==2)&(grid.fade=='fade')]
    print('CONTROL_START',flush=True);print(q.groupby(['group','order','exit'])[metrics].sum().reset_index().to_csv(index=False),flush=True);print('CONTROL_END',flush=True)
if __name__=='__main__':study(load(sys.argv[1]),sys.argv[1])
