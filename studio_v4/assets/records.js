import {$,esc,state,project,money,button,download,panel,request,empty,actionForm,toast,badges,official} from './common.js'

const tabs=['基本信息','备赛记录','作品评审','经费差旅','成果归档']
const groups=[
 '管理队员 修改申报 提交申报 撤回申报 报名审核 指派教师',
 '制定计划 记录训练',
 '提交作品 提交归档材料 指派盲评',
 '登记经费 登记差旅',
 '登记或更正结果 存档证书 申请实践学分 审核实践学分 完成归档 发布经验'
]
const line=(key,html)=>`<div class="line"><b>${esc(key)}</b><span>${html}</span></div>`
const block=(title,content)=>`<section class="block"><h3>${title}</h3>${content||empty()}</section>`
const date=t=>new Date(t.replace(' ','T')+'Z').toLocaleString('zh-CN',{hour12:false})
export async function openProject(id,render,tab=0){
  try{
    const p=project(id),d=await request('/detail?id='+id+'&uid='+state.uid)
    // 根据所选项目的实际数据过滤无可用选项的表单。
    function available(a){
      if(a==='记录训练')return d.plans.length>0
      if(a==='登记差旅')return d.expenses.length>0
      if(a==='指派教师'||a==='指派盲评')return state.teachers.some(t=>![...d.mentors,...d.reviewers].some(m=>m.教师===t.编号))
      return true
    }
    function show(i){
      const root=panel('项目详情')
      root.innerHTML=`<div class="intro"><small>${esc(p.竞赛名称)} · ${esc(p.届次)}</small>
        <h2>${esc(p.项目名称)}</h2><p>${esc(p.队名)}　/　${p.状态}　/　${esc(p.导师姓名)} 指导</p></div>
        <div class="tabs">${tabs.map((t,j)=>`<button data-tab="${j}" class="${j===i?'on':''}">${t}</button>`).join('')}</div>
        <div class="actions">${groups[i].split(' ').filter(a=>p.actions.includes(a)&&available(a)).map(a=>button(a)).join('')}</div>
        ${content(i)}
        <details class="timeline" ${i===0?'open':''}><summary>流程时间线 · ${d.timeline.length} 个节点</summary>
        ${d.timeline.map(t=>line(t.状态,esc([t.动作,t.意见,date(t.变更时间)].filter(Boolean).join(' · ')))).join('')}</details>`
      root.onclick=e=>{
        const el=e.target.closest('button')
        if(!el)return
        if(el.dataset.tab!==undefined)show(+el.dataset.tab)
        if(el.dataset.action)actionForm(el.dataset.action,{报名:id},d,()=>show(i),()=>{render();openProject(id,render,i)})
      }
    }
    function content(i){
      if(i===0)return block('项目简介',esc(p.简介)+line('赛项',esc(p.赛项名称))+line('截止时间',esc(p.截止时间)))+
        block('竞赛与资格',badges(p)+`<p class="requirement">${esc(p.参赛对象要求||'参赛要求待公布')}</p>`+official(p.官网链接,true))+
        block('参赛队伍',d.members.map(m=>line(m.角色,esc(m.姓名+' · '+m.学号))).join('')+line('指导教师',esc(d.mentors.map(m=>m.姓名).join('、')||p.导师姓名)))
      if(i===1)return block('备赛计划与训练',d.plans.map(j=>line(j.状态,esc(j.目标+' · '+(j.到期日||'未设日期')))+d.training.filter(t=>t.计划===j.编号).map(t=>line(t.姓名,esc(t.内容)+'<small>'+date(t.记录时间)+'</small>')).join('')).join(''))
      if(i===2)return block('作品版本与材料',d.works.map(w=>`<h4>V${w.版本} · ${esc(w.名称)}</h4><p>${esc(w.说明)}</p>`+
        d.files.filter(f=>f.作品===w.作品).map(f=>line(f.分类,download('提交材料',f.编号,f.文件名)+' · '+esc(f.来源说明))).join('')).join(''))+
        block('独立盲评',line('已评 / 指派',p.已评人数+' / '+p.指派人数)+line('当前均分',p.当前均分??'—')+
        d.scores.map((r,j)=>line('评委 '+(j+1),`${r.得分} 分 · ${esc(r.意见)}<small>创新 ${r.创新}　技术 ${r.技术}　展示 ${r.展示}</small>`)).join(''))
      if(i===3)return block('项目支出 · '+money(d.expenses.reduce((s,r)=>s+r.金额分,0)),
        d.expenses.map(r=>line(r.用途,money(r.金额分))+d.trips.filter(t=>t.经费===r.编号).map(t=>line('差旅',esc(t.出发地+' → '+t.目的地+' · '+t.事由))).join('')).join(''))
      return block('竞赛成果',line('结果',esc(p.最终结果))+d.certs.map(c=>line(c.证书号,download('证书',c.编号,c.文件名))).join(''))+
        block('学分认定',line('团队标准',p.学分?p.学分+' 分':'—')+d.cases.map(c=>line(c.状态,esc(c.成果标识)+'<br>'+c.分配.map(x=>esc(x.姓名)+' '+x.学分+' 分').join(' / ')+'<br>'+esc(c.意见))).join(''))+
        block('经验分享',state.experience.filter(r=>r.报名==id).map(r=>`<p>${esc(r.心得)}</p>`).join(''))
    }
    show(tab)
  }catch(e){toast(e.message)}
}

