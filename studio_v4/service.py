"""授权后的项目投影、查询与附件。"""
from pathlib import Path
from .db import connect
from .flows import A,S,T,ACTIONS,EVENT_OPTIONS,identity,project,allowed,one

ROOT=Path(__file__).resolve().parent


def rows(db,sql,*args):
    return [dict(r) for r in db.execute(sql,args)]


def workspace(db,uid):
    role=identity(db,uid)
    scope={A:'1',S:'队伍 IN (SELECT 队伍 FROM 成员 WHERE 学生=%(uid)s)',
           T:'主导师=%(uid)s OR 编号 IN (SELECT 报名 FROM 指导指派 WHERE 教师=%(uid)s)'}[role]
    ids=[r[0] for r in db.execute('SELECT 编号 FROM 报名 WHERE '+scope+' ORDER BY 编号',dict(uid=uid) if role!=A else None)]
    projects=[]
    for bid in ids:
        p=project(db,uid,role,bid)
        p['actions']=allowed(p,uid,role)
        projects.append(p)
    def scoped(sql):
        if not ids:
            return []
        return rows(db,sql+' WHERE 报名 IN ('+','.join('%s' for _ in ids)+')',*ids)
    history=scoped('SELECT * FROM 学生参赛履历')
    credits=scoped('SELECT c.报名,c.学生,u.姓名,c.核定学分 FROM 学分认定 c JOIN 用户 u ON u.编号=c.学生') if role!=T else []
    if role==S:
        history=[r for r in history if r['学生']==uid]
        credits=[r for r in credits if r['学生']==uid]
    blind=rows(db,"""SELECT t.编号 AS 任务,m.文件名 FROM 专家任务 t JOIN 提交材料 m ON t.作品=m.作品 AND m.分类='作品' LEFT JOIN 评审 r ON t.编号=r.任务
        WHERE t.教师=%s AND r.编号 IS NULL""",uid)
    for task in blind:
        ext=Path(task.pop('文件名')).suffix.lower()[1:]
        task['扩展']=ext if ext in ('txt','pdf','docx','pptx','zip','xlsx','mp4','png','jpg') else 'bin'
    stats=rows(db,'SELECT * FROM 届次统计') if role==A else scoped(
        "SELECT 竞赛名称 AS 竞赛,届次,审核状态,奖项 FROM 参赛项目")
    if role!=A:
        groups={}
        for row in stats:
            item=groups.setdefault((row['竞赛'],row['届次']),dict(竞赛=row['竞赛'],届次=row['届次'],参赛项目数=0,获奖项目数=0))
            item['参赛项目数']+=row['审核状态']=='已通过'
            item['获奖项目数']+=bool(row['奖项'])
        stats=list(groups.values())
    return dict(uid=uid,role=role,
        effectiveCredits=one(db,"SELECT fn_student_effective_credits(%s)",uid)[0] if role==S else None,
        name=one(db,'SELECT 姓名 FROM 用户 WHERE 编号=%s',uid)[0],
        actions={k:fields.split() for k,(r,fields,_) in ACTIONS.items() if r==role},
        projects=projects,blind=blind,stats=stats,history=history,credits=credits,
        eventOptions=EVENT_OPTIONS,levels=rows(db,'SELECT * FROM 竞赛级别 ORDER BY 编号'),
        events=rows(db,'SELECT c.*,l.名称 AS 级别名称 FROM 竞赛 c JOIN 竞赛级别 l ON l.编号=c.级别 ORDER BY c.编号'),
        editions=rows(db,"SELECT *,截止时间>=NOW() AS 开放 FROM 竞赛届次 ORDER BY 截止时间 DESC"),
        tracks=rows(db,'SELECT * FROM 赛项'),rules=rows(db,'SELECT * FROM 认定规则'),
        teachers=rows(db,'SELECT 编号,姓名 FROM 用户 WHERE 身份=%s',T) if role!=T else [],
        experience=scoped('SELECT 报名,心得 FROM 经验'),
        funds=scoped("""SELECT f.报名,f.用途,f.金额分,(SELECT GROUP_CONCAT(CONCAT(出发地,' → ',目的地) ORDER BY 编号)
          FROM 差旅 WHERE 经费=f.编号) AS 行程 FROM 经费 f"""),
        versions=scoped('SELECT DISTINCT 报名,max(版本) OVER(PARTITION BY 报名) AS 版本 FROM 作品版本'))


