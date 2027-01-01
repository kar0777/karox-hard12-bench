"""Stand-in model server: keeps every request body and answers 'Done.' in each API's form."""
import json,sys,time
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler as H
out=sys.argv[1]; n=[0]
class S(H):
    def log_message(s,*a): pass
    def send(s,b,t='application/json'):
        s.send_response(200); s.send_header('Content-Type',t); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s.send(json.dumps({'object':'list','data':[{'id':'m','object':'model'}]}).encode())
    def do_POST(s):
        b=s.rfile.read(int(s.headers.get('Content-Length') or 0)); p=s.path.split('?')[0]
        try: j=json.loads(b)
        except Exception: j={}
        n[0]+=1; json.dump({'path':p,'body':j},open(f'{out}/{n[0]:03d}.json','w'))
        ev=lambda t,d:f'event: {t}\ndata: {json.dumps(dict(d,type=t))}\n\n'
        st=j.get('stream')
        if 'count_tokens' in p: return s.send(b'{"input_tokens":10}')
        if p.endswith('/messages'):
            u={'input_tokens':10,'output_tokens':1}; m={'id':'x','type':'message','role':'assistant','model':'m','content':[],'stop_reason':None,'stop_sequence':None,'usage':u}
            if not st: return s.send(json.dumps(dict(m,content=[{'type':'text','text':'Done.'}],stop_reason='end_turn')).encode())
            return s.send((ev('message_start',{'message':m})+ev('content_block_start',{'index':0,'content_block':{'type':'text','text':''}})+ev('content_block_delta',{'index':0,'delta':{'type':'text_delta','text':'Done.'}})+ev('content_block_stop',{'index':0})+ev('message_delta',{'delta':{'stop_reason':'end_turn','stop_sequence':None},'usage':u})+ev('message_stop',{})).encode(),'text/event-stream')
        if p.endswith('/responses'):
            it={'type':'message','id':'i','role':'assistant','status':'completed','content':[{'type':'output_text','text':'Done.','annotations':[]}]}
            r={'id':'r','object':'response','status':'completed','model':'m','output':[it],'usage':{'input_tokens':10,'output_tokens':1,'total_tokens':11}}
            return s.send((ev('response.created',{'response':dict(r,output=[],status='in_progress')})+ev('response.output_item.done',{'output_index':0,'item':it})+ev('response.completed',{'response':r})).encode(),'text/event-stream')
        u={'prompt_tokens':10,'completion_tokens':1,'total_tokens':11}
        if not st: return s.send(json.dumps({'id':'x','object':'chat.completion','model':'m','choices':[{'index':0,'message':{'role':'assistant','content':'Done.'},'finish_reason':'stop'}],'usage':u}).encode())
        c=lambda d,f=None:'data: '+json.dumps({'id':'x','object':'chat.completion.chunk','model':'m','choices':[{'index':0,'delta':d,'finish_reason':f}],'usage':u if f else None})+'\n\n'
        s.send((c({'role':'assistant','content':'Done.'})+c({},'stop')+'data: [DONE]\n\n').encode(),'text/event-stream')
ThreadingHTTPServer(('127.0.0.1',int(sys.argv[2])),S).serve_forever()
