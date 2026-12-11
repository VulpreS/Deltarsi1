"""Causal multi-timeframe neural forecasts, rolling OOS and feature ablations."""
import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.metrics import roc_auc_score, brier_score_loss, log_loss
from numba import njit
from nw_regime_walkforward import load
from nw_btc_backtest import bars
from nw_delta_mtf_exit import delta

TFS=[1,3,5,15,30,60,240,1440]
HORIZONS=[15,30,60,120,240,480]
TARGETS=[.5,1.,2.,3.]
DAY=1440
@njit
def targets(o,h,l,c,ids):
    y=np.zeros((len(ids),6,11),np.float32)
    for k,i in enumerate(ids):
        e=o[i];mx=0.;mn=0.
        for j,hor in enumerate((15,30,60,120,240,480)):
            r=100*(c[i+hor-1]/e-1)
            y[k,j,0]=r
            y[k,j,1]=100*(np.max(h[i:i+hor])/e-1)
            y[k,j,2]=100*(1-np.min(l[i:i+hor])/e)
            for a,tp in enumerate((.5,1.,2.,3.)):
                for t in range(i,i+hor):
                    if l[t]<=e*.997:break
                    if h[t]>=e*(1+tp/100):
                        y[k,j,3+a]=1;break
                for t in range(i,i+hor):
                    if h[t]>=e*1.003:break
                    if l[t]<=e*(1-tp/100):
                        y[k,j,7+a]=1;break
    return y

def dataset(df):
    B={tf:bars(df,tf,18,8,18) for tf in TFS}
    feats=[];positions=[]
    ids=np.arange(120*DAY,len(df)-480,15)
    idx=df.index[ids]
    for tf,b in B.items():
        c=b.close;prev=c.shift();rg=b.high-b.low
        atr=pd.concat([rg,(b.high-prev).abs(),(b.low-prev).abs()],axis=1).max(axis=1).ewm(alpha=1/14,adjust=False).mean()
        f=pd.DataFrame(index=b.index)
        # All price distances in percent or ATR units; no absolute price level.
        f['ret']=100*(c/prev-1);f['body']=100*(c-b.open)/prev
        f['upper']=100*(b.high-np.maximum(c,b.open))/prev
        f['lower']=100*(np.minimum(c,b.open)-b.low)/prev
        f['range']=100*rg/prev;f['vol']=np.log((b.volume+1)/(b.volume.rolling(20).mean()+1))
        own=b.nw
        f['own_dist']=100*(c/own-1);f['own_slope']=100*(own/own.shift()-1)
        for other in TFS:
            a=B[other].nw.reindex(b.index,method='ffill')
            f[f'dist_{other}']=100*(c/a-1)
            f[f'gap_{other}']=100*(own/a-1)
            f[f'high_{other}']=100*(b.high/a-1)
            f[f'low_{other}']=100*(b.low/a-1)
        # Seven line values relative to close encode all 21 pairwise differences.
        z=delta(c);f['delta']=z/10;f['delta_diff']=z.diff()/10
        f['delta_diff3']=z.diff(3)/10
        f['atr']=100*atr/c
        for s in [50,100,200]:f[f'ema{s}']=100*(c/c.ewm(span=s,adjust=False).mean()-1)
        f['hh']=100*(c/b.high.shift().rolling(20).max()-1)
        f['ll']=100*(c/b.low.shift().rolling(20).min()-1)
        f['compression']=100*(b.high.rolling(10).max()-b.low.rolling(10).min())/c
        a=f.replace([np.inf,-np.inf],np.nan).fillna(0).to_numpy(np.float32)
        feats.append(a);positions.append(b.index.searchsorted(idx,side='right')-1)
    return ids,feats,np.stack(positions,1),list(f.columns)


import copy
import os
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import mean_absolute_error

class Seq(nn.Module):
    def __init__(self,nf,task):
        super().__init__()
        self.enc=nn.ModuleList([nn.Sequential(nn.Conv1d(nf,12,5,padding=2),nn.GELU(),nn.Conv1d(12,12,5,padding=4,dilation=2),nn.GELU(),nn.Conv1d(12,12,3,padding=8,dilation=8),nn.GELU(),nn.AdaptiveAvgPool1d(4)) for _ in TFS])
        self.proj=nn.Linear(48,24)
        self.attn=nn.MultiheadAttention(24,4,batch_first=True)
        self.shared=nn.Sequential(nn.Linear(len(TFS)*24,64),nn.GELU(),nn.Dropout(.15))
        self.dir=nn.Linear(64,6)
        self.vol=nn.Linear(64,6*3)
        self.path=nn.Linear(64,6*8)
        self.task=task
    def forward(self,x):
        v=self.proj(torch.stack([m(x[:,i].transpose(1,2)).flatten(1) for i,m in enumerate(self.enc)],1))
        a,_=self.attn(v,v,v,need_weights=False);z=self.shared((v+a).flatten(1))
        return self.dir(z),self.vol(z).reshape(-1,6,3),self.path(z).reshape(-1,6,8)

