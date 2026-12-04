from nw_delta_5m import load
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.metrics import roc_auc_score, brier_score_loss
from pathlib import Path
import sys

def events(d):
    C,O,H,L,V,T=[d[k].to_numpy() for k in ['c','o','h','l','v','t']]
    ch=d.c.diff()
    def rma(x):
        y=x.copy();y.iloc[:27]=np.nan;y.iloc[27]=x.iloc[1:28].mean()
        return y.ewm(alpha=1/27,adjust=False).mean()
    u,v=rma(ch.clip(lower=0)),rma(-ch.clip(upper=0))
    r=100*u/(u+v);D=(r-r.ewm(span=7,adjust=False).mean()).to_numpy()
    A=pd.concat([d.h-d.l,(d.h-d.c.shift()).abs(),(d.l-d.c.shift()).abs()],axis=1).max(axis=1).ewm(alpha=1/14,adjust=False).mean().to_numpy()
    E={p:d.c.ewm(span=p,adjust=False).mean().to_numpy() for p in (50,100,200)}
    vol=d.v.rolling(48).median().to_numpy()
    rows=[]
    for sma,n,h in [(18,18,8),(6,30,10)]:
        w=np.exp(-.5*(np.arange(n)/h)**2);w/=w.sum()
        N=d.c.rolling(sma).mean().rolling(n).apply(lambda x:x@w[::-1],raw=True).to_numpy()
        for s in (1,-1):
            q=s*D;z=s*(C-N)
            def feat(i):
                a=i-48
                # Last two confirmed opposite-sign troughs, and recovery between them.
                ps=[j for j in range(a+1,i) if q[j]<-.3 and q[j]<=q[j-1] and q[j]<q[j+1]]
                x=dict(delta=q[i],delta_change=q[i]-q[i-1],delta_change3=q[i]-q[i-3],nw_slope=s*(N[i]-N[i-5])/A[i],nw_gap=z[i]/A[i],atr_pct=A[i]/C[i],volume_rel=V[i]/max(vol[i],1e-9),body=s*(C[i]-O[i])/A[i],range=(H[i]-L[i])/A[i],prior_return=s*(C[i]-C[i-12])/A[i],peak_count=len(ps),wave_ratio=np.nan,wave_gap=np.nan,wave_recovery=np.nan,price_divergence=np.nan)
                if len(ps)>=2:
                    b,e=ps[-2:]
                    x.update(wave_ratio=(-q[e])/max(-q[b],.3),wave_gap=e-b,wave_recovery=(max(q[b:e+1])-max(q[b],q[e]))/max(min(-q[b],-q[e]),.3),price_divergence=s*(C[e]-C[b])/A[i])
                for p,m in E.items():
                    x[f'ema{p}_gap']=s*(C[i]-m[i])/A[i];x[f'ema{p}_slope']=s*(m[i]-m[i-5])/A[i]
                x['ema_stack']=int(s*(E[50][i]-E[100][i])>0 and s*(E[100][i]-E[200][i])>0)
                return x
            def add(i,phase,extra):
                # Predict extension by 1.5 ATR before adverse 1 ATR, over 24 bars.
                e=O[i+1];a=A[i];target=e+s*1.5*a;stop=e-s*a
                outcome=0;reason='timeout'
                for j in range(i+1,i+25):
                    good=H[j]>=target if s==1 else L[j]<=target
                    bad=L[j]<=stop if s==1 else H[j]>=stop
                    if bad:reason='adverse';break
                    if good:outcome=1;reason='extension';break
                rows.append(dict(t=int(T[i]),sma=sma,side=s,phase=phase,y=outcome,reason=reason,**feat(i),**extra))
            for i in np.flatnonzero((z[1:]>0)&(z[:-1]<=0))+1:
                if i<600 or i+100>=len(C):continue
                add(i,'cross',{})
                # First expansion defined by price excursion, not an EMA hit.
                peak=0.;extreme=0.;imp=None
                for j in range(i+1,i+25):
                    if z[j]<=0:break
                    peak=max(peak,q[j]);extreme=max(extreme,s*(C[j]-C[i]))
                    if extreme>=A[i] and peak>=.3:imp=j;break
                if imp is None:continue
                add(imp,'impulse',dict(first_amp=peak,first_move=extreme/A[i],elapsed=imp-i))
                pull=None
                for j in range(imp+1,imp+25):
                    if z[j]<=0:break
                    peak=max(peak,q[j]);extreme=max(extreme,s*(C[j]-C[i]))
                    near=L[j]<=N[j-1]+.15*A[j-1] if s==1 else H[j]>=N[j-1]-.15*A[j-1]
                    if near and q[j]<=.65*peak:pull=j;break
                if pull is None:continue
                extra=dict(first_amp=peak,first_move=extreme/A[i],elapsed=pull-i,pull_depth=(extreme-s*(C[pull]-C[i]))/max(extreme,1e-9),fade_ratio=q[pull]/max(peak,.3))
                add(pull,'pullback',extra)
                for j in range(pull+1,pull+13):
                    if z[j]<=0:break
                    if q[j]>q[j-1] and q[j-1]<=q[j-2] and s*(C[j]-C[j-1])>0:
                        add(j,'second_turn',dict(extra,turn_delay=j-pull));break
    return pd.DataFrame(rows)

def fit(x,cut):
    output=[]
    for (sma,phase),b in x.groupby(['sma','phase']):
        tr=b[b.t<cut-24*300000];te=b[b.t>=cut]
        if len(tr)<200 or len(te)<50 or te.y.nunique()<2:continue
        features=[c for c in b if c not in ['t','sma','side','phase','y','reason'] and tr[c].notna().any()]
        for name,cols in [('no_ema',[c for c in features if not c.startswith('ema')]),('with_ema',features)]:
            fill=tr[cols].median();a=tr[cols].fillna(fill);z=te[cols].fillna(fill)
            m=DecisionTreeClassifier(max_depth=3,min_samples_leaf=max(50,int(len(tr)*.03)),random_state=42).fit(a,tr.y)
            p=m.predict_proba(z)[:,1]
            print('MODEL',sma,phase,name,len(tr),len(te),'base',round(te.y.mean(),4),'auc',round(roc_auc_score(te.y,p),4),'brier',round(brier_score_loss(te.y,p),4),flush=True)
            print(export_text(m,feature_names=cols),flush=True)
            for leaf in np.unique(m.apply(z)):
                mask=m.apply(z)==leaf
                output.append(dict(sma=sma,phase=phase,model=name,leaf=int(leaf),n=int(mask.sum()),rate=te.y.to_numpy()[mask].mean(),prediction=p[mask].mean(),baseline=te.y.mean()))
    return pd.DataFrame(output)
if __name__=='__main__':
    sym=sys.argv[1];d=load(sym);x=events(d)
    cut=int(d.t.iloc[-1]-90*86400000)
    p=Path('nw_phase_results');p.mkdir(exist_ok=True)
    x.to_csv(p/(sym+'_events.csv.gz'),index=False,compression='gzip')
    fit(x,cut).to_csv(p/(sym+'_rules.csv'),index=False)
    print('PHASE COUNTS',sym,x.groupby(['sma','phase']).size().to_string(),flush=True)
