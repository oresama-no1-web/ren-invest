import json, urllib.request, datetime, time, pathlib
p=pathlib.Path('quotes.json')
try: old=json.loads(p.read_text()).get('quotes',{})
except Exception: old={}
out={}
for code in ('6315','3697','5803','6323','SPCX','JPY=X','VTI','IVV','VEA','VWO','IAGG','GLDM','IYR'):
    try:
        symbol=code+'.T' if code.isdigit() else code
        url=f'https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=1d&interval=1d'
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=20) as r: m=json.load(r)['chart']['result'][0]['meta']
        assert m['symbol']==symbol and m['currency']==('USD' if not code.isdigit() and code!='JPY=X' else 'JPY') and m['regularMarketPrice']>0 and m['regularMarketTime']>0
        out[code]={'price':m['regularMarketPrice'],'time':m['regularMarketTime'],'ok':True}
    except Exception as e:
        print(code,type(e).__name__,str(e))
        out[code]={**old.get(code,{}),'ok':False}
    time.sleep(2)
p.write_text(json.dumps({'checked':datetime.datetime.now(datetime.timezone.utc).isoformat(),'quotes':out},indent=2))
