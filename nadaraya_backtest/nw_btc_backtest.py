import argparse,time,io,gzip,concurrent.futures
import numpy as np
import pandas as pd
import requests

DAY=86400000

def download(start,end,exchange):
    if exchange=='bybit':
        # Public Bybit historical trades archive, aggregated to 1m.
        days=pd.date_range(pd.Timestamp(start,unit='ms',tz='UTC').floor('D'),pd.Timestamp(end-1,unit='ms',tz='UTC').floor('D'),freq='D')
        def day(d):
            url=f'https://public.bybit.com/trading/BTCUSDT/BTCUSDT{d:%Y-%m-%d}.csv.gz'
            r=requests.get(url,timeout=180);r.raise_for_status()
            x=pd.read_csv(io.BytesIO(r.content),compression='gzip',usecols=['timestamp','price','size'])
            x['timestamp']=pd.to_datetime(x.timestamp,unit='s',utc=True);x=x.sort_values('timestamp',kind='stable').set_index('timestamp')
            b=x.price.resample('min').ohlc();b['volume']=x['size'].resample('min').sum();b=b.dropna().reset_index();return b
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            return pd.concat(pool.map(day,days),ignore_index=True)

    rows=[]; cur=start
    while cur<end:
        if exchange=='bybit':
            url='https://api.bybit.com/v5/market/kline'
            p=dict(category='linear',symbol='BTCUSDT',interval='1',start=cur,end=min(end-1,cur+999*60000),limit=1000)
        else:
            url='https://fapi.binance.com/fapi/v1/klines'
            p=dict(symbol='BTCUSDT',interval='1m',startTime=cur,endTime=end-1,limit=1000)
        for attempt in range(5):
            try:
                r=requests.get(url,params=p,timeout=30);r.raise_for_status();j=r.json()
                a=j['result']['list'] if exchange=='bybit' else j
                if not a: raise ValueError('Empty response')
                a=sorted(a,key=lambda x:int(x[0]));break
            except Exception:
                if attempt==4: raise
                time.sleep(2**attempt)
        rows.extend(x[:6] for x in a);cur=int(a[-1][0])+60000
        time.sleep(.12)
    return pd.DataFrame(rows,columns=['timestamp','open','high','low','close','volume'])

def prepare(df):
    t=df.timestamp
    if pd.api.types.is_numeric_dtype(t) or t.astype(str).str.fullmatch(r'\d+').all():
        t=pd.to_numeric(t); idx=pd.to_datetime(t,unit='ms' if t.max()>1e11 else 's',utc=True)
    else: idx=pd.to_datetime(t,utc=True)
    df=df.assign(timestamp=idx).set_index('timestamp').sort_index();df=df[~df.index.duplicated()]
    return df[['open','high','low','close','volume']].astype(float)

def bars(df,n,length,bw,sma):
    r=df.resample(f'{n}min',label='right',closed='left')
    b=r.agg(dict(open='first',high='max',low='min',close='last',volume='sum'))
    b=b[r.close.count()==n].copy()
    w=np.exp(-.5*(np.arange(length)/bw)**2);w/=w.sum()
    b['nw']=b.close.rolling(sma).mean().rolling(length).apply(lambda x: x@w[::-1],raw=True)
    return b

