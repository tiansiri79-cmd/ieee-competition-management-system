// This module is imported only by the generated GitHub Pages frontend.
// The public fixture contains fictitious identities. This is not an authentication service.
const key='ieee-competition:v1', session=key+':uid'
const seed=await fetch(new URL('./demo_seed.json',import.meta.url)).then(r=>r.json())
const check=(valid,message='当前阶段或身份不可办理')=>{if(!valid)throw Error(message)}
const stamp=()=>new Date().toISOString().slice(0,19).replace('T',' ')
const integer=(x,min=1,max=1e9)=>{
  check(String(x).trim() && Number.isInteger(+x)&&+x>=min&&+x<=max,'请输入有效整数')
  return +x
}
const by=(rows,id)=>rows.find(x=>x.编号==id)
const add=(rows,obj)=>{
  const row={...obj,编号:1+Math.max(0,...rows.map(x=>x.编号))}
  rows.push(row)
  return row.编号
}
const same=(a,b)=>a.竞赛===b.竞赛&&a.届次===b.届次
const open=e=>Date.parse(e.截止时间.replace(' ','T')+'+08:00')>=Date.now()
const save=t=>{
  try{localStorage.setItem(key,JSON.stringify(t))}
  catch{throw Error('浏览器存储不足，请减小附件或重置演示数据。本次操作未保存。')}
}
function load(){
  const raw=localStorage.getItem(key)
  if(raw)return JSON.parse(raw)
  const t=structuredClone(seed.tables)
  // Anchor the original demo schedule to the visitor's first day.
  const base=Date.parse(t.竞赛届次.find(e=>e.竞赛===1).截止时间.slice(0,10))
  const delta=Math.floor((Date.now()+8*3600000-base)/86400000)+5
  for(const rows of Object.values(t))for(const r of rows)
    for(const k of ['截止时间','到期日','记录时间','提交时间','办理时间','变更时间'])
      if(r[k])r[k]=new Date(Date.parse(r[k].slice(0,10))+delta*86400000).toISOString().slice(0,10)+r[k].slice(10)
  save(t)
  return t
}

