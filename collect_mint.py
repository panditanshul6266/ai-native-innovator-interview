"""Collect permitted Livemint articles from its daily sitemaps."""
import urllib.request, urllib.robotparser, urllib.parse, xml.etree.ElementTree as ET
from html.parser import HTMLParser
import json, time, re, html
from archive import connect
UA='InterviewArchive/1.0'
BASE='https://www.livemint.com'
def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=25) as r: return r.read().decode('utf-8','replace')
class Scripts(HTMLParser):
    def __init__(self): super().__init__(); self.active=False; self.buf=[]; self.items=[]
    def handle_starttag(self,t,a):
        if t=='script' and dict(a).get('type')=='application/ld+json': self.active=True; self.buf=[]
    def handle_data(self,d):
        if self.active: self.buf.append(d)
    def handle_endtag(self,t):
        if t=='script' and self.active:
            try: self.items.append(json.loads(''.join(self.buf)))
            except ValueError: pass
            self.active=False
def extract(s):
    p=Scripts(); p.feed(s)
    for obj in p.items:
        if isinstance(obj,dict) and obj.get('articleBody'):
            author=obj.get('author','')
            if isinstance(author,dict): author=author.get('name','')
            if isinstance(author,list): author=', '.join(str(x.get('name','') if isinstance(x,dict) else x) for x in author)
            return obj.get('headline',''),obj.get('datePublished',''),str(author),html.unescape(re.sub('<[^>]+>',' ',obj['articleBody']))
    return None
def main():
    rp=urllib.robotparser.RobotFileParser(BASE+'/robots.txt'); rp.read()
    urls=[]
    for day in ['today','yesterday']:
        sm=BASE+'/sitemap/'+day+'.xml'
        if not rp.can_fetch(UA,sm): continue
        root=ET.fromstring(fetch(sm))
        urls.extend(x.text for x in root.iter() if x.tag.endswith('loc') and x.text and x.text.startswith(BASE+'/') and x.text.endswith('.html'))
        time.sleep(1.1)
    with connect() as c:
        # Remove entries from the earlier category-page experiment.
        c.execute("delete from chunks where url not like '%.html'")
        c.execute("delete from articles where url not like '%.html'"); c.commit()
        for url in dict.fromkeys(urls):
            if c.execute('select count(*) from articles').fetchone()[0]>=500: break
            if c.execute('select 1 from articles where url=?',(url,)).fetchone() or not rp.can_fetch(UA,url): continue
            try:
                a=extract(fetch(url))
                if a and len(a[3])>=300:
                    title,date,author,body=a
                    c.execute('insert or ignore into articles values(?,?,?,?,?)',(url,title,date,author,body))
                    words=body.split()
                    for i in range(0,len(words),180): c.execute('insert into chunks values(?,?,?)',(url,title,' '.join(words[i:i+220])))
                    c.commit()
                    print(c.execute('select count(*) from articles').fetchone()[0],title[:55],flush=True)
            except Exception as e: print('Skipped',str(e)[:100],flush=True)
            time.sleep(max(1.1,rp.crawl_delay(UA) or 0))
        print('Total',c.execute('select count(*) from articles').fetchone()[0],flush=True)
if __name__=='__main__': main()
