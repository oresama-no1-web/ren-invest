import re, html, json, urllib.request, datetime, time, pathlib
p=pathlib.Path('quotes.json')
try: old=json.loads(p.read_text()).get('quotes',{})
except Exception: old={}
out={}
for code in ('6315','3697','5803','6323','SPCX','JPY=X','VTI','IVV','VEA','VWO','IAGG','GLDM','IYR'):
    try:
        symbol=code+'.T' if code.isdigit() else code
        url=f'https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=1mo&interval=1d'
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=20) as r: result=json.load(r)['chart']['result'][0]
        m=result['meta']
        assert m['symbol']==symbol and m['currency']==('USD' if not code.isdigit() and code!='JPY=X' else 'JPY') and m['regularMarketPrice']>0 and m['regularMarketTime']>0
        out[code]={'price':m['regularMarketPrice'],'time':m['regularMarketTime'],'ok':True}
        if code in ('6315','3697','5803','6323','SPCX'):
            closes=result.get('indicators',{}).get('quote',[{}])[0].get('close',[])
            stamps=result.get('timestamp',[])
            out[code]['history']=[{'time':t,'price':v} for t,v in zip(stamps,closes) if isinstance(v,(int,float)) and v>0]
    except Exception as e:
        print(code,type(e).__name__,str(e))
        out[code]={**old.get(code,{}),'ok':False}
    time.sleep(2)
try:
    symbol='03311187'
    req=urllib.request.Request('https://query1.finance.yahoo.com/v8/finance/chart/'+symbol+'.T?range=1mo&interval=1d',headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req,timeout=20) as r:
        result=json.load(r)['chart']['result'][0]
    m=result['meta']
    assert m['symbol']==symbol+'.T' and m['currency']=='JPY' and m.get('instrumentType')=='MUTUALFUND'
    price=m['regularMarketPrice']
    date=datetime.datetime.fromtimestamp(m['regularMarketTime'],datetime.timezone(datetime.timedelta(hours=9))).date()
    assert price>0
    out[symbol]={'price':price,'date':date.isoformat(),'ok':True}
except Exception as e:
    print('03311187',type(e).__name__,str(e))
    out['03311187']={**old.get('03311187',{}),'ok':False}
p.write_text(json.dumps({'checked':datetime.datetime.now(datetime.timezone.utc).isoformat(),'quotes':out},indent=2))
