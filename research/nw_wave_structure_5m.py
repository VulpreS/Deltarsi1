from nw_delta_5m import load
import numpy as np
import pandas as pd
from pathlib import Path
import sys

def study(d,sym):
    C,O,H,L,T=[d[k].to_numpy() for k in ['c','o','h','l','t']]
    ch=d.c.diff()
    def rma(x):
        y=x.copy(); y.iloc[:27]=np.nan; y.iloc[27]=x.iloc[1:28].mean()
        return y.ewm(alpha=1/27,adjust=False).mean()
    u,v=rma(ch.clip(lower=0)),rma(-ch.clip(upper=0))
    r=100*u/(u+v); D=(r-r.ewm(span=7,adjust=False).mean()).to_numpy()
    A=pd.concat([d.h-d.l,(d.h-d.c.shift()).abs(),(d.l-d.c.shift()).abs()],axis=1).max(axis=1).ewm(alpha=1/14,adjust=False).mean().to_numpy()
    cut=T[-1]-90*86400000
    E={p:d.c.ewm(span=p,adjust=False).mean().to_numpy() for p in (50,100,200)}
    records=[]
    for sma,n,h in [(18,18,8),(6,30,10)]:
        w=np.exp(-.5*(np.arange(n)/h)**2);w/=w.sum()
        N=d.c.rolling(sma).mean().rolling(n).apply(lambda x:x@w[::-1],raw=True).to_numpy()
        for s in (1,-1):
            q=s*D; z=s*(C-N)
            crossings=np.flatnonzero((z[1:]>0)&(z[:-1]<=0))+1
            # Distinct negative lobes, and separately two same-sign troughs with a substantial recovery.
            def features(i):
                a=max(100,i-48); x=q[a:i+1]
                neg=x<0
                starts=np.flatnonzero(neg & ~np.r_[False,neg[:-1]])
                ends=np.flatnonzero(neg & ~np.r_[neg[1:],False])
                lobes=[(a+b,a+e,float(-min(x[b:e+1]))) for b,e in zip(starts,ends) if e-b>=2 and -min(x[b:e+1])>=.5 and b>0]
                peaks=[k for k in range(a+1,i) if q[k]<0 and q[k]<=q[k-1] and q[k]<q[k+1] and -q[k]>=.5]
                pairs=[]
                for b,e in zip(peaks,peaks[1:]):
                    if e-b>=3 and np.max(q[b:e+1])-max(q[b],q[e])>=.35*min(-q[b],-q[e]):
                        pairs.append((b,e))
                fade=any(q[k-1]<0 and q[k]>q[k-1] for k in range(max(a+1,i-3),i+1))
                lratio=lobes[-1][2]/lobes[-2][2] if len(lobes)>=2 else np.nan
                pratio=-q[pairs[-1][1]]/-q[pairs[-1][0]] if pairs else np.nan
                return fade,lratio,pratio,len(lobes),len(pairs)
            def record(i,kind,base,f,stop,delay=0):
                if i+49>=len(C) or i<100:return
                # Keep the development and holdout windows disjoint.
                if T[i]<cut<=T[i+48]:return
                e=O[i+1]
                row=dict(symbol=sym,sma=sma,length=n,h=h,side=s,kind=kind,t=int(T[i]),oos=bool(T[i]>=cut),fade=f[0],lobe_ratio=f[1],peak_ratio=f[2],lobes=f[3],pairs=f[4],delay=delay,stop_pct=100*s*(e-stop)/e,nw_slope=s*(N[i]-N[i-3])/A[i])
                for p,eavg in E.items():
                    row[f'ema{p}_dist']=s*(C[i]-eavg[i])/A[i]
                    row[f'ema{p}_slope']=s*(eavg[i]-eavg[i-5])/A[i]
                    row[f'ema{p}_cross']=bool(s*(C[i]-eavg[i])>0 and s*(C[i-1]-eavg[i-1])<=0)
                    row[f'ema{p}_nw_dist']=abs(N[i]-eavg[i])/A[i]
                row['ema_count']=sum(row[f'ema{p}_dist']>0 for p in E)
                row['ema_stack']=bool(s*(E[50][i]-E[100][i])>0 and s*(E[100][i]-E[200][i])>0)
                row['ema_all_slope']=all(row[f'ema{p}_slope']>0 for p in E)
                for k in (3,6,12,24,48):
                    hi=H[i+1:i+k+1];lo=L[i+1:i+k+1]
                    row[f'mfe{k}']=100*max(0,(max(hi)-e)/e if s==1 else (e-min(lo))/e)
                    row[f'mae{k}']=100*max(0,(e-min(lo))/e if s==1 else (max(hi)-e)/e)
                    row[f'ret{k}']=100*s*(C[i+k]/e-1)
                # Fixed horizon and reverse crossing, with and without structural stop.
                for use_stop in (False,True):
                    for tp in (0,.003,.005,.01,.02):
                        if use_stop and s*(e-stop)<=0:continue
                        ex=C[i+48]
                        for j in range(i+1,i+49):
                            if use_stop and s*(O[j]-stop)<=0:ex=O[j];break
                            if use_stop and (L[j]<=stop if s==1 else H[j]>=stop):ex=stop;break
                            if tp and (H[j]>=e*(1+tp) if s==1 else L[j]<=e*(1-tp)):ex=e*(1+s*tp);break
                            if not tp and z[j]<=0:
                                ex=O[j+1];break
                        gross=100*s*(ex/e-1)
                        row[f'g_{int(use_stop)}_{tp}']=gross
                        row[f'n_{int(use_stop)}_{tp}']=gross-100*(.0008*(1+ex/e)+.0004)
                records.append(row)
            for i in crossings:
                if i<100 or i+49>=len(C):continue
                f=features(i)
                a=max(0,i-48)
                # last opposite histogram lobe, using only information available at signal
                neg=np.flatnonzero(q[a:i+1]<0)
                if len(neg):
                    end=a+neg[-1];start=end
                    while start>a and q[start-1]<0:start-=1
                else:start=i-5
                stop=(min(L[start:i+1])-.1*A[i]) if s==1 else (max(H[start:i+1])+.1*A[i])
                record(i,'cross',i,f,stop)
                # First positive impulse, then its contraction, touch of NW, then renewed histogram growth.
                impulse=False; peak=0.; touch=None
                for j in range(i+1,min(i+49,len(C)-49)):
                    if z[j]<=0:break
                    peak=max(peak,q[j])
                    impulse=impulse or (peak>=.5 and z[j]>=.5*A[j])
                    near=(L[j]<=N[j]+.15*A[j]) if s==1 else (H[j]>=N[j]-.15*A[j])
                    if impulse and near and q[j]<=.65*peak and touch is None:touch=j
                    if touch is not None:
                        if j-touch>12:break
                        if j>touch and q[j]>q[j-1] and q[j-1]<=q[j-2] and s*(C[j]-C[j-1])>0:
                            stop=(min(L[touch:j+1])-.1*A[j]) if s==1 else (max(H[touch:j+1])+.1*A[j])
                            record(j,'retest_turn',i,f,stop,j-i)
                            break
    return pd.DataFrame(records)

