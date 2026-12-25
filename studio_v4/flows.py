"""唯一动作定义。role、表单字段与项目阶段由服务和前端共用。"""
from decimal import Decimal, InvalidOperation
import unicodedata
from urllib.parse import urlsplit
from .accounts import check, create

A,S,T='竞赛办','学生','指导教师'
EDIT='草稿 已退回'
DONE='已获奖 未获奖 已归档'
ACTIVE='备赛中 已提交 已评审 已获奖 未获奖'
EVENT_OPTIONS={
    '学科类别':'人工智能与大数据 电子与嵌入式 软件与程序设计 数学建模 网络与信息安全 智能机器人与控制 创新创业与工程综合'.split(),
    '推免类别':'I类 II类 III类 未纳入推免'.split()
}
EVENT_FIELDS='名称 级别 学科类别 推免类别 主办单位 官网链接 推免说明 参赛对象要求 竞赛简介 参赛指引'.split()
ACTIONS={
 '新增用户':(A,'身份 姓名 登录名 班级或院系 初始密码',''),
 '新增级别':(A,'名称',''), '竞赛配置':(A,' '.join(EVENT_FIELDS),''),
 '届次管理':(A,'竞赛 届次 截止时间',''),
 '赛项配置':(A,'竞赛 届次 名称 最少人数 最多人数 限定班级',''),
 '创建项目':(S,'队名 赛项 项目名称 简介 主导师',''),
 '修改申报':(S,'项目名称 简介 主导师',EDIT),
 '提交申报':(S,'',EDIT),'撤回申报':(S,'','待审核'),
 '报名审核':(T,'决定 意见','待审核'),
 '管理队员':(S,'操作 学号',EDIT),'指派教师':(A,'教师','备赛中 已提交'),
 '制定计划':(T,'目标 到期日','备赛中'),'记录训练':(S,'计划 内容','备赛中'),
 '提交作品':(S,'名称 说明 来源说明 附件','备赛中 已提交'),
 '提交归档材料':(S,'分类 来源说明 附件','已提交 已评审 已获奖 未获奖'),
 '指派盲评':(A,'评委','已提交'),'专家评分':(T,'创新 技术 展示 意见',''),
 '登记或更正结果':(A,'奖等','已评审 已获奖 未获奖'),
 '登记经费':(A,'用途 金额分',ACTIVE),'登记差旅':(A,'经费 出发地 目的地 事由',ACTIVE),
 '存档证书':(A,'证书号 附件','已获奖'),'完成归档':(A,'','已获奖 未获奖'),
 '设置认定规则':(A,'级别 奖等 学分',''),
 '申请实践学分':(S,'成果标识 分配','已获奖 已归档'),
 '审核实践学分':(A,'决定 意见','已获奖 已归档'),
 '发布经验':(S,'心得',DONE)
}


def one(db,sql,*params):
    return db.execute(sql,params).fetchone()


def identity(db,uid):
    row=one(db,'SELECT u.姓名,a.岗位 FROM 账号 a JOIN 用户 u ON u.编号=a.用户 WHERE a.用户=%s',uid)
    check(row,'账号无效')
    return row['岗位']


def project(db,uid,role,bid):
    # 已提交的学分申请沿用提交时的规则，退回重填才匹配当前级别。
    p=one(db,"""SELECT p.*,m.角色, r.编号 AS 规则,r.学分,
      EXISTS(SELECT 1 FROM 指导指派 WHERE 报名=p.报名 AND 教师=%s) AS 已指派,
      EXISTS(SELECT 1 FROM 证书 WHERE 奖项=p.奖项) AS 有证书,
      x.状态 AS 认定状态,
      g.指派人数,g.已评人数,g.当前均分,p.截止时间>=NOW() AS 开放
      FROM 参赛项目 p JOIN 评审进度 g USING(报名)
      LEFT JOIN 成员 m ON m.队伍=p.队伍 AND m.学生=%s
      LEFT JOIN 实践申请 x ON x.编号=(SELECT max(编号) FROM 实践申请 WHERE 奖项=p.奖项)
      LEFT JOIN 认定规则 r ON r.编号=CASE WHEN x.状态<>'已退回' THEN x.规则 ELSE
        (SELECT 编号 FROM 认定规则 WHERE 级别=p.级别 AND 奖等=p.奖等) END
      WHERE p.报名=%s""",uid,uid,bid)
    check(p and (role==A or p['角色'] or p['主导师']==uid or p['已指派']),'无权访问项目')
    return dict(p)


