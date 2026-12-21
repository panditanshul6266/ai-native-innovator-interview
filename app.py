from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import json, sqlite3, uuid, os
from urllib.parse import urlparse, parse_qs
import support, news, archive, hiring, agent

ROOT=Path(__file__).resolve().parent
DATA=Path(os.getenv('STUDIO_DATA_DIR',str(ROOT/'data')))
DATA.mkdir(parents=True,exist_ok=True)
def db():
    c=sqlite3.connect(DATA/'app.sqlite')
    c.row_factory=sqlite3.Row
    c.execute('create table if not exists tickets(id text primary key, customer text, title text, description text, category text, priority text, status text, notes text)')
    c.execute('create table if not exists applications(id text primary key, email text unique, payload text, created text)')
    return c

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw): super().__init__(*a,directory=str(ROOT),**kw)
    def reply(self,obj,code=200):
        b=json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(code); self.send_header('Content-Type','application/json; charset=utf-8'); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        u=urlparse(self.path)
        if u.path=='/healthz': return self.reply({'ok':True})
        if not u.path.startswith('/api/'):
            if u.path not in ('/','/index.html','/style.css','/app.js','/finished.mp4'): return self.reply({'error':'Not found'},404)
            return super().do_GET()
        q=parse_qs(u.query)
        try:
            if u.path=='/api/news': return self.reply(news.lookup(q.get('q',[''])[0]))
            if u.path=='/api/archive': return self.reply(archive.stats())
            if u.path=='/api/tickets':
                with db() as c: return self.reply([dict(r) for r in c.execute('select * from tickets')])
            if u.path=='/api/applications' and not os.getenv('PORT'):
                with db() as c: return self.reply([dict(r) for r in c.execute('select * from applications')])
            self.reply({'error':'Not found'},404)
        except Exception as e: self.reply({'error':str(e)},400)
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length',0))
            if n>1000000: raise ValueError('Request too large')
            p=json.loads(self.rfile.read(n))
            if self.path=='/api/support':
                with db() as c: result=agent.chat(c,p)
            elif self.path=='/api/hiring':
                with db() as c: result=hiring.submit(c,p)
            elif self.path=='/api/chat': result=archive.answer(p.get('question',''))
            else: return self.reply({'error':'Not found'},404)
            self.reply(result)
        except Exception as e: self.reply({'error':str(e)},400)

if __name__=='__main__':
    print('Open http://localhost:8000',flush=True)
    ThreadingHTTPServer(('0.0.0.0' if os.getenv('PORT') else '127.0.0.1',int(os.getenv('PORT','8000'))),Handler).serve_forever()