function datasets(){
  const list=state.projects
  const name=r=>project(r.报名).项目名称
  return {
    项目综合查询:list.map(p=>({项目名称:p.项目名称,竞赛:p.竞赛名称,届次:p.届次,赛项:p.赛项名称,队伍:p.队名,导师:p.导师姓名,阶段:p.状态,结果:p.最终结果,
      级别:p.级别名称,推免类别:p.推免类别,学科类别:p.学科类别,主办单位:p.主办单位,官网链接:p.官网链接,
      推免说明:p.推免说明,参赛对象要求:p.参赛对象要求,竞赛简介:p.竞赛简介,参赛指引:p.参赛指引})),
    学生参赛履历:state.history.map(({学生,报名,...info})=>info),
    作品与评审进度:list.map(p=>({项目名称:p.项目名称,最新版本:state.versions.find(v=>v.报名===p.报名)?.版本??0,指派:p.指派人数,已评:p.已评人数,均分:p.当前均分})),
    届次参赛及获奖统计:state.stats,
    经费差旅汇总:state.funds.map(r=>({项目名称:name(r),用途:r.用途,金额元:(r.金额分/100).toFixed(2),行程:r.行程})),
    学分认定结果:state.credits.map(r=>({项目名称:name(r),姓名:r.姓名,核定学分:r.核定学分})),
    经验成果库:state.experience.map(r=>({项目名称:name(r),心得:r.心得}))
  }
}
function exportCSV(name,rows,keys){
  const cell=x=>'"'+String(x??'').replace(/^\s*[=+@-]/,"'$&").replaceAll('"','""')+'"'
  const csv=[keys,...rows.map(r=>keys.map(k=>r[k]))].map(r=>r.map(cell).join(',')).join('\r\n')
  const link=document.createElement('a')
  link.href=URL.createObjectURL(new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8'}))
  link.download=name+'.csv'
  link.click()
  setTimeout(()=>URL.revokeObjectURL(link.href),1000)
}
export function query(root){
  const sets=datasets(),max=Math.max(1,...state.stats.map(r=>r.参赛项目数))
  root.innerHTML=`<h1>查询统计</h1><section class="panel"><h3>届次参赛与获奖 <small>获奖 / 已通过</small></h3>
    <div class="bars">${state.stats.map(r=>`<div><div class="row"><span>${esc(r.竞赛)} · ${esc(r.届次)}</span><b>${r.获奖项目数} / ${r.参赛项目数}</b></div>
    <div class="track"><div style="width:${100*r.参赛项目数/max}%"><i style="width:${100*r.获奖项目数/Math.max(1,r.参赛项目数)}%"></i></div></div></div>`).join('')||empty()}</div></section>
    <section class="panel"><div class="tools"><select id="query" aria-label="查询类型">${Object.keys(sets).map(k=>`<option>${k}</option>`).join('')}</select>
    <input type="search" placeholder="搜索当前结果"><button class="secondary csv">导出 CSV</button></div><div class="scroll"></div><div class="pager"></div></section>`
  const select=$('#query'),input=$('.tools input')
  let page=0,sort='',direction=1
  function draw(){
    const rows=sets[select.value],keys=Object.keys(rows[0]||{})
    const filtered=rows.filter(r=>Object.values(r).join(' ').toLowerCase().includes(input.value.trim().toLowerCase()))
    if(sort)filtered.sort((a,b)=>direction*String(a[sort]??'').localeCompare(String(b[sort]??''),'zh-CN',{numeric:true}))
    $('.scroll').innerHTML=filtered.length?`<table><thead><tr>${keys.map(k=>`<th><button data-sort="${k}">${k}${sort===k?(direction>0?' ↑':' ↓'):''}</button></th>`).join('')}</tr></thead>
    <tbody>${filtered.slice(page*8,page*8+8).map(r=>`<tr>${keys.map(k=>`<td>${k==='官网链接'?official(r[k],true)||'—':`<span title="${esc(r[k])}">${esc(r[k]??'—')}</span>`}</td>`).join('')}</tr>`).join('')}</tbody></table>`:empty('暂无匹配记录')
    const pages=Math.max(1,Math.ceil(filtered.length/8))
    $('.pager').innerHTML=`共 ${filtered.length} 条 <button ${page?'':'disabled'}>上一页</button>${page+1} / ${pages}<button ${page+1>=pages?'disabled':''}>下一页</button>`
    $('.pager button').onclick=()=>{page--;draw()}
    $('.pager button:last-child').onclick=()=>{page++;draw()}
    $('.csv').disabled=!filtered.length
    $('.csv').onclick=()=>exportCSV(select.value,filtered,keys)
  }
  $('.scroll').onclick=e=>{const k=e.target.dataset.sort;if(k){direction=sort===k?-direction:1;sort=k;page=0;draw()}}
  select.onchange=()=>{page=0;sort='';input.value='';draw()}
  input.oninput=()=>{page=0;draw()}
  draw()
}
