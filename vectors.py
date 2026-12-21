"""Local feature-hashed text embeddings for reproducible vector retrieval."""
import hashlib, math, re, json
from archive import connect, STOP
def embed(text):
    v={}
    for w in re.findall(r'[a-z0-9]+',text.lower()):
        if len(w)<3 or w in STOP: continue
        k=int.from_bytes(hashlib.blake2b(w.encode(),digest_size=4).digest(),'big')%8192
        v[k]=v.get(k,0)+1
    norm=math.sqrt(sum(n*n for n in v.values())) or 1
    return {k:n/norm for k,n in v.items()}
def index():
    with connect() as c:
        c.execute('create table if not exists vectors(chunk_id integer primary key, vector text)')
        for id,body in c.execute('select rowid, title || " " || body from chunks').fetchall():
            c.execute('insert or replace into vectors values(?,?)',(id,json.dumps(embed(body))))
        print('Indexed',c.execute('select count(*) from vectors').fetchone()[0],'passages')
def retrieve(c,q,limit=8):
    v=embed(q)
    try: rows=c.execute('select chunk_id,vector from vectors').fetchall()
    except Exception: return []
    scored=[]
    for id,raw in rows:
        w=json.loads(raw)
        score=sum(n*w.get(str(k),0) for k,n in v.items())
        if score>0: scored.append((score,id))
    scored.sort(reverse=True)
    return [id for _,id in scored[:limit]]
if __name__=='__main__': index()
