"""Build editable Word and HTML from the same content. Run render.cjs for the PDF."""
from html import escape
from pathlib import Path
from zipfile import ZipFile

from docx import Document
from docx.shared import Pt, Mm
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = '深圳大学数据库系统实验4报告_2024401045_田希睿'
DOC = HERE.parent / (NAME+'.docx')
PAGES = 'https://tiansiri79-cmd.github.io/ieee-competition-management-system/'
REPO = 'https://github.com/tiansiri79-cmd/ieee-competition-management-system.git'
# Original English numbered text, including the template's eight-entity minimum.
english = """I. Objectives:
1. Master database design methods;
2. Understand the relationship and differences among conceptual, logical, and physical data models;
3. Learn to access and operate databases with a programming language, and deepen understanding of front-end/back-end data interaction.
II. Requirements:
1. Select a topic, conduct requirements analysis, and implement a small database application system using a programming language;
2. Complete the database design of a small system and draw the E-R diagram;
3. Convert the E-R diagram into logical and physical data models, export the SQL script, and create the database. The E-R diagram must include at least 8 entities and 7 relationships. Design at least one view, one non-PK/non-FK index, one trigger, and one stored procedure or function. These can be created directly in the DBMS and do not have to be created in the PDM;
4. Consider relational integrity constraints: primary keys, foreign keys, and null constraints;
5. Use MySQL as the database;
6. Any programming language may be used;
7. Assessment focuses on database design and front-end/back-end interaction.A simple, clear GUI is required.
III. Equipment:
Windows, MySQL Community Server 8.0.46, Python 3.12.16, PyMySQL 1.2.4, HTML, CSS, JavaScript, Graphviz 14.1.3, Git (GitHub & Gitee).
IV. Lab Content:
1. Complete the database lab guide requirements and design/implement a small system. Beyond the required items, extra functions may be added. Grading: database design 30, CDM drawing/conversion 20, executable objects 20, front end 20, documentation 10.
2. Attach solutions to key problems, execution results, and screenshots.
3. Optional: record a short video of about 5 minutes to explain and demonstrate your highlights.""".splitlines()
pledge = 'Our team solemnly promises that no dishonest conduct will occur during the project. All consequences of academic misconduct will be borne by our team members.'
signature = 'Signature (handwritten and uploaded digitally):'
fields = [('课程名称','数据库系统'),('实验序号','实验 4'),('实验名称','数据库设计'),
          ('专    业','计算机科学与技术'),('学    号','2024401045'),('姓    名','田希睿')]
date = '实验完成日期：2026年12月25日'
doc = Document()
doc.core_properties.author = '田希睿'
doc.core_properties.title = NAME
section = doc.sections[0]
section.page_width, section.page_height = Mm(210), Mm(297)
section.left_margin = section.right_margin = Mm(22)
section.top_margin = section.bottom_margin = Mm(19)
normal = doc.styles['Normal']
normal.font.name = 'Times New Roman'
normal.font.size = Pt(11)
normal._element.rPr.rFonts.set(qn('w:eastAsia'),'宋体')
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.widow_control = False
normal.paragraph_format.line_spacing = Pt(14)
html = ['''<!doctype html><html lang="zh-CN"><head><link rel="icon" href="data:,"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>深圳大学 · 数据库系统实验 4 · 田希睿</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#e7eaed;color:#111;font:11pt/14pt "Times New Roman",SimSun,serif}
.sheet{width:210mm;height:296mm;padding:19mm 22mm 0;background:white;margin:18px auto;box-shadow:0 4px 20px #13203019}
main{display:flow-root}p{margin:0;white-space:pre-wrap;overflow-wrap:anywhere}a{color:#173f66}
.cover{border-top:1.5pt solid black;text-align:center}.field{font:14pt/26pt SimSun;display:flex;width:140mm;margin:0 auto 13pt;text-align:left}
.field span{width:32mm;white-space:pre}.field b{flex:1;text-align:center;border-bottom:1px solid black;font-weight:400}
.images{display:flex;justify-content:space-around;align-items:center;margin:4pt 0 0}.images img{display:block;width:100%}
table{border-collapse:collapse;width:100%;font-size:12pt}td{border:1px solid black;vertical-align:top;padding:6pt}
@page{size:A4;margin:0}@media print{body{background:white}.sheet{margin:0;box-shadow:none;break-after:page}.sheet:last-child{break-after:auto}}
@media screen and (max-width:800px){.sheet{width:100%;height:auto;margin:6px auto;padding:6vw}.field{width:100%;font-size:13pt}.images{flex-wrap:wrap}}
</style></head><body>''']
page = 0
new_page = False


def start():
    global page, new_page
    if page:
        html.append('</main></div>')
    page += 1
    new_page = page > 1
    html.append('<div class="sheet"><main'+(' class="cover"' if page==1 else '')+'>')


