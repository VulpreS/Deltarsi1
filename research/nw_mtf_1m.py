from nw_chop_1m import load,colors
import numpy as np
import pandas as pd
from pathlib import Path
import sys

def indicators(c,sma):
    n,h=(30,10) if sma==6 else (18,8)
    w=np.exp(-.5*(np.arange(n)/h)**2);w/=w.sum()
    nw=np.convolve(c.rolling(sma).mean().to_numpy(),w,'full')[:len(c)]
    ema=c.ewm(span=100,adjust=False).mean().to_numpy()
    z=c.to_numpy()-nw
    sig=np.zeros(len(c),np.int8)
    sig[1:]=np.where((z[1:]>0)&(z[:-1]<=0),1,np.where((z[1:]<0)&(z[:-1]>=0),-1,0))
    return nw,ema,z,sig,colors(c,1)

def study(d,sym):
    C,O,H,L=[d[x].to_numpy(float) for x in ['c','o','h','l']]
    T=d.t.to_numpy(np.int64);split=np.searchsorted(T,T[-1]+60000-90*86400000)
    if d.c.iloc[split:].nunique()<2:print('INVALID_OOS',sym,flush=True);return pd.DataFrame()
    c=d.c;rows=[];events=[]
    er=((c-c.shift(120)).abs()/c.diff().abs().rolling(120).sum().replace(0,np.nan)).to_numpy()
    for sma in [6,18]:
        nw,ema,z,sig,col=indicators(c,sma)
        flips=pd.Series((np.sign(col)!=np.sign(np.r_[0,col[:-1]]))&(col!=0)&(np.r_[0,col[:-1]]!=0)).rolling(120).sum().to_numpy()
        xc=pd.Series(abs(sig)).rolling(120).sum().shift(1).to_numpy()
        p,q,r=flips<=3,xc<=8,er>=.15
        masks={'base':np.ones(len(C),bool),'delta3':p,'two_of_three':p.astype(int)+q.astype(int)+r.astype(int)>=2,'all_three':p&q&r}
        tf={}
        for m in [3,5]:
            # Timestamp is candle OPEN; aggregate on UTC boundaries, publish only at close.
            bucket=T//(m*60000)
            g=d.groupby(bucket).agg(c=('c','last'),n=('c','size'))
            g=g[g.n==m].reset_index()
            close_time=(g.iloc[:,0].to_numpy(np.int64)+1)*m*60000
            N,E,Z,S,D=indicators(g.c,sma)
            idx=np.searchsorted(close_time,T+60000,side='right')-1
            valid=idx>=0;safe=np.maximum(idx,0)
            fresh=valid&(close_time[safe]==T+60000)
            tf[m]=(np.where(valid,Z[safe],np.nan),np.where(valid,(N-E)[safe],np.nan),np.where(fresh,S[safe],0))
        z3,e3,s3=tf[3];z5,e5,s5=tf[5]
        masks['aligned']=((sig*z3>0)&(sig*z5>0))
        masks['aligned_delta']=masks['aligned']&p
        masks['aligned_all']=masks['aligned']&p&q&r
        ids=np.flatnonzero((sig!=0)&(sig*(nw-ema)>0))
        for oos,lo,hi in [(False,1500,split),(True,split,len(C))]:
            ix=ids[(ids>=lo)&(ids<hi-1)]
            for mode in ['base','promote_cross','promote_state','promote_cross_hold','promote_state_hold']:
                candidates=[]
                for i in ix:
                    s=int(sig[i]);e=C[i];sl=L[i] if s==1 else H[i]
                    if s*(e-sl)<=0:continue
                    stage=1;t3=-1;t5=-1;j=hi-1;ex=C[j];reason='boundary'
                    # Initial stop stays fixed in all modes. Hold variants remove it only after promotion? No: keep it throughout.
                    for t in range(i+1,hi):
                        if s*(O[t]-sl)<=0:j=t;ex=O[t];reason='stop';break
                        if (L[t]<=sl if s==1 else H[t]>=sl):j=t;ex=sl;reason='stop';break
                        if mode!='base':
                            if stage==1 and (s*s3[t]>0 if 'cross' in mode else s*z3[t]>0):
                                stage=3;t3=t
                            elif stage==3 and (s*s5[t]>0 if 'cross' in mode else s*z5[t]>0):
                                stage=5;t5=t
                        # On 1m use original Delta exit, except hold modes wait up to 15 min for 3m confirmation.
                        if stage==1:
                            exitnow=s*col[t-1]==2 and s*col[t]==4
                            if 'hold' in mode and t-i<15:exitnow=False
                        elif stage==3:exitnow=s*s3[t]<0
                        else:exitnow=s*s5[t]<0
                        if exitnow:j=t;ex=C[t];reason='signal';break
                    candidates.append((i,j,100*s*(ex/e-1),reason,stage,t3,t5))
                for name,mask in masks.items():
                    last=lo-1;tr=[]
                    for i,j,g,reason,stage,t3,t5 in candidates:
                        if i<=last or not mask[i]:continue
                        tr.append((g,reason,stage,j-i,t3-i if t3>=0 else -1,t5-i if t5>=0 else -1));last=j
                    if not tr:continue
                    a=np.array([[x[0],x[1]=='stop',x[2],x[3],x[4],x[5]] for x in tr]);g=a[:,0]
                    rows.append(dict(symbol=sym,sma=sma,oos=oos,mode=mode,filter=name,n=len(g),mean=g.mean(),total=g.sum(),win=100*(g>0).mean(),stop=100*a[:,1].mean(),p3=100*(a[:,2]>=3).mean(),p5=100*(a[:,2]==5).mean(),profit=g[g>0].sum(),loss=-g[g<0].sum(),duration=np.median(a[:,3])))
                    for stage in [1,3,5]:
                        v=g[a[:,2]==stage]
                        if len(v):events.append(dict(symbol=sym,sma=sma,oos=oos,mode=mode,filter=name,stage=stage,n=len(v),mean=v.mean(),total=v.sum()))
    p=Path('nw_mtf_1m_results');p.mkdir(exist_ok=True)
    pd.DataFrame(events).to_csv(p/(sym+'_stages.csv'),index=False)
    return pd.DataFrame(rows)
if __name__=='__main__':
    sym=sys.argv[1];r=study(load(sym),sym);p=Path('nw_mtf_1m_results');p.mkdir(exist_ok=True)
    r.to_csv(p/(sym+'_grid.csv'),index=False)
    print('GRID',sym,flush=True);print(r.to_csv(index=False),flush=True);print('END_GRID',flush=True)
