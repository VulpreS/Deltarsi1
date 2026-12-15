import concurrent.futures as cf,subprocess,zipfile,os
def grab(k):
 s,m=k
 f=f'{s}USDT-1h-{m}.zip'
 p='data/'+f
 if os.path.exists(p) and zipfile.is_zipfile(p):return
 subprocess.run(['curl','-sL','--max-time','25','-o',p,f'https://data.binance.vision/data/futures/um/monthly/klines/{s}USDT/1h/'+f])
 if not zipfile.is_zipfile(p):print(f,flush=True)
with cf.ThreadPoolExecutor(12) as pool:list(pool.map(grab,[(s,f'{y}-{m:02}') for y in range(2022,2026) for m in range(1,13) for s in ['BTC','ETH']]))
