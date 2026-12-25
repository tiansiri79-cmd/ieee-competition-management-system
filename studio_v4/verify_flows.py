"""端到端数据库回归。只在交付目录内创建独立的临时库。"""
from contextlib import closing
from datetime import date,datetime
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from .accounts import authenticate,change_password
from .app import prepare_database
from .flows import apply,ACTIONS,EVENT_OPTIONS
from .service import connect,detail,workspace,attachment,ROOT

TABLES=set('用户 学生 教师 账号 竞赛级别 竞赛 竞赛届次 赛项 报名 申报历史 状态历史 队伍 成员 指导指派 备赛计划 训练记录 作品 提交材料 专家任务 评审 奖项 经费 差旅 证书 认定规则 实践申请 实践分配 经验'.split())
VIEWS=set('参赛项目 作品版本 评审进度 学生参赛履历 届次统计 届次占用 冻结名单 学分认定'.split())


def rejected(fn,*args,reason=None,**kwargs):
    try:
        fn(*args,**kwargs)
    except (sqlite3.IntegrityError,ValueError) as err:
        if reason and reason not in str(err):
            raise AssertionError(str(err)) from err
    else:
        raise AssertionError(f'应拒绝操作 {args}')


def verify_dates(db):
    today=date.today()
    projects=workspace(db,1)['projects']
    assert {p['报名'] for p in projects if p['开放']}=={1,6,8}
    assert len({p['截止时间'][:10] for p in projects})==9
    for p in projects:
        bid=p['报名']
        deadline=datetime.fromisoformat(p['截止时间'])
        delta=(deadline.date()-today).days
        assert p['届次']==str(deadline.year)
        if p['开放']:
            assert 2<=delta<=6
        elif bid in (4,5,7):
            assert -120<=delta<=-30
        else:
            assert -29<=delta<0

        def times(sql):
            return [datetime.fromisoformat(r[0]) for r in db.execute(sql,(bid,))]
        history=db.execute("SELECT 状态,datetime(变更时间,'localtime') FROM 状态历史 WHERE 报名=? ORDER BY 编号",(bid,))
        timeline=[(state,datetime.fromisoformat(t)) for state,t in history]
        stamps=[t for _,t in timeline]
        assert stamps[-1].date()<today and all(a.date()<b.date() for a,b in zip(stamps,stamps[1:]))
        stages=dict(timeline)
        assert stages['草稿']<deadline
        applications=times("SELECT datetime(办理时间,'localtime') FROM 申报历史 WHERE 报名=? ORDER BY 编号")
        assert applications==[stages[k] for k in ('待审核','已退回','备赛中') if k in stages]
        assert all(t<deadline for t in applications)
        if '备赛中' not in stages:
            continue
        training,=times("""SELECT datetime(t.记录时间,'localtime') FROM 训练记录 t
                            JOIN 备赛计划 j ON t.计划=j.编号 WHERE j.报名=?""")
        due=date.fromisoformat(db.execute('SELECT 到期日 FROM 备赛计划 WHERE 报名=?',(bid,)).fetchone()[0])
        assert deadline<training and training.date()<min(today,due)
        if '已提交' not in stages:
            assert due>today
            continue
        files=times("""SELECT datetime(m.提交时间,'localtime') FROM 提交材料 m
                       JOIN 作品 w ON m.作品=w.编号 WHERE w.报名=? ORDER BY m.编号""")
        assert files[0]==stages['已提交'] and files[0].date()==due
        assert all(a<b for a,b in zip(files,files[1:])) and files[-1].date()<today
        if '已评审' in stages:
            assert files[-1]<stages['已评审']
        if '已获奖' in stages:
            claim,=times("""SELECT datetime(x.提交时间,'localtime') FROM 实践申请 x
                            JOIN 奖项 a ON x.奖项=a.编号 WHERE a.报名=?""")
            assert stages['已获奖']<claim and claim.date()<today
            if '已归档' in stages:
                assert claim<stages['已归档']


