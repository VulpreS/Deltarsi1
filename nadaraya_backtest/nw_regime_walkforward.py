from nw_btc_backtest import bars,prepare
from nw_grid import metrics
import pandas as pd
import numpy as np
import requests,io,zipfile,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from numba import njit

def load():
    cache=Path('monthly_cache');cache.mkdir(exist_ok=True)
    months=pd.date_range('2023-12-01','2026-11-01',freq='MS')
    def month(m):
        f=cache/f'BTCUSDT-1m-{m:%Y-%m}.zip'
        path='data/futures/um/monthly/klines/BTCUSDT/1m/'+f.name
        if not f.exists():
            for base in ['https://data.binance.vision/','https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/']:
                for k in range(3):
                    try:
                        r=requests.get(base+path,timeout=60);r.raise_for_status()
                        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                            if z.testzip() is not None:raise ValueError('bad zip')
                        f.write_bytes(r.content);break
                    except Exception as e:print(f.name,e,flush=True);time.sleep(k+1)
                if f.exists():break
        with zipfile.ZipFile(f) as z:
            with z.open(next(n for n in z.namelist() if n.endswith('.csv'))) as h:
                x=pd.read_csv(h,header=None,usecols=list(range(6)),names=['timestamp','open','high','low','close','volume'])
        x=x.apply(pd.to_numeric,errors='coerce').dropna()
        print('MONTH',m,len(x),flush=True)
        return x
    with ThreadPoolExecutor(max_workers=6) as pool:
        d=prepare(pd.concat(pool.map(month,months),ignore_index=True))
    assert d.index.equals(pd.date_range('2023-12-01','2026-11-30 23:59',freq='min',tz='UTC')), 'Missing bars'
    return d

def regime(df):
    # 1h and 4h NW slopes, price relative to EMA100 on 4h, DeltaRSI 4h.
    a=bars(df,60,18,8,18);b=bars(df,240,18,8,18)
    x=b.close;delta=x.diff()
    up=delta.clip(lower=0).ewm(alpha=1/27,adjust=False,min_periods=27).mean()
    down=(-delta.clip(upper=0)).ewm(alpha=1/27,adjust=False,min_periods=27).mean()
    rsi=100*up/(up+down);dr=rsi-rsi.ewm(span=7,adjust=False).mean()
    # normalized slope with deadband in units of ATR, no fitted thresholds
    def slope(z):
        atr=pd.concat([z.high-z.low,(z.high-z.close.shift()).abs(),(z.low-z.close.shift()).abs()],axis=1).max(axis=1).ewm(alpha=1/14,adjust=False).mean()
        return (z.nw-z.nw.shift(3))/atr
    s1=slope(a).reindex(df.index,method='ffill');s4=slope(b).reindex(df.index,method='ffill')
    ema=x.ewm(span=100,adjust=False,min_periods=100).mean()
    trend=((x-ema)/ema).reindex(df.index,method='ffill')
    momentum=dr.reindex(df.index,method='ffill')
    score=np.zeros(len(df),np.int8)
    for v,dead in [(s1,.10),(s4,.10),(trend,.002),(momentum,.5)]:
        score+=np.where(v>dead,1,np.where(v< -dead,-1,0)).astype(np.int8)
    valid=s1.notna()&s4.notna()&trend.notna()&momentum.notna()
    return np.where(valid,np.where(score>=3,4,np.where(score>=1,3,np.where(score<=-3,0,np.where(score<=-1,1,2)))),-1).astype(np.int8)

@njit
def sim(O,H,L,C,entry,rev,reg,params,lo,hi):
    n=hi-lo;ret=np.empty(n);side=np.empty(n,np.int8);phase=np.empty(n,np.int8);why=np.empty(n,np.int8);idx=np.empty(n,np.int64)
    k=0;d=0;e=0.;sl=-.5;mfe=0.;opened=0;g=0;mode=0;be=0.;timeout=0.;imp=0.;scale=1.
    for i in range(lo,hi):
        o=O[i];h=H[i];l=L[i];reason=-1;p=0.
        if d!=0:
            if timeout>0 and i-opened>=timeout*3 and mfe<imp:reason=4;p=o
            elif mode==2 and rev[i]==-d:reason=3;p=o
            if reason>=0:
                ret[k]=100*d*(p/e-1);side[k]=d;phase[k]=g;why[k]=reason;idx[k]=i;k+=1;d=0
        if d==0 and entry[i]!=0 and reg[i]>=0:
            g=int(reg[i]);j=0 if entry[i]==1 else 1
            mode=int(params[g,j,0])
            if mode>0:
                d=entry[i];e=o;sl=-.5;mfe=0.;opened=i
                be,timeout,imp,scale=params[g,j,1:]
        if d==0:continue
        stop=e*(1+d*sl/100);target=e*(1+d*.01)
        adverse=l if d==1 else h;fav=h if d==1 else l
        reason=-1
        if d*(adverse-stop)<=0:
            p=min(o,stop) if d==1 else max(o,stop)
            reason=0 if sl<0 else (1 if sl==0 else 5)
        elif mode==1 and d*(fav-target)>=0:p=target;reason=2
        if reason>=0:
            ret[k]=100*d*(p/e-1);side[k]=d;phase[k]=g;why[k]=reason;idx[k]=i;k+=1;d=0;continue
        mfe=max(mfe,100*d*(fav/e-1))
        if mfe>=be:sl=max(sl,0.)
        if mode==2:
            if mfe>=.7*scale:sl=max(sl,.2)
            if mfe>=1.5*scale:sl=max(sl,.5)
            if mfe>=2*scale:sl=max(sl,mfe-scale)
    if d!=0:
        ret[k]=100*d*(C[hi-1]/e-1);side[k]=d;phase[k]=g;why[k]=6;idx[k]=hi-1;k+=1
    return ret[:k],side[:k],phase[:k],why[:k],idx[:k]

