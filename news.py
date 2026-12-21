import urllib.request,urllib.parse,xml.etree.ElementTree as ET,email.utils,datetime,re
from html import unescape
ALIASES={'tcs':'Tata Consultancy Services','tcs.ns':'Tata Consultancy Services','tata consultancy':'Tata Consultancy Services','reliance':'Reliance Industries','infy':'Infosys','hdfcbank':'HDFC Bank'}
def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req,timeout=20) as r: return r.read()
def lookup(q):
    q=q.strip()
    if not q or len(q)>100: raise ValueError('Enter a company name or ticker.')
    name=ALIASES.get(q.lower(),q.removesuffix('.NS').removesuffix('.BO'))
    url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':name+' stock when:7d','hl':'en-IN','gl':'IN','ceid':'IN:en'})
    root=ET.fromstring(fetch(url)); out=[]; seen=set()
    for item in root.findall('.//item'):
        title=unescape(item.findtext('title','')); source=item.findtext('source','Unknown')
        clean=title.removesuffix(' - '+source)
        key=' '.join(re.findall(r'\w+',clean.lower()))
        if key in seen: continue
        seen.add(key)
        try: date=email.utils.parsedate_to_datetime(item.findtext('pubDate',''))
        except Exception: continue
        if date < datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(days=7): continue
        out.append({'title':clean,'source':source,'time':date.isoformat(),'url':item.findtext('link',''),'summary':clean,'sentiment':sentiment(clean)})
    out.sort(key=lambda x:x['time'],reverse=True)
    return {'company':name,'articles':out[:30], 'note':'Headlines from syndicated RSS. Summaries use headline text.'}
def sentiment(s):
    s=s.lower()
    if any(w in s for w in ['rise','gain','profit rises','surge','jumps']): return 'positive'
    if any(w in s for w in ['fall','drop','loss','slump','decline']): return 'negative'
    return 'neutral'
