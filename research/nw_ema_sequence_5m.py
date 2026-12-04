from nw_delta_5m import load
import numpy as np
import pandas as pd
from pathlib import Path
import sys

def run(d,sym):
    C,O,H,L,T=[d[k].to_numpy() for k in ['c','o','h','l','t']]
    ch=d.c.diff()
    def rma(x):
        y=x.copy(); y.iloc[:27]=np.nan; y.iloc[27]=x.iloc[1:28].mean()
        return y.ewm(alpha=1/27,adjust=False).mean()
    u,v=rma(ch.clip(lower=0)),rma(-ch.clip(upper=0))
    r=100*u/(u+v); D=(r-r.ewm(span=7,adjust=False).mean()).to_numpy()
    A=pd.concat([d.h-d.l,(d.h-d.c.shift()).abs(),(d.l-d.c.shift()).abs()],axis=1).max(axis=1).ewm(alpha=1/14,adjust=False).mean().to_numpy()
    E={p:d.c.ewm(span=p,adjust=False).mean().to_numpy() for p in (50,100,200)}
    w=np.exp(-.5*(np.arange(18)/8)**2);w/=w.sum()
    N=d.c.rolling(18).mean().rolling(18).apply(lambda x:x@w[::-1],raw=True).to_numpy()
    cut=T[-1]-90*86400000
    rows=[]
    for s in (1,-1):
        z=s*(C-N); q=s*D
        for i in np.flatnonzero((z[1:]>0)&(z[:-1]<=0))+1:
            if i<600 or i+145>=len(C) or T[i]<cut<=T[i+144]:continue
            for p,e in E.items():
                dist=s*(e[i]-C[i])/A[i]
                if dist<=0:continue
                # Compare dynamic EMA with a fixed level at the same initial distance and
                # a fixed level at +/- 0.5 ATR. All levels available at the crossing.
                for typ,level in [('ema',e),('fixed',None),('fixed_near',None),('fixed_far',None)]:
                    target=e[i]+s*A[i]*({'fixed_near':-.5,'fixed_far':.5}.get(typ,0))
                    if s*(target-C[i])<=0:continue
                    def lev(j):return level[j-1] if level is not None else target
                    hit=None; fail=None; pull=None; turn=None; recross=None; br=None
                    impulse=0.; peakprice=C[i]; rejection=False
                    for j in range(i+1,i+49):
                        if z[j]<=0:fail=j;break
                        if (H[j]>=lev(j) if s==1 else L[j]<=lev(j)):
                            hit=j;break
                    row=dict(symbol=sym,side=s,p=p,typ=typ,t=int(T[i]),oos=T[i]>=cut,dist=dist+(s*(target-e[i])/A[i]),fade=bool(np.any((q[i-4:i]<0)&(q[i-3:i+1]>q[i-4:i]))),hit=hit is not None,fail_before_hit=fail is not None)
                    if hit is not None:
                        impulse=max(0.,np.max(q[i:hit+1]))
                        row['hit_bars']=hit-i
                        row['impulse1']=impulse
                        row['hit_close_beyond']=s*(C[hit]-lev(hit))>0
                        # Only classify rejection on later bars; no same-bar path assumption.
                        for j in range(hit+1,hit+49):
                            if z[j]<=0:recross=j;break
                            if s*(C[j]-lev(j))<=-.25*A[j]:rejection=True
                            if rejection and (L[j]<=N[j-1]+.15*A[j-1] if s==1 else H[j]>=N[j-1]-.15*A[j-1]):
                                pull=j;break
                        row['reject']=rejection;row['pull']=pull is not None;row['invalid_after_hit']=recross is not None
                        if pull is not None:
                            row['pull_bars']=pull-hit
                            row['impulse_fade']=q[pull]/max(impulse,1e-9)
                            for j in range(pull+1,min(pull+13,i+97)):
                                if z[j]<=0:break
                                if q[j]>q[j-1] and q[j-1]<=q[j-2] and s*(C[j]-C[j-1])>0:
                                    turn=j;break
                            row['turn']=turn is not None
                            if turn is not None:
                                ep=O[turn+1]
                                stop=(min(L[pull:turn+1])-.1*A[turn]) if s==1 else (max(H[pull:turn+1])+.1*A[turn])
                                row['stop_pct']=100*s*(ep-stop)/ep
                                row['second_peak_ratio']=max(0.,max(q[turn:turn+25]))/max(impulse,1e-9)
                                for j in range(turn+1,turn+25):
                                    if z[j]<=0:break
                                    if s*(C[j]-lev(j))>0:br=j;break
                                row['break_target']=br is not None
                                row['hit_ema200']=bool(any((H[j]>=E[200][j-1] if s==1 else L[j]<=E[200][j-1]) for j in range(turn+1,turn+25))) if s*(E[200][turn]-C[turn])>0 else np.nan
                                for k in (6,12,24):
                                    row[f'ret{k}']=100*s*(C[turn+k]/ep-1)
                                    row[f'mfe{k}']=100*max(0,(max(H[turn+1:turn+k+1])-ep)/ep if s==1 else (ep-min(L[turn+1:turn+k+1]))/ep)
                                    row[f'mae{k}']=100*max(0,(ep-min(L[turn+1:turn+k+1]))/ep if s==1 else (max(H[turn+1:turn+k+1])-ep)/ep)
                    rows.append(row)
    x=pd.DataFrame(rows)
    x['bin']=pd.cut(x.dist,[0,.5,1,2,4,8,np.inf])
    out=[]
    for keys,b in x.groupby(['oos','p','typ','bin'],observed=True):
        hit=b[b.hit]; pull=hit[hit.pull==True]; turn=pull[pull.turn==True]
        row=dict(zip(['oos','p','typ','bin'],keys),n=len(b),hits=len(hit),pulls=len(pull),turns=len(turn),hit_pct=100*len(hit)/len(b),pull_given_hit=100*len(pull)/max(1,len(hit)),turn_given_pull=100*len(turn)/max(1,len(pull)))
        for c in ['reject','hit_bars','hit_close_beyond']:
            row[c]=hit[c].mean()
        for c in ['break_target','ret6','ret12','ret24','mfe24','mae24','stop_pct','second_peak_ratio','hit_ema200']:
            row[c]=turn[c].mean()
        out.append(row)
    return x,pd.DataFrame(out)
if __name__=='__main__':
    sym=sys.argv[1];x,r=run(load(sym),sym)
    p=Path('nw_sequence_results');p.mkdir(exist_ok=True)
    x.to_csv(p/(sym+'_events.csv.gz'),index=False,compression='gzip');r.to_csv(p/(sym+'_summary.csv'),index=False)
    print('SEQUENCE SUMMARY',sym,flush=True)
    print(r[(r.oos)&(r.typ.isin(['ema','fixed']))].to_string(index=False),flush=True)
