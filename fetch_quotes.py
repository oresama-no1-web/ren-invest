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
def get_nav():
    url='https://fs.bk.mufg.jp/webasp/mufg/fund/detail/chart/m00355320.html'
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0','Accept-Language':'ja'})
    with urllib.request.urlopen(req,timeout=20) as r:
        data=r.read()
        enc=r.headers.get_content_charset()
    import unicodedata
    for encoding in (enc,'utf-8','cp932','euc_jp'):
        if not encoding: continue
        try: raw=data.decode(encoding)
        except (UnicodeError,LookupError): continue
        raw=re.sub(r'<(script|style)\b[^>]*>.*?</\1>',' ',raw,flags=re.I|re.S)
        plain=unicodedata.normalize('NFKC',html.unescape(re.sub(r'<[^>]+>',' ',raw)))
        plain=re.sub(r'\s+',' ',plain)
        if not re.search(r'eMAXIS\s*Slim\s*米国株式\s*\(S&P\s*500\)',plain,re.I): continue
        price=re.search(r'基準価額\s*[?？]?\s*([\d,]+)\s*円',plain)
        date=re.search(r'基準日\s*[:：]?\s*(\d{4})年\s*(\d{1,2})月\s*(\d{1,2})日',plain)
        if price and date:
            d=datetime.date(*map(int,date.groups()))
            v=int(price[1].replace(',',''))
            today=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
            if 0<v and 0<=(today-d).days<=14:
                return {'price':v,'date':d.isoformat(),'ok':True,'source':url}
    raise ValueError('MUFG fund NAV or date not found')
try:
    out['03311187']=get_nav()
    f=out['03311187']
    hist={v['date']:v['price'] for v in old.get('03311187',{}).get('history',[]) if 'date' in v and 'price' in v}
    hist[f['date']]=f['price']
    f['history']=[{'date':d,'price':hist[d]} for d in sorted(hist)[-31:]]
except Exception as e:
    print('03311187',type(e).__name__,str(e))
    out['03311187']={**old.get('03311187',{}),'ok':False}
p.write_text(json.dumps({'checked':datetime.datetime.now(datetime.timezone.utc).isoformat(),'quotes':out},indent=2))