function workspace(t,uid){
  const role=t.账号.find(x=>x.用户===uid).岗位
  const admin=role==='竞赛办',student=role==='学生'
  const name=id=>by(t.用户,id).姓名
  const actions={}, events=t.竞赛.map(c=>({...c,级别名称:by(t.竞赛级别,c.级别).名称}))
  for(const [a,[owner,fields]] of Object.entries(seed.actions))
    if(owner===role)actions[a]=fields?fields.split(' '):[]
  const editions=t.竞赛届次.map(e=>({...e,开放:open(e)})).sort((a,b)=>b.截止时间.localeCompare(a.截止时间))
  const projects=[],history=[],credits=[],versions=[],funds=[],experience=[]
  const stats=editions.map(e=>({竞赛:by(events,e.竞赛).名称,届次:e.届次,参赛项目数:0,获奖项目数:0}))
  const visible=new Set()
  for(const b of t.报名){
    const id=b.编号, matching=x=>x.报名===id
    const members=t.成员.filter(x=>x.队伍===b.队伍)
    const member=members.find(m=>m.学生===uid)
    const mentor=t.指导指派.some(m=>matching(m)&&m.教师===uid)
    if(!admin&&!member&&!mentor&&b.主导师!==uid)continue
    const track=by(t.赛项,b.赛项), event=by(events,track.竞赛)
    const i=editions.findIndex(e=>same(e,track)),ed=editions[i]
    visible.add(i)
    const award=t.奖项.find(matching),cert=!!award&&t.证书.some(z=>z.奖项===award.编号)
    const last=award&&t.实践申请.filter(x=>x.奖项===award.编号).at(-1)
    const rule=last&&last.状态!=='已退回'?by(t.认定规则,last.规则):t.认定规则.find(r=>r.级别===event.级别&&r.奖等===award?.奖等)
    const scores=t.评审.filter(matching),count=t.专家任务.filter(matching).length
    const approved=!['草稿','已退回','待审核'].includes(b.状态)
    const result=award?.奖等||(['已归档','未获奖'].includes(b.状态)?'未获奖':'待公布')
    const leader=member?.角色==='队长'
    const available=Object.keys(actions).filter(a=>{
      if(!seed.actions[a][2].split(' ').includes(b.状态))return false
      if(['管理队员','修改申报','提交申报','撤回申报'].includes(a))return leader&&ed.开放
      if(a==='报名审核')return b.主导师===uid
      if(['指派教师','提交作品'].includes(a))return !count
      if(a==='指派盲评')return !scores.length
      if(['登记或更正结果','存档证书'].includes(a))return !cert
      if(a==='申请实践学分')return leader&&cert&&rule&&(!last||last.状态==='已退回')
      if(a==='审核实践学分')return last?.状态==='待审核'
      return true
    })
    projects.push({...event,...ed,...b,报名:id,竞赛名称:event.名称,赛项名称:track.名称,队名:by(t.队伍,b.队伍).名称,
      导师姓名:name(b.主导师),角色:member?.角色,奖项:award?.编号,奖等:award?.奖等,最终结果:result,审核状态:approved?'已通过':b.状态,
      规则:rule?.编号,学分:rule?.学分,认定状态:last?.状态,有证书:cert,已指派:mentor,
      已评人数:scores.length,指派人数:count,当前均分:scores.length?+(scores.reduce((s,x)=>s+x.得分,0)/scores.length).toFixed(2):null,actions:available})
    if(approved){
      stats[i].参赛项目数++
      if(award)stats[i].获奖项目数++
      for(const m of members)if(!student||m.学生===uid)
        history.push({学生:m.学生,姓名:name(m.学生),报名:id,项目名称:b.项目名称,竞赛:event.名称,届次:ed.届次,角色:m.角色,最终结果:result})
    }
    if(last?.状态==='已认定')for(const f of t.实践分配.filter(x=>x.申请===last.编号))
      if(admin||f.学生===uid)credits.push({报名:id,学生:f.学生,姓名:name(f.学生),核定学分:f.百分值/100})
    versions.push({报名:id,版本:t.作品.filter(matching).length})
    for(const f of t.经费.filter(matching))funds.push({...f,行程:t.差旅.filter(x=>x.经费===f.编号).map(x=>x.出发地+' → '+x.目的地).join(', ')})
    experience.push(...t.经验.filter(matching))
  }
  const blind=t.专家任务.filter(x=>x.教师===uid&&!t.评审.some(r=>r.任务===x.编号)).map(x=>{
    const ext=t.提交材料.find(f=>f.作品===x.作品&&f.分类==='作品').文件名.split('.').pop()
    return {任务:x.编号,扩展:/^(txt|pdf|docx|pptx|xlsx|zip|mp4|png|jpg)$/i.test(ext)?ext:'bin'}
  })
  return {uid,role,name:name(uid),actions,projects,events,editions,history,credits,versions,experience,funds,blind,
    stats:stats.filter((_,i)=>admin||visible.has(i)),eventOptions:seed.options,levels:t.竞赛级别,tracks:t.赛项,rules:t.认定规则,
    teachers:t.用户.filter(x=>x.身份==='指导教师'),effectiveCredits:credits.reduce((s,c)=>s+c.核定学分,0)}
}

