import argparse
import base64
import json
import secrets
from http.cookies import SimpleCookie
from .db import SQL, DatabaseError, database_message, json_value
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import webbrowser
import mimetypes
from urllib.parse import urlsplit, parse_qs
from . import accounts, flows
import threading, time
from .service import ROOT, connect, workspace, detail, attachment
from .seed import seed_workspace


class Handler(BaseHTTPRequestHandler):
    def reply(self, data, mime='application/json; charset=utf-8', status=200, cookie=None):
        if not isinstance(data,bytes):
            data=json.dumps(data,ensure_ascii=False,default=json_value).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        if mime=='application/octet-stream':
            self.send_header('Content-Disposition','attachment')
        if cookie:
            self.send_header('Set-Cookie',cookie)
        self.end_headers()
        self.wfile.write(data)

    def key(self):
        cookies=SimpleCookie()
        cookies.load(self.headers.get('Cookie',''))
        key=cookies.get(self.server.cookie)
        return key.value if key else None

    def identity(self,expected=None):
        key=self.key()
        user,expires=self.server.sessions.get(key,(None,0))
        if not user or expires<time.time() or expected is not None and str(user)!=str(expected):
            raise PermissionError('请重新登录')
        return user

    def do_GET(self):
        p=urlsplit(self.path)
        try:
            if p.path.startswith('/assets/'):
                asset=ROOT/'assets'/p.path.split('/')[-1]
                if asset.is_file() and asset.suffix in {'.css','.js','.png'}:
                    mime={'.css':'text/css','.js':'text/javascript'}.get(asset.suffix)
                    return self.reply(asset.read_bytes(),mime or mimetypes.guess_type(asset.name)[0])
            if p.path in ('/','/query','/events'):
                return self.reply((ROOT/'studio.html').read_bytes(),'text/html; charset=utf-8')
            q=parse_qs(p.query)
            uid=self.identity(q.get('uid',[None])[0])
            with closing(connect(self.server.path)) as db:
                db.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ')
                db.execute('START TRANSACTION READ ONLY')
                if p.path=='/workspace':
                    return self.reply(workspace(db,uid))
                if p.path=='/detail':
                    return self.reply(detail(db,uid,int(q['id'][0])))
                if p.path=='/file':
                    raw=attachment(db,uid,q['table'][0],int(q['id'][0]))
                    if raw:
                        return self.reply(raw,'application/octet-stream')
            self.reply('资源不存在',status=404)
        except PermissionError as e:
            if p.path=='/workspace' and 'uid' not in q:
                return self.reply(None)
            self.reply(str(e),status=401)
        except DatabaseError as e:
            self.reply(database_message(e),status=500)
        except (KeyError,ValueError,IndexError,TypeError):
            self.reply('资源不可用',status=400)

    def do_POST(self):
        try:
            if self.path not in ('/action','/session','/logout','/password') or self.headers.get_content_type()!='application/json':
                raise ValueError('无效请求')
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<8_000_000:
                raise ValueError('附件最大 5 MB')
            body=json.loads(self.rfile.read(size))
            if not isinstance(body,dict):
                raise ValueError('无效表单')
            if self.path=='/session':
                key=str(body.get('login','')).strip().lower()
                with self.server.lock:
                    now=time.time()
                    failures=[x for x in self.server.failed.get(key,[]) if x>now-60]
                    if len(failures)>=6:
                        raise ValueError('请稍后再试')
                    with closing(connect(self.server.path)) as db:
                        try:
                            uid=accounts.authenticate(db,key,body['password'])
                        except ValueError:
                            self.server.failed[key]=failures+[now]
                            raise
                    self.server.failed.pop(key,None)
                    self.server.sessions.pop(self.key(),None)
                    token=secrets.token_urlsafe(32)
                    self.server.sessions[token]=(uid,now+28800)
                return self.reply('登录成功',cookie=f'{self.server.cookie}={token}; HttpOnly; SameSite=Strict; Path=/')
            if self.path=='/logout':
                self.server.sessions.pop(self.key(),None)
                return self.reply('已退出',cookie=f'{self.server.cookie}=; Max-Age=0; HttpOnly; SameSite=Strict; Path=/')
            if not isinstance(body.get("uid"),int):
                raise PermissionError("请重新登录")
            uid=self.identity(body['uid'])
            if self.path=='/password':
                with self.server.lock, closing(connect(self.server.path)) as db, db:
                    accounts.change_password(db,uid,body['old'],body['password'])
                    for key,(owner,_) in list(self.server.sessions.items()):
                        if owner==uid:
                            self.server.sessions.pop(key,None)
                return self.reply('已保存')
            data=body['data']
            if not isinstance(data,dict):
                raise ValueError('无效表单')
            if '附件' in data:
                name,encoded=data['附件']
                raw=base64.b64decode(encoded,validate=True)
                if not raw or len(raw)>5_000_000 or not isinstance(name,str) or not name:
                    raise ValueError('请选择 1 字节至 5 MB 的文件')
                data['附件']=(name,raw)
            with closing(connect(self.server.path)) as db,db:
                result=flows.apply(db,uid,body['action'],data)
            self.reply(result or '已保存')
        except PermissionError as e:
            self.reply(str(e),status=401)
        except DatabaseError as e:
            self.reply(database_message(e),status=400)
        except (ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError) as e:
            self.reply(str(e) if isinstance(e,ValueError) else '请检查表单字段',status=400)


def prepare_database(path=None):
    """DDL is installed separately. Seed only an empty, installed schema."""
    with closing(connect(path)) as db:
        lock = 'ieee.seed.' + db.execute('SELECT DATABASE()').fetchone()[0]
        if not db.execute('SELECT GET_LOCK(%s,30)',(lock,)).fetchone()[0]:
            raise RuntimeError('初始化超时')
        with db:
            if not db.execute('SELECT 1 FROM 用户 LIMIT 1').fetchone():
                db.run_script(SQL/'06_demo.sql')
            if not db.execute('SELECT 1 FROM 账号 LIMIT 1').fetchone():
                # Support importing 06_demo.sql before starting the application.
                demo_users=db.execute("SELECT 编号,姓名 FROM 用户 ORDER BY 编号").fetchall()
                names='林老师 陈晨 周宁 许舟 苏澄 梁悦 王凯 韩遥 徐然 高远 程知行 陆明'.split()
                if demo_users!=list(enumerate(names,1)) or db.execute('SELECT 1 FROM 竞赛 LIMIT 1').fetchone():
                    raise RuntimeError('数据库初始化不完整，请检查演示数据')
                seed_workspace(db)


def make_server(port,path=None):
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    server.failed={}
    server.lock=threading.Lock()
    server.sessions={}
    server.cookie=f'competition_{server.server_port}'
    server.path=path
    return server


def serve():
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8766)
    parser.add_argument('--open',action='store_true')
    args=parser.parse_args()
    prepare_database()
    try:
        httpd=make_server(args.port)
    except OSError as exc:
        if args.open and exc.errno in (98,10048):
            from urllib.request import urlopen
            url=f'http://127.0.0.1:{args.port}/'
            with urlopen(url,timeout=2) as response:
                if response.read()!=(ROOT/'studio.html').read_bytes():
                    raise exc
            webbrowser.open(url)
            return
        raise
    with httpd as server:
        url=f'http://127.0.0.1:{server.server_port}/'
        print(url,flush=True)
        if args.open:
            webbrowser.open(url)
        server.serve_forever()
