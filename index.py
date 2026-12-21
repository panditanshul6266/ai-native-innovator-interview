from pathlib import Path
import os, json, sqlite3
from urllib.parse import parse_qs
import news, archive, hiring, agent
ROOT=Path(__file__).resolve().parent
os.environ.setdefault('STUDIO_DATA_DIR','/tmp/studio-data')
DATA=Path(os.environ['STUDIO_DATA_DIR']); DATA.mkdir(parents=True,exist_ok=True)
def db():
 c=sqlite3.connect(DATA/'app.sqlite'); c.row_factory=sqlite3.Row
 c.execute('create table if not exists tickets(id text primary key, customer text,title text,description text,category text,priority text,status text,notes text)')
 c.execute('create table if not exists applications(id text primary key,email text unique,payload text,created text)')
 return c
def app(env,start):
 path=env.get('PATH_INFO','/'); method=env.get('REQUEST_METHOD','GET')
 def respond(body,typ='application/json',status='200 OK'):
  if not isinstance(body,bytes): body=json.dumps(body,ensure_ascii=False).encode()
  start(status,[('Content-Type',typ)]); return [body]
 try:
  static={'/':'index.html','/index.html':'index.html','/app.js':'app.js','/style.css':'style.css','/finished.mp4':'finished.mp4'}
  if method=='GET' and path in static:
   f=static[path]; typ={'html':'text/html; charset=utf-8','js':'text/javascript','css':'text/css','mp4':'video/mp4'}[f.rsplit('.',1)[1]]
   return respond((ROOT/f).read_bytes(),typ)
  if method=='GET' and path=='/api/news': return respond(news.lookup(parse_qs(env.get('QUERY_STRING','')).get('q',[''])[0]))
  if method=='GET' and path=='/api/archive': return respond(archive.stats())
  if method=='POST':
   n=min(int(env.get('CONTENT_LENGTH') or 0),1000000); p=json.loads(env['wsgi.input'].read(n))
   if path=='/api/chat': return respond(archive.answer(p.get('question','')))
   with db() as c:
    if path=='/api/support': return respond(agent.chat(c,p))
    if path=='/api/hiring': return respond(hiring.submit(c,p))
  return respond({'error':'Not found'},status='404 Not Found')
 except Exception as e: return respond({'error':str(e)},status='400 Bad Request')