def losses(p,y,task):
    d,v,b=p
    direction=nn.functional.binary_cross_entropy_with_logits(d,(y[:,:,0]>0).float())
    vol=nn.functional.smooth_l1_loss(v[:,:,:2],y[:,:,1:3])+nn.functional.binary_cross_entropy_with_logits(v[:,:,2],(y[:,:,1:3].amax(2)>=1).float())
    path=nn.functional.binary_cross_entropy_with_logits(b,y[:,:,3:])
    return {'joint':direction+vol+path,'direction':direction,'volatility':vol,'path':path}[task]

def sigmoid(x):return 1/(1+np.exp(-np.clip(x,-30,30)))
def pred(model,x):
    model.eval();p=[]
    with torch.no_grad():
        for a in torch.from_numpy(x).split(512):
            d,v,b=model(a);p.append(torch.cat([d[:,:,None],v,b],2).numpy())
    return np.concatenate(p)
def binary(y):
    return np.concatenate([(y[:,:,:1]>0).astype(float),(y[:,:,1:3].max(2,keepdims=True)>=1).astype(float),y[:,:,3:]],2)
def probabilities(p):
    return sigmoid(p[:,:,[0,3,4,5,6,7,8,9,10,11]])

@njit
def outcomes(O,H,L,C,ids):
    R=np.zeros((len(ids),2));T=np.zeros((len(ids),2),np.int64);W=np.zeros((len(ids),2),np.int8)
    for k,i in enumerate(ids):
      for j,d in enumerate((1,-1)):
        e=O[i];r=100*d*(C[i+239]/e-1);end=i+239;w=0
        for t in range(i,i+240):
            adv=L[t] if d==1 else H[t];fav=H[t] if d==1 else L[t]
            if d*(adv/e-1)<=-.003:r=min(-.3,100*d*(O[t]/e-1));end=t;w=1;break
            if d*(fav/e-1)>=.01:r=1.;end=t;w=2;break
        R[k,j]=r;T[k,j]=end;W[k,j]=w
    return R,T,W

@njit
def simulate(ids,R,T,probs,cross,threshold,mode):
    take=np.empty(len(ids),np.int64);side=np.empty(len(ids),np.int64);last=-1;k=0
    for a,i in enumerate(ids):
        if i<=last:continue
        j=0 if probs[a,0]>=probs[a,1] else 1
        if mode==1:
            if cross[a]==0:continue
            j=0 if cross[a]==1 else 1
        if probs[a,j]<threshold:continue
        take[k]=a;side[k]=j;k+=1;last=T[a,j]
    return take[:k],side[:k]