def verify(db):
    def one(sql,*params):
        return db.execute(sql,params).fetchone()[0]
    def sql(stmt,*params):
        with db:
            db.execute(stmt,params)
    def do(uid,action,**kwargs):
        with db:
            db.execute('BEGIN IMMEDIATE')
            return apply(db,uid,action,kwargs)
    def objects(kind):
        return {r[0] for r in db.execute('SELECT name FROM sqlite_master WHERE type=?',(kind,))}
    assert objects('table')==TABLES and len(TABLES)==28
    assert objects('view')==VIEWS and len(VIEWS)==8
    assert len(ACTIONS)==27 and one('PRAGMA user_version')==5
    nav=(ROOT/'studio.html').read_text(encoding='utf8').split('<nav>')[1].split('</nav>')[0]
    assert nav.count('<a ')==3 and all(f'href="{url}"' in nav for url in ('/','/events','/query'))
    counts={name:one(f'SELECT count(*) FROM {name}') for name in sorted(TABLES)}
    assert min(counts.values())>0 and counts['报名']==9 and counts['教师']==3
    assert counts['训练记录']>=4 and counts['经费']>=3 and counts['差旅']>=2 and counts['经验']>=2
    assert one("SELECT count(*) FROM 评审进度 WHERE 已评人数=2")>=1
    assert one("SELECT count(*) FROM 实践申请 WHERE 状态='待审核'") and one('SELECT count(*) FROM 学分认定')
    verify_dates(db)
    print('初始行数',counts)
    print('01 PASS 28 表、8 视图、27 动作、九项截止日期与历史时序')

    for table,field in [('账号','岗位'),('用户','身份')]:
        assert {r[0] for r in db.execute(f'SELECT DISTINCT {field} FROM {table}')}=={'竞赛办','学生','指导教师'}
    rejected(sql,"INSERT INTO 用户(姓名,身份) VALUES('非法','访客')",reason='CHECK')
    assert authenticate(db,'admin','Demo@2026')==1
    with db:
        change_password(db,1,'Demo@2026','Updated@2026')
    rejected(authenticate,db,'admin','Demo@2026')
    assert authenticate(db,'admin','Updated@2026')==1
    rejected(do,2,'新增级别',名称='测试')
    do(1,'新增级别',名称='测试级别')
    do(1,'竞赛配置',名称='数据设计赛',级别=5,学科类别='软件与程序设计',推免类别='未纳入推免')
    do(1,'届次管理',竞赛=10,届次='测试届',截止时间='2099-12-01T12:00')
    do(1,'届次管理',竞赛=10,届次='测试届',截止时间='2099-12-10T12:00')
    assert one('SELECT 截止时间 FROM 竞赛届次 WHERE 竞赛=10')=='2099-12-10 12:00:00'
    do(1,'设置认定规则',级别=3,奖等='优胜奖',学分=1)
    print('02 PASS 三角色、登录、改密与权限')

    assert one("SELECT sql FROM sqlite_master WHERE name='单队长'").find('WHERE')>0
    rejected(sql,"INSERT INTO 成员 VALUES(8,2,'队长')",reason='UNIQUE')
    print('03 PASS 单队长部分唯一索引')

    year=one('SELECT 届次 FROM 赛项 WHERE 编号=1')
    do(1,'赛项配置',竞赛=1,届次=year,名称='第二赛道',最少人数=1,最多人数=4,限定班级='不限')
    new=dict(队名='重复队',赛项=one('SELECT max(编号) FROM 赛项'),项目名称='新作',简介='介绍',主导师=3)
    rejected(do,2,'创建项目',**new,reason='本届其他项目')
    assert not one("SELECT count(*) FROM 队伍 WHERE 名称='重复队'") and one('SELECT count(*) FROM 成员')==18
    print('04 PASS 同届跨赛项冲突与建队回滚')

    rejected(sql,"INSERT INTO 成员 VALUES(1,5,'队员')",reason='冻结')
    rejected(sql,"DELETE FROM 成员 WHERE 队伍=1 AND 学生=4",reason='冻结')
    do(2,'撤回申报',报名=1)
    do(2,'管理队员',报名=1,操作='移除',学号='S1004')
    rejected(do,2,'提交申报',报名=1,reason='人数')
    do(2,'管理队员',报名=1,操作='添加',学号='S1004')
    do(2,'修改申报',报名=1,项目名称='智能感知终端',简介='修改后的实验方案',主导师=3)
    do(2,'提交申报',报名=1)
    do(3,'报名审核',报名=1,决定='退回',意见='请补充对照实验')
    do(2,'修改申报',报名=1,项目名称='智能感知终端',简介='已补充三组对照实验',主导师=3)
    do(2,'提交申报',报名=1)
    for bid,leader,member in [(6,4,'S1006'),(8,8,'S1005')]:
        do(leader,'管理队员',报名=bid,操作='移除',学号=member)
        do(leader,'管理队员',报名=bid,操作='添加',学号=member)
        do(leader,'提交申报',报名=bid)
        do(leader,'撤回申报',报名=bid)
    print('05 PASS 名单冻结、撤回、退回重提与开放项目组队')

    rejected(sql,"UPDATE 报名 SET 状态='已评审' WHERE 编号=8",reason='前置条件')
    rejected(do,11,'报名审核',报名=1,决定='通过',意见='越权')
    do(3,'报名审核',报名=1,决定='通过',意见='合格')
    assert one('SELECT 教师 FROM 指导指派 WHERE 报名=1')==3
    do(1,'指派教师',报名=9,教师=3)
    assert one('SELECT count(*) FROM 指导指派 WHERE 报名=9')==2
    print('06 PASS 状态机与主导师授权')

    rejected(sql,"UPDATE 报名 SET 状态='已提交' WHERE 编号=1",reason='前置条件')
    do(3,'制定计划',报名=1,目标='单元测试')
    do(2,'记录训练',报名=1,计划=one('SELECT max(编号) FROM 备赛计划'),内容='完成')
    work=dict(报名=1,名称='原型',说明='说明',来源说明='原创',附件=('v.txt',b'work'))
    do(2,'提交作品',**work)
    do(2,'提交作品',**work)
    assert one('SELECT max(版本) FROM 作品版本 WHERE 报名=1')==2
    print('07 PASS 作品材料前置、训练、版本')

    rejected(do,1,'指派盲评',报名=1,评委=3,reason='回避')
    for uid in (11,12):
        do(1,'指派盲评',报名=1,评委=uid)
    rejected(do,2,'提交作品',**work)
    print('08 PASS 导师回避与作品锁定')

    def score(uid,show):
        task=one('SELECT 编号 FROM 专家任务 WHERE 报名=1 AND 教师=?',uid)
        vote=dict(任务=task,创新=100,技术=80,展示=show,意见='通过')
        rejected(do,3,'专家评分',**vote)
        do(uid,'专家评分',**vote)
    score(11,70)
    assert one('SELECT 状态 FROM 报名 WHERE 编号=1')=='已提交'
    rejected(sql,"UPDATE 报名 SET 状态='已评审' WHERE 编号=1",reason='未评审')
    print('09 PASS 首评后禁止提前完成')
    score(12,90)
    assert tuple(db.execute('SELECT 状态,指派人数,已评人数,当前均分 FROM 评审进度 WHERE 报名=1').fetchone())==('已评审',2,2,88)
    print('10 PASS 双专家自动完成，均分 88')

    rejected(sql,"INSERT INTO 奖项(报名,奖等) VALUES(8,'一等奖')",reason='先完成评审')
    rejected(sql,"INSERT INTO 奖项(报名,奖等) VALUES(999,'一等奖')",reason='FOREIGN KEY')
    do(1,'登记或更正结果',报名=1,奖等='二等奖')
    for cat in ('参赛报告','答辩材料'):
        do(2,'提交归档材料',报名=1,分类=cat,来源说明='原创',附件=('doc.txt',b'doc'))
    claim=dict(报名=1,成果标识='Sample 01',分配={'2':3.25,'4':2.75})
    rejected(do,1,'完成归档',报名=1,reason='前置条件')
    rejected(do,2,'申请实践学分',**claim)
    do(1,'存档证书',报名=1,证书号='TEST1',附件=('cert.txt',b'cert'))
    print('11 PASS 奖项关联、证书前置')

    for shares in ({'2':3,'5':3},{'2':4,'4':3}):
        rejected(do,2,'申请实践学分',**dict(claim,分配=shares))
    rejected(sql,'INSERT INTO 实践分配 VALUES(1,2,10)',reason='本队成员')
    with db:
        db.execute("INSERT INTO 实践申请(奖项,申请人,规则,成果标识) SELECT 编号,2,2,'test-low' FROM 奖项 WHERE 报名=1")
        case=one('SELECT max(编号) FROM 实践申请')
        db.execute('INSERT INTO 实践分配 VALUES(?,2,100)',(case,))
        db.execute('INSERT INTO 实践分配 VALUES(?,4,200)',(case,))
    rejected(do,1,'审核实践学分',报名=1,决定='通过',意见='总额错误',reason='分配总额')
    do(1,'审核实践学分',报名=1,决定='退回',意见='请重填')
    do(2,'申请实践学分',**claim)
    print('12 PASS 成员资格、分配总额、退回重填')

    approve=dict(决定='通过',意见='核实')
    do(1,'审核实践学分',报名=1,**approve)
    rejected(do,2,'申请实践学分',**claim)
    do(1,'完成归档',报名=1)
    # 同一队长在另一届次获得更高分值，审核前原分仍有效。
    do(1,'登记或更正结果',报名=4,奖等='二等奖')
    do(1,'存档证书',报名=4,证书号='TEST4',附件=('cert.txt',b'cert'))
    rejected(do,7,'申请实践学分',报名=4,成果标识='sample01',分配={'7':3,'8':3},reason='最高值')
    do(2,'提交作品',**dict(work,报名=2))
    do(1,'指派盲评',报名=2,评委=11)
    do(11,'专家评分',任务=one('SELECT 编号 FROM 专家任务 WHERE 报名=2'),创新=96,技术=96,展示=96,意见='好')
    do(1,'登记或更正结果',报名=2,奖等='一等奖')
    do(1,'存档证书',报名=2,证书号='TEST2',附件=('cert.txt',b'cert'))
    do(2,'申请实践学分',报名=2,成果标识=' SAMPLE01 ',分配={'2':4,'4':4})
    total="SELECT sum(核定学分) FROM 学分认定 WHERE 成果标识='sample01'"
    assert one(total)==6
    do(1,'审核实践学分',报名=2,**approve)
    assert one(total)==8 and one("SELECT count(*) FROM 实践申请 WHERE 状态='已替代'")==1
    print('13 PASS 成果去重、审批后取最高')

    rejected(sql,"INSERT INTO 经费(报名,用途,金额分) VALUES(2,'测试',0)",reason='CHECK')
    do(1,'登记经费',报名=2,用途='交通',金额分=2300)
    fid=one('SELECT max(编号) FROM 经费')
    trip=dict(经费=fid,出发地='深圳',目的地='广州',事由='比赛')
    rejected(do,1,'登记差旅',报名=3,**trip,reason='FOREIGN KEY')
    do(1,'登记差旅',报名=2,**trip)
    print('14 PASS 经费正数与同项目差旅')
    do(2,'发布经验',报名=1,心得='实测经验')
    assert any(e['心得']=='实测经验' for e in workspace(db,2)['experience'])
    print('15 PASS 经验发布与查询')
    rejected(do,1,'新增用户',身份='学生',姓名='回滚样例',登录名='S9999',班级或院系='测试',初始密码='short')
    assert not one("SELECT count(*) FROM 用户 WHERE 姓名='回滚样例'")
    assert not one("SELECT count(*) FROM 学生 WHERE 学号='S9999'")
    print('16 PASS 跨表事务失败完整回滚')


