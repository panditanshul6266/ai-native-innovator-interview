import re,json,uuid
from datetime import datetime,timezone
def submit(c,p):
    fields=['name','email','phone','portfolio','role','fit']
    p={k:str(p.get(k,'')).strip() for k in fields}
    if not all(p.values()): raise ValueError('Please complete every field.')
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',p['email']): raise ValueError('Enter a valid email.')
    if not 7<=len(re.sub(r'\D','',p['phone']))<=15: raise ValueError('Enter a valid phone number.')
    if not re.match(r'https?://[^\s.]+\.[^\s]+',p['portfolio']): raise ValueError('Enter a valid portfolio URL.')
    import sqlite3
    try:
        c.execute('insert into applications values(?,?,?,?)',(uuid.uuid4().hex,p['email'].lower(),json.dumps(p),datetime.now(timezone.utc).isoformat()))
    except sqlite3.IntegrityError: raise ValueError('An application with this email already exists.')
    return {'message':'Thank you! Your interest has been recorded.'}
