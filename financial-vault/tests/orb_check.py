# ORB as the skill plays it: first 5m close above the 15-min range high, stop = range midpoint,
# exit at target or 15:55. Stop checked before target. Costs in % of price, round trip.
import json,urllib.request,datetime as d,statistics as s,time,sys
from zoneinfo import ZoneInfo
NY=ZoneInfo('America/New_York')
SY="SPY QQQ IWM AAPL MSFT NVDA AMZN GOOGL META TSLA AMD INTC F BAC T PFE CCL SOFI PLTR KO XOM JPM WMT DIS UBER".split()
def bars(x):
    r=urllib.request.Request(f'https://query2.finance.yahoo.com/v8/finance/chart/{x}?range=60d&interval=5m',headers={'User-Agent':'Mozilla/5.0'})
    c=json.load(urllib.request.urlopen(r,timeout=30))['chart']['result'][0];q=c['indicators']['quote'][0];o={}
    for t,h,l,cl in zip(c['timestamp'],q['high'],q['low'],q['close']):
        if None in(h,l,cl):continue
        k=d.datetime.fromtimestamp(t,NY);o.setdefault(k.date(),[]).append((k.hour*60+k.minute,h,l,cl))
    today=d.datetime.now(NY).date()
    return {k:[b for b in v if 570<=b[0]<960] for k,v in o.items() if k!=today}
def trade(v,R):
    if len(v)!=78:return None
    hi=max(b[1] for b in v[:3]);lo=min(b[2] for b in v[:3])
    for i in range(3,72):
        if v[i][3]>hi:
            e=v[i][3];st=(hi+lo)/2;k=e-st;tg=e+R*k
            for b in v[i+1:77]:
                if b[2]<=st:return -1,k/e,e
                if b[1]>=tg:return R,k/e,e
            return (v[76][3]-e)/k,k/e,e
D={}
for x in SY:
    try:D[x]=bars(x)
    except Exception as ex:print('fail',x,ex)
    time.sleep(.4)
days=sorted(set(k for v in D.values() for k in v));print(len(D),'symbols',days[0],'to',days[-1])
for R in(1,2):
    T=[(x,k,t) for x in D for k,v in sorted(D[x].items()) if (t:=trade(v,R))]
    r=[t[0] for _,_,t in T];print(f'\nTarget {R}R: {len(T)} trades, wins {sum(a>0 for a in r)/len(r):.1%}, median stop distance {s.median(t[1] for *_,t in T):.2%}')
    for c in(0,.0005,.001,.012):
        n=[t[0]-c/t[1] for *_,t in T]
        dm={}
        for (_,k,_t),z in zip(T,n):dm.setdefault(k,[]).append(z)
        m=[s.mean(z) for z in dm.values()]
        pct=s.mean(t[0]*t[1]-c for *_,t in T)
        print(f' cost {c:.2%}: avg {s.mean(n):+.3f}R  ({pct:+.3%} of position)  t(by day) {s.mean(m)/(s.stdev(m)/len(m)**.5):+.2f}')
    print(' symbols with positive gross avg:',sum(s.mean([t[0] for x,_,t in T if x==y])>0 for y in D),'of',len(D))
