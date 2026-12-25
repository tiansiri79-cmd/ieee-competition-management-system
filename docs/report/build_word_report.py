"""Build editable Word and HTML from the same content. Run render.cjs for the PDF."""
import base64
import json
import shutil
from html import escape
from pathlib import Path
from zipfile import ZipFile

from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import RGBColor
from docx.shared import Pt, Mm
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = '深圳大学数据库系统实验4报告_2024401045_田希睿'
DOC = HERE.parent / (NAME+'.docx')
PAGES = 'https://tiansiri79-cmd.github.io/ieee-competition-management-system/'
REPO = 'https://github.com/tiansiri79-cmd/ieee-competition-management-system'
review_links = [('项目源码  ·  GitHub', REPO), ('在线交互演示  ·  GitHub Pages', PAGES)]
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
section.different_first_page_header_footer = True
section.footer_distance = Mm(9)
footer = section.footer.paragraphs[0]
footer.alignment = 1
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'), 'PAGE')
footer._p.append(field)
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
body{counter-reset:sheet}.sheet{position:relative;counter-increment:sheet}
.sheet:not(:first-child)::after{content:counter(sheet);position:absolute;bottom:8mm;left:0;right:0;text-align:center;font-size:10pt}
.sheet{width:210mm;height:296mm;padding:19mm 22mm 0;background:white;margin:18px auto;box-shadow:0 4px 20px #13203019}
main{display:flow-root}p{margin:0;white-space:pre-wrap;overflow-wrap:anywhere}a{color:#173f66}
.cover{border-top:1.5pt solid black;text-align:center}.field{font:14pt/26pt SimSun;display:flex;width:140mm;margin:0 auto 13pt;text-align:left}
.field span{width:32mm;white-space:pre}.field b{flex:1;text-align:center;border-bottom:1px solid black;font-weight:400}
.review{width:148mm;max-width:100%;margin:32pt auto 0;padding:9pt 13pt;background:#eff6fc;border:1pt solid #9ebbd4;border-left:3pt solid #275c88;text-align:left;color:#183e61;print-color-adjust:exact}
.review b,.review a{display:block;line-height:16pt;overflow-wrap:anywhere}
.review b{font-size:11.5pt}.review a{font-size:11pt;color:#114f84}.review a+b{margin-top:6pt}
.figure{display:block;max-width:100%;margin:6pt auto 0}.figure img{width:100%;display:block}
.data{table-layout:fixed;margin:4pt 0}.data td{font:inherit;padding:var(--gap) 4pt;vertical-align:middle;overflow-wrap:anywhere;border:.6pt solid #8c9da9}.data tr:nth-child(odd){background:#f3f6f8}.data tr:first-child{font-weight:bold;background:#dce8f0}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font-family:Consolas,SimSun,monospace;margin:5pt 0;padding:3pt 6pt;background:#edf3f7}
table{border-collapse:collapse;width:100%;font-size:12pt}td{border:1px solid black;vertical-align:top;padding:6pt}
@page{size:A4;margin:0}@media print{body{background:white}.sheet{margin:0;box-shadow:none;break-after:page}.sheet:last-child{break-after:auto}}
@media screen and (max-width:800px){.sheet::after{display:none}.sheet{width:100%;height:auto;margin:6px auto;padding:6vw}.field{width:100%;font-size:13pt}}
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


def word_link(p, url, size):
    link = OxmlElement('w:hyperlink')
    link.set(qn('r:id'), p.part.relate_to(url, RT.HYPERLINK, is_external=True))
    run = p.add_run(url)
    run.font.size = Pt(size)
    run.font.underline = True
    run.font.color.rgb = RGBColor.from_string('114F84')
    link.append(run._r)
    p._p.append(link)


def text(s,size=10.5,line=14,before=0,bold=False,align=0,link=False):
    global new_page
    p=doc.add_paragraph()
    p.alignment=align
    fmt=p.paragraph_format
    fmt.page_break_before=new_page
    new_page=False
    fmt.line_spacing=Pt(line)
    fmt.space_before=Pt(before)
    content=escape(s)
    if link:
        word_link(p,s,size)
        content=f'<a href="{content}">{content}</a>'
    else:
        r=p.add_run(s)
        r.font.size=Pt(size)
        r.bold=bold
    align_name=['left','center','right'][align]
    html.append(f'<p style="font-size:{size}pt;line-height:{line}pt;margin-top:{before}pt;text-align:{align_name};font-weight:{700 if bold else 400}">{content}</p>')
    return p


def heading(s):
    text(s,12,17,6,True)


evidence = json.loads((HERE/'evidence.json').read_text('utf8'))
assert evidence['version']=='8.0.46'
assert len(evidence['parity'])==2 and all(
    line.endswith('tables=28, columns=137, foreign_keys=39, indexes=75, checks=42, views=8, triggers=31, routines=2, parameters=6, explicit_indexes=13 0 mismatches')
    for line in evidence['parity'])
assert evidence['replacement']==[[4,6,'已替代',1],[5,8,'已认定',1]]
assert evidence['function']==[['2.50','3.50'],['4.50','3.50'],['2.50','3.50']]
meta = json.loads((ROOT/'docs/models/schema_metadata.json').read_text('utf8'))
shots = HERE/'screenshots'
figures = []


def sql_file(n):
    return next((ROOT/'sql/mysql80').glob(f'{n:02}_*.sql')).read_text('utf8')


def shade(element, color):
    fill = OxmlElement('w:shd')
    fill.set(qn('w:fill'),color)
    element.append(fill)


def title(label):
    start()
    text(label,15,22,0,True)


def prose(s):
    text(s,11,17,6)


def sub(s):
    text(s,11.5,17,10,True)


def grid(headers, widths, rows, size=10, gap=3):
    """Create native editable cells and the matching fixed-layout HTML table."""
    assert sum(widths)==166 and len(widths)==len(headers)
    t=doc.add_table(rows=0,cols=len(widths))
    t.autofit=False
    t.style='Table Grid'
    for col,mm in zip(t.columns,widths):
        col.width=Mm(mm)
    html.append(f'<table class="data" style="font-size:{size}pt;line-height:{size+3}pt;--gap:{gap}pt"><colgroup>')
    html.extend(f'<col style="width:{w/166*100}%">' for w in widths)
    html.append('</colgroup>')
    for i,values in enumerate([headers,*rows]):
        assert len(values)==len(widths)
        row=t.add_row()
        row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        html.append('<tr>')
        for cell,val,width in zip(row.cells,values,widths):
            cell.width=Mm(width)
            if not i or i%2==0:
                shade(cell._tc.get_or_add_tcPr(),'DCE8F0' if not i else 'F3F6F8')
            p=cell.paragraphs[0]
            fmt=p.paragraph_format
            fmt.space_before=fmt.space_after=Pt(gap)
            fmt.line_spacing=Pt(size+3)
            r=p.add_run(str(val))
            r.font.size=Pt(size)
            r.bold=not i
            html.append('<td>'+escape(str(val))+'</td>')
        html.append('</tr>')
    html.append('</table>')


def code(s, size=10):
    s=s.strip()
    p=doc.add_paragraph()
    fmt=p.paragraph_format
    fmt.line_spacing=Pt(size+3)
    fmt.space_before=fmt.space_after=Pt(5)
    fmt.left_indent=Pt(6)
    shade(p._p.get_or_add_pPr(),'EDF3F7')
    r=p.add_run(s)
    r.font.name='Consolas'
    r.font.size=Pt(size)
    html.append(f'<pre style="font-size:{size}pt;line-height:{size+3}pt">{escape(s)}</pre>')


def figure(name, caption, width=165):
    figures.append(name)
    img=shots/(name+'.png')
    with Image.open(img) as im:
        assert im.width>=1250
        im.verify()
    para=doc.add_paragraph()
    para.alignment=1
    para.paragraph_format.space_before=Pt(6)
    para.paragraph_format.line_spacing=1.0
    shape=para.add_run().add_picture(str(img),width=Mm(width))
    shape._inline.docPr.set('descr',caption)
    src='docs/report/screenshots/'+img.name
    target='docs/models/'+name+'.svg' if (ROOT/'docs/models'/(name+'.svg')).exists() else src
    html.append(f'<a class="figure" href="{target}" style="width:{width}mm"><img src="{src}" alt="{escape(caption)}"></a>')
    text('图 '+str(len(figures))+'　'+caption,9.5,14,3,align=1)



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

# Use a native table and external hyperlinks so the cover remains editable.
doc.add_paragraph().paragraph_format.line_spacing = Pt(32)
panel = doc.add_table(rows=1, cols=1)
panel.autofit = False
panel.alignment = 1
panel.columns[0].width = Mm(148)
cell = panel.cell(0,0)
cell.width = Mm(148)
props = cell._tc.get_or_add_tcPr()
edges = OxmlElement('w:tcBorders')
for side in ('top','left','bottom','right'):
    edge = OxmlElement('w:'+side)
    edge.set(qn('w:val'), 'single')
    edge.set(qn('w:sz'), '24' if side=='left' else '8')
    edge.set(qn('w:color'), '275C88' if side=='left' else '9EBBD4')
    edges.append(edge)
props.append(edges)
shade(props,'EFF6FC')
html.append('<div class="review">')
for i,(label,url) in enumerate(review_links):
    p = cell.add_paragraph() if i else cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(6 if i else 9)
    p.paragraph_format.left_indent = Pt(7)
    p.paragraph_format.line_spacing = Pt(16)
    r = p.add_run(label)
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = RGBColor.from_string('183E61')
    p = cell.add_paragraph()
    p.paragraph_format.left_indent = Pt(7)
    p.paragraph_format.line_spacing = Pt(16)
    if i:
        p.paragraph_format.space_after = Pt(9)
    word_link(p,url,11)
    html.append(f'<b>{escape(label)}</b><a href="{url}">{url}</a>')
html.append('</div>')
text(date,14,26,54,align=2)

start()
for s in english:
    if s.startswith(('I.','II.','III.','IV.')):
        heading(s)
    else:
        text(s,12,16,2)
heading('1. 选题 10　需求分析与角色权限')
prose('IEEE 荣誉班竞赛管理以一次报名为主线。一个队伍可以有多名成员，报名后会陆续产生训练、作品、评审、经费和获奖记录。最后需要回答两个问题：谁有权推进当前阶段？同一成果跨届获奖后，每位学生应计多少学分？')
prose('本项目按至少 20 个实体、7 组关系和 3 类角色验收。实际设计含 28 个实体、39 组关系。演示视频时长 4 分 49 秒。')

title('1.1　角色、权限与九项基础功能')
prose('登录账号只确定基本身份。系统还要检查用户与当前报名的关系。例如，同一教师既可以担任某队的主导师，也可以受邀评审另一队的作品。')
sub('表 1　角色权限与限制')
grid(['角色','可办理的业务','权限边界'],[25,71,70],[
    ['竞赛办','维护竞赛与赛项，分派评委，登记结果、经费和证书，审核学分。','可查看全部项目，不能代替队长提交申请，也不能代评委打分。'],
    ['学生','创建队伍、训练、提交作品与归档材料，查看本人履历与学分。','仅访问所在队伍。只有队长可改名单、提交或撤回报名、分配学分。'],
    ['指导教师','主导师审核报名，指导教师制定计划，受邀评委提交分项评分。','仅查看指导项目。盲评只展示匿名任务与作品，导师须回避本队。']
],10.5,4)
sub('表 2　业务入口与回归用例对照')
grid(['编号','功能','操作与验收依据','测试'],[15,44,85,22],[
    ['01','竞赛与级别','按级别、推免类别和学科筛选，编辑后重连核验。','19–21'],
    ['02','赛项与报名','设置届次、报名截止时间、人数上下限与限定班级。','02、05'],
    ['03','队伍组建','队长按学号管理成员，提交后冻结名单。','03–05'],
    ['04','教师指派','主导师通过后自动加入指导名单，禁止自评。','06、08'],
    ['05','计划与训练','教师制定计划，学生在项目内提交训练日志。','07'],
    ['06','作品与材料','按提交次序保留版本，分派后锁定最新作品。','07–08'],
    ['07','评审与获奖','全体评委完成后算均分，再登记奖项与证书。','09–11'],
    ['08','经费差旅与归档','差旅引用本项目经费，归档核验三类材料和证书。','11、14'],
    ['09','学分与经验','核验成员分配，跨届只计最高值，分享参赛经验。','12–15']
],10,4)
prose('三个顶层页面分别承担项目办理、竞赛检索和查询统计。项目详情将基本信息、备赛记录、作品评审、经费差旅与成果归档放在同一报名下。')

title('2. 概念模型（CDM）')
prose('先识别需要独立保存的事实，再决定实体间的联系。队伍描述人员组合，报名描述一次参赛行为，作品记录一次提交的内容。三者具有不同的标识和生命周期。')
figure('cdm_full','概念模型总览。七个主题共 28 个实体、39 组联系。')
sub('图例与阅读路径')
prose('深色标题下逐行列出实体属性。<pi> 表示主标识符，多行标记表示共同标识。浅色节点引用同编号的父实体。沿连线从父实体读向子实体，1 表示恰好一个，0..1 表示至多一个，0..N 表示零个或多个。')
grid(['主题','实体范围','需要回答的问题'],[39,72,55],[
    ['身份与账号','用户、学生、教师、账号','一个账号对应谁？'],
    ['竞赛与赛项','竞赛级别、竞赛、竞赛届次、赛项','本届何时截止？'],
    ['组队与申报','队伍、成员、报名、指导指派','谁能提交和审批？'],
    ['备赛与材料','备赛计划、训练记录、作品、提交材料','哪一版可以归档？'],
    ['盲评与获奖','专家任务、评审、奖项、证书','谁评了哪一版？'],
    ['经费与过程留痕','经费、差旅、状态历史、申报历史','经费归属和操作人是谁？'],
    ['学分与经验','认定规则、实践申请、实践分配、经验','谁获得多少有效学分？']
],9.5,2)
prose('总图用于定位主题。以下三页逐一展开报名、评审和学分。HTML 版可点击图片打开矢量图。')

title('2.1　队伍、成员与申报')
figure('cdm_03','组队与申报。成员和指导指派分别记录两类多对多联系。')
sub('从成员标识到队长约束')
prose('同一位学生可以跨届参赛。单靠学号无法区分参赛记录，因此成员以队伍和学生共同标识。成员的角色说明谁有权代表全队提交。条件唯一索引限制每队至多一名队长，创建报名时再检查至少有一名队长。')
prose('一个队伍可以暂时没有报名，最多对应一条报名。每份报名必须指定一个赛项和一位主导师。主导师审批通过后，系统把该教师加入指导指派，竞赛办还可追加其他教师。')
sub('操作验证')
prose('测试 04 让同一学生在同届的另一赛项再次建队。报名被拒绝，之前插入的队伍和队长记录随事务回滚。测试 05 则验证截止前撤回、恢复名单编辑和退回后重提。')

title('2.2　独立评审、奖项与证书')
figure('cdm_05','盲评与获奖。评委任务绑定具体作品，每项任务最多产生一份评分。')
prose('专家任务关联报名、教师和作品。导师须回避所指导的项目。首份评分提交后，系统禁止再增加评委，避免评审过程中改变分母。')
prose('每项任务只能提交一次评分。测试 09 验证一人完成时项目仍为“已提交”，测试 10 中两份得分分别为 86 和 90，均分为 88。最后一份评分触发阶段变更。')
prose('报名至多有一条奖项记录。未获奖项目仍可归档，获奖项目还须有证书。两类项目都要补齐最新作品、参赛报告与答辩材料。')

title('2.3　认定规则、申请与成员份额')
figure('cdm_07','认定规则 1 → 0..N 实践申请。箭头从规则指向申请。')
sub('规则如何与申请关联')
prose('一条规则可以暂未使用，也可以适用于多份申请。每份申请必须引用一条规则，因此“规则”是实践申请中的非空外键。审核人可以为空，因为提交时还未审批。')
prose('队长提交成果标识和全体成员的分配值，系统按百分之一学分保存。竞赛办核对证书、人员及合计。示例项目 7 的标准是 6 分，学生 6 和学生 9 分别获得 3.50 分和 2.50 分。')
prose('同一成果跨届获奖时，旧认定在新申请获批前仍生效。被替代的记录继续保留，便于解释学生累计学分的变化。')

title('3. 逻辑模型（LDM）与 MySQL 8.0 物理模型')
prose('逻辑模型把联系落实为可核查的键。PK 标识一行，FK 引用父关系，AK 标记候选键，NN 表示 NOT NULL。同一表内重复出现的相同键号表示一组复合键。')
figure('ldm_full','逻辑模型全图。28 个关系保留业务属性与完整性约束。')
sub('表 3　从概念联系到关系模式')
grid(['业务关系','逻辑键','约束效果'],[40,58,68],[
    ['用户与账号','账号.用户同时是 PK 和 FK','一个用户至多拥有一个登录账号。'],
    ['队伍与学生','成员 PK（队伍，学生）','同一学生不能重复加入同一队伍。'],
    ['教师与项目','指导指派 PK（报名，教师）','允许多人指导，同一指派不能重复。'],
    ['任务与评分','评审.任务为 AK','同一评委任务不能重复打分。'],
    ['规则与申请','实践申请.规则为 FK、NN','一条规则对应零至多份申请。'],
    ['申请与学生','实践分配 PK（申请，学生）','每位成员在一份申请中只有一个份额。']
],10,3)
prose('关系转换保留了 133 个业务属性。评审得分可由分项成绩确定，在逻辑层标记为计算值。后续为实现条件唯一性增加的 4 个辅助列只出现在物理层。')

title('3.1　逻辑模型局部图：竞赛与届次')
figure('ldm_02','赛项通过竞赛与届次两个字段引用同一届的报名条件。')
prose('竞赛名称、主办单位和参赛指引属于竞赛本身。截止时间随届次改变，因此以（竞赛，届次）作为竞赛届次的联合主键。新增一届只需新建届次和赛项，无需复制整份竞赛介绍。')
prose('同一届可以开设多个赛项，候选键（竞赛，届次，名称）避免重复设置同名赛项。人数上下限和限定班级保存在赛项内，在报名提交与导师通过时复核。')
sub('外键与关系基数的区别')
prose('外键从子表字段引用父表主键。图中的业务联系按父到子阅读，例如一届可以设置多个赛项，而每个赛项只属于一届。')

title('3.2　MySQL 8.0 物理模型（PDM）')
prose('数据库使用 InnoDB、utf8mb4 与严格模式。独立编号使用 INT AUTO_INCREMENT，共享用户标识和联合主键不另行自增。UQ 表示唯一索引，黄色单元格表示生成列。')
figure('pdm_mysql80_full','物理模型全图。137 列中有 133 个业务列和 4 个条件唯一性辅助列。')
sub('表 4　物理类型与存储理由')
grid(['对象','MySQL 定义','选择依据'],[39,58,69],[
    ['账号凭据','BINARY(16)、BINARY(32)','分别存储随机盐与派生摘要。'],
    ['提交材料、证书','MEDIUMBLOB','应用限制单件不超过 5,000,000 字节。'],
    ['到期日、截止时间','DATE、DATETIME','截止时间按东八区判断，日志存 UTC。'],
    ['金额分、百分值','INT','按分或百分之一学分计算，避免浮点累积误差。'],
    ['评审.得分','INT … STORED','由三项成绩计算，入库时保存结果。'],
    ['认定成果','VARCHAR(80) … VIRTUAL','仅在已认定状态生成参与唯一校验的值。']
],10,3)
prose('生成列分别承担计算和约束职责。应用只提交原始分项、角色与状态，无需另写维护得分和唯一键的更新逻辑。')

title('3.3　物理模型局部图：作品与评审')
figure('pdm_mysql80_05','专家任务和评审的联合外键保证项目、版本与任务一致。')
prose('专家任务以（报名，作品）引用作品的复合唯一键。评审同时引用（任务，报名，作品），因此不能拿一个真实任务编号给另一项目或旧版本打分。')
sub('得分生成表达式　/　01_tables.sql')
code(next(s.strip().rstrip(',') for s in sql_file(1).splitlines() if '得分 INT' in s))
prose('创新和技术各占 40%，展示占 20%。以 100、80、70 为例，加权后为 86 分。分项各自限制在 0 到 100 之间，非负整数先加 5 再整除 10，实现四舍五入。')

title('3.4　28 张表的键与约束核对')
prose('表 5 按主题列出主键、外键字段组、CHECK 数量和生成列。括号内的多列合计为一个外键。辅助列和得分均由数据库生成。')
groups = [
    ('身份','用户 学生 教师 账号'),('竞赛','竞赛级别 竞赛 竞赛届次 赛项'),
    ('申报','队伍 成员 报名 指导指派'),('备赛','备赛计划 训练记录 作品 提交材料'),
    ('评审','专家任务 评审 奖项 证书'),('留痕','经费 差旅 状态历史 申报历史'),
    ('认定','认定规则 实践申请 实践分配 经验')]
schema=[]
for group,names in groups:
    for name in names.split():
        pk=next(i['fields'] for i in meta['indexes'] if i['table_name']==name and i['index_name']=='PRIMARY')
        refs=[i['child_columns'] for i in meta['foreign_keys'] if i['table_name']==name]
        fk='、'.join('('+x+')' if ',' in x else x for x in refs)
        checks=sum(c['constraint_name'].startswith(name+'_chk_') for c in meta['checks'])
        generated='、'.join(c['column_name'] for c in meta['columns'] if c['table_name']==name and c['generation_expression'])
        schema.append([group,name,pk,fk or '—',checks,generated or '—'])
assert len(schema)==28 and sum(r[4] for r in schema)==42
grid(['主题','表名','PK','FK 字段组','CHECK','生成列'],[14,22,23,55,16,36],schema,9,1.25)
sub('表 6　INFORMATION_SCHEMA 比对结果')
grid(['对象来源','表 / 列','FK / CHECK','视图 / 显式索引','触发器 / 例程','差异'],[32,23,28,32,28,23],
     [['合并脚本空库','28 / 137','39 / 42','8 / 13','31 / 2',0],
      ['已部署演示库','28 / 137','39 / 42','8 / 13','31 / 2',0]],9,2)
text('metadata.py --deployed 两次比对均为 0 mismatches。75 个索引包含主键、约束及外键支撑索引，13 个显式索引按 02_indexes.sql 单独识别。',10,14,4)

title('4. 数据库可执行对象与一致性控制')
sub('4.1　视图：只汇总当前有效的分配')
view='CREATE VIEW 学分认定'+sql_file(3).split('CREATE VIEW 学分认定')[1].split(';')[0]+';'
code(view.replace('f.百分值/100.0','\n        f.百分值/100.0').replace(' JOIN 奖项','\n JOIN 奖项')+
     '\n\nSELECT 报名,成果标识,学生,标准,核定学分 FROM 学分认定 ORDER BY 学生;')
grid(['报名','成果标识','学生','标准','核定学分'],[22,45,25,30,44],evidence['view'])
prose('项目 7 的两条记录都显示团队标准 6。统计个人学分时须累加核定学分，不能重复相加标准。视图的状态条件排除了待审、已退回和已替代记录。')
sub('4.2　由生成列实现“每项成果一次”')
col=next(s.strip().rstrip(',') for s in sql_file(1).splitlines() if '认定成果 VARCHAR' in s)
indexes=sql_file(2)
code('-- 实践申请表中的列定义（节选）\n'+col.replace(' AS (',' AS\n  (')+'\n'+
     next(s for s in indexes.splitlines() if '每项成果一次' in s))
prose('只有已认定记录产生非空键。相同成果再次进入已认定时触发唯一性冲突，其他状态仍能保留多行。测试 13 直接尝试重复认定，数据库拒绝了该写入。')
sub('4.3　独立业务索引与执行计划')
code(indexes[indexes.index('CREATE INDEX 竞赛分类'):].replace('\n\n','\n')+
     '\n'+'\n'.join('EXPLAIN '+s+';' for s,_ in evidence['plans']))
grid(['table','type','key','key_len','rows','Extra'],[24,18,24,20,15,65],[list(r.values()) for _,r in evidence['plans']],9.5,3)
prose('第一条查询按学科和推免类别等值匹配，第二条按截止时间做范围扫描。两条语句均未强制指定索引。rows 为本次优化器估算值，随演示数据和执行日期变化。')

title('4.4　触发器与学生有效学分函数')
prose('31 个触发器中，28 个校验业务条件，共有 30 处 SIGNAL。另 3 个分别写入初始日志、记录状态变化和自动完成评审。下面两段定义分别来自 04_triggers.sql 和 05_routines.sql。')
sub('导师回避：先检查指导指派和主导师，再允许写入专家任务')
trigger='CREATE TRIGGER 回避导师'+sql_file(4).split('CREATE TRIGGER 回避导师')[1].split('END$$')[0]+'END$$'
code('DELIMITER $$\n'+trigger.replace(' AND 教师=NEW.教师','\n             AND 教师=NEW.教师').replace(' AND 主导师=NEW.教师','\n             AND 主导师=NEW.教师')+'\nDELIMITER ;')
code('INSERT INTO 专家任务(报名,教师,作品)\nSELECT 3,11,MAX(编号) FROM 作品 WHERE 报名=3;')
grid(['测试条件','错误号','SQLSTATE','MySQL 返回消息'],[64,24,28,50],
     [['项目 3 的主导师 11 申请评审',evidence['trigger'][0],'45000',evidence['trigger'][1]]])
sub('累计学分：仅对当前学生的有效记录求和')
routine=sql_file(5)
fn='CREATE FUNCTION'+routine.split('CREATE FUNCTION')[1].split('END$$')[0]+'END$$'
code('DELIMITER $$\n'+fn.replace(' FROM 学分认定','\n            FROM 学分认定')+'\nDELIMITER ;')
prose('学生登录时，工作区通过该函数取得个人有效学分。没有认定记录时返回 0.00。下列实测在新建演示库中执行，以学生 6 作为对照。')
query='SELECT fn_student_effective_credits(9), fn_student_effective_credits(6);'
code("START TRANSACTION;\n"+query+"\nCALL sp_review_practice_credit(1,1,'通过','核实');\n"+query+"\nROLLBACK;\n"+query)
grid(['读取时点','学生 9','学生 6'],[80,43,43],[[label,*r] for label,r in zip(['审批前','通过后，尚未提交','执行 ROLLBACK 后'],evidence['function'])],10,2)
prose('学生 9 的学分从 2.50 升至 4.50，回滚后恢复 2.50。学生 6 在三个时点均为 3.50。')

title('4.5　存储过程：审核与替代')
prose('下列定义取自 05_routines.sql，仅调整空白并省略注释。调用方控制事务边界。过程锁定待审申请，检查已有认定和成员资格，在一次 UPDATE 中按顺序切换两条记录。')
proc='CREATE PROCEDURE'+routine.split('CREATE PROCEDURE')[1].split('END$$')[0]+'END$$'
proc='\n'.join(line.rstrip() for line in proc.splitlines() if line.strip() and not line.lstrip().startswith('--'))
proc=proc.replace(' WHERE 用户=p_reviewer_id','\n                      WHERE 用户=p_reviewer_id').replace(' WHERE 申请=v_previous','\n                           WHERE 申请=v_previous').replace(" SET MESSAGE_TEXT", "\n            SET MESSAGE_TEXT")
code('DELIMITER $$\n'+proc+'\nDELIMITER ;',9.5)
prose('ORDER BY 让旧申请先变为“已替代”，释放唯一键。若新申请的证书、分配总额或成员名单未通过核定实践分触发器的检查，整条更新失败，旧认定继续有效。')

title('4.6　存储过程的执行、回滚与并发证据')
sub('实验 A　同一成果跨届申报更高分')
prose('测试 13 先认定一个 6 分成果，再由同一队长以带空格和不同大小写的标识申请 8 分。后端规范化后两份申请的成果标识均为 sample01。下列调用在隔离测试库内执行。')
code("""SELECT SUM(核定学分) FROM 学分认定 WHERE 成果标识='sample01';
START TRANSACTION;
CALL sp_review_practice_credit(5,1,'通过','回滚测试');
SELECT SUM(核定学分) FROM 学分认定 WHERE 成果标识='sample01';
ROLLBACK;
SELECT SUM(核定学分) FROM 学分认定 WHERE 成果标识='sample01';""")
grid(['操作阶段','当前有效团队分','观察结果'],[48,38,80],[
    ['较高分申请待审',6,'旧认定继续计分。'],
    ['事务内批准新申请',8,'本连接读到较高分。'],
    ['主动回滚',6,'旧认定恢复，学生 2 仍为 3.25 分。'],
    ['再次批准并提交',8,'有效份额各 4 分，合计 8 分。']])
sub('表 7　提交后按申请编号读取的实际记录')
code("""SELECT x.编号, r.学分, x.状态, x.审核人
FROM 实践申请 x JOIN 认定规则 r ON x.规则=r.编号
WHERE x.成果标识='sample01' ORDER BY x.编号;""")
grid(['申请编号','团队标准','最终状态','审核人'],[40,40,46,40],evidence['replacement'])
sub('实验 B　两个连接同时审批同一申请')
prose('另选仍待审核的申请 1。两个连接到达同一同步点后各自开启事务，并执行相同的 CALL。表中 A、B 为本次连接标识，哪一方首先获得锁取决于调度。')
code("CALL sp_review_practice_credit(1,1,'通过','并发审核');")
grid(['连接','执行结果或错误号','返回消息或最终状态'],[25,57,84],evidence['concurrency'])
prose('两次执行只有一次提交。后到的连接在取得行锁后重新判断“待审核”条件，不能覆盖第一次审批的意见。两项实验都使用临时库，结束后自动清理。')

title('5. 前后端交互与运行截图')
sub('5.1　竞赛办工作区与两种运行方式')
figure('board','竞赛办工作区。浏览器在初始演示数据下显示项目看板和角色待办。')
grid(['运行方式','入口与数据路径'],[31,135],[
    ['本机模式','http://127.0.0.1:8766/　Python 处理 /session、/workspace 和 /action 请求。PyMySQL 连接 MySQL 8.0.46，执行权限校验和数据库事务。'],
    ['在线演示','GitHub Pages 加载 demo_seed.json。浏览器使用本地交互模块处理请求，数据保存在 localStorage，可一键恢复初始九个项目。']
],10,3)
text(PAGES,10.5,15,5,link=True)
text('图 9 至图 11 由 Playwright 在本机静态服务上截取。上方链接为 Pages 发布目标。',10,14,4)

title('5.2　主导师审批与实践学分审核')
prose('学生队长 S1002 在项目 1 撤回申请后重新提交。主导师 T003 登录并填写意见。通过后页面显示“备赛中”，刷新仍保持该状态。')
figure('review','主导师审批。T003 对“智能感知终端”填写通过意见。',138)
prose('项目 5 的审核页同时显示成果标识、两位成员的份额和证书下载入口。竞赛办核对总额后通过申请。浏览器测试随后检查详情中的“已认定”状态。')
figure('credit','竞赛办审核项目 5。界面展示分配明细、证明材料和审批意见。',138)

title('6. 部署流程、版本管理与回归测试')
sub('6.1　Windows 环境与建库顺序')
prose('在本机启动 MySQL Community Server 8.0.46，监听 127.0.0.1:3306。创建 utf8mb4 空库 ieee_competition，分开配置应用与测试账号。应用账号只获得业务库读写和 EXECUTE，测试账号仅管理 ieee_test_ 前缀的隔离库。')
sub('表 8　sql/mysql80/ 导出文件')
grid(['脚本','内容与执行顺序'],[58,108],[
    ['01_tables.sql','先建立 28 张 InnoDB 表、父键、外键和 CHECK。'],
    ['02_indexes.sql','完成报名作品索引命名，建立条件唯一与查询索引。'],
    ['03_views.sql','创建 8 个视图，供业务查询和触发器使用。'],
    ['04_triggers.sql','建立 31 个触发器，维护资格、状态及历史记录。'],
    ['05_routines.sql','创建 1 个存储过程与 1 个存储函数。'],
    ['schema_mysql80.sql','合并 01 至 05。空库导入时与分卷方式二选一。'],
    ['06_demo.sql','可选基础演示数据。首次启动按日期补齐九个项目。']
],10,3)
prose('在仓库根目录启动 mysql 客户端，以管理账号选择空库并导入结构。')
code('USE ieee_competition;\nSOURCE sql/mysql80/schema_mysql80.sql')
prose('PowerShell 中创建 Python 3.12 虚拟环境。仅在首次配置时复制模板，在本机 .env 填写口令。运行验证后启动服务。')
code(r"""py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -B verify_studio.py
.\.venv\Scripts\python.exe -B studio.py --open""")
sub('6.2　Git 版本记录与远程地址')
prose('master 保留 V4 基线 9a68532、MySQL 迁移 539a980、模型核验 dc625d7、部署指南 c2ba212、静态交互 8342837 和初版模板报告 782061b。提交前排除口令、虚拟环境、备份和临时库。以下为本地配置的远程地址。')
text(REPO,10.5,15,4,link=True)
text('origin　https://gitee.com/siri-tian/ieee-competition-management-system.git',10,15,2)

title('6.3　真实 MySQL 回归测试矩阵')
prose('两个入口运行同一组 27 项测试。每次分别使用合并脚本与分卷脚本创建隔离数据库。表中结果来自 MySQL '+evidence['version']+' 的实际输出，每列对应一次独立执行。')
code(r""".\.venv\Scripts\python.exe -B verify_studio.py
.\.venv\Scripts\python.exe -B studio_v4/verify_flows.py""")
a,b=evidence['tests'].values()
assert a==b and len(a)==27
grid(['编号','核验内容','入口 A','入口 B'],[15,109,21,21],
     [[n,v,'PASS','PASS'] for n,v in a.items()],9.5,2.3)
prose('入口 A 为 verify_studio.py，入口 B 为 studio_v4/verify_flows.py。两次均输出 27/27 PASS。测试覆盖身份权限、跨表回滚、重连、附件隔离和并发审核。')
text('另行执行 node scripts/verify_pages.cjs --check，验证四种身份、撤回重提、审批、跨角色写入、刷新、CSV 导出和 9 → 10 → 9 项目重置。静态验证不计入上述 27 项。',10,14,5)

title('V. Problem Analysis (problems encountered and solutions)')
for label,problem,solution in [
    ('1. 保留历史申请时如何避免重复计分？',
     '对成果标识直接设置唯一键会阻止退回重填；取消该限制又会让不同届次的同一成果重复计分。',
     '按状态生成待审成果和认定成果，分别设置唯一索引。退回后释放对应键。测试 12 验证重填，测试 13 验证 6 分替换为 8 分，直接写入第二条有效认定时被唯一约束拒绝。'),
    ('2. 两人同时点击审核通过会怎样？',
     '如果先读状态、稍后无条件更新，两次请求都可能读到待审核，后一次提交还会覆盖先前的意见。',
     '过程把状态条件写入 SELECT … FOR UPDATE，调用方持有事务直到审批成功。测试 27 让两个连接同步提交，只有一方成功。测试 13 又在新分生效后主动回滚，确认旧分没有丢失。'),
    ('3. 为什么差旅引用了存在的经费仍可能出错？',
     '经费编号存在只能说明有这笔钱，不能证明它属于当前项目。把一笔有效经费填到另一项目时，单列外键仍可能通过。',
     '经费表建立（报名，编号）唯一键，差旅以（报名，经费）联合引用。测试 14 让项目 3 引用项目 2 的经费，数据库拒绝；同一经费换回项目 2 后写入成功。'),
    ('4. 评委下拉框已过滤导师，为什么还需要触发器？',
     '页面打开后指导名单可能改变，直接执行 SQL 也会绕过下拉框。只在前端过滤不能保证每次写入都符合回避规则。',
     '在专家任务插入前同时检查主导师和指导指派。教师 11 评审项目 3 的写入返回 1644。测试 08 至 10 还核对了作品锁定、提前结束被拒绝和最后一份评分触发的状态更新。')]:
    sub(label)
    prose(problem)
    prose(solution)
heading('VI. Lab Reflection')
prose('画图时，我发现“申请引用规则”和“规则适用于多份申请”虽然说的是同一件事，箭头却很容易画反。我改用两个问题核对每条关系：一条申请能否没有规则？一条规则能否暂时没有申请？这两个答案分别决定了外键非空和规则端允许零份申请。')
prose('这次最有帮助的测试是在事务中间读取学分，再撤销审批。只检查最后的 8 分看不出旧记录是否曾被错误删除。现在我会同时检查事务内的读数、回滚后的旧值、并发连接的结果和刷新后的界面，再判断一个流程是否完成。')

start()

heading('VII. Academic Integrity Statement')
text(pledge,12,15,3)
text(signature,12,16,8)
# Crop only transparent margins in the document, retaining the original PNG.
ink = HERE/'signature_tianxirui.png'
with Image.open(ink) as img:
    img.verify()
with Image.open(ink) as img:
    w,h = img.size
    x,y,right,bottom = img.getchannel('A').getbbox()
scale = 38 / (right-x)
sp = doc.add_paragraph()
sp.paragraph_format.line_spacing = 1.0
sp.paragraph_format.space_before = Pt(7)
sp.paragraph_format.space_after = Pt(12)
sign = sp.add_run().add_picture(str(ink),width=Mm(38),height=Mm((bottom-y)*scale))
sign._inline.docPr.set('descr','田希睿手写签名')
crop = OxmlElement('a:srcRect')
for key,ratio in zip('ltrb',(x/w,y/h,1-right/w,1-bottom/h)):
    crop.set(key,str(round(100000*ratio)))
sign._inline.xpath('.//pic:blipFill')[0].insert(1,crop)
encoded = base64.b64encode(ink.read_bytes()).decode('ascii')
html.append(f'<div style="margin:7pt 0 12pt;height:{(bottom-y)*scale}mm;position:relative">'
            f'<img alt="田希睿手写签名" style="position:absolute;width:{w*scale}mm;left:{-x*scale}mm;top:{-y*scale}mm;'
            f'clip-path:inset({y*scale}mm {(w-right)*scale}mm {(h-bottom)*scale}mm {x*scale}mm)" '
            f'src="data:image/png;base64,{encoded}"></div>')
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
(ROOT/'site/screenshots').mkdir(exist_ok=True)
for name in figures:
    shutil.copyfile(shots/(name+'.png'),ROOT/'site/screenshots'/(name+'.png'))
out=Document(DOC)
content='\n'.join(p.text for p in out.paragraphs)
assert all(s in content for s in [*english,pledge,signature,date,'田希睿','2024401045','计算机科学与技术','V. Problem Analysis','VI. Lab Reflection','VII. Academic Integrity Statement'])
assert page==22 and len(out.tables)>10
assert sum(bool(p.paragraph_format.page_break_before) for p in out.paragraphs)==21
assert any(len(t.rows)==29 and t.cell(0,1).text=='表名' for t in out.tables)
assert any(len(t.rows)==28 and t.cell(0,1).text=='核验内容' for t in out.tables)
assert len(out.inline_shapes)==12 and len(out.tables[-1].rows)==2
def links_in(element):
    return [out.part.rels[a.get(qn('r:id'))].target_ref for a in element.xpath('.//w:hyperlink')]
assert links_in(out.tables[0]._tbl)==[REPO,PAGES]
assert links_in(out._element.body)==[REPO,PAGES,PAGES,REPO]
assert out.tables[-1]._tbl.getprevious().xpath('.//a:srcRect')
assert all(s in out.tables[-1].cell(0,0).text for s in ['Instructor Comments:','Grade:','Instructor Signature:'])
with ZipFile(DOC) as z:
    assert z.testzip() is None
    media = [f for f in z.namelist() if f.startswith('word/media/') and f.endswith('.png')]
    assert len(media)==12 and any(z.read(f)==ink.read_bytes() for f in media)
print('PASS DOCX 7 sections, 4 hyperlinks, 11 figures, original signature, instructor table')