def main():
    torch.set_num_threads(2);torch.manual_seed(42)
    df=load();ids,F,pos,names=dataset(df)
    O,H,L,C=[df[c].to_numpy(float) for c in ['open','high','low','close']]
    Y=targets(O,H,L,C,ids);B=binary(Y);R,T,W=outcomes(O,H,L,C,ids)
    b3=bars(df,3,18,8,18);b15=bars(df,15,18,8,18)
    dif=b3.close-b15.nw.reindex(b3.index,method='ffill')
    s=pd.Series(np.where((dif>0)&(dif.shift()<=0),1,np.where((dif<0)&(dif.shift()>=0),-1,0)),index=b3.index)
    # last nonzero crossing since previous 15m observation; execute only at observation.
    cross=s.replace(0,np.nan).resample('15min',closed='right',label='right').last().reindex(df.index[ids]).fillna(0).to_numpy(np.int8)
    # exact 3m crossing at 15m observation, separately reported.
    exact=s.reindex(df.index[ids]).fillna(0).to_numpy(np.int8)
    atr=F[3][pos[:,3],names.index('atr')]
    rows=[];trades=[];thresholds=[];epochs=[]
    groups={'A_OHLCV':6,'B_ownNW':8,'C_MTF':40,'D_Delta':43,'E_full':len(names)}
    # 64 candles; 20 epochs maximum, early stop after three epochs without validation improvement.
    # Five joint ablations plus three independently trained E heads.
    specs=[(k,v,'joint') for k,v in groups.items()]+[('E_'+t,len(names),t) for t in ['direction','volatility','path']]
    offsets=np.arange(-63,1)
    labels=['up','impulse_1']+[f'long_{a}' for a in TARGETS]+[f'short_{a}' for a in TARGETS]
    for fold,cut in enumerate(range(480*DAY,len(df)-90*DAY+1,90*DAY)):
        if os.getenv('FOLD') is not None and fold!=int(os.environ['FOLD']):continue
        tr=np.flatnonzero((ids>=cut-360*DAY)&(ids<cut-60*DAY-480))
        va=np.flatnonzero((ids>=cut-60*DAY)&(ids<cut-480))
        te=np.flatnonzero((ids>=cut)&(ids<cut+90*DAY-480))
        P={};V={};raw={}
        for name,nf,task in specs:
            torch.manual_seed(42)
            def build(ix):
                out=np.empty((len(ix),len(TFS),len(offsets),nf),np.float32)
                for j in range(len(TFS)):out[:,j]=F[j][np.maximum(0,pos[ix,j,None]+offsets),:nf]
                return out
            x=build(tr);v=build(va);u=build(te)
            # use float64 reduction to avoid accumulation error; fit on training only
            mu=np.zeros((1,len(TFS),1,nf),np.float32);sd=np.ones_like(mu)
            for j in range(len(TFS)):
                # exact moments on training, bounded temporary memory
                a=x[:,j];m=a.mean(axis=(0,1),dtype=np.float64)
                sq=np.zeros(nf,np.float64)
                for chunk in np.array_split(a,32):sq+=np.square(chunk.astype(np.float64)-m).sum(axis=(0,1))
                mu[0,j,0]=m;sd[0,j,0]=np.sqrt(sq/(a.shape[0]*a.shape[1]))+1e-5
            for a in [x,v,u]:
                a-=mu;a/=sd;np.clip(a,-10,10,out=a)
            model=Seq(nf,task);opt=torch.optim.AdamW(model.parameters(),lr=.001)
            dl=DataLoader(TensorDataset(torch.from_numpy(x),torch.from_numpy(Y[tr])),batch_size=256,shuffle=True,generator=torch.Generator().manual_seed(42))
            best=float('inf');stale=0;state=None
            for ep in range(20):
                model.train()
                for a,b in dl:
                    opt.zero_grad();l=losses(model(a),b,task);l.backward();opt.step()
                model.eval();total=0.
                with torch.no_grad():
                    for a,b in zip(torch.from_numpy(v).split(512),torch.from_numpy(Y[va]).split(512)):
                        total+=losses(model(a),b,task).item()*len(a)
                val=total/len(va);epochs.append(dict(fold=fold,model=name,epoch=ep,val_loss=val))
                print('TRAIN',fold,name,ep,val,flush=True)
                if val<best-1e-5:best=val;state=copy.deepcopy(model.state_dict());stale=0
                else:stale+=1
                if stale>=3:break
            model.load_state_dict(state);pv=pred(model,v);pt=pred(model,u)
            V[name]=probabilities(pv);P[name]=probabilities(pt);raw[name]=pt[:,:,1:3]
            del x,v,u,model,dl,opt
        # combine ONLY independently trained heads for final model
        V['E_separate']=np.concatenate([V['E_direction'][:,:,:1],V['E_volatility'][:,:,1:2],V['E_path'][:,:,2:]],2)
        P['E_separate']=np.concatenate([P['E_direction'][:,:,:1],P['E_volatility'][:,:,1:2],P['E_path'][:,:,2:]],2)
        raw['E_separate']=raw['E_volatility']
        for key in ['E_direction','E_volatility','E_path']:del P[key],V[key],raw[key]
        # ATR baseline uses only one input and training labels.
        av=np.log(np.maximum(atr,1e-5)).reshape(-1,1)
        pv=np.zeros((len(va),6,10));pt=np.zeros((len(te),6,10))
        for h in range(6):
          for z in range(10):
            y=B[tr,h,z]
            if len(np.unique(y))<2:pv[:,h,z]=pt[:,h,z]=y.mean()
            else:
                m=LogisticRegression().fit(av[tr],y);pv[:,h,z]=m.predict_proba(av[va])[:,1];pt[:,h,z]=m.predict_proba(av[te])[:,1]
        V['ATR']=pv;P['ATR']=pt
        for name,p in P.items():
            v=V[name]
            # validation-only Platt calibration; raw predictions remain separately scored
            calp=p.copy();calv=v.copy()
            for h in range(6):
              for z in range(10):
                y=B[va,h,z]
                if len(np.unique(y))<2:continue
                def logit(a):
                    a=np.clip(a,1e-6,1-1e-6);return np.log(a/(1-a)).reshape(-1,1)
                m=LogisticRegression(C=1).fit(logit(v[:,h,z]),y)
                calp[:,h,z]=m.predict_proba(logit(p[:,h,z]))[:,1];calv[:,h,z]=m.predict_proba(logit(v[:,h,z]))[:,1]
            for scope,mask in [('all',np.ones(len(te),bool)),('nw_recent',cross[te]!=0),('nw_exact',exact[te]!=0)]:
              for h,hor in enumerate(HORIZONS):
                for z,lab in enumerate(labels):
                    a=B[te,h,z][mask];b=p[mask,h,z];c=calp[mask,h,z];base=B[tr,h,z].mean()
                    if not len(a):continue
                    rows.append(dict(fold=fold,model=name,scope=scope,horizon=hor,target=lab,n=len(a),auc=roc_auc_score(a,b) if len(np.unique(a))>1 else np.nan,brier=np.mean((a-b)**2),cal_brier=np.mean((a-c)**2),base_brier=np.mean((a-base)**2),actual=a.mean(),predicted=b.mean()))
                if name in raw:
                    for z,lab in enumerate(['mfe','mae']):
                        a=Y[te,h,z+1][mask]
                        if len(a):rows.append(dict(fold=fold,model=name,scope=scope,horizon=hor,target=lab,n=len(a),mae=np.mean(np.abs(raw[name][mask,h,z]-a)),base_mae=np.mean(np.abs(np.median(Y[tr,h,z+1])-a))))
            # choose thresholds using RAW validation predictions (calibration is separate),
            # optimize net after 0.08% round trip, minimum 20 validation trades
            for scope,cr in [('all',np.zeros(len(ids),np.int8)),('nw_recent',cross),('nw_exact',exact)]:
              mode=int(scope!='all')
              for kind,pp,vv in [('raw',p,v),('calibrated',calp,calv)]:
                vv=vv[:,4][:,[3,7]];pp=pp[:,4][:,[3,7]]
                # validation and calibration share the validation segment; test remains untouched.
                options=[]
                for th in [.10,.15,.20,.225,.25,.275,.30,.35]:
                    a,j=simulate(ids[va],R[va],T[va],vv,cr[va],th,mode)
                    if len(a)>=20:options.append((float((R[va[a],j]-.08).sum()),th,len(a)))
                if not options:continue
                score,th,num=max(options)
                thresholds.append(dict(fold=fold,model=name,scope=scope,kind=kind,threshold=th,val_net=score,val_trades=num))
                # negative validation expectancy -> abstain (explicit result)
                if score<=0:continue
                a,j=simulate(ids[te],R[te],T[te],pp,cr[te],th,mode)
                for k,d in zip(te[a],j):
                    trades.append(dict(fold=fold,model=name,scope=scope,kind=kind,threshold=th,entry=str(df.index[ids[k]]),exit=str(df.index[T[k,d]]),side=1 if d==0 else -1,gross=R[k,d],reason=int(W[k,d])))
        pd.DataFrame(rows).to_csv('forecast_v2_scores.csv',index=False)
        pd.DataFrame(epochs).to_csv('forecast_v2_epochs.csv',index=False)
        pd.DataFrame(thresholds).to_csv('forecast_v2_thresholds.csv',index=False)
        pd.DataFrame(trades,columns=['fold','model','scope','kind','threshold','entry','exit','side','gross','reason']).to_csv('forecast_v2_trades.csv',index=False)
        print('FOLD_DONE',fold,flush=True)
    q=pd.DataFrame(rows)
    print('AUC_BRIER',q[(q.scope=='all') & q.target.isin(['up','impulse_1','long_1.0','short_1.0'])].groupby(['model','horizon','target'])[['auc','brier','cal_brier','base_brier']].mean().to_string(),flush=True)
    print('MAE',q[(q.scope=='all') & q.target.isin(['mfe','mae'])].groupby(['model','horizon','target'])[['mae','base_mae']].mean().to_string(),flush=True)
    t=pd.DataFrame(trades);out=[]
    if len(t):
      for keys,g in t.groupby(['model','scope','kind']):
        g=g.sort_values('entry')
        for fee in [0.,.04,.08,.16]:
            r=g.gross.to_numpy()-fee;eq=np.r_[1.,np.cumprod(1+r/100)]
            out.append(dict(model=keys[0],scope=keys[1],kind=keys[2],fee=fee,trades=len(r),pnl=r.sum(),compound=100*(eq[-1]-1),dd=100*np.max(1-eq/np.maximum.accumulate(eq)),pf=r[r>0].sum()/max(1e-12,-r[r<0].sum()),win=(r>0).mean(),long_pnl=r[g.side==1].sum(),short_pnl=r[g.side==-1].sum()))
    res=pd.DataFrame(out);res.to_csv('forecast_v2_summary.csv',index=False);print('TRADE_SUMMARY',res.to_string(index=False),flush=True)
if __name__=='__main__':main()
