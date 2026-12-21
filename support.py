import uuid, json, re
def create_ticket(c,customer,title,description,category,priority):
    id=uuid.uuid4().hex[:8].upper()
    c.execute('insert into tickets values(?,?,?,?,?,?,?,?)',(id,customer,title,description,category,priority,'Open','[]'))
    return id
def get_ticket(c,customer,id):
    return c.execute('select * from tickets where id=? and customer=?',(id,customer)).fetchone()
def update_ticket(c,customer,id,note,status=None):
    t=get_ticket(c,customer,id)
    if not t: raise ValueError('Ticket not found for this customer')
    notes=json.loads(t['notes']); notes.append(note)
    c.execute('update tickets set notes=?,status=? where id=?',(json.dumps(notes),status or t['status'],id))
def escalate(c,customer,id,summary):
    update_ticket(c,customer,id,'Handoff: '+summary,'Escalated')
def chat(c,p):
    customer=p.get('customer','').strip().lower(); msg=p.get('message','').strip()
    if not customer or not msg: raise ValueError('Enter a customer email and message')
    m=msg.lower(); idmatch=re.search(r'\b[0-9a-f]{8}\b',m)
    if idmatch:
        id=idmatch.group().upper(); t=get_ticket(c,customer,id)
        if not t: return {'reply':'I could not find that ticket for this email.'}
        if any(w in m for w in ['human','person','frustrated']):
            escalate(c,customer,id,msg); return {'reply':'I have escalated '+id+' with your message.'}
        if 'note' in m or 'update' in m:
            update_ticket(c,customer,id,msg)
        return {'reply':f"Ticket {id} is {t['status']}. Category: {t['category']}."}
    cats=[('Refund',['refund','return']),('Delivery',['order','delivery','shipping']),('Account',['password','login','account']),('Technical',['broken','error','not working','bug'])]
    category=next((k for k,words in cats if any(w in m for w in words)),None)
    human=any(w in m for w in ['human','person','frustrated','angry','complaint'])
    if not category and not human and len(msg.split())<5:
        return {'reply':'Could you describe the issue and include any relevant order or account details?'}
    category=category or 'General'
    id=create_ticket(c,customer,msg[:60],msg,category,'High' if human else 'Normal')
    if human or category=='General':
        escalate(c,customer,id,msg)
        return {'reply':f'I created {id} and sent your summary to the support team.'}
    return {'reply':f'I opened ticket {id} for your {category.lower()} issue. Could you share any additional details? You can check it using its ID.'}

