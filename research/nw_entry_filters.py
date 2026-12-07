"""NW 1m entry, sequential fresh price/NW crosses 3m/5m/15m.
On promotion replace stop with confirmed native signal candle extreme.
Compare exact replacement vs tighten-only and original fixed 1m control.
All signals at close, fills at next minute open, no time cap.
"""
from nw_volume_1m import load
from nw_mtf_1m import indicators
import numpy as np
import pandas as pd
from numba import njit
from pathlib import Path
import sys,json

@njit
def run(O,H,L,C,entry,cross,delta,low,high,left,right,mode):
    # result rows: entry index, exit index, side, gross %, highest stage, reason,
    # number of transfers, loosens, risk above original, break-even transfers, profit locks
    rows=[];side=0;e=0.;sl=0.;initial=0.;stage=0;start=0;transfers=0;loosen=0;above=0;be=0;lock=0
    for t in range(max(left,1),right):
        # existing stop at open takes priority over queued close signals
        if side!=0 and side*(O[t]-sl)<=0:
            rows.append((start,t,side,100*side*(O[t]/e-1),stage,0,transfers,loosen,above,be,lock));side=0
        if side!=0:
            i=t-1;promoted=False
            if mode!=0 and stage<3 and side*cross[stage+1,i]>0:
                cand=low[stage+1,i] if side==1 else high[stage+1,i]
                if np.isfinite(cand):
                    stage+=1;transfers+=1;promoted=True
                    if side*(cand-sl)<0:loosen+=1
                    if side*(cand-initial)<0:above+=1
                    if mode==1:sl=cand
                    else:sl=max(sl,cand) if side==1 else min(sl,cand)
                    if side*(sl-e)>=0:be+=1
                    if side*(sl-e)>0:lock+=1
            if side*(O[t]-sl)<=0:
                rows.append((start,t,side,100*side*(O[t]/e-1),stage,0,transfers,loosen,above,be,lock));side=0
            elif not promoted and side*delta[stage,i-1]==2 and side*delta[stage,i]==4 and i>0:
                rows.append((start,t,side,100*side*(O[t]/e-1),stage,1,transfers,loosen,above,be,lock));side=0
        if side==0 and t-1>=left and entry[t-1]!=0:
            s=entry[t-1];candidate=low[0,t-1] if s==1 else high[0,t-1]
            if s*(O[t]-candidate)>0:
                side=s;e=O[t];sl=candidate;initial=sl;stage=0;start=t;transfers=0;loosen=0;above=0;be=0;lock=0
        if side!=0 and (L[t]<=sl if side==1 else H[t]>=sl):
            rows.append((start,t,side,100*side*(sl/e-1),stage,0,transfers,loosen,above,be,lock));side=0
    if side!=0:rows.append((start,right-1,side,100*side*(C[right-1]/e-1),stage,2,transfers,loosen,above,be,lock))
    return rows