def main():
    df=load();reg=regime(df)
    b3=bars(df,3,18,8,18);b15=bars(df,15,18,8,18)
    def cross(x):return pd.Series(np.where((x>0)&(x.shift()<=0),1,np.where((x<0)&(x.shift()>=0),-1,0)),index=x.index)
    entry=cross(b3.close-b15.nw.reindex(b3.index,method='ffill')).reindex(df.index,fill_value=0).to_numpy(np.int8)
    rev=cross(b3.close-b3.nw).reindex(df.index,fill_value=0).to_numpy(np.int8)
    args=tuple(df[x].to_numpy(float) for x in ['open','high','low','close'])+(entry,rev,reg)
    # compact predefined grid, not optimized on OOS
    candidates=[]
    for mode in [1,2]:
        for be,(t,imp),scale in product([.10,.20,.25,.30,.40],[(0,0.),(4,.025),(4,.10),(4,.20),(6,.075),(6,.25),(8,.075),(8,.15),(10,.025),(10,.20),(10,.25),(15,.15)],[1.] if mode==1 else [.75,1.,1.25]):
            candidates.append(np.array([mode,be,t,imp,scale],float))
    candidates.extend([np.array([1,.15,0,0,1]),np.array([2,.20,0,0,1])])
    candidates=np.array(candidates)
    day=1440;first=30*day;train=180*day;test=90*day
    base1=np.tile([1,.15,0,0,1],(5,2,1)).astype(float);base2=np.tile([2,.2,0,0,1],(5,2,1)).astype(float)
    summaries=[];chosen=[];trades=[];grid=[]
    for fold,cut in enumerate(range(first+train,len(df)-test+1,test)):
        lo=cut-train;hi=cut+test
        # each phase/side candidate trained independently; only positive expected net after optional cost criterion
        tables=np.zeros((5,2,len(candidates),4))
        for g in range(5):
            for j in range(2):
                p=np.zeros((5,2,5))
                for ci,c in enumerate(candidates):
                    p[g,j]=c
                    r,s,ph,w,idx=sim(*args,p,lo,cut)
                    m=metrics(r,w)
                    tables[g,j,ci]=[m['pnl'],m['dd'],m['trades'],m['avg']]
                    grid.append([fold,g,j,ci,*c,m['trades'],m['pnl'],m['dd'],m['avg']])
        for cost in [0.,.04,.08,.16]:
            p=np.zeros((5,2,5))
            for g in range(5):
                for j in range(2):
                    a=tables[g,j];net=a[:,0]-cost*a[:,2]
                    score=net/np.maximum(a[:,1],1.)
                    score[(a[:,2]<40)|(net<=0)]=-np.inf
                    ci=int(np.argmax(score))
                    if np.isfinite(score[ci]):p[g,j]=candidates[ci]
                    chosen.append([fold,cost,g,j,ci if np.isfinite(score[ci]) else -1,*p[g,j],a[ci,2],net[ci]])
            for name,par in [('adaptive',p),('base1',base1),('base2',base2)]:
                r,s,ph,w,idx=sim(*args,par,cut,hi)
                for g in [-1,0,1,2,3,4]:
                    for j in [0,1,-1]:
                        mask=((ph==g) if g>=0 else np.ones(len(r),bool))&((s==j) if j else np.ones(len(r),bool))
                        m=metrics(r[mask]-cost,w[mask])
                        summaries.append(dict(fold=fold,cost=cost,strategy=name,phase=g,side=j,**m))
                for v,ss,gg,ww,ii in zip(r,s,ph,w,idx):
                    trades.append([fold,cost,name,int(ss),int(gg),int(ww),str(df.index[ii]),v,v-cost])
        print('FOLD',fold,str(df.index[cut]),str(df.index[hi-1]),flush=True)
    pd.DataFrame(grid,columns=['fold','phase','side_index','candidate','mode','be','timeout','impulse','scale','trades','pnl','dd','avg']).to_csv('regime_training_grid.csv',index=False)
    pd.DataFrame(chosen,columns=['fold','cost','phase','side_index','candidate','mode','be','timeout','impulse','scale','train_trades','train_net']).to_csv('regime_selected.csv',index=False)
    pd.DataFrame(summaries).to_csv('regime_folds.csv',index=False)
    t=pd.DataFrame(trades,columns=['fold','cost','strategy','side','phase','reason','exit','gross','net']);t.to_csv('regime_trades.csv',index=False)
    rows=[]
    for (cost,name),z in t.groupby(['cost','strategy']):
        for g in [-1,0,1,2,3,4]:
            for s in [0,1,-1]:
                q=z.loc[((z.phase==g) if g>=0 else np.ones(len(z),bool))&((z.side==s) if s else np.ones(len(z),bool))].sort_values('exit')
                m=metrics(q.net.to_numpy(),q.reason.to_numpy())
                rows.append(dict(cost=cost,strategy=name,phase=g,side=s,**m))
    out=pd.DataFrame(rows);out.to_csv('regime_summary.csv',index=False)
    print('OOS_TOTAL',out[(out.phase==-1)&(out.side==0)][['cost','strategy','trades','pnl','dd','pf','avg','max_loss_skip_be_pct']].to_string(index=False),flush=True)
    print('OOS_PHASE_SIDE_GROSS',out[(out.cost==0)&(out.phase>=0)&(out.side!=0)][['strategy','phase','side','trades','pnl','dd','pf','avg']].to_string(index=False),flush=True)
    print('PHASE_MINUTES',np.bincount(reg[reg>=0],minlength=5),flush=True)

if __name__=='__main__':main()