function detail(t,p,role){
  check(p,'无权查看项目')
  const rows=a=>a.filter(x=>x.报名===p.报名),person=id=>by(t.用户,id).姓名
  const plans=rows(t.备赛计划),works=rows(t.作品).map((w,i)=>({...w,作品:w.编号,版本:i+1})).reverse()
  const logs=rows(t.申报历史)
  return {plans,works,members:t.成员.filter(m=>m.队伍===p.队伍).map(m=>({...m,学号:by(t.学生,m.学生).学号,姓名:person(m.学生)})),
    mentors:rows(t.指导指派).map(x=>({...x,姓名:person(x.教师)})),
    timeline:rows(t.状态历史).map((x,i)=>({...x,...(i&&['待审核','已退回','草稿','备赛中'].includes(x.状态)?logs.shift():{})})),
    training:t.训练记录.filter(x=>by(plans,x.计划)).map(x=>({...x,姓名:person(x.记录人)})),
    files:t.提交材料.filter(x=>by(works,x.作品)),reviewers:role==='竞赛办'?rows(t.专家任务):[],
    scores:rows(t.评审),expenses:rows(t.经费),trips:rows(t.差旅),certs:t.证书.filter(x=>x.奖项===p.奖项),
    cases:role==='指导教师'?[]:t.实践申请.filter(x=>x.奖项===p.奖项).reverse().map(x=>({...x,
      分配:t.实践分配.filter(f=>f.申请===x.编号).map(f=>({姓名:person(f.学生),学分:f.百分值/100}))}))}
}

