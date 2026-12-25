"""Build the public demo from an unmodified MySQL fixture. No server secrets are copied."""
import hashlib
import json
from contextlib import closing
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from studio_v4.db import connect, json_value
from studio_v4.flows import ACTIONS, EVENT_OPTIONS

SITE = ROOT/'site'
UI = ROOT/'studio_v4'
meta = json.loads((ROOT/'docs/models/schema_metadata.json').read_text('utf8'))


def export():
    tables = {}
    with closing(connect()) as db:
        db.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ')
        db.execute('START TRANSACTION READ ONLY')
        for item in meta['tables']:
            name = item['table_name']
            pk = next(i['fields'] for i in meta['indexes'] if i['table_name']==name and i['index_name']=='PRIMARY')
            fields = '用户,登录名,岗位' if name=='账号' else '*'
            tables[name] = [dict(row) for row in db.execute(f'SELECT {fields} FROM {name} ORDER BY {pk}')]
    if any(not re.fullmatch(r'IEEE-[0-9]{4}-00[57]',x['证书号']) for x in tables['证书']):
        raise ValueError('仅允许演示证书')
    if any(not re.fullmatch(r'[0-9]{4}',x['届次']) for x in tables['竞赛届次']):
        raise ValueError('仅允许演示届次')
    for a in tables['账号']:
        a['密码'] = 'Demo@2026'
    # Fail closed if non-demo text, accounts or attachments have been added.
    public = [{k:v for k,v in row.items() if k not in ('截止时间','到期日','提交时间','记录时间','变更时间','办理时间','届次','证书号')}
              for rows in tables.values() for row in rows]
    fingerprint = hashlib.sha256(json.dumps(public,sort_keys=True,default=json_value).encode()).hexdigest()
    if fingerprint != '4907afeb9e90c86cd14434102aedbf0d05de64991bac95919401ac031f9127bf' or len(tables['报名'])!=9 or len(tables)!=28:
        raise ValueError('请使用原始九项目演示库，禁止发布自定义资料 '+fingerprint)
    return json.dumps(dict(tables=tables, actions=ACTIONS, options=EVENT_OPTIONS),
                      ensure_ascii=False,indent=2,default=json_value)+'\n'


def write(file, text):
    (SITE/file).write_text(text,encoding='utf8',newline='\n')


def build():
    SITE.mkdir(exist_ok=True)
    write('demo_seed.json',export())
    shutil.copytree(UI/'assets',SITE/'assets',dirs_exist_ok=True)
    for path in (ROOT/'docs/models').glob('*'):
        if path.suffix in ('.svg','.pdf'):
            (SITE/'models').mkdir(exist_ok=True)
            shutil.copyfile(path,SITE/'models'/path.name)
    html=(UI/'studio.html').read_text('utf8').replace('/assets/','./assets/')
    html=html.replace('href="/"','href="./index.html"').replace('href="/events"','href="?page=events"').replace('href="/query"','href="?page=query"')
    html=html.replace('仅供本机演示','公开样例，请勿使用真实密码或资料').replace('选择演示身份','点击身份直接登录')
    write('index.html',html.replace('<body>','''<body>
<aside class="demo-bar"><span>GitHub Pages 在线交互演示 · 浏览器本地存储</span>
<a href="report.html" target="_blank">实验报告</a>
<a href="models/cdm_full.svg" target="_blank">CDM</a>
<a href="models/ldm_full.svg" target="_blank">LDM</a>
<a href="models/pdm_mysql80_full.svg" target="_blank">PDM</a>
<button id="resetDemo">重置演示数据</button></aside>'''))
    css=(UI/'assets/studio.css').read_text('utf8')
    write('assets/studio.css',css+"""
.demo-bar{display:flex;gap:16px;flex-wrap:wrap;align-items:center;background:#eaf2ff;padding:7px 4vw;font-size:13px;color:#24477b}
.demo-bar span{margin-right:auto}.demo-bar a,.demo-bar button{color:#144caa;font-weight:600}
.demo-bar button{background:white;border:1px solid #c1d4f4;border-radius:6px;padding:5px 10px;font-size:13px}
#gate{min-height:calc(100dvh - 45px)}#demo button:nth-child(n){grid-column:span 2;padding:10px}
@media(max-width:650px){.demo-bar{gap:9px}.demo-bar span{width:100%}#demo button:nth-child(n){grid-column:span 3}}
""")
    common=(UI/'assets/common.js').read_text('utf8')
    common=re.sub(r'export async function request.*?\n}',"export {request} from '../static_backend.js'\nimport {request} from '../static_backend.js'",common,flags=re.S)
    write('assets/common.js',common.replace('href="/file?', 'href="#file?'))
    js=(UI/'assets/studio.js').read_text('utf8')
    js=js.replace("location.replace('/')","location.replace('./index.html')")
    js=js.replace('const path=location.pathname',"""const path='/'+(new URLSearchParams(location.search).get('page')||'')""")
    js=js.replace("""$('nav a[href="'+path+'"]')""","""document.querySelectorAll('nav a')[path==='/events'?1:path==='/query'?2:0]""")
    js=re.sub('const demos=.*',"""const demos=[['admin','竞赛办管理员','林老师'],['T003','主导师','周宁'],['S1002','学生队长','陈晨'],['S1004','学生队员','许舟'],['T011','导师 / 评委','程知行'],['T012','独立评委','陆明']]""",js)
    write('assets/studio.js',js.replace("password.value='Demo@2026'","password.value='Demo@2026'\n    form.requestSubmit()"))
    report=(ROOT/'课程设计报告.html').read_text('utf8')
    write('report.html',report.replace('docs/models/','models/').replace('docs/report/screenshots/','screenshots/'))
    for img in (ROOT/'docs/report/screenshots').glob('*.png'):
        (SITE/'screenshots').mkdir(exist_ok=True)
        shutil.copyfile(img,SITE/'screenshots'/img.name)


if __name__=='__main__':
    build()
