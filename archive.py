from pathlib import Path
import sqlite3,re,os
PATH=Path(os.getenv('STUDIO_DATA_DIR',str(Path(__file__).resolve().parent/'data')))/'news.sqlite'
def connect():
    PATH.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(PATH)
    c.execute('create table if not exists articles(url text primary key,title text,date text,author text,body text)')
    c.execute('create virtual table if not exists chunks using fts5(url unindexed,title,body)')
    return c
def stats():
    with connect() as c: return {'articles':c.execute('select count(*) from articles').fetchone()[0],'chunks':c.execute('select count(*) from chunks').fetchone()[0]}
STOP=set('the a an is are was were what when where who how did do does on of in for to and or about latest last tell me announce announced'.split())
def answer(q):
    from vectors import retrieve
    words=list(dict.fromkeys(w.lower() for w in re.findall(r'[A-Za-z0-9]+',q) if w.lower() not in STOP and len(w)>2))[:12]
    if not words: return {'answer':"I don't know.",'sources':[]}
    query=' OR '.join('"'+w+'"' for w in words)
    with connect() as c:
        rows=c.execute('select url,title,body from chunks where chunks match ? order by bm25(chunks) limit 16',(query,)).fetchall()
        ids=retrieve(c,q)
        for id in ids:
            row=c.execute('select url,title,body from chunks where rowid=?',(id,)).fetchone()
            if row and row not in rows: rows.append(row)
    sources=[]; seen=set(); excerpts=[]
    for url,title,body in rows:
        if url in seen: continue
        if sum(w in (title+' '+body).lower() for w in words)<max(min(2,len(words)), __import__('math').ceil(len(words)*0.65)): continue
        seen.add(url); sources.append({'title':title,'url':url})
        sentences=re.split(r'(?<=[.!?])\s+',body)
        best=sorted(sentences,key=lambda s:sum(w in s.lower() for w in words),reverse=True)[:2]
        excerpts.append(' '.join(best)[:550])
        if len(sources)==3: break
    return {'answer':'\n\n'.join(excerpts) if excerpts else "I don't know.",'sources':sources}
