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

TFS=[1,3,5,15,30,60,240]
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
    ids=np.arange(30*DAY,len(df)-480,15)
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

class Seq(nn.Module):
    def __init__(self,nf):
        super().__init__()
        self.enc=nn.ModuleList([nn.Sequential(nn.Conv1d(nf,16,5,padding=2),nn.GELU(),nn.Conv1d(16,16,5,padding=4,dilation=2),nn.GELU(),nn.Conv1d(16,16,3,padding=4,dilation=4),nn.GELU()) for _ in TFS])
        self.attn=nn.MultiheadAttention(16,2,batch_first=True)
        self.head=nn.Sequential(nn.Linear(7*16,48),nn.GELU(),nn.Dropout(.1),nn.Linear(48,6*12))
    def forward(self,x):
        v=torch.stack([m(x[:,i].transpose(1,2))[:,:,-1] for i,m in enumerate(self.enc)],1)
        a,_=self.attn(v,v,v,need_weights=False)
        return self.head((a+v).flatten(1)).reshape(-1,6,12)

def loss(p,y):
    # probability of positive terminal return plus 8 barrier events, and 3 continuous forecasts
    binary=torch.cat([(y[:,:,:1]>0).float(),y[:,:,3:]],2)
    return nn.functional.binary_cross_entropy_with_logits(p[:,:,3:],binary)+.2*nn.functional.smooth_l1_loss(p[:,:,:3],y[:,:,:3])

