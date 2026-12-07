from nw_chop_1m import load, colors
import numpy as np
import pandas as pd
from pathlib import Path
import sys

def study(d,sym):
    C,O,H,L=[d[x].to_numpy(float) for x in ['c','o','h','l']]
    T=d.t.to_numpy(dtype=np.int64);split=np.searchsorted(T,T[-1]+60000-90*86400000)
    c=d.c;col=colors(c,1);ema=c.ewm(span=100,adjust=False).mean().to_numpy()
    atr=pd.concat([d.h-d.l,(d.h-c.shift()).abs(),(d.l-c.shift()).abs()],axis=1).max(axis=1).ewm(alpha=1/14,adjust=False).mean().to_numpy()
    def nw(s,n,h):
        w=np.exp(-.5*(np.arange(n)/h)**2);w/=w.sum()
        return np.convolve(c.rolling(s).mean().to_numpy(),w,mode='full')[:len(c)]
    a,b=nw(6,30,10),nw(18,18,8)
    flips=pd.Series((np.sign(col)!=np.sign(np.r_[0,col[:-1]]))&(col!=0)&(np.r_[0,col[:-1]]!=0)).rolling(120).sum().to_numpy()
    er=((c-c.shift(120)).abs()/c.diff().abs().rolling(120).sum().replace(0,np.nan)).to_numpy()
    extrema={k:(d.l.rolling(k).min().to_numpy(),d.h.rolling(k).max().to_numpy()) for k in [1,3,5,10]}
    modes=['candle','ext3','ext5','ext10','atr1','atr1.5','atr2','atr2.5','nw0.5','close_candle','close_atr1','no_stop']
    rows=[];recovery=[]
    for sma,N in [(6,a),(18,b)]:
        z=C-N;sig=np.zeros(len(C),np.int8)
        sig[1:]=np.where((z[1:]>0)&(z[:-1]<=0),1,np.where((z[1:]<0)&(z[:-1]>=0),-1,0))
        xc=pd.Series(abs(sig)).rolling(120).sum().shift(1).to_numpy()
        p,q,r=flips<=3,xc<=8,er>=.15
        masks={'base':np.ones(len(C),bool),'delta3':p,'cross8':q,'er15':r,'two_of_three':p.astype(int)+q.astype(int)+r.astype(int)>=2,'all_three':p&q&r}
        ids=np.flatnonzero((sig!=0)&(sig*(N-ema)>0))
        for oos,lo,hi in [(False,500,split),(True,split,len(C))]:
            ix=ids[(ids>=lo)&(ids<hi-1)]
            if not len(ix):print('NO_SIGNALS',sym,sma,oos,flush=True);continue
            # Same Delta exit for all stop variants, independently of stop.
            nexts={s:np.flatnonzero((s*col[:-1]==2)&(s*col[1:]==4))+1 for s in [1,-1]}
            for mode in modes:
                candidates=[]
                for i in ix:
                    s=int(sig[i]);e=C[i]
                    # Keep same eligible entries across stop variants.
                    if s*(e-(L[i] if s==1 else H[i]))<=0:continue
                    if mode in ['candle','close_candle']:sl=L[i] if s==1 else H[i]
                    elif mode.startswith('ext'):
                        l,h=extrema[int(mode[3:])];sl=l[i] if s==1 else h[i]
                    elif mode.startswith('atr'):sl=e-s*float(mode[3:])*atr[i]
                    elif mode=='close_atr1':sl=e-s*atr[i]
                    elif mode=='nw0.5':sl=N[i]-s*.5*atr[i]
                    else:sl=np.nan
                    if mode!='no_stop' and (not np.isfinite(sl) or s*(e-sl)<=0):continue
                    exits=nexts[s];j0=np.searchsorted(exits,i,side='right')
                    j=min(int(exits[j0]) if j0<len(exits) else hi-1,hi-1)
                    ex=C[j];reason=1 if j0<len(exits) and exits[j0]<hi else 2
                    if mode!='no_stop':
                        for t in range(i+1,j+1):
                            if mode.startswith('close_'):
                                if s*(C[t]-sl)<=0:j=t;ex=C[t];reason=0;break
                            else:
                                if s*(O[t]-sl)<=0:j=t;ex=O[t];reason=0;break
                                if (L[t]<=sl if s==1 else H[t]>=sl):j=t;ex=sl;reason=0;break
                    candidates.append((i,j,100*s*(ex/e-1),reason))
                for name,mask in masks.items():
                    last=lo-1;tr=[];rec=[]
                    for i,j,g,reason in candidates:
                        if i<=last or not mask[i]:continue
                        tr.append((g,reason,j-i));last=j
                        if mode=='candle' and name=='base' and reason==0 and j+1<hi:
                            s=int(sig[i]);end=min(j+61,hi)
                            # Exclude stop candle: intrabar ordering unknown.
                            v=100*(max(H[j+1:end])/C[i]-1) if s==1 else 100*(1-min(L[j+1:end])/C[i])
                            rec.append(v)
                    if not tr:continue
                    x=np.array(tr);g=x[:,0];win=g[g>0];loss=g[g<0]
                    rows.append(dict(symbol=sym,sma=sma,oos=oos,stop_mode=mode,filter=name,n=len(g),mean=g.mean(),total=g.sum(),win=100*(g>0).mean(),stop=100*(x[:,1]==0).mean(),gross_profit=win.sum(),gross_loss=-loss.sum(),avg_win=win.mean() if len(win) else 0,avg_loss=loss.mean() if len(loss) else 0,median_minutes=np.median(x[:,2])))
                    if rec:
                        v=np.array(rec);recovery.append(dict(symbol=sym,sma=sma,oos=oos,n=len(v),**{f'p{t}':100*(v>=t).mean() for t in [.25,.5,.75,1]}))
    return pd.DataFrame(rows),pd.DataFrame(recovery)
if __name__=='__main__':
    sym=sys.argv[1];d=load(sym)
    print('DATA',sym,'OOS unique close',d.c.iloc[-129600:].nunique(),'range',d.c.iloc[-129600:].min(),d.c.iloc[-129600:].max(),flush=True)
    r,v=study(d,sym);p=Path('nw_stop_1m_results');p.mkdir(exist_ok=True)
    r.to_csv(p/(sym+'_grid.csv'),index=False);v.to_csv(p/(sym+'_recovery.csv'),index=False)
    print('GRID',sym,flush=True);print(r.to_csv(index=False),flush=True)
    print('RECOVERY',sym,flush=True);print(v.to_csv(index=False),flush=True)