def allowed(p,uid,role):
    result=[]
    for name,(owner,fields,stages) in ACTIONS.items():
        if owner!=role or p['状态'] not in stages.split():
            continue
        if name in ('管理队员','修改申报','提交申报','撤回申报') and not (p['角色']=='队长' and p['开放']):
            continue
        if name=='报名审核' and p['主导师']!=uid:
            continue
        if name in ('指派教师','提交作品') and p['指派人数']:
            continue
        if name=='指派盲评' and p['已评人数']:
            continue
        if name in ('登记或更正结果','存档证书') and p['有证书']:
            continue
        if name=='申请实践学分' and not (p['角色']=='队长' and p['有证书'] and p['规则'] and p['认定状态'] in (None,'已退回')):
            continue
        if name=='审核实践学分' and p['认定状态']!='待审核':
            continue
        result.append(name)
    return result


def integer(x,low=1,high=1000000000):
    check(str(x).isascii() and str(x).isdigit() and low<=int(x)<=high,f'请输入 {low} 到 {high} 的整数')
    return int(x)


def configure_event(db,data):
    event_id=integer(data['竞赛']) if '竞赛' in data else None
    current={}
    if event_id:
        row=one(db,'SELECT * FROM 竞赛 WHERE 编号=%s',event_id)
        check(row,'竞赛不存在，请刷新后重试')
        current=dict(row)
    values={k:data.get(k,current.get(k,'')) for k in EVENT_FIELDS}
    for k,v in values.items():
        if k!='级别':
            check(isinstance(v,str),f'{k}须为文本')
            values[k]=v.strip()
    check(values['名称'],'请填写竞赛名称')
    check(one(db,'SELECT 1 FROM 竞赛级别 WHERE 编号=%s',integer(values['级别'])),'请选择有效的竞赛级别')
    for k,options in EVENT_OPTIONS.items():
        check(values[k] in options,f'请选择有效的{k}')
    url=values['官网链接']
    if url:
        try:
            parts=urlsplit(url)
            valid=(url.startswith(('https://','http://')) and parts.hostname and parts.username is None
                   and not any(c.isspace() or ord(c)<32 or c in '\\<>"' for c in url))
            parts.port  # 检查端口格式及范围
        except ValueError:
            valid=False
        check(valid,'官网链接请填写有效的 http:// 或 https:// 网址，或留空')
    # 列名只取自固定字段清单，所有表单值均使用绑定参数。
    if event_id:
        fields=','.join(f'{k}=%s' for k in EVENT_FIELDS)
        db.execute(f'UPDATE 竞赛 SET {fields} WHERE 编号=%s',(*values.values(),event_id))
    else:
        fields=','.join(EVENT_FIELDS)
        params=','.join('%s' for _ in EVENT_FIELDS)
        db.execute(f'INSERT INTO 竞赛({fields}) VALUES({params})',tuple(values.values()))


def credit(db,uid,p,d):
    key=''.join(unicodedata.normalize('NFKC',d['成果标识']).casefold().split())
    members={str(r[0]) for r in db.execute('SELECT 学生 FROM 成员 WHERE 队伍=%s',(p['队伍'],))}
    allocation=d['分配']
    check(isinstance(allocation,dict) and set(allocation)==members,'分配名单须与队伍一致')
    amounts={}
    for sid,value in allocation.items():
        try:
            x=Decimal(str(value))
            check(x.is_finite() and 0<=x<=p['学分'] and x.as_tuple().exponent>=-2,'学分非负，最多两位小数')
            amounts[sid]=int(x*100)
        except InvalidOperation as exc:
            raise ValueError('分值无效') from exc
    check(sum(amounts.values())==p['学分']*100,'分配合计须等于团队标准')
    case=db.execute('INSERT INTO 实践申请(奖项,申请人,规则,成果标识) VALUES(%s,%s,%s,%s)',
                    (p['奖项'],uid,p['规则'],key)).lastrowid
    db.executemany('INSERT INTO 实践分配 VALUES(%s,%s,%s)',[(case,k,v) for k,v in amounts.items()])