def text(s,size=10.5,line=14,before=0,bold=False,align=0,link=False):
    global new_page
    p=doc.add_paragraph()
    p.alignment=align
    fmt=p.paragraph_format
    fmt.page_break_before=new_page
    new_page=False
    fmt.line_spacing=Pt(line)
    fmt.space_before=Pt(before)
    r=p.add_run(s)
    r.font.size=Pt(size)
    r.bold=bold
    content=escape(s)
    if link:
        content=f'<a href="{content}">{content}</a>'
    align_name=['left','center','right'][align]
    html.append(f'<p style="font-size:{size}pt;line-height:{line}pt;margin-top:{before}pt;text-align:{align_name};font-weight:{700 if bold else 400}">{content}</p>')
    return p


def heading(s):
    text(s,12,17,6,True)


def gallery(names,caption):
    p=doc.add_paragraph()
    p.alignment=1
    p.paragraph_format.space_before=Pt(4)
    p.paragraph_format.line_spacing=1.0
    html.append('<div class="images">')
    width=159/len(names)
    for i,name in enumerate(names):
        img=HERE/'screenshots'/(name+'.png')
        with Image.open(img) as picture:
            assert picture.width>=2000
            picture.verify()
        if i:
            p.add_run('  ')
        p.add_run().add_picture(str(img),width=Mm(width))
        src='docs/report/screenshots/'+img.name
        target='docs/models/'+name+'.svg' if name.endswith('_full') else src
        html.append(f'<a href="{target}" style="width:{width}mm;max-width:100%"><img src="{src}" alt="{name}"></a>')
    html.append('</div>')
    text(caption,9,12,1,align=1)


start()
p=text('深  圳  大  学',22,44,10,True,1)
borders=OxmlElement('w:pBdr')
top=OxmlElement('w:top')
for attr,val in [('val','single'),('sz','12'),('space','10')]:
    top.set(qn('w:'+attr),val)
borders.append(top)
p._p.get_or_add_pPr().append(borders)
text('实     验     报     告',26,48,12,True,1)
html.append('<div style="height:90pt"></div>')
for i,(k,v) in enumerate(fields):
    p=doc.add_paragraph()
    p.alignment=1
    p.paragraph_format.space_before=Pt(90 if i==0 else 13)
    p.paragraph_format.line_spacing=Pt(26)
    p.add_run(k+'：').font.size=Pt(14)
    pad=(36-sum(2 if ord(c)>127 else 1 for c in v))//2
    r=p.add_run(' '*pad+v+' '*pad)
    r.font.size=Pt(14)
    r.underline=True
    html.append(f'<div class="field"><span>{k}：</span><b>{v}</b></div>')
text(date,14,26,180,align=2)

start()
for s in english:
    if s.startswith(('I.','II.','III.','IV.')):
        heading(s)
    else:
        text(s,12,16,2)
heading('1. 选题 10　需求分析与权限')
text('竞赛办维护竞赛库、登记结果、经费差旅与证书并审核学分。学生组队报名、训练、提交作品和申请学分。指导教师审核所带项目，也可作为独立评委评审其他项目。')
text('九项功能依次为竞赛与级别、赛项报名、队伍管理、导师指派、计划与训练、作品与材料、评审与获奖、经费差旅与证书归档、实践学分与经验分享。项目按至少 20 个实体、7 组关系和 3 类角色验收，演示视频时长 4 分 49 秒。',before=3)

start()
heading('2. 概念模型（CDM）')
text('28 个实体、39 组关系。<pi> 标出主标识属性。认定规则 1 → 0..N 实践申请，每份申请只引用一条规则。归档时校验最新作品、报告、答辩材料和获奖证书。')
heading('3. 逻辑模型（LDM）与物理模型（PDM）')
text('成员以队伍、学生为联合主键。差旅以报名、经费联合引用经费表。MySQL 8.0 的 133 个业务列含得分计算列，另有 4 个条件唯一性辅助列。导入 sql/mysql80/schema_mysql80.sql 后比对 INFORMATION_SCHEMA，28 张表、39 组外键及 42 个 CHECK 等均为 0 差异。')
gallery(['cdm_full','ldm_full','pdm_mysql80_full'],'图 1　CDM、LDM、PDM 总图（从左至右）。详图见 docs/models，对应 HTML 图片可放大。')
heading('4. 数据库可执行对象与一致性控制')
text('8 个视图中的“学分认定”只统计已认定份额。13 个显式索引含“每项成果一次”，由可空生成列保证同一成果至多一条有效记录。EXPLAIN 实测，竞赛(学科类别,推免类别) 双等值命中竞赛分类（ref，rows=1），竞赛届次(截止时间) 范围命中届次截止（range，rows=3）。',10,13)
text("31 个触发器中，28 个执行校验，另 3 个记日志或更新阶段。“回避导师”用 SIGNAL SQLSTATE '45000' 拒绝导师自评，实测错误码 1644。sp_review_practice_credit 锁定待审记录并替代旧认定。fn_student_effective_credits(9) 由 2.50 升至 4.50，回滚后恢复 2.50。",10,13,2)
text("EXPLAIN SELECT 编号 FROM 竞赛 WHERE 学科类别='数学建模' AND 推免类别='I类';",9,12,2)
text("EXPLAIN SELECT 截止时间 FROM 竞赛届次 WHERE 截止时间 >= NOW();",9,12)
heading('5. 前后端交互与运行截图')
text('本机由 Python 接收 /session、/workspace、/action 请求，使用参数绑定和 MySQL 事务。在线版沿用相同表单，在浏览器中验证、写入 localStorage，可重置。',10,13)
text(PAGES,10,13,link=True)
gallery(['board','review'],'图 2　竞赛办项目看板与主导师审核。浏览器实测撤回、重提、审批、刷新持久化及重置。')
heading('6. 部署、版本管理与验证')
text('创建空库、导入 DDL、安装 requirements.txt、配置 .env，执行 python studio.py --open。Git 的 github 与 origin 分别指向 GitHub 和 Gitee。verify_studio.py 与 studio_v4/verify_flows.py 在 MySQL 8.0.46 上均为 27/27 PASS。',10,13)
text(REPO,10,13,link=True)