def study(d,sym):
    T=d.t.to_numpy(np.int64);O,H,L,C=[d[k].to_numpy(float) for k in ['o','h','l','c']]
    n=len(C);day=1440
    bounds=[1500]+list(range(n-540*day,n,90*day))+[n]
    out=[];p=Path('nw_entry_filters_results');p.mkdir(exist_ok=True)
    for sma in [6,18]:
        cross=np.zeros((4,n),np.int8);delta=np.zeros((4,n),np.int8);low=np.full((4,n),np.nan);high=low.copy()
        tf={};ema={}
        for m in [1,3,5,15,30,60]:
            g=d.groupby(T//(m*60000)).agg(c=('c','last'),h=('h','max'),l=('l','min'),n=('c','size'))
            g=g[g.n==m];idx=np.searchsorted(T,(g.index.to_numpy()+1)*m*60000)-1
            c=g.c.reset_index(drop=True);N,E,z,S,D=indicators(c,sma)
            k=np.searchsorted(idx,np.arange(n),side='right')-1;safe=np.maximum(k,0)
            prev=np.r_[0,D[:-1]]
            fade=np.where(np.isin(abs(prev),[1,3])&np.isin(abs(D),[2,4])&(np.sign(prev)==np.sign(D)),np.sign(D),0)
            weak=np.where((abs(prev)==2)&(abs(D)==4)&(np.sign(prev)==np.sign(D)),np.sign(D),0)
            last=np.maximum.accumulate(np.where(fade!=0,np.arange(len(D)),-100000))
            lastw=np.maximum.accumulate(np.where(weak!=0,np.arange(len(D)),-100000))
            tf[m]=(np.where(k>=0,N[safe],np.nan),np.where(k>=0,D[safe],0),fade[np.maximum(last[safe],0)],safe-last[safe],weak[np.maximum(lastw[safe],0)],safe-lastw[safe])
            if m in [1,3,5,15]:
                j=[1,3,5,15].index(m);cross[j,idx]=S;low[j,idx]=g.l.to_numpy();high[j,idx]=g.h.to_numpy();delta[j]=np.where(k>=0,D[safe],0)
            if m==1:
                base=np.zeros(n,np.int8);base[idx]=S
                for span in [50,100]:
                    e=c.ewm(span=span,adjust=False).mean().to_numpy()
                    ema[span]=np.where(k>=0,N[safe]-e[safe],np.nan)
        ids=np.flatnonzero(base!=0);side=base[ids];one=np.ones(len(ids),bool)
        em={'none':one,'ema50':side*ema[50][ids]>0,'ema100':side*ema[100][ids]>0}
        nw={'none':one};de={'none':one}
        for m in [3,5,15,30,60]:
            N,D,F,age,W,agew=tf[m];gap=side*(C[ids]-N[ids])
            nw[f'aligned{m}']=gap>0;nw[f'against{m}']=gap<0
            for direction,sign in [('same',1),('opposite',-1)]:
                de[f'fade_{direction}_{m}']=(side*F[ids]==sign)&(age[ids]<=1)&(np.sign(D[ids])==sign*side)&np.isin(abs(D[ids]),[2,4])
                de[f'weak_{direction}_{m}']=(side*W[ids]==sign)&(agew[ids]<=1)&(np.sign(D[ids])==sign*side)&np.isin(abs(D[ids]),[2,4])
                de[f'fading_{direction}_{m}']=(side*D[ids]*sign>0)&np.isin(abs(D[ids]),[2,4])
        for ms in [(3,5),(5,15),(3,5,15),(15,30,60)]:
            for prefix in ['aligned','against']:
                nw[prefix+'_'.join(map(str,ms))]=np.logical_and.reduce([nw[f'{prefix}{m}'] for m in ms])
            for direction in ['same','opposite']:
                masks=[de[f'fade_{direction}_{m}'] for m in ms]
                de[f'any_{direction}_'+'_'.join(map(str,ms))]=np.logical_or.reduce(masks)
                de[f'all_{direction}_'+'_'.join(map(str,ms))]=np.logical_and.reduce(masks)
        combos=[(e,w,'none') for e in em for w in nw]+[(e,'none',v) for e in em for v in de if v!='none']
        for e in ['none','ema50']:
            for m in [3,5,15,30,60]:
                for w in [f'aligned{m}',f'against{m}']:
                    for v in [f'fade_same_{m}',f'fade_opposite_{m}',f'weak_same_{m}',f'weak_opposite_{m}']:
                        combos.append((e,w,v))
        for e,w,v in combos:
            mask=em[e]&nw[w]&de[v]
            entry=np.zeros(n,np.int8);entry[ids[mask]]=side[mask]
            for mode in [0,1,2]:
                for f,(lo,hi) in enumerate(zip(bounds[:-1],bounds[1:])):
                    a=np.asarray(run(O,H,L,C,entry,cross,delta,low,high,lo,hi,mode),dtype=float).reshape(-1,11);g=a[:,3];eq=np.r_[0,np.cumsum(g)]
                    out.append(dict(symbol=sym,sma=sma,ema=e,nw=w,delta=v,mode=mode,fold=f,n=len(g),gross=float(g.sum()),profit=float(g[g>0].sum()),loss=float(-g[g<0].sum()),dd=float(np.max(np.maximum.accumulate(eq)-eq)),duration=float((a[:,1]-a[:,0]).sum()),stops=int((a[:,5]==0).sum()),reach3=int((a[:,4]>=1).sum()),reach5=int((a[:,4]>=2).sum()),reach15=int((a[:,4]>=3).sum())))
    grid=pd.DataFrame(out);grid.to_csv(p/(sym+'_grid.csv'),index=False)
    key=['symbol','sma','ema','nw','delta','mode'];metrics=['n','gross','profit','loss','duration','reach3','reach5','reach15']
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
    print('SUMMARY',json.dumps(dict(symbol=sym,configs=len(te),robust=len(good),walk=dec,top_total=good.sort_values('gross',ascending=False).reset_index().head(15).to_dict('records'),top_mean=good.sort_values('mean',ascending=False).reset_index().head(15).to_dict('records')),default=lambda x:x.item() if isinstance(x,np.generic) else str(x)),flush=True)
    print('GRID_START',flush=True);print(grid.to_csv(index=False),flush=True);print('GRID_END',flush=True)
if __name__=='__main__':study(load(sys.argv[1]),sys.argv[1])