def apply(db,uid,action,d):
    """在调用方的写事务内执行。项目编号和匿名任务编号来自独立上下文。"""
    role=identity(db,uid)
    check(action in ACTIONS and ACTIONS[action][0]==role,'当前身份无权办理')
    if action=='竞赛配置':
        return configure_event(db,d)
    _,fields,stages=ACTIONS[action]
    keys=fields.split()
    check(all(k=='到期日' or (d.get(k) is not None and str(d[k]).strip()) for k in keys),'请填写所有必填项')
    if stages:
        bid=integer(d['报名'])
        one(db,'SELECT 编号 FROM 报名 WHERE 编号=%s FOR UPDATE',bid)
        p=project(db,uid,role,bid)
        check(action in allowed(p,uid,role),'当前阶段或身份不可办理')
    if '附件' in keys:
        filename,raw=d['附件']
        check(isinstance(raw,bytes) and 0<len(raw)<=5000000 and isinstance(filename,str) and filename.strip(),'附件应为 1 字节至 5 MB')
    if '决定' in keys:
        check(d['决定'] in ('通过','退回'),'审核结论无效')
    def run(sql,*params):
        return db.execute(sql,params).lastrowid
    def transition(state):
        run('UPDATE 报名 SET 状态=%s WHERE 编号=%s',state,bid)
    values=[d.get(k) for k in keys]
    if action=='新增用户':
        kind,name,login,group,pw=values
        login=login.strip()
        check(kind in (S,T),'请选择学生或指导教师')
        user=run('INSERT INTO 用户(姓名,身份) VALUES(%s,%s)',name,kind)
        run('INSERT INTO '+('学生' if kind==S else '教师')+' VALUES(%s,%s,%s)',user,login,group)
        create(db,user,login,kind,pw)
    elif action=='新增级别':
        run('INSERT INTO 竞赛级别(名称) VALUES(%s)',*values)
    elif action=='届次管理':
        from datetime import datetime
        end=datetime.fromisoformat(d['截止时间']).strftime('%Y-%m-%d %H:%M:%S')
        run('INSERT INTO 竞赛届次 VALUES(%s,%s,%s) ON DUPLICATE KEY UPDATE 截止时间=%s',*values[:2],end,end)
    elif action=='赛项配置':
        check(not one(db,"""SELECT 1 FROM 赛项 e JOIN 报名 b ON b.赛项=e.编号
          WHERE e.竞赛=%s AND e.届次=%s AND e.名称=%s AND b.状态 NOT IN ('草稿','已退回')""",*values[:3]),'已有提交，资格不可修改')
        limits=(integer(values[3]),integer(values[4]),values[5])
        run("""INSERT INTO 赛项(竞赛,届次,名称,最少人数,最多人数,限定班级) VALUES(%s,%s,%s,%s,%s,%s)
          ON DUPLICATE KEY UPDATE 最少人数=%s,最多人数=%s,限定班级=%s""",
          *values[:3],*limits,*limits)
    elif action=='创建项目':
        one(db,'SELECT 编号 FROM 学生 WHERE 编号=%s FOR UPDATE',uid)
        team=run('INSERT INTO 队伍(名称) VALUES(%s)',d['队名'])
        run("INSERT INTO 成员(队伍,学生,角色) VALUES(%s,%s,'队长')",team,uid)
        return dict(报名=run('INSERT INTO 报名(队伍,赛项,项目名称,简介,主导师) VALUES(%s,%s,%s,%s,%s)',team,*values[1:]))
    elif action=='修改申报':
        run('UPDATE 报名 SET 项目名称=%s,简介=%s,主导师=%s WHERE 编号=%s',*values,bid)
    elif action=='管理队员':
        sid=one(db,'SELECT 编号 FROM 学生 WHERE 学号=%s FOR UPDATE',d['学号'])
        check(sid and d['操作'] in ('添加','移除'),'学号或操作无效')
        if d['操作']=='添加':
            run("INSERT INTO 成员(队伍,学生,角色) VALUES(%s,%s,'队员')",p['队伍'],sid[0])
        else:
            check(db.execute("DELETE FROM 成员 WHERE 队伍=%s AND 学生=%s AND 角色='队员'",(p['队伍'],sid[0])).rowcount,'只能移除本队队员')
    elif action in ('提交申报','撤回申报','报名审核'):
        op=d['决定'] if action=='报名审核' else action[:2]
        run('INSERT INTO 申报历史(报名,操作者,动作,意见) VALUES(%s,%s,%s,%s)',bid,uid,op,d.get('意见'))
        if op=='通过':
            run('INSERT INTO 指导指派 VALUES(%s,%s)',bid,uid)
        transition({'提交':'待审核','撤回':'草稿','通过':'备赛中','退回':'已退回'}[op])
    elif action=='指派教师':
        run('INSERT INTO 指导指派 VALUES(%s,%s)',bid,d['教师'])
    elif action=='制定计划':
        run('INSERT INTO 备赛计划(报名,目标,到期日) VALUES(%s,%s,%s)',bid,d['目标'],d.get('到期日') or None)
    elif action=='记录训练':
        check(one(db,'SELECT 1 FROM 备赛计划 WHERE 编号=%s AND 报名=%s',d['计划'],bid),'计划不属于本项目')
        run('INSERT INTO 训练记录(记录人,计划,内容) VALUES(%s,%s,%s)',uid,*values)
    elif action in ('提交作品','提交归档材料','指派盲评'):
        work=one(db,'SELECT max(编号) FROM 作品 WHERE 报名=%s',bid)[0]
        if action=='指派盲评':
            run('INSERT INTO 专家任务(报名,教师,作品) VALUES(%s,%s,%s)',bid,d['评委'],work)
            return
        if action=='提交作品':
            work=run('INSERT INTO 作品(报名,名称,说明) VALUES(%s,%s,%s)',bid,d['名称'],d['说明'])
            category='作品'
        else:
            category=d['分类']
            check(category in ('参赛报告','答辩材料'),'归档分类错误')
        run('INSERT INTO 提交材料(作品,分类,来源说明,文件名,文件) VALUES(%s,%s,%s,%s,%s) AS incoming '
            'ON DUPLICATE KEY UPDATE 来源说明=incoming.来源说明,文件名=incoming.文件名,文件=incoming.文件,提交时间=UTC_TIMESTAMP()',
            work,category,d['来源说明'],filename,raw)
        if p['状态']=='备赛中':
            run("UPDATE 备赛计划 SET 状态='已完成' WHERE 报名=%s",bid)
            transition('已提交')
    elif action=='专家评分':
        task=one(db,'SELECT * FROM 专家任务 WHERE 编号=%s AND 教师=%s',d['任务'],uid)
        check(task,'未分配的评审任务')
        one(db,'SELECT 编号 FROM 报名 WHERE 编号=%s FOR UPDATE',task['报名'])
        run('INSERT INTO 评审(任务,报名,作品,创新,技术,展示,意见) VALUES(%s,%s,%s,%s,%s,%s,%s)',
            task['编号'],task['报名'],task['作品'],*(integer(x,0,100) for x in values[:3]),d['意见'])
    elif action=='登记或更正结果':
        won=d['奖等']!='未获奖'
        if won:
            run('INSERT INTO 奖项(报名,奖等) VALUES(%s,%s) ON DUPLICATE KEY UPDATE 奖等=%s',bid,d['奖等'],d['奖等'])
        else:
            run('DELETE FROM 奖项 WHERE 报名=%s',bid)
        dest='已获奖' if won else '未获奖'
        if p['状态']!=dest:
            transition(dest)
    elif action=='登记经费':
        run('INSERT INTO 经费(报名,用途,金额分) VALUES(%s,%s,%s)',bid,d['用途'],integer(d['金额分']))
    elif action=='登记差旅':
        run('INSERT INTO 差旅(报名,经费,出发地,目的地,事由) VALUES(%s,%s,%s,%s,%s)',bid,*values)
    elif action=='存档证书':
        run('INSERT INTO 证书(奖项,证书号,文件名,文件) VALUES(%s,%s,%s,%s)',p['奖项'],d['证书号'],filename,raw)
    elif action=='完成归档':
        transition('已归档')
    elif action=='设置认定规则':
        run('INSERT INTO 认定规则(级别,奖等,学分) VALUES(%s,%s,%s)',*values[:2],integer(d['学分']))
    elif action=='申请实践学分':
        credit(db,uid,p,d)
    elif action=='审核实践学分':
        case=one(db,"SELECT * FROM 实践申请 WHERE 奖项=%s AND 状态='待审核'",p['奖项'])
        check(case,'申请不存在或已审核')
        with db.execute('CALL sp_review_practice_credit(%s,%s,%s,%s)',
                        (case['编号'],uid,d['决定'],d['意见'])) as cursor:
            while cursor.nextset():
                pass
    elif action=='发布经验':
        run('INSERT INTO 经验(报名,作者,心得) VALUES(%s,%s,%s)',bid,uid,d['心得'])
