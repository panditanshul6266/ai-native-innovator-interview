import urllib.request,urllib.parse,xml.etree.ElementTree as ET,email.utils,datetime,re
from html import unescape
ALIASES={'tcs':'Tata Consultancy Services','tcs.ns':'Tata Consultancy Services','tata consultancy':'Tata Consultancy Services','reliance':'Reliance Industries','infy':'Infosys','hdfcbank':'HDFC Bank'}
FEEDS=['https://www.livemint.com/rss/markets','https://www.livemint.com/rss/companies','https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms']
def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'InterviewArchive/1.0'}),timeout=15) as r: return r.read()
def sentiment(s):
    s=s.lower()
    if any(w in s for w in ['rise','gain','surge','jumps','profit rises']): return 'positive'
    if any(w in s for w in ['fall','drop','loss','slump','decline']): return 'negative'
    return 'neutral'
def plain(s): return ' '.join(unescape(re.sub('<[^>]+>',' ',s)).split())
def lookup(q):
    q=q.strip()
    if not q or len(q)>100: raise ValueError('Enter a company name or ticker.')
    name=ALIASES.get(q.lower(),q.removesuffix('.NS').removesuffix('.BO'))
    terms=[name.lower(),q.lower().split('.')[0]]
    sources=list(FEEDS)
    sources.append('https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':name+' stock when:7d','hl':'en-IN','gl':'IN','ceid':'IN:en'}))
    out=[]; failures=[]; seen=set()
    for url in sources:
        try:
            root=ET.fromstring(fetch(url))
            for item in root.findall('.//item'):
                title=plain(item.findtext('title','')); desc=plain(item.findtext('description',''))
                if not any(t in (title+' '+desc).lower() for t in terms if len(t)>2): continue
                try: date=email.utils.parsedate_to_datetime(item.findtext('pubDate',''))
                except Exception: continue
                if date < datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(days=7): continue
                source=item.findtext('source','') or ('LiveMint' if 'livemint' in url else 'Economic Times' if 'indiatimes' in url else 'Google News')
                title=title.removesuffix(' - '+source)
                key=' '.join(re.findall(r'\w+',title.lower()))
                if key in seen: continue
                seen.add(key)
                summary=desc if desc and desc!=title and not desc.startswith(title) else title
                out.append({'title':title,'source':source,'time':date.isoformat(),'url':item.findtext('link',''),'summary':summary[:280],'sentiment':sentiment(title)})
        except Exception: failures.append(url.split('/')[2])
    out.sort(key=lambda x:x['time'],reverse=True)
    return {'company':name,'articles':out[:30],'note':('Some feeds unavailable: '+', '.join(failures)) if failures else 'Publisher and syndicated feeds'}
