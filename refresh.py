"""Incremental market update. Never overwrite the approved research snapshot."""
import json, math, datetime as dt, urllib.request, urllib.parse, os, copy
from pathlib import Path
from zoneinfo import ZoneInfo
P=Path(__file__).resolve().parent
ICT=ZoneInfo('Asia/Ho_Chi_Minh')
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0','Accept':'application/json'})
    with urllib.request.urlopen(req,timeout=20) as r:return json.load(r)
def cafe(symbol,start,end):
    rows=[]; page=1
    while True:
        params=dict(ExchangeType='HOSE',Symbol=symbol,StartDate=start.strftime('%m/%d/%Y'),EndDate=end.strftime('%m/%d/%Y'),PageIndex=page,PageSize=100)
        url='https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?'+urllib.parse.urlencode(params)
        data=get(url)['Data']; chunk=data['Data'];rows+=chunk
        if len(rows)>=data['TotalCount']:break
        if not chunk or page>=100:raise ValueError('Incomplete CafeF response')
        page+=1
    return {dt.datetime.strptime(r['Ngay'],'%d/%m/%Y').date().isoformat():r for r in rows}
def yahoo(symbol,start,end):
    a=int(dt.datetime.combine(start,dt.time(),dt.timezone.utc).timestamp())
    b=int(dt.datetime.combine(end+dt.timedelta(days=1),dt.time(),dt.timezone.utc).timestamp())
    result=get('https://query1.finance.yahoo.com/v8/finance/chart/'+urllib.parse.quote(symbol,safe='')+f'?period1={a}&period2={b}&interval=1d')['chart']['result'][0]
    zone=ZoneInfo(result['meta']['exchangeTimezoneName'])
    return {dt.datetime.fromtimestamp(t,zone).date().isoformat():float(v) for t,v in zip(result['timestamp'],result['indicators']['quote'][0]['close']) if v is not None and v>0}
def atomic(path,obj):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(obj,separators=(',',':')));os.replace(tmp,path)
def update():
    base=json.loads((P/'data/baseline.json').read_text())
    path=P/'data/live.json'; d=json.loads(path.read_text()) if path.exists() else copy.deepcopy(base)
    end=dt.datetime.now(ICT).date()-dt.timedelta(days=1)
    status={}
    for n in ['TCB','BMP']:
        try:
            i=['TCB','BMP'].index(n); last=d['cand'][n][-1][0]; start=dt.date.fromisoformat(last)
            rows={}
            # query in short batches including anchor
            while start<=end:
                e=min(end,start+dt.timedelta(days=89));rows.update(cafe(n,start,e));start=e+dt.timedelta(days=1)
            new=sorted(k for k in rows if last<k<=end.isoformat())
            if not new:status[n]='No new completed quote';continue
            anchor=rows[last]; adj=float(anchor['GiaDieuChinh']);raw=float(anchor['GiaDongCua'])
            if min(adj,raw)<=0:raise ValueError('Invalid adjustment anchor')
            oldclose=d['cand'][n][-1][4]
            # Re-anchor historical display to the latest raw close using the provider adjusted ratio.
            latest=rows[new[-1]]; scale=float(latest['GiaDongCua'])/float(latest['GiaDieuChinh'])*1000
            factor=adj*scale/oldclose
            if not math.isfinite(factor) or factor<=0:raise ValueError('Invalid adjustment')
            cs=[[r[0],*[v*factor for v in r[1:5]],r[5]] for r in d['cand'][n]]
            ts=[[v[0]*factor,v[1]] for v in d['trend'][n]]
            for k in new:
                r=rows[k]; c=float(r['GiaDongCua']); ac=float(r['GiaDieuChinh'])
                if min(c,ac)<=0:raise ValueError('Invalid close')
                f=ac/c*scale; o,h,l=[float(r[j])*f for j in ['GiaMoCua','GiaCaoNhat','GiaThapNhat']]
                close=ac*scale
                if min(o,h,l)<=0 or h<max(o,close) or l>min(o,close):raise ValueError('Invalid OHLC')
                tr=ts[-1][0]*math.exp(d['slope'][i]/21)
                cs.append([k,o,h,l,close,float(r['KhoiLuongKhopLenh'])]);ts.append([tr,math.log(close/tr)/d['sd'][i]])
            d['cand'][n]=cs;d['trend'][n]=ts;status[n]='Updated '+new[-1]
        except Exception as e:status[n]='Retained previous data: '+str(e)
    try:
        last=d['cand']['Gold'][-1][0]; start=dt.date.fromisoformat(last)-dt.timedelta(days=7)
        g=yahoo('GC=F',start,end); fx=yahoo('VND=X',start,end)
        if last not in g:raise ValueError('Missing gold anchor')
        cs=copy.deepcopy(d['cand']['Gold']);ts=copy.deepcopy(d['trend']['Gold'])
        usdtrend=g[last]*math.exp(-ts[-1][1]*d['sd'][2])
        for k in sorted(k for k in g if last<k<=end.isoformat()):
            q=max((v for v in fx if v<=k),default=None)
            if not q or (dt.date.fromisoformat(k)-dt.date.fromisoformat(q)).days>4:raise ValueError('Missing fresh FX')
            usdtrend*=math.exp(d['slope'][2]/21); rate=fx[q]*37.5/31.1034768
            cs.append([k,g[k]*rate]);ts.append([usdtrend*rate,math.log(g[k]/usdtrend)/d['sd'][2]])
        d['cand']['Gold']=cs;d['trend']['Gold']=ts;status['Gold / FX']='Latest '+cs[-1][0]
    except Exception as e:status['Gold / FX']='Retained previous data: '+str(e)
    # Benchmark observations are saved separately; research regressions remain frozen.
    benchmark={}
    bp=P/'data/benchmark_updates.json'
    if bp.exists():benchmark=json.loads(bp.read_text())
    for n in ['VNINDEX','VIC','VHM']:
        try:
            out=benchmark.setdefault(n,{})
            start=dt.date.fromisoformat(max(out,default='2026-12-04'))
            while start<=end:
                e=min(end,start+dt.timedelta(days=89));out.update(cafe(n,start,e));start=e+dt.timedelta(days=1)
            status[n]='Latest '+max(out,default='no quote')
        except Exception as e:status[n]='Retained prior observations: '+str(e)
    atomic(bp,benchmark)
    d['refresh']={'attempt':dt.datetime.now(ICT).isoformat(timespec='seconds'),'status':status}
    atomic(path,d);return status
if __name__=='__main__':print(json.dumps(update(),indent=2,ensure_ascii=False))
