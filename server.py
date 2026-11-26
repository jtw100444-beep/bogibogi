import os, json, sqlite3, secrets, hmac, hashlib, time, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from datetime import datetime, timezone, timedelta
BASE=Path(__file__).resolve().parent
DB=Path(os.environ.get('DB_PATH',str(BASE/'responses.sqlite3')))
PASSWORD=os.environ.get('ADMIN_PASSWORD','')
SECRET=os.environ.get('SESSION_SECRET',secrets.token_hex(32)).encode()
SECURE=os.environ.get('SECURE_COOKIE','0')=='1'
def db():
    c=sqlite3.connect(DB,timeout=10); c.execute('CREATE TABLE IF NOT EXISTS responses (id TEXT PRIMARY KEY, data TEXT NOT NULL)'); return c
def signature(t): return hmac.new(SECRET,t.encode(),hashlib.sha256).hexdigest()
class Handler(BaseHTTPRequestHandler):
    def reply(self,status,data,cookie=None):
        b=json.dumps(data,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(b)))
        if cookie:self.send_header('Set-Cookie',cookie)
        self.end_headers(); self.wfile.write(b)
    def authorized(self):
        try:
            v=next(x.strip().split('=',1)[1] for x in self.headers.get('Cookie','').split(';') if x.strip().startswith('bt_session=')); t,s=v.split('.'); return int(t)>time.time() and hmac.compare_digest(s,signature(t))
        except (ValueError,StopIteration):return False
    def handle_request(self):
        path=urlsplit(self.path).path; method=self.command
        if method=='GET' and path in ('/','/index.html'):
            b=(BASE/'index.html').read_bytes();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
        if not path.startswith('/api/'):return self.reply(404,{'error':'not found'})
        data={}
        if method in ('POST','PATCH','DELETE'):
            if self.headers.get('Sec-Fetch-Site')=='cross-site':return self.reply(403,{'error':'origin'})
            if method!='DELETE':
                if self.headers.get_content_type()!='application/json':return self.reply(415,{'error':'json required'})
                try:
                    n=int(self.headers.get('Content-Length','0')); assert 0<n<=20000;data=json.loads(self.rfile.read(n));assert isinstance(data,dict)
                except Exception:return self.reply(400,{'error':'invalid body'})
        if path=='/api/login' and method=='POST':
            pw=data.get('password');
            if not isinstance(pw,str) or not PASSWORD or not hmac.compare_digest(pw.encode(),PASSWORD.encode()):time.sleep(1);return self.reply(401,{'error':'login failed'})
            t=str(int(time.time()+28800));return self.reply(200,{'ok':True},f'bt_session={t}.{signature(t)}; Path=/; HttpOnly; SameSite=Strict; Max-Age=28800'+('; Secure' if SECURE else ''))
        if path=='/api/count' and method=='GET':
            with db() as c:return self.reply(200,{'count':c.execute('SELECT count(*) FROM responses').fetchone()[0]})
        if path=='/api/responses' and method=='POST':
            fields={'favoriteBook':300,'bookNote':1000,'frequency':30,'nickname':100,'contact':200}
            record={}
            for k,limit in fields.items():
                v=data.get(k,'');
                if not isinstance(v,str) or len(v)>limit:return self.reply(400,{'error':'invalid field'})
                record[k]=v.strip()
            reasons=data.get('reasons',[]); allowed=['선물 받아서','개인관심','베스트/스테디 셀러','미디어 추천']; interview=data.get('applyInterview')
            if not isinstance(interview,bool) or not isinstance(reasons,list) or len(reasons)>4 or any(x not in allowed for x in reasons) or not record['favoriteBook'] or not record['nickname'] or (interview and not record['contact']):return self.reply(400,{'error':'required field'})
            if not interview:record['contact']=''
            ident=uuid.uuid4().hex; record.update(id=ident,reasons=reasons,applyInterview=interview,createdAt=int(time.time()*1000),createdDateStr=datetime.now(timezone(timedelta(hours=9))).strftime('%Y-%m-%d %H:%M:%S'),status='섭외 대기' if interview else '단순 설문',adminMemo='')
            with db() as c:c.execute('INSERT INTO responses VALUES (?,?)',(ident,json.dumps(record,ensure_ascii=False)))
            return self.reply(201,{'id':ident})
        if not self.authorized():return self.reply(401,{'error':'admin only'})
        if path=='/api/responses' and method=='GET':
            with db() as c:items=[json.loads(x[0]) for x in c.execute('SELECT data FROM responses')]
            return self.reply(200,sorted(items,key=lambda x:x['createdAt'],reverse=True))
        if path.startswith('/api/responses/') and method in ('PATCH','DELETE'):
            ident=path.rsplit('/',1)[1]
            with db() as c:
                row=c.execute('SELECT data FROM responses WHERE id=?',(ident,)).fetchone()
                if not row:return self.reply(404,{'error':'not found'})
                if method=='DELETE':c.execute('DELETE FROM responses WHERE id=?',(ident,))
                else:
                    record=json.loads(row[0]);
                    if 'status' in data and data['status'] in ('섭외 대기','연락 완료','인터뷰 완료','단순 설문'):record['status']=data['status']
                    if isinstance(data.get('adminMemo'),str):record['adminMemo']=data['adminMemo'][:2000]
                    c.execute('UPDATE responses SET data=? WHERE id=?',(json.dumps(record,ensure_ascii=False),ident))
            return self.reply(200,{'ok':True})
        return self.reply(404,{'error':'not found'})
    do_GET=do_POST=do_PATCH=do_DELETE=handle_request
if __name__=='__main__':
    if len(PASSWORD)<8:raise SystemExit('Set ADMIN_PASSWORD to at least 8 characters.')
    DB.parent.mkdir(parents=True,exist_ok=True)
    with db():pass
    ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8000'))),Handler).serve_forever()
