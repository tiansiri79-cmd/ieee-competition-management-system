export const $=(s,r=document)=>r.querySelector(s), state={}
export const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
export const money=n=>'¥'+(n/100).toFixed(2)
export const project=id=>state.projects.find(p=>p.报名==id)
export const empty=(s='暂无记录')=>`<p class="empty">${esc(s)}</p>`
export const button=(a,attrs='',label=a)=>state.actions[a]?`<button class="secondary" data-action="${a}" ${attrs}>${esc(label)}</button>`:''
export function official(url,compact=false){
  if(!/^https?:\/\//.test(url))return ''
  try{new URL(url)}catch{return ''}
  return `<a class="${compact?'quick-link':'primary'}" href="${esc(url)}" target="_blank" rel="noopener noreferrer">${compact?'官网':'前往官方网站'} ↗</a>`
}
export function badges(c){
  const tier=c.推免类别
  return `<div class="badges"><span class="tag">${esc(c.级别名称)}</span>
    <span class="tag" data-tier="${esc(tier)}">${tier==='未纳入推免'?'':'推免 '}${esc(tier)}</span>
    <span class="tag subject">${esc(c.学科类别)}</span></div>`
}
export function toast(msg){
  $('#toast').textContent=msg
  $('#toast').hidden=false
  clearTimeout(toast.id)
  toast.id=setTimeout(()=>$('#toast').hidden=true,2600)
}
export async function request(url,body){
  const res=await fetch(url,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{})
  if(res.status===401){if(state.uid)location.reload();return null}
  const data=await res.json()
  if(!res.ok)throw Error(data)
  return data
}
export async function refresh(){
  const data=await request('/workspace'+(state.uid?'?uid='+state.uid:''))
  if(data)Object.assign(state,data)
  return !!data
}
export function panel(title,back){
  const drawer=$('#drawer')
  $('#return').hidden=!back
  $('#return').onclick=back||null
  $('.dialog-bar h2').textContent=title
  $('#body').onclick=null
  $('#body').replaceChildren()
  if(!drawer.open)drawer.showModal()
  drawer.scrollTop=0
  return $('#body')
}
export function download(table,id,name){
  return `<a download="${esc(name)}" href="/file?${new URLSearchParams({table,id,uid:state.uid})}">↓ ${esc(name)}</a>`
}
const hints={
 '竞赛配置':'名称、级别、学科类别和推免类别必填。官网链接可留空，仅支持 http:// 或 https://。分类请按当年清单核实。',
 '创建项目':'创建人自动成为队长。保存草稿后可按学号添加队员。',
 '管理队员':'使用学号添加或移除队员。队长不可移除，提交后名单冻结。',
 '提交申报':'提交后冻结队员名单，截止前队长可以撤回。',
 '届次管理':'相同竞赛与届次将更新截止时间。',
 '赛项配置':'相同竞赛、届次与名称将更新资格。提交报名后锁定。',
 '提交作品':'提交时自动创建新版本。请移除作者、学校和文件元数据中的身份信息。分派评委后版本锁定。',
 '提交归档材料':'关联最新作品，同类材料将替换原件。',
 '指派盲评':'可分派多名非本队导师。首份评分提交后名单锁定。',
 '专家评分':'创新 40% · 技术 40% · 展示 20%，每项满分 100。',
 '完成归档':'请确认最新作品、报告、答辩材料齐全，获奖项目须已存档证书。',
 '申请实践学分':'同一成果请沿用同一标识。团队总额按认定规则计算，按贡献调整分配。',
 '登记或更正结果':'证书存档后锁定结果。选择未获奖将清除原奖项。'
}
function choices(k,a,d,data){
  if(state.eventOptions[k])return state.eventOptions[k].map(v=>[v,v])
  const list=x=>x.map(v=>[v.编号,v.名称])
  const fixed={身份:['学生','指导教师'],操作:['添加','移除'],决定:['通过','退回'],分类:['参赛报告','答辩材料']}
  if(fixed[k])return fixed[k].map(v=>[v,v])
  if(k==='竞赛')return list(state.events)
  if(k==='级别')return list(state.levels)
  if(k==='届次'&&a==='赛项配置')return state.editions.filter(x=>x.竞赛==data.竞赛).map(x=>[x.届次,x.届次])
  if(k==='赛项')return state.tracks.filter(t=>state.editions.some(e=>e.竞赛===t.竞赛&&e.届次===t.届次&&e.开放)).map(t=>[t.编号,state.events.find(c=>c.编号===t.竞赛).名称+' · '+t.届次+' · '+t.名称])
  if(['主导师','教师','评委'].includes(k))return state.teachers.filter(t=>k==='主导师'||(!d.mentors.some(m=>m.教师===t.编号)&&!d.reviewers.some(m=>m.教师===t.编号))).map(t=>[t.编号,t.姓名])
  if(k==='经费')return d.expenses.map(t=>[t.编号,t.用途+' · '+money(t.金额分)])
  if(k==='计划')return d.plans.map(t=>[t.编号,t.目标])
}
const labels={班级或院系:'班级或院系',登录名:'学号或工号',初始密码:'初始密码（8–128 位）',到期日:'到期日（选填）',金额分:'金额（元）',附件:'附件（最多 5 MB）',限定班级:'限定班级（可填“不限”）',来源说明:'材料来源',奖等:'奖等'}
function field(k,a,d,data,p){
  const opts=choices(k,a,d,data)
  const val=k==='截止时间'&&data[k]?data[k].replace(' ','T'):data[k]??''
  const optional=k==='到期日'||(a==='竞赛配置'&&!['名称','级别','学科类别','推免类别'].includes(k))
  const attrs=`name="${k}" ${optional?'':'required'}`
  let input
  if(k==='分配'){
    const cents=p.学分*100,n=d.members.length
    return `<fieldset><legend>全队共 ${p.学分} 分</legend>${d.members.map((m,i)=>`<label>${esc(m.姓名)} · ${m.角色}<input type="number" required min="0" step=".01" name="share${m.学生}" value="${(Math.floor(cents/n)+(i<cents%n?1:0))/100}"></label>`).join('')}</fieldset>`
  }
  if(opts)input=`<select ${attrs}><option value="">${opts.length?'请选择':'暂无可选项'}</option>${opts.map(([id,name])=>`<option value="${esc(id)}" ${id==val||opts.length===1?'selected':''}>${esc(name)}</option>`).join('')}</select>`
  else if(['说明','简介','意见','心得','内容','目标','推免说明','参赛对象要求','竞赛简介','参赛指引'].includes(k))input=`<textarea ${attrs}>${esc(val)}</textarea>`
  else{
    const score=['创新','技术','展示'].includes(k)
    const type=({附件:'file',截止时间:'datetime-local',到期日:'date',初始密码:'password',官网链接:'url'})[k]||(score||['最少人数','最多人数','金额分','学分'].includes(k)?'number':'text')
    const grades=k==='奖等'&&a==='登记或更正结果'
    input=`<input type="${type}" ${attrs} value="${esc(val)}" ${score?'min="0" max="100"':k==='金额分'?'min=".01" step=".01"':type==='number'?'min="1"':''} ${grades?'list="grades"':''}>`
    if(grades)input+=`<datalist id="grades">${[...state.rules.filter(r=>r.级别===p.级别).map(r=>r.奖等),'未获奖'].map(x=>`<option value="${esc(x)}"></option>`).join('')}</datalist>`
  }
  return `<label>${labels[k]||k}${input}</label>`
}
function encode(file){
  if(!file.size||file.size>5000000)throw Error('请选择 1 字节至 5 MB 的文件')
  return new Promise((resolve,reject)=>{
    const reader=new FileReader()
    reader.onload=()=>resolve([file.name,reader.result.split(',')[1]])
    reader.onerror=()=>reject(Error('读取附件失败'))
    reader.readAsDataURL(file)
  })
}
export function actionForm(a,context,d,back,saved){
  const title=a==='竞赛配置'?(context.竞赛?'编辑竞赛':'新增竞赛'):a
  const p=project(context.报名),root=panel(title,back)
  const defaults={最少人数:1,最多人数:5,限定班级:'不限',来源说明:'原创',...context}
  if(a==='修改申报')Object.assign(defaults,p)
  let evidence=''
  if(a==='专家评分')evidence=download('盲评',context.任务,'匿名作品-'+context.任务+'.'+context.扩展)
  if(a==='审核实践学分')evidence=`<p>${esc(d.cases[0].成果标识)} · ${d.cases[0].分配.map(x=>esc(x.姓名)+' '+x.学分+' 分').join(' / ')}</p>`+d.certs.map(c=>download('证书',c.编号,c.文件名)).join('')
  root.innerHTML=`${p?`<h3>${esc(p.项目名称)}</h3>`:''}${hints[a]?`<p class="note">${hints[a]}</p>`:''}${evidence}
    <form><div class="fields ${a==='竞赛配置'?'event-fields':''}">${state.actions[a].map(k=>field(k,a,d,defaults,p)).join('')}</div>
    <button class="primary">${a==='竞赛配置'?'保存竞赛':'确认'+a}</button><output role="alert"></output></form>`
  const form=$('form',root)
  if(a==='新增用户')form.elements.身份.onchange=()=>{
    const teacher=form.elements.身份.value==='指导教师'
    form.elements.登录名.parentElement.firstChild.textContent=teacher?'工号':'学号'
    form.elements.班级或院系.parentElement.firstChild.textContent=teacher?'院系':'班级'
  }
  if(a==='赛项配置')form.elements.竞赛.onchange=()=>{
    form.elements.届次.parentElement.outerHTML=field('届次',a,d,{竞赛:form.elements.竞赛.value},p)
  }
  form.onsubmit=async e=>{
    e.preventDefault()
    const b=$('button',form)
    b.disabled=true
    try{
      const data=Object.fromEntries(new FormData(form))
      if(a==='竞赛配置'&&context.竞赛)data.竞赛=context.竞赛
      for(const k in data)if(k!=='初始密码'&&typeof data[k]==='string')data[k]=data[k].trim()
      if(data.附件)data.附件=await encode(data.附件)
      if(data.金额分)data.金额分=Math.round(Number(data.金额分)*100)
      if(a==='申请实践学分')data.分配=Object.fromEntries(d.members.map(m=>[m.学生,data['share'+m.学生]]))
      const result=await request('/action',{uid:state.uid,action:a,data:{报名:context.报名,任务:context.任务,...data }})
      await refresh()
      $('#drawer').close()
      saved(result)
      toast(a+'已保存')
    }catch(err){$('output',form).textContent=err.message}
    finally{b.disabled=false}
  }
}