def detail(db,uid,bid):
    role=identity(db,uid)
    p=project(db,uid,role,bid)
    def items(sql):
        return rows(db,sql,bid)
    cases=items("""SELECT x.编号,x.成果标识,x.状态,x.意见 FROM 实践申请 x JOIN 奖项 a ON a.编号=x.奖项
      WHERE a.报名=%s ORDER BY x.编号 DESC""") if role!=T else []
    for case in cases:
        case['分配']=rows(db,'SELECT u.姓名,f.百分值/100.0 AS 学分 FROM 实践分配 f JOIN 用户 u ON u.编号=f.学生 WHERE 申请=%s',case['编号'])
    return dict(
        members=rows(db,'SELECT 学生,姓名,学号,角色 FROM 成员 JOIN 学生 s ON 学生=s.编号 JOIN 用户 u ON u.编号=s.编号 WHERE 队伍=%s',p['队伍']),
        mentors=items('SELECT 教师,姓名 FROM 指导指派 JOIN 用户 ON 编号=教师 WHERE 报名=%s'),
        timeline=rows(db,"""WITH h AS (SELECT *,row_number() OVER(ORDER BY 编号) AS n FROM 申报历史 WHERE 报名=%s),
          s AS (SELECT *,sum(状态 IN ('待审核','已退回','备赛中','草稿')) OVER(ORDER BY 编号)-1 AS n FROM 状态历史 WHERE 报名=%s)
          SELECT s.状态,s.变更时间,h.动作,h.意见 FROM s LEFT JOIN h ON s.n=h.n AND s.状态 IN ('待审核','已退回','备赛中','草稿') ORDER BY s.编号""",bid,bid),
        plans=items('SELECT * FROM 备赛计划 WHERE 报名=%s'),
        training=items('SELECT 计划,姓名,内容,记录时间 FROM 训练记录 t JOIN 备赛计划 j ON j.编号=t.计划 JOIN 用户 u ON u.编号=t.记录人 WHERE j.报名=%s'),
        works=items('SELECT * FROM 作品版本 WHERE 报名=%s ORDER BY 版本 DESC'),
        files=items('SELECT m.编号,m.作品,m.分类,m.来源说明,m.文件名 FROM 提交材料 m JOIN 作品 w ON w.编号=m.作品 WHERE w.报名=%s'),
        reviewers=items('SELECT 教师 FROM 专家任务 WHERE 报名=%s') if role==A else [],
        scores=items('SELECT 创新,技术,展示,得分,意见 FROM 评审 WHERE 报名=%s'),
        expenses=items('SELECT * FROM 经费 WHERE 报名=%s'),trips=items('SELECT * FROM 差旅 WHERE 报名=%s'),
        certs=items('SELECT z.编号,z.证书号,z.文件名 FROM 证书 z JOIN 奖项 a ON a.编号=z.奖项 WHERE a.报名=%s'),
        cases=cases)


def attachment(db,uid,kind,idx):
    if kind=='盲评':
        row=one(db,"""SELECT m.文件 FROM 专家任务 t JOIN 提交材料 m ON m.作品=t.作品
            WHERE t.编号=%s AND t.教师=%s AND m.分类='作品'""",idx,uid)
        return row[0] if row else None
    sql={'提交材料':'SELECT w.报名,m.文件 FROM 提交材料 m JOIN 作品 w ON w.编号=m.作品 WHERE m.编号=%s',
         '证书':'SELECT a.报名,z.文件 FROM 证书 z JOIN 奖项 a ON a.编号=z.奖项 WHERE z.编号=%s'}
    if kind in sql:
        row=one(db,sql[kind],idx)
        if row:
            project(db,uid,identity(db,uid),row[0])
            return row[1]
