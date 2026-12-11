from nw_btc_backtest import download,prepare,bars
import numpy as np
import pandas as pd
from itertools import product
from numba import njit
import json

@njit
def sim(O,H,L,C,entry,rev,mode,be,timeout,impulse,trail_scale,side_filter):
    n=len(O); returns=np.empty(n); sides=np.empty(n,np.int8); reasons=np.empty(n,np.int8); times=np.empty(n,np.int64)
    k=0;d=0;e=0.;sl=-.5;mfe=0.;opened=0
    for i in range(n):
        o=O[i];h=H[i];l=L[i]
        reason=-1;p=0.
        if d!=0:
            if timeout>0 and i-opened>=timeout*3 and mfe<impulse:
                reason=4;p=o
            elif mode==2 and rev[i]==-d:
                reason=3;p=o
            if reason>=0:
                returns[k]=100*d*(p/e-1);sides[k]=d;reasons[k]=reason;times[k]=i;k+=1;d=0
        if d==0 and entry[i]!=0 and (side_filter==0 or entry[i]==side_filter):
            d=entry[i];e=o;sl=-.5;mfe=0.;opened=i
        if d==0:continue
        stop=e*(1+d*sl/100);target=e*(1+d*.01)
        adverse=l if d==1 else h;fav=h if d==1 else l
        reason=-1
        if d*(adverse-stop)<=0:
            p=min(o,stop) if d==1 else max(o,stop)
            reason=0 if sl<0 else (1 if sl==0 else 5)
        elif mode==1 and d*(fav-target)>=0:
            p=target;reason=2
        if reason>=0:
            returns[k]=100*d*(p/e-1);sides[k]=d;reasons[k]=reason;times[k]=i;k+=1;d=0;continue
        mfe=max(mfe,100*d*(fav/e-1))
        if mfe>=be:sl=max(sl,0.)
        if mode==2:
            if mfe>=.7*trail_scale:sl=max(sl,.2)
            if mfe>=1.5*trail_scale:sl=max(sl,.5)
            if mfe>=2*trail_scale:sl=max(sl,mfe-1*trail_scale)
    if d!=0:
        returns[k]=100*d*(C[-1]/e-1);sides[k]=d;reasons[k]=6;times[k]=n-1;k+=1
    return returns[:k],sides[:k],reasons[:k],times[:k]

def metrics(r,why):
    wins=r>1e-8;loss=r< -1e-8;zero=~(wins|loss)
    eq=np.r_[1.,np.cumprod(1+r/100)]
    streaks=[]
    for ignore in [False,True]:
        count=0;amount=0.;mc=0;ma=0.
        for v in r:
            if v< -1e-8:count+=1;amount-=v;mc=max(mc,count);ma=max(ma,amount)
            elif not(ignore and abs(v)<=1e-8):count=0;amount=0.
        streaks.extend([mc,ma])
    return dict(trades=len(r),wins=int(wins.sum()),losses=int(loss.sum()),be_count=int(zero.sum()),wr=100*wins.mean() if len(r) else 0,wr_ex_be=100*wins.sum()/max(1,wins.sum()+loss.sum()),pnl=r.sum(),compound=100*(eq[-1]-1),dd=100*np.max(1-eq/np.maximum.accumulate(eq)),pf=r[wins].sum()/-r[loss].sum() if loss.any() else np.nan,avg=r.mean() if len(r) else 0,full_stops=int((why==0).sum()),timeout_exits=int((why==4).sum()),timeout_pnl=r[why==4].sum(),max_losses=streaks[0],max_loss_pct=streaks[1],max_losses_skip_be=streaks[2],max_loss_skip_be_pct=streaks[3])

def main():
    end=pd.Timestamp('2026-12-10',tz='UTC');start=end-pd.Timedelta(days=90);warm=start-pd.Timedelta(minutes=690)
    df=prepare(download(int(warm.timestamp()*1000),int(end.timestamp()*1000),'binance')).loc[lambda d:(d.index>=warm)&(d.index<end)]
    assert df.index.equals(pd.date_range(warm,end-pd.Timedelta(minutes=1),freq='min')), 'Missing minute data'
    b3=bars(df,3,18,8,18);b15=bars(df,15,18,8,18)
    def cross(x):return pd.Series(np.where((x>0)&(x.shift()<=0),1,np.where((x<0)&(x.shift()>=0),-1,0)),index=x.index)
    d=df.loc[df.index>=start]
    entry=cross(b3.close-b15.nw.reindex(b3.index,method='ffill')).reindex(d.index,fill_value=0).to_numpy(np.int8)
    rev=cross(b3.close-b3.nw).reindex(d.index,fill_value=0).to_numpy(np.int8)
    O,H,L,C=[d[x].to_numpy(float) for x in ['open','high','low','close']]
    rows=[]
    be_values=[.05,.10,.15,.20,.25,.30,.40,.50]
    deadlines=[2,3,4,5,6,8,10,15,20]
    thresholds=[.025,.05,.075,.10,.15,.20,.25]
    exits=[(0,0.)]+list(product(deadlines,thresholds))
    for mode in [1,2]:
        for be,(timeout,impulse),scale in product(be_values,exits,[1.] if mode==1 else [.75,1.,1.25]):
            # Keep the first profitable stop trigger at or above the BE threshold.
            if mode==2 and be>.7*scale:continue
            for side_filter in [0,1,-1]:
                r,s,w,t=sim(O,H,L,C,entry,rev,mode,be,timeout,impulse,scale,side_filter)
                for side in ([0,1,-1] if side_filter==0 else [side_filter]):
                    mask=np.ones(len(r),bool) if side==0 else s==side
                    rr,ww,tt=r[mask],w[mask],t[mask]
                    a=metrics(rr,ww)
                    # Chronological split by exit time, diagnostic only.
                    a.update(first60_pnl=rr[tt<60*1440].sum(),last30_pnl=rr[tt>=60*1440].sum())
                    rows.append(dict(mode=mode,be_trigger=be,timeout_bars=timeout,impulse=impulse,trail_scale=scale,book='combined' if side_filter==0 else 'standalone',side={0:'ALL',1:'LONG',-1:'SHORT'}[side],**a))
        print('MODE DONE',mode,len(rows),flush=True)
    out=pd.DataFrame(rows);out.to_csv('nw_test_grid.csv',index=False)
    keys=['mode','be_trigger','timeout_bars','impulse','trail_scale','book','side','trades','pnl','dd','pf','avg','wr','be_count','max_loss_pct','max_loss_skip_be_pct','first60_pnl','last30_pnl']
    for (mode,book,side),g in out.groupby(['mode','book','side']):
        print('TOP',mode,book,side,flush=True)
        print(g.nlargest(5,'pnl')[keys].to_string(index=False),flush=True)
        print('TOP_STABLE',mode,book,side,flush=True)
        stable=g[(g.first60_pnl>0)&(g.last30_pnl>0)&(g.trades>=30)].copy()
        stable['score']=stable.pnl/stable.dd.clip(lower=.01)
        print(stable.nlargest(3,'score')[keys].to_string(index=False),flush=True)
    base=out[(out.book=='combined')&(out.side=='ALL')&(out.trail_scale==1)&((out.mode==1)&(out.be_trigger==.15)|(out.mode==2)&(out.be_trigger==.2))]
    print('BASELINES',base[(base.timeout_bars==0)|((base.timeout_bars==4)&(base.impulse==base.be_trigger))][keys].to_string(index=False),flush=True)
    print('ROWS',len(out),flush=True)

if __name__=='__main__':main()