def main():
    torch.set_num_threads(2);torch.manual_seed(42)
    df=load();ids,F,pos,names=dataset(df)
    O,H,L,C=[df[c].to_numpy(float) for c in ['open','high','low','close']]
    Y=targets(O,H,L,C,ids);rows=[];preds=[];trades=[]
    groups={'A_OHLCV':6,'B_ownNW':8,'C_MTF':36,'D_Delta':39,'E_full':len(names)}
    # fixed 32 candles per TF for initial CPU feasibility; chronological splits with 8h purge
    offsets=np.arange(-31,1)
    for fold,cut in enumerate(range(390*DAY,len(df)-90*DAY+1,90*DAY)):
        tr=np.flatnonzero((ids>=cut-360*DAY)&(ids<cut-480))
        te=np.flatnonzero((ids>=cut)&(ids<cut+90*DAY-480))
        for name,nf in groups.items():
            torch.manual_seed(42)
            # 32 historical closed candles on each TF. Fit normalization on train only.
            def build(ix):
                return np.stack([F[j][np.maximum(0,pos[ix,j,None]+offsets),:nf] for j in range(len(TFS))],1)
            x=build(tr);v=build(te)
            mu=x.mean(axis=(0,2),keepdims=True);sd=x.std(axis=(0,2),keepdims=True)+1e-5
            x=np.clip((x-mu)/sd,-10,10);v=np.clip((v-mu)/sd,-10,10)
            model=Seq(nf);opt=torch.optim.AdamW(model.parameters(),lr=.001)
            dl=DataLoader(TensorDataset(torch.from_numpy(x),torch.from_numpy(Y[tr])),batch_size=256,shuffle=True,generator=torch.Generator().manual_seed(42))
            for ep in range(3):
                model.train();total=0.
                for a,b in dl:
                    opt.zero_grad();l=loss(model(a),b);l.backward();opt.step();total+=l.item()*len(a)
                print('TRAIN',fold,name,ep,total/len(tr),flush=True)
            model.eval()
            with torch.no_grad():
                p=torch.cat([model(a) for a in torch.from_numpy(v).split(512)]).numpy()
            prob=1/(1+np.exp(-np.clip(p[:,:,3:],-30,30)))
            yy=np.concatenate([(Y[te,:,:1]>0).astype(float),Y[te,:,3:]],2)
            for j,hor in enumerate(HORIZONS):
                for z,lab in enumerate(['up']+[f'long_{a}' for a in TARGETS]+[f'short_{a}' for a in TARGETS]):
                    a=yy[:,j,z];b=prob[:,j,z]
                    base=np.clip(np.mean(np.concatenate([(Y[tr,j,:1]>0).astype(float),Y[tr,j,3:]],1)[:,z]),1e-6,1-1e-6)
                    rows.append(dict(fold=fold,model=name,horizon=hor,target=lab,n=len(a),auc=roc_auc_score(a,b) if len(np.unique(a))>1 else np.nan,brier=brier_score_loss(a,b),base_brier=np.mean((a-base)**2),logloss=log_loss(a,b,labels=[0,1]),actual=a.mean(),predicted=b.mean()))
                for k,col in enumerate(['return','mfe','mae']):
                    rows.append(dict(fold=fold,model=name,horizon=hor,target=col,n=len(te),mae=np.mean(np.abs(p[:,j,k]-Y[te,j,k])),baseline_mae=np.mean(np.abs(np.median(Y[tr,j,k])-Y[te,j,k]))))
            # Explicit forecast-driven simulation: 1% target, .3% stop, 4h time limit.
            # No trade overlap; stop first when both barriers touched within minute.
            for threshold in [.35,.45,.55,.65]:
                last=-1
                for q,i in enumerate(ids[te]):
                    if i<=last:continue
                    a,b=prob[q,4,2],prob[q,4,6]
                    if max(a,b)<threshold:continue
                    d=1 if a>b else -1;e=O[i];r=100*d*(C[i+239]/e-1);end=i+239;reason='time'
                    for t in range(i,i+240):
                        adv=L[t] if d==1 else H[t];fav=H[t] if d==1 else L[t]
                        if d*(adv/e-1)<=-.003:
                            r=min(-.3,100*d*(O[t]/e-1));end=t;reason='stop';break
                        if d*(fav/e-1)>=.01:r=1.;end=t;reason='target';break
                    last=end;trades.append(dict(fold=fold,model=name,threshold=threshold,entry=str(df.index[i]),exit=str(df.index[end]),side=d,gross=r,reason=reason,prob=float(max(a,b))))
            for q,i in enumerate(ids[te]):
                for j,hor in enumerate(HORIZONS):
                    preds.append([fold,name,str(df.index[i]),hor,*p[q,j,:3],*prob[q,j],*Y[te[q],j]])
            pd.DataFrame(rows).to_csv('forecast_scores.csv',index=False)
            print('DONE',fold,name,flush=True)
    m=pd.DataFrame(rows);print('AUC_BRIER',m[m.target.isin(['up','long_1.0','short_1.0'])].groupby(['model','horizon','target'])[['auc','brier','base_brier']].mean().to_string(),flush=True)
    pd.DataFrame(preds,columns=['fold','model','time','horizon','pred_return','pred_mfe','pred_mae','p_up',*[f'p_long_{a}' for a in TARGETS],*[f'p_short_{a}' for a in TARGETS],'actual_return','actual_mfe','actual_mae',*[f'actual_long_{a}' for a in TARGETS],*[f'actual_short_{a}' for a in TARGETS]]).to_csv('forecast_predictions.csv.gz',index=False,compression='gzip')
    t=pd.DataFrame(trades);t.to_csv('forecast_trades.csv',index=False);out=[]
    if len(t):
      for (name,thr),g in t.groupby(['model','threshold']):
        for fee in [0.,.04,.08,.16]:
            r=g.gross.to_numpy()-fee;eq=np.r_[1.,np.cumprod(1+r/100)]
            out.append(dict(model=name,threshold=thr,fee=fee,trades=len(r),pnl=r.sum(),compound=100*(eq[-1]-1),dd=100*np.max(1-eq/np.maximum.accumulate(eq)),pf=r[r>0].sum()/max(1e-12,-r[r<0].sum()),win=(r>0).mean()))
    s=pd.DataFrame(out);s.to_csv('forecast_trade_summary.csv',index=False);print('TRADE_SUMMARY',s.to_string(index=False),flush=True)
if __name__=='__main__':main()
