import {$,state,esc,refresh,request,toast,panel,actionForm,button,empty,badges,official} from './common.js'
import {openProject,query} from './records.js'

const root=$('#view')
const lanes=['申报中','备赛中','评审中','已结项']
const stage=p=>p.审核状态!=='已通过'?0:p.状态==='备赛中'?1:['已提交','已评审'].includes(p.状态)?2:3
const demos=[['admin','竞赛办管理员','林老师'],['T003','主导师','周宁'],['S1002','学生队长','陈晨'],['S1004','学生队员','许舟'],['T011','导师 / 评委','程知行'],['T012','独立评委','陆明']]
function login(){
  $('#gate').hidden=false
  const form=$('#signin')
  $('#demo').innerHTML=demos.map(([id,role,name])=>`<button type="button" data-login="${id}"><small>${role}</small>${name}</button>`).join('')
  $('#demo').onclick=e=>{
    const b=e.target.closest('button')
    if(!b)return
    $('#demo .on')?.classList.remove('on')
    b.classList.add('on')
    form.elements.login.value=b.dataset.login
    form.elements.password.value='Demo@2026'
    form.requestSubmit()
  }
  form.onsubmit=async e=>{
    e.preventDefault()
    const b=$('.primary',form)
    b.disabled=true
    try{await request('/session',Object.fromEntries(new FormData(form)));location.reload()}
    catch(err){$('output',form).textContent=err.message;b.disabled=false}
  }
}
function board(){
  const list=state.projects
  const todo=state.blind.map(t=>button('专家评分',`data-task="${t.任务}"`,'专家评分 · 匿名作品 #'+t.任务))
  for(const p of list){
    let task,tab=0
    if(p.actions.includes('报名审核'))task='报名审核'
    else if(p.actions.includes('审核实践学分')){task='学分审核';tab=4}
    else if(p.actions.includes('申请实践学分')){task='学分申请';tab=4}
    else if(p.actions.includes('指派盲评')&&!p.指派人数){task='分配评委';tab=2}
    else if(p.actions.includes('登记或更正结果')&&p.状态==='已评审'){task='登记结果';tab=4}
    else if(p.actions.includes('提交申报'))task='完善申报'
    else if(p.actions.includes('记录训练')){task='备赛记录';tab=1}
    else if(p.actions.includes('存档证书')){task='存档证书';tab=4}
    if(task)todo.push(`<button class="secondary" data-id="${p.报名}" data-section="${tab}">${task} · ${esc(p.项目名称)}</button>`)
  }
  const metrics=[['全部项目',list.length,''],['待审核',list.filter(p=>p.状态==='待审核').length,'待审核'],['正在备赛',list.filter(p=>stage(p)===1).length,'备赛中'],['获奖项目',list.filter(p=>p.奖项).length,'已获奖']]
  root.innerHTML=`<div class="heading"><h1>项目管理</h1>${button('创建项目','','＋ 创建项目')}</div>
    <div class="metrics">${metrics.map(([name,n,f],i)=>`<button data-filter="${f}"><span>${name}</span><strong>${n}</strong><i>${['▤','◷','◎','☆'][i]}</i></button>`).join('')}</div>
    <div class="todo"><b>我的待办 · ${todo.length}</b>${todo.join('')||'<small>当前没有待办事项</small>'}</div>
    <div class="tools"><h2>项目看板</h2><input type="search" placeholder="搜索项目、竞赛或队伍">
    <select aria-label="阶段"><option value="">全部阶段</option>${[...lanes,'待审核','已获奖'].map(s=>`<option>${s}</option>`).join('')}</select></div><div class="board"></div>`
  const input=$('.tools input'),filter=$('.tools select')
  function draw(){
    const f=filter.value
    const visible=list.filter(p=>[p.项目名称,p.竞赛名称,p.队名].join(' ').toLowerCase().includes(input.value.trim().toLowerCase())&&
      (!f||f===lanes[stage(p)]||f===p.状态||(f==='已获奖'&&p.奖项)))
    $('.board').innerHTML=lanes.map((name,i)=>{
      const items=visible.filter(p=>stage(p)===i)
      return `<section class="lane"><h3>${name} <small>${items.length}</small></h3>${items.map(p=>`<button class="card" data-id="${p.报名}">
        <div class="row"><span class="tag">${p.状态}</span><small>#${String(p.报名).padStart(3,'0')}</small></div>
        <strong>${esc(p.项目名称)}</strong><small>${esc(p.竞赛名称)} · ${esc(p.推免类别)}</small>
        <div class="row meta"><span>${esc(p.队名)}</span><span>${esc(i===3?p.最终结果:p.导师姓名)}</span></div></button>`).join('')||empty('暂无项目')}</section>`
    }).join('')
  }
  input.oninput=filter.onchange=draw
  $('.metrics').onclick=e=>{filter.value=e.target.closest('button').dataset.filter;draw()}
  draw()
}
const editions=c=>state.editions.filter(e=>e.竞赛===c.编号)
const tracks=e=>state.tracks.filter(t=>t.竞赛===e.竞赛&&t.届次===e.届次)
const editEvent=c=>button('竞赛配置',`data-event="${c.编号}"`,'编辑竞赛')
const applyTrack=t=>button('创建项目',`data-track="${t.编号}"`,'申报参赛')
const teamSize=t=>t.最少人数===t.最多人数?t.最少人数+' 人':t.最少人数+'–'+t.最多人数+' 人'
function eventCard(c){
  const list=editions(c),latest=list[0],items=latest?tracks(latest):[]
  const open=list.filter(e=>e.开放).flatMap(tracks)
  const sizes=items.length?teamSize({最少人数:Math.min(...items.map(t=>t.最少人数)),最多人数:Math.max(...items.map(t=>t.最多人数))}):''
  const deadline=latest?`${esc(latest.届次)} 届 · ${esc(latest.截止时间.slice(0,16))} ${latest.开放?'截止':'已截止'}`:'暂无届次'
  const apply=open.length===1?applyTrack(open[0]):open.length&&state.actions.创建项目?`<button class="secondary" data-guide="${c.编号}">申报参赛</button>`:''
  return `<section class="panel event-card">${badges(c)}<h3>${esc(c.名称)}</h3>
    <p class="organizer" title="${esc(c.主办单位)}">主办 · ${esc(c.主办单位||'待公布')}</p>
    <p class="deadline">${deadline}${sizes?' · '+esc(sizes):''}</p>
    <p class="eligibility">${esc(c.参赛对象要求||'参赛要求待公布')}</p>
    <footer><button class="secondary" data-guide="${c.编号}">详情与指引</button>${official(c.官网链接,true)}
      ${editEvent(c)}${apply}</footer></section>`
}
function guide(id){
  const c=state.events.find(c=>c.编号===id),box=panel('详情与指引')
  const section=(name,value)=>`<section class="block"><h3>${name}</h3><p>${esc(value||'待公布')}</p></section>`
  const list=editions(c).map(e=>`<div class="edition">
    <div class="row"><b>${esc(e.届次)} 届</b><small>${e.开放?'截止':'已截止'} · ${esc(e.截止时间.slice(0,16))}</small>
    ${button('届次管理',`data-event="${id}" data-year="${esc(e.届次)}"`,'调整截止时间')}</div>
    ${tracks(e).map(t=>`<div class="row"><div>${esc(t.名称)}<small>${esc(teamSize(t))} · 班级${esc(t.限定班级)}</small></div>
      ${e.开放?applyTrack(t):''}${button('赛项配置',`data-edit="${t.编号}"`,'编辑赛项')}</div>`).join('')||empty('暂无赛项')}
    </div>`).join('')
  box.innerHTML=`<div class="intro"><h2>${esc(c.名称)}</h2>${badges(c)}
    <p>主办单位 · ${esc(c.主办单位||'待公布')}</p></div>
    <div class="actions guide-actions">${official(c.官网链接)}${editEvent(c)}</div>
    ${section('推免政策 · '+esc(c.推免类别),c.推免说明||'请以当年教务部清单和学院推免细则为准。')}
    ${section('竞赛简介',c.竞赛简介)}${section('参赛学生要求',c.参赛对象要求)}${section('参赛与备赛指引',c.参赛指引)}
    <section class="block"><div class="row"><h3>届次与赛项</h3><div class="actions">
      ${button('届次管理',`data-event="${id}"`)}${button('赛项配置',`data-event="${id}"`)}</div></div>
    ${list||empty('暂无届次')}</section>`
  box.onclick=e=>{
    const b=e.target.closest('button[data-action]')
    if(b)startAction(b,()=>guide(id))
  }
}
function events(){
  const previous=$('.catalog-filters')
  const values=previous?new FormData(previous):new FormData()
  const select=(k,options)=>`<select name="${k}" aria-label="${k}筛选"><option value="">全部${k}</option>
    ${options.map(v=>`<option value="${esc(v)}">${esc(v)}</option>`).join('')}</select>`
  root.innerHTML=`<div class="heading"><h1>竞赛库</h1><div class="actions">${button('新增用户')}${button('新增级别')}${button('竞赛配置','','＋ 新增竞赛')}</div></div>
    <form class="catalog-filters" role="search"><input name="关键词" type="search" aria-label="搜索竞赛" placeholder="搜索竞赛、主办单位、简介或参赛要求">
    ${select('级别',state.levels.map(l=>l.名称))}${select('推免类别',state.eventOptions.推免类别)}${select('学科类别',state.eventOptions.学科类别)}</form>
    <div class="catalog"></div>
    <section class="panel"><div class="row"><h3>学分认定规则</h3>${button('设置认定规则')}</div>
    ${state.levels.map(l=>`<div class="rule"><b>${esc(l.名称)}</b>${state.rules.filter(r=>r.级别===l.编号).map(r=>`<span>${esc(r.奖等)} · ${r.学分} 分</span>`).join('')||'暂无规则'}</div>`).join('')}</section>`
  const form=$('.catalog-filters')
  for(const [k,v] of values)form.elements[k].value=v
  function draw(){
    const f=Object.fromEntries(new FormData(form))
    const keyword=f.关键词.trim().toLowerCase()
    const matched=state.events.filter(c=>(!f.级别||c.级别名称===f.级别)&&(!f.推免类别||c.推免类别===f.推免类别)&&
      (!f.学科类别||c.学科类别===f.学科类别)&&[c.名称,c.主办单位,c.竞赛简介,c.参赛对象要求].join(' ').toLowerCase().includes(keyword))
    $('.catalog').innerHTML=matched.map(eventCard).join('')||empty('没有符合条件的竞赛，请调整筛选条件')
  }
  form.onsubmit=e=>e.preventDefault()
  form.oninput=draw
  draw()
}
function render(){
  const path='/'+(new URLSearchParams(location.search).get('page')||'')
  document.querySelectorAll('nav a')[path==='/events'?1:path==='/query'?2:0].setAttribute('aria-current','page')
  $('#app').hidden=false
  $('#profile').textContent=state.name+' · '+state.role
  if(path==='/events')events()
  else if(path==='/query')query(root)
  else board()
  document.title=$('h1',root).textContent+' · 学科竞赛项目管理系统'
}
root.onclick=e=>{
  const b=e.target.closest('button')
  if(!b)return
  const {id,section,guide:guideId,action}=b.dataset
  if(id)openProject(+id,render,Number(section||0))
  if(guideId)guide(+guideId)
  if(action)startAction(b)
}
function startAction(b,back){
  const {action,track,event,task,year,edit}=b.dataset
  const preset={赛项:track,竞赛:event,任务:task,扩展:state.blind.find(t=>t.任务==task)?.扩展}
  if(action==='竞赛配置'&&event)Object.assign(preset,state.events.find(c=>c.编号==event))
  if(year)Object.assign(preset,state.editions.find(t=>t.竞赛==event&&t.届次===year))
  if(edit)Object.assign(preset,state.tracks.find(t=>t.编号==edit))
  actionForm(action,preset,null,back,result=>{
    render()
    if(result.报名)openProject(result.报名,render)
  })
}
$('#close').onclick=()=>$('#drawer').close()
$('#logout').onclick=async()=>{await request('/logout',{});location.replace('./index.html')}
$('#profile').onclick=()=>{
  const box=panel('修改密码')
  box.innerHTML=`<form><label>当前密码<input type="password" autocomplete="current-password" name="old" required></label>
   <label>新密码<input type="password" autocomplete="new-password" minlength="8" maxlength="128" name="password" required></label>
   <button class="primary">保存并重新登录</button><output></output></form>`
  $('form',box).onsubmit=async e=>{
    e.preventDefault()
    try{await request('/password',{uid:state.uid,...Object.fromEntries(new FormData(e.target))});location.replace('./index.html')}
    catch(err){$('output',box).textContent=err.message}
  }
}
refresh().then(ok=>ok?render():login()).catch(e=>toast(e.message))