start()
heading('V. Problem Analysis (problems encountered and solutions)')
for s in [
 '1. 历史申请和当前认定共用一张表，直接对成果标识加唯一约束会阻止退回重填。改用 CASE 生成列，非目标状态返回 NULL。测试 12、13、23 验证了重填、去重与高分替代。',
 '2. 两个连接可能同时审批同一申请。过程先用 SELECT … FOR UPDATE 锁定待审行，再复核状态。测试 27 的两个连接只有一个成功，另一个收到已审核提示。测试 13 还验证了事务回滚不会丢失原分。',
 '3. 单独检查经费编号不能阻止甲项目引用乙项目的经费。建立（报名，编号）唯一键，用差旅的（报名，经费）联合引用。测试 14 拒绝跨项目行，允许同项目行。',
 '4. 只在界面过滤导师仍可被直接写入绕过。将回避约束放在专家任务插入前，同时检查主导师与指导指派。测试 08 拒绝导师自评，测试 10 在两位独立评委提交后才完成评审，均分为 88。']:
    text(s,10.5,14,3)
heading('VI. Lab Reflection')
text('将 CDM 转成 LDM 时，我先用“每份申请依赖几条规则”核对关系方向，再确定外键放在申请端。转成 PDM 后，我把历史保留与当前唯一性分开处理。跨连接审批和整笔回滚让我看到，只看界面上的成功提示无法证明数据库一致。后续我会同时检查变更前后的数据、接口响应与刷新后的页面。')
heading('VII. Academic Integrity Statement')
text(pledge,12,15,3)
text(signature,12,16,8)
html.append('<div style="height:47pt"></div>')
sp=doc.add_paragraph()
sp.paragraph_format.line_spacing=Pt(47)
table=doc.add_table(rows=2,cols=1)
table.style='Table Grid'
for i,h in enumerate([184,60]):
    table.rows[i].height=Pt(h)
    cell=table.cell(i,0)
    cell.paragraphs[0].add_run(['Instructor Comments:','Remarks:'][i]).font.size=Pt(12)
    if i==0:
        for label,gap,alignment in [('Grade:',96,0),('Instructor Signature:',9,2),('Year    Month    Day',0,2)]:
            p=cell.add_paragraph()
            p.alignment=alignment
            p.paragraph_format.space_before=Pt(gap)
            p.add_run(label).font.size=Pt(12)
html.append('''<table><tr><td style="height:184pt">Instructor Comments:<div style="margin-top:96pt">Grade:</div>
<div style="text-align:right;margin-top:9pt">Instructor Signature:<br>Year　 Month　 Day</div></td></tr>
<tr><td style="height:60pt">Remarks:</td></tr></table></main></div></body></html>''')
doc.save(DOC)
body='\n'.join(html)+'\n'
(ROOT/'课程设计报告.html').write_text(body,'utf8')
(ROOT/'site/report.html').write_text(body.replace('docs/report/screenshots/','screenshots/').replace('docs/models/','models/'),'utf8')
out=Document(DOC)
content='\n'.join(p.text for p in out.paragraphs)
assert all(s in content for s in [*english,pledge,signature,date,'田希睿','2024401045','计算机科学与技术','V. Problem Analysis','VI. Lab Reflection','VII. Academic Integrity Statement'])
assert len(out.inline_shapes)==5 and len(out.tables[-1].rows)==2
assert all(s in out.tables[-1].cell(0,0).text for s in ['Instructor Comments:','Grade:','Instructor Signature:'])
with ZipFile(DOC) as z:
    assert z.testzip() is None
    assert len([f for f in z.namelist() if f.startswith('word/media/') and f.endswith('.png')])==5
print('PASS DOCX 7 sections, template text, student fields, 5 PNGs, instructor table')