def verify_catalog(db,path):
    def change(uid,**fields):
        with db:
            apply(db,uid,'竞赛配置',dict(竞赛=2,**fields))
    w=workspace(db,1)
    assert [l['名称'] for l in w['levels']]==['国际级','国家级','省级','市级','校级']
    assert {l['编号'] for l in w['levels']}=={r['级别'] for r in w['rules']}
    assert len(w['events'])==9
    assert [e['推免类别'] for e in w['events']]==['II类','I类','II类','I类','III类','II类','II类','未纳入推免','II类']
    for event in w['events']:
        assert all(event[k] in options for k,options in EVENT_OPTIONS.items())
        assert all(event[k].strip() for k in ('主办单位','竞赛简介','推免说明','参赛对象要求','参赛指引'))
        assert event['级别名称']=={5:'省级',8:'市级'}.get(event['编号'],'国家级')
        assert not event['官网链接'] or event['官网链接'].startswith(('https://','http://'))
    print('19 PASS 五级认定规则、九项竞赛分类及参赛指引')
    for k,v in [('学科类别','其他'),('推免类别','IV类'),('官网链接','javascript:alert(1)'),('官网链接','data:text/html,x')]:
        with db:
            rejected(db.execute,f'UPDATE 竞赛 SET {k}=? WHERE 编号=2',(v,),reason='CHECK')
        rejected(change,1,**{k:v},reason=k)
    rejected(change,1,官网链接='https://',reason='官网链接')
    rejected(change,2,参赛指引='越权',reason='无权')
    rejected(change,3,参赛指引='越权',reason='无权')
    print('20 PASS 数据库及服务端拒绝非法类别、危险链接与越权编辑')
    updates=dict(参赛指引='提前一周核对报名回执',官网链接='https://www.mcm.edu.cn/?demo=1',推免类别='II类')
    change(1,**updates)
    with db:
        apply(db,1,'竞赛配置',dict(竞赛=5,级别=2))
        apply(db,1,'竞赛配置',dict(竞赛=7,级别=3))
    with closing(connect(path)) as other:
        projects={p['报名']:p for p in workspace(other,1)['projects']}
        assert (projects[5]['级别名称'],projects[5]['学分'])==('国家级',3)
        assert (projects[7]['级别名称'],projects[7]['学分'])==('省级',6)
        data=workspace(other,2)
        event=next(e for e in data['events'] if e['编号']==2)
        project=next(p for p in data['projects'] if p['报名']==2)
        view=other.execute('SELECT * FROM 参赛项目 WHERE 报名=2').fetchone()
        for row in (event,project,view):
            assert all(row[k]==v for k,v in updates.items()) and row['学科类别']=='数学建模'
    print('21 PASS 竞赛办编辑持久化，工作区与参赛项目视图同步')


