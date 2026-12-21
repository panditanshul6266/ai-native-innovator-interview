"""Optional model-driven ticket tools using the OpenAI Responses API."""
import os,json,urllib.request
import support
TOOLS=[
 ('create_ticket',{'title':'string','description':'string','category':'string','priority':'string'}),
 ('get_ticket',{'id':'string'}),
 ('update_ticket',{'id':'string','note':'string'}),
 ('escalate',{'id':'string','summary':'string'})]
def chat(c,p):
    if not os.getenv('OPENAI_API_KEY'): return support.chat(c,p)
    customer=p.get('customer','').strip().lower()
    message=p.get('message','').strip()
    if not customer or not message: raise ValueError('Enter email and message')
    tools=[{'type':'function','name':name,'description':name.replace('_',' '),'parameters':{'type':'object','properties':{k:{'type':v} for k,v in fields.items()},'required':list(fields),'additionalProperties':False},'strict':True} for name,fields in TOOLS]
    inp=[{'role':'user','content':message}]
    instructions='You are a helpful store support representative. Ask clarifying questions. Create a ticket for each issue. Never invent policies or promise refunds. Escalate on request, frustration or unsupported actions. Use ticket tools for actual changes. If escalation is needed create a ticket first if necessary.'
    for _ in range(8):
        body=json.dumps({'model':os.getenv('OPENAI_MODEL','gpt-4.1-mini'),'instructions':instructions,'input':inp,'tools':tools}).encode()
        req=urllib.request.Request('https://api.openai.com/v1/responses',body,{'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=60) as r: out=json.load(r)
        calls=[x for x in out['output'] if x['type']=='function_call']
        if not calls:
            return {'reply':' '.join(t['text'] for x in out['output'] if x['type']=='message' for t in x['content'] if t['type']=='output_text')}
        inp.extend(out['output'])
        for call in calls:
            a=json.loads(call['arguments']); name=call['name']
            try:
                if name=='create_ticket': result={'id':support.create_ticket(c,customer,**a)}
                elif name=='get_ticket':
                    t=support.get_ticket(c,customer,a['id']); result=dict(t) if t else {'error':'Not found'}
                elif name=='update_ticket': support.update_ticket(c,customer,**a); result={'ok':True}
                elif name=='escalate': support.escalate(c,customer,**a); result={'ok':True}
                else: result={'error':'Unknown tool'}
            except Exception as e: result={'error':str(e)}
            inp.append({'type':'function_call_output','call_id':call['call_id'],'output':json.dumps(result)})
    return {'reply':'I could not finish this request. Please try again.'}