function mutate(t,w,a,d){
  const {uid,actions}=w
  check(Object.hasOwn(actions,a))
  const fields=actions[a]
  for(const k of fields)if(k!=='到期日'&&(a!=='竞赛配置'||fields.indexOf(k)<4))
    check(d[k]!=null&&String(d[k]).trim(),'请填写所有必填项')
  const values=Object.fromEntries(fields.map(k=>[k,d[k]??'']))
  const id=+d.报名,p=w.projects.find(x=>x.报名===id),b=by(t.报名,id)
  if(seed.actions[a][2])check(p?.actions.includes(a))
  const now=stamp(),members=t.成员.filter(x=>x.队伍===p?.队伍)
  const transition=状态=>{
    b.状态=状态
    add(t.状态历史,{报名:id,状态,变更时间:now})
  }
  const unique=(arr,k,v)=>check(!arr.some(x=>x[k]===v),'已有相同记录')
  function eligible(sid,track){
    const occupied=t.报名.some(r=>same(track,by(t.赛项,r.赛项))&&t.成员.some(m=>m.学生===sid&&m.队伍===r.队伍))
    check(!occupied,'成员已加入本届其他项目')
  }
  const latest=t.作品.filter(x=>x.报名===id).at(-1)
  const attached=()=>{
    const [文件名,文件]=d.附件
    check(文件名&&文件&&atob(文件).length<=5000000,'附件无效')
    return {文件名,文件}
  }
  switch(a){
    case '新增用户':{
      check(['学生','指导教师'].includes(d.身份)&&!/\s/.test(d.登录名)&&d.登录名.length<=64&&d.初始密码.length>=8&&d.初始密码.length<=128,'账号或密码无效')
      check(!t.账号.some(x=>x.登录名.toLowerCase()===d.登录名.toLowerCase()),'账号重复')
      const 编号=add(t.用户,{姓名:d.姓名,身份:d.身份})
      t.账号.push({用户:编号,岗位:d.身份,登录名:d.登录名,密码:d.初始密码})
      if(d.身份==='学生')t.学生.push({编号,学号:d.登录名,班级:d.班级或院系})
      else t.教师.push({编号,工号:d.登录名,院系:d.班级或院系})
      break
    }
    case '新增级别':unique(t.竞赛级别,'名称',d.名称);add(t.竞赛级别,values);break
    case '竞赛配置':{
      check(by(t.竞赛级别,d.级别)&&Object.entries(seed.options).every(([k,v])=>v.includes(d[k])),'分类或级别无效')
      if(d.官网链接)check(/^https?:\/\/[^\s<>\\"]+$/.test(d.官网链接)&&!new URL(d.官网链接).username,'官网地址无效')
      unique(t.竞赛.filter(x=>x.编号!=d.竞赛),'名称',d.名称)
      values.级别=+d.级别
      if(d.竞赛)Object.assign(by(t.竞赛,d.竞赛),values)
      else add(t.竞赛,values)
      break
    }
    case '届次管理':case '赛项配置':{
      values.竞赛=+d.竞赛
      check(by(t.竞赛,d.竞赛))
      const ed=t.竞赛届次.find(x=>same(x,values))
      if(a==='届次管理'){
        check(Number.isFinite(Date.parse(d.截止时间)),'截止时间无效')
        values.截止时间=d.截止时间.replace('T',' ').slice(0,16)+':00'
        if(ed)Object.assign(ed,values);else t.竞赛届次.push(values)
      }else{
        check(ed,'请先设置届次')
        values.最少人数=integer(d.最少人数)
        values.最多人数=integer(d.最多人数,values.最少人数,999)
        const track=t.赛项.find(x=>same(x,values)&&x.名称===d.名称)
        if(track){
          check(!t.报名.some(r=>r.赛项===track.编号&&!['草稿','已退回'].includes(r.状态)),'已有提交，资格不可修改')
          Object.assign(track,values)
        }else add(t.赛项,values)
      }
      break
    }
    case '创建项目':{
      const track=by(t.赛项,d.赛项)
      check(track&&w.editions.some(e=>same(e,track)&&e.开放)&&by(t.教师,d.主导师),'赛项未开放或导师无效')
      eligible(uid,track)
      unique(t.队伍,'名称',d.队名)
      const 队伍=add(t.队伍,{名称:d.队名})
      t.成员.push({队伍,学生:uid,角色:'队长'})
      const 报名=add(t.报名,{队伍,项目名称:d.项目名称,简介:d.简介,主导师:+d.主导师,赛项:+d.赛项,状态:'草稿'})
      add(t.状态历史,{报名,状态:'草稿',变更时间:now})
      return {报名}
    }
    case '修改申报':check(by(t.教师,d.主导师));Object.assign(b,values,{主导师:+d.主导师});break
    case '管理队员':{
      const s=t.学生.find(x=>x.学号.toLowerCase()===d.学号.toLowerCase())
      check(s,'学号无效')
      if(d.操作==='添加'){
        eligible(s.编号,by(t.赛项,b.赛项))
        t.成员.push({队伍:b.队伍,学生:s.编号,角色:'队员'})
      }else{
        const m=members.find(x=>x.学生===s.编号&&x.角色==='队员')
        check(m&&d.操作==='移除','只能移除本队队员')
        t.成员.splice(t.成员.indexOf(m),1)
      }
      break
    }
    case '提交申报':case '撤回申报':case '报名审核':{
      const op=a==='报名审核'?d.决定:a.slice(0,2)
      if(a==='报名审核')check(['通过','退回'].includes(op))
      if(['提交','通过'].includes(op)){
        const r=by(t.赛项,b.赛项)
        check(members.length>=r.最少人数&&members.length<=r.最多人数&&members.every(m=>['不限',by(t.学生,m.学生).班级].includes(r.限定班级)),'人数或班级不符合赛项资格')
      }
      add(t.申报历史,{报名:id,操作者:uid,动作:op,意见:d.意见,办理时间:now})
      if(op==='通过')t.指导指派.push({报名:id,教师:uid})
      transition(({提交:'待审核',撤回:'草稿',通过:'备赛中',退回:'已退回'})[op])
      break
    }
    case '指派教师':case '指派盲评':{
      const teacher=+(a==='指派教师'?d.教师:d.评委)
      check(by(t.教师,teacher)&&teacher!==b.主导师&&!t.指导指派.some(x=>x.报名===id&&x.教师===teacher),'导师必须回避或已指派')
      if(a==='指派教师')t.指导指派.push({报名:id,教师:teacher})
      else{
        check(latest&&!t.专家任务.some(x=>x.报名===id&&x.教师===teacher),'评委重复或无作品')
        add(t.专家任务,{报名:id,教师:teacher,作品:latest.编号})
      }
      break
    }
    case '制定计划':add(t.备赛计划,{报名:id,...values,状态:'进行中'});break
    case '记录训练':
      check(by(t.备赛计划,d.计划)?.报名===id)
      add(t.训练记录,{计划:+d.计划,记录人:uid,内容:d.内容,记录时间:now});break
    case '提交作品':case '提交归档材料':{
      const work=a==='提交作品'
      check(work||['答辩材料','参赛报告'].includes(d.分类))
      const 作品=work?add(t.作品,{报名:id,名称:d.名称,说明:d.说明}):latest.编号
      const 分类=work?'作品':d.分类
      const row={作品,分类,来源说明:d.来源说明,提交时间:now,...attached()}
      const old=t.提交材料.find(x=>x.作品===作品&&x.分类===分类)
      if(old)Object.assign(old,row);else add(t.提交材料,row)
      if(b.状态==='备赛中'){
        for(const plan of t.备赛计划.filter(x=>x.报名===id))plan.状态='已完成'
        transition('已提交')
      }
      break
    }
    case '专家评分':{
      const task=by(t.专家任务,d.任务)
      check(task?.教师===uid&&!t.评审.some(x=>x.任务===task.编号),'无待办评分任务')
      const [创新,技术,展示]=[d.创新,d.技术,d.展示].map(x=>integer(x,0,100))
      const {报名,作品}=task
      add(t.评审,{报名,作品,任务:task.编号,创新,技术,展示,意见:d.意见,得分:Math.round((创新*4+技术*4+展示*2)/10)})
      if(t.评审.filter(x=>x.报名===报名).length===t.专家任务.filter(x=>x.报名===报名).length){
        by(t.报名,报名).状态='已评审'
        add(t.状态历史,{报名,状态:'已评审',变更时间:now})
      }
      break
    }
    case '登记或更正结果':{
      const win=d.奖等!=='未获奖',target=win?'已获奖':'未获奖'
      if(!win)t.奖项=t.奖项.filter(x=>x.报名!==id)
      else if(p.奖项)by(t.奖项,p.奖项).奖等=d.奖等
      else add(t.奖项,{报名:id,奖等:d.奖等})
      if(b.状态!==target)transition(target)
      break
    }
    case '登记经费':add(t.经费,{报名:id,用途:d.用途,金额分:integer(d.金额分)});break
    case '登记差旅':
      check(by(t.经费,d.经费)?.报名===id,'经费不属于本项目')
      add(t.差旅,{报名:id,...values,经费:+d.经费});break
    case '存档证书':
      unique(t.证书,'证书号',d.证书号)
      add(t.证书,{奖项:p.奖项,证书号:d.证书号,...attached()});break
    case '完成归档':
      check((!p.奖项||p.有证书)&&t.提交材料.filter(f=>f.作品===latest?.编号).length===3,'请补齐最新作品、报告、答辩材料与获奖证书')
      transition('已归档');break
    case '设置认定规则':
      check(by(t.竞赛级别,d.级别)&&!t.认定规则.some(x=>x.级别==d.级别&&x.奖等===d.奖等),'规则重复或级别无效')
      add(t.认定规则,{级别:+d.级别,奖等:d.奖等,学分:integer(d.学分)});break
    case '申请实践学分':{
      const 成果标识=d.成果标识.normalize('NFKC').toLowerCase().replace(/\s/g,'')
      check(成果标识.length>=2&&成果标识.length<=80,'成果标识应为 2–80 字')
      const prior=t.实践申请.filter(x=>x.成果标识===成果标识)
      check(!prior.some(x=>x.状态==='待审核'),'该成果正在审核')
      const old=prior.find(x=>x.状态==='已认定')
      check(!old||(by(t.认定规则,old.规则).学分<p.学分&&t.实践分配.some(f=>f.申请===old.编号&&f.学生===uid)),'同一成果只认最高值')
      const shares=members.map(m=>{
        const n=d.分配[m.学生]
        check(/^\d+(\.\d{1,2})?$/.test(n),'学分非负，最多两位小数')
        return {学生:m.学生,百分值:Math.round(n*100)}
      })
      check(Object.keys(d.分配).length===shares.length&&shares.reduce((s,x)=>s+x.百分值,0)===p.学分*100,'分配合计须等于团队标准')
      const 申请=add(t.实践申请,{奖项:p.奖项,申请人:uid,规则:p.规则,成果标识,状态:'待审核',提交时间:now})
      t.实践分配.push(...shares.map(x=>({...x,申请})))
      break
    }
    case '审核实践学分':{
      const claim=t.实践申请.find(x=>x.奖项===p.奖项&&x.状态==='待审核')
      check(claim&&['通过','退回'].includes(d.决定))
      if(d.决定==='通过'){
        const shares=t.实践分配.filter(x=>x.申请===claim.编号)
        check(p.有证书&&shares.length===members.length&&members.every(m=>shares.some(f=>f.学生===m.学生))&&
          shares.reduce((s,x)=>s+x.百分值,0)===p.学分*100,'证书或分配不符')
        const old=t.实践申请.find(x=>x.成果标识===claim.成果标识&&x.状态==='已认定')
        if(old){
          check(by(t.认定规则,old.规则).学分<p.学分&&t.实践分配.some(f=>f.申请===old.编号&&f.学生===claim.申请人),'同一成果只认最高值')
          old.状态='已替代'
        }
      }
      Object.assign(claim,{状态:d.决定==='通过'?'已认定':'已退回',审核人:uid,意见:d.意见})
      break
    }
    case '发布经验':add(t.经验,{作者:uid,报名:id,心得:d.心得});break
    default:throw Error('未知操作')
  }
  return '已保存'
}

// All writes operate on a fresh snapshot. Validation errors never publish partial state.
async function dispatch(url,body){
  const {pathname:path,searchParams:q}=new URL(url,location.origin)
  const uid=Number(sessionStorage.getItem(session)),t=load()
  if(path==='/session'){
    const user=t.账号.find(x=>x.登录名.toLowerCase()===body.login.trim().toLowerCase())
    check(user&&user.密码===body.password,'账号或密码错误')
    sessionStorage.setItem(session,user.用户)
    return '登录成功'
  }
  if(path==='/logout'){sessionStorage.removeItem(session);return}
  const user=t.账号.find(x=>x.用户===uid)
  if(!user&&path==='/workspace')return null
  check(user&&(!body||body.uid===uid),'请重新登录')
  if(path==='/password'){
    check(user.密码===body.old&&body.password!==body.old&&body.password.length>=8&&body.password.length<=128,'原密码不正确或新密码无效')
    user.密码=body.password
    save(t)
    sessionStorage.removeItem(session)
    return
  }
  const w=workspace(t,uid)
  if(path==='/workspace')return w
  if(path==='/detail')return detail(t,w.projects.find(p=>p.报名==q.get('id')),w.role)
  if(path==='/action'){
    const result=mutate(t,w,body.action,body.data)
    save(t)
    return result
  }
  if(path==='/file'){
    const id=q.get('id'),kind=q.get('table')
    if(kind==='盲评'){
      const task=by(t.专家任务,id)
      check(task?.教师===uid)
      return t.提交材料.find(f=>f.作品===task.作品&&f.分类==='作品').文件
    }
    check(['证书','提交材料'].includes(kind))
    const file=by(t[kind],id),project=kind==='证书'?by(t.奖项,file.奖项):by(t.作品,file.作品)
    check(w.projects.some(x=>x.报名===project.报名))
    return file.文件
  }
  throw Error('未知请求')
}
export function request(url,body){
  return navigator.locks?navigator.locks.request(key,()=>dispatch(url,body)):dispatch(url,body)
}
document.querySelector('#resetDemo').onclick=()=>{
  localStorage.removeItem(key)
  sessionStorage.removeItem(session)
  location.replace('./index.html')
}
document.addEventListener('click',async e=>{
  const link=e.target.closest('a[href^="#file?"]')
  if(!link)return
  e.preventDefault()
  const base64=await request('/'+link.hash.slice(1))
  const a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob([Uint8Array.from(atob(base64),c=>c.charCodeAt(0))]))
  a.download=link.download
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),2000)
})
