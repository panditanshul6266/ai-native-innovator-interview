"""Collect publicly accessible financial articles from a permitted sitemap or feed."""
import argparse, time, urllib.request, urllib.parse, urllib.robotparser, xml.etree.ElementTree as ET, re, gzip
from html.parser import HTMLParser
from archive import connect
from datetime import datetime
class Extract(HTMLParser):
    def __init__(self):
        super().__init__(); self.skip=0; self.parts=[]; self.title=[]; self.in_title=False; self.meta={}
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if t in ('script','style','nav','footer','header','aside'): self.skip+=1
        if t=='title': self.in_title=True
        if t=='meta': self.meta[a.get('property',a.get('name',''))]=a.get('content','')
    def handle_endtag(self,t):
        if t in ('script','style','nav','footer','header','aside'): self.skip=max(0,self.skip-1)
        if t=='title': self.in_title=False
    def handle_data(self,s):
        if self.in_title: self.title.append(s)
        if not self.skip and len(s.strip())>45: self.parts.append(s.strip())
def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'InterviewArchive/1.0'})
    with urllib.request.urlopen(req,timeout=25) as r:
        b=r.read()
        if r.headers.get('Content-Encoding')=='gzip' or url.endswith('.gz'): b=gzip.decompress(b)
        return b
def main():
    a=argparse.ArgumentParser(); a.add_argument('sitemap'); a.add_argument('--limit',type=int,default=500); a.add_argument('--delay',type=float,default=1.5); args=a.parse_args()
    origin=urllib.parse.urlsplit(args.sitemap); base=origin.scheme+'://'+origin.netloc
    rp=urllib.robotparser.RobotFileParser(base+'/robots.txt'); rp.read()
    pending=[args.sitemap]; urls=[]; visited=set()
    while pending and len(urls)<args.limit*3:
        sm=pending.pop(0)
        if sm in visited or not rp.can_fetch('InterviewArchive',sm): continue
        visited.add(sm)
        try:
            root=ET.fromstring(fetch(sm))
            loc=[e.text for e in root.iter() if e.tag.split('}')[-1]=='loc' and e.text]
            if root.tag.endswith('sitemapindex'): pending.extend(x for x in loc if x.startswith(base+'/'))
            else: urls.extend(x for x in loc if x.startswith(base+'/'))
        except Exception as e: print('Sitemap:',e)
        time.sleep(max(args.delay,1))
    count=0
    with connect() as c:
        for url in dict.fromkeys(urls):
            if count>=args.limit: break
            if not rp.can_fetch('InterviewArchive',url): continue
            if c.execute('select 1 from articles where url=?',(url,)).fetchone(): continue
            try:
                p=Extract(); p.feed(fetch(url).decode('utf-8','replace'))
                body=' '.join(p.parts); title=p.meta.get('og:title') or ''.join(p.title)
                if len(body)<500 or not title: continue
                date=p.meta.get('article:published_time',''); author=p.meta.get('author','')
                c.execute('insert into articles values(?,?,?,?,?)',(url,title,date,author,body))
                words=body.split()
                for i in range(0,len(words),180):
                    c.execute('insert into chunks values(?,?,?)',(url,title,' '.join(words[i:i+220])))
                c.commit(); count+=1; print(count,title[:70],flush=True)
            except Exception as e: print('Article:',e,flush=True)
            time.sleep(max(args.delay,1))
    print('Collected',count)
if __name__=='__main__': main()
