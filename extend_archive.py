from collect_mint import *
from collections import deque
from html.parser import HTMLParser
class Links(HTMLParser):
 def __init__(self): super().__init__(); self.urls=[]
 def handle_starttag(self,t,attrs):
  if t=='a':
   u=dict(attrs).get('href','')
   if u.startswith(BASE+'/') and re.search(r'-\d{12,}\.html$',u): self.urls.append(u)
def financial(u): return any('/'+s+'/' in u for s in ['market','companies','economy','industry','money','mutual-fund','insurance','budget'])
rp=urllib.robotparser.RobotFileParser(BASE+'/robots.txt'); rp.read()
q=deque(BASE+'/'+x for x in ['market/stock-market-news','companies/news','economy','industry/banking','money/personal-finance','mutual-fund/mf-news'])
seen=set(); c=connect()
while q and c.execute('select count(*) from articles').fetchone()[0]<500:
 u=q.popleft()
 if u in seen or not rp.can_fetch(UA,u): continue
 seen.add(u)
 existing=c.execute('select 1 from articles where url=?',(u,)).fetchone()
 try:
  page=fetch(u); links=Links(); links.feed(page)
  q.extend(x for x in links.urls if x not in seen and financial(x))
  if not existing and financial(u):
   a=extract(page)
   if a and len(a[3])>=300:
    title,date,author,body=a
    c.execute('insert or ignore into articles values(?,?,?,?,?)',(u,title,date,author,body))
    words=body.split()
    for i in range(0,len(words),180): c.execute('insert into chunks values(?,?,?)',(u,title,' '.join(words[i:i+220])))
    c.commit()
    print(c.execute('select count(*) from articles').fetchone()[0],flush=True)
 except Exception as e: print('Skipped',str(e)[:60],flush=True)
 time.sleep(max(1.1,rp.crawl_delay(UA) or 0))
print('Finished',c.execute('select count(*) from articles').fetchone()[0],len(seen),flush=True)