def run(df,signals,start,end,mode):
    trades=[]; pos=None
    def close(t,p,reason):
        nonlocal pos
        e=pos['entry'];d=pos['side'];ret=d*(p/e-1)*100
        trades.append(dict(entry_time=pos['time'],exit_time=t,side='LONG' if d==1 else 'SHORT',entry=e,exit=p,pnl_pct=ret,reason=reason,mfe_pct=pos['mfe']))
        pos=None
    for t,o,h,l,c in df.loc[(df.index>=start)&(df.index<end),['open','high','low','close']].itertuples():
        s=signals.get(t)
        if pos is not None and mode==2 and s is not None and s[1]==-pos['side']:
            close(t,o,'reverse_3m')
        if pos is None and s is not None and s[0]:
            pos=dict(time=t,entry=o,side=s[0],sl=-.5,mfe=0.)
        if pos is None: continue
        e=pos['entry'];d=pos['side'];stop=e*(1+d*pos['sl']/100);target=e*(1+d*.01)
        adverse=l if d==1 else h; favorable=h if d==1 else l
        if d*(adverse-stop)<=0:
            p=min(o,stop) if d==1 else max(o,stop)
            close(t,p,'SL' if pos['sl']<0 else ('BE' if pos['sl']==0 else 'trailing'));continue
        if mode==1 and d*(favorable-target)>=0:
            close(t,target,'TP');continue
        pos['mfe']=max(pos['mfe'],d*(favorable/e-1)*100)
        m=pos['mfe']
        if mode==1:
            if m>=.15:pos['sl']=max(pos['sl'],0)
        else:
            for trigger,lock in [(.2,0),(.7,.2),(1.5,.5)]:
                if m>=trigger:pos['sl']=max(pos['sl'],lock)
            if m>=2:pos['sl']=max(pos['sl'],m-1)
    if pos is not None:
        last=df[df.index<end].iloc[-1];close(last.name+pd.Timedelta(minutes=1),last.close,'end_of_test')
    return pd.DataFrame(trades,columns=['entry_time','exit_time','side','entry','exit','pnl_pct','reason','mfe_pct'])

def stats(t):
    r=t.pnl_pct;eq=(1+r/100).cumprod();curve=pd.concat([pd.Series([1.]),eq],ignore_index=True)
    return dict(trades=len(r),wins=int((r>1e-8).sum()),losses=int((r< -1e-8).sum()),breakeven=int((r.abs()<=1e-8).sum()),winrate_pct=round(100*(r>1e-8).mean(),3),sum_pct=round(r.sum(),3),compound_pct=round(100*(curve.iloc[-1]-1),3),max_drawdown_pct=round(100*(1-curve/curve.cummax()).max(),3),profit_factor=round(r[r>0].sum()/-r[r<0].sum(),3) if (r<0).any() else None,avg_pct=round(r.mean(),4),exits=t.reason.value_counts().to_dict())

def main():
    p=argparse.ArgumentParser();p.add_argument('--csv');p.add_argument('--exchange',choices=['bybit','binance'],default='bybit');p.add_argument('--end',default=None);p.add_argument('--length',type=int,default=88);p.add_argument('--bw',type=float,default=8);p.add_argument('--sma',type=int,default=18);a=p.parse_args()
    end=pd.Timestamp(a.end,tz='UTC') if a.end else pd.Timestamp.now(tz='UTC').floor('15min');start=end-pd.Timedelta(days=90);warm=start-pd.Timedelta(minutes=15*(a.length+a.sma+10));warm=warm.floor('15min')
    df=prepare(pd.read_csv(a.csv) if a.csv else download(int(warm.timestamp()*1000),int(end.timestamp()*1000),a.exchange));df=df.loc[(df.index>=warm)&(df.index<end)]
    expected=pd.date_range(warm,end-pd.Timedelta(minutes=1),freq='min');missing=expected.difference(df.index)
    if len(missing):raise ValueError(f'Missing {len(missing)} one-minute bars; first: {missing[:5]}')
    b3=bars(df,3,a.length,a.bw,a.sma);b15=bars(df,15,a.length,a.bw,a.sma);b3['nw15']=b15.nw.reindex(b3.index,method='ffill')
    def cross(x):return np.where((x>0)&(x.shift()<=0),1,np.where((x<0)&(x.shift()>=0),-1,0))
    sig=dict(zip(b3.index,zip(cross(b3.close-b3.nw15),cross(b3.close-b3.nw))))
    print('Period UTC:',start,end,'1m bars:',len(df))
    for mode in [1,2]:
        t=run(df,sig,start,end,mode);t.to_csv(f'nw_test_{mode}_trades.csv',index=False);print('TEST',mode,stats(t));print(t.groupby('side').pnl_pct.agg(['count','sum','mean']))
if __name__=='__main__':main()