def report(x):
    rows=[]
    for (sma,side,oos),a in x.groupby(['sma','side','oos']):
        cross=a[a.kind=='cross']
        ret=a[a.kind=='retest_turn']
        for label,b in [('all_cross',cross),('fade',cross[cross.fade]),('two_lobes',cross[cross.lobe_ratio.notna() & cross.fade]),('weaker_lobe',cross[(cross.lobe_ratio<1)&cross.fade]),('two_peaks',cross[cross.peak_ratio.notna()&cross.fade]),('weaker_peak',cross[(cross.peak_ratio<1)&cross.fade]),('retest_turn',ret)]:
            if len(b)<20:continue
            row=dict(sma=sma,side=side,oos=oos,group=label,n=len(b),stop_med=b.stop_pct.median())
            for k in (3,6,12,24,48):
                row[f'mfe{k}_med']=b[f'mfe{k}'].median();row[f'mae{k}_med']=b[f'mae{k}'].median();row[f'ret{k}_mean']=b[f'ret{k}'].mean()
            for col in [c for c in b if c.startswith(('g_','n_'))]:
                row[col]=b[col].mean()
            rows.append(row)
    return pd.DataFrame(rows)

def ema_report(x):
    rows=[]
    for (sma,side,oos,kind),a in x.groupby(['sma','side','oos','kind']):
        groups={'all':a,'above_all_directional':a[a.ema_count==3],'against_all':a[a.ema_count==0],'mixed':a[a.ema_count.between(1,2)],'ordered':a[a.ema_stack],'ordered_and_slope':a[a.ema_stack & a.ema_all_slope]}
        for p in (50,100,200):
            groups[f'cross_ema{p}']=a[a[f'ema{p}_cross']]
            groups[f'nw_near_ema{p}']=a[a[f'ema{p}_nw_dist']<=.25]
        for name,b in groups.items():
            if len(b)<20:continue
            row=dict(sma=sma,side=side,oos=oos,kind=kind,group=name,n=len(b))
            for col in ['ret12','ret24','ret48','mfe24','mae24','g_0_0','n_0_0','g_1_0.01','n_1_0.01']:
                if col in b:row[col]=b[col].mean()
            rows.append(row)
    return pd.DataFrame(rows)
if __name__=='__main__':
    sym=sys.argv[1];d=load(sym);x=study(d,sym);r=report(x)
    p=Path('nw_wave_results');p.mkdir(exist_ok=True)
    x.to_csv(p/(sym+'_events.csv.gz'),index=False,compression='gzip');r.to_csv(p/(sym+'_summary.csv'),index=False)
    er=ema_report(x);er.to_csv(p/(sym+'_ema_summary.csv'),index=False)
    print('EMA SUMMARY',sym,flush=True);print(er[er.oos].to_string(index=False),flush=True)
    print('SUMMARY',sym, len(d),len(x),flush=True)
    print(r[r.oos].to_string(index=False),flush=True)