def main():
    if not __debug__:
        raise RuntimeError('验证时请关闭 Python 优化选项')
    with TemporaryDirectory(dir=ROOT.parent) as folder:
        path=Path(folder)/'trial.db'
        catalog=Path(folder)/'catalog.db'
        prepare_database(path)
        with closing(connect(path)) as db:
            with closing(connect(catalog)) as snapshot:
                db.backup(snapshot)
            verify(db)
        prepare_database(path)
        with closing(connect(path)) as db:
            assert db.execute("SELECT sum(核定学分) FROM 学分认定 WHERE 成果标识='sample01'").fetchone()[0]==8
            assert len(workspace(db,1)['projects'])==9
            assert {p['报名'] for p in workspace(db,2)['projects']}=={1,2,9}
            assert all(c['学生']==2 for c in workspace(db,2)['credits'])
            w=workspace(db,12)
            assert not w['projects'] and len(w['blind'])==1 and set(w['blind'][0])=={'任务','扩展'}
            task=w['blind'][0]['任务']
            rejected(detail,db,12,3)
            rejected(detail,db,5,2)
            assert attachment(db,12,'盲评',task) and not attachment(db,11,'盲评',task)
            fid=detail(db,1,3)['files'][0]['编号']
            rejected(attachment,db,12,'提交材料',fid)
            print('17 PASS 重开持久化、项目及附件隔离、匿名盲评')
            assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
            assert not db.execute('PRAGMA foreign_key_check').fetchall()
            print('18 PASS integrity_check=ok，foreign_key_check=[]')
        with closing(connect(catalog)) as db:
            verify_catalog(db,catalog)
    print('21/21 PASS')
