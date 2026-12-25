// Run with Node, @viz-js/viz and Playwright. Layout uses Graphviz nop2 (neato -n2).
const fs = require('node:fs'), path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');
const { instance } = require('@viz-js/viz');
process.chdir(__dirname);
const data = JSON.parse(fs.readFileSync('schema_metadata.json','utf8'));
const subjects = [
  ['身份与账号','用户 学生 教师 账号'],
  ['竞赛与赛项','竞赛级别 竞赛 竞赛届次 赛项'],
  ['组队与申报','队伍 成员 报名 指导指派'],
  ['备赛与材料','备赛计划 训练记录 作品 提交材料'],
  ['盲评与获奖','专家任务 评审 奖项 证书'],
  ['经费与过程留痕','经费 差旅 状态历史 申报历史'],
  ['学分与经验','认定规则 实践申请 实践分配 经验']
];
const verbs = {
  专家任务:'指定版本 执行 接受盲评',作品:'提交',备赛计划:'制定',奖项:'获得',学生:'学生身份',
  实践分配:'获得份额 分配',实践申请:'审核 适用于 提出 支持',差旅:'列支',成员:'加入 包含',
  报名:'担任主导师 接收 申报',指导指派:'承担 接受指导',提交材料:'归集',教师:'教师身份',
  状态历史:'记录阶段',申报历史:'办理 保留动作',竞赛:'划分级别',竞赛届次:'举办',经费:'登记',
  经验:'撰写 形成',认定规则:'设定',训练记录:'产生 记录',证书:'颁发',评审:'接受评分 产生',
  账号:'持有',赛项:'设置'
};
const modes = [
  ['cdm','概念数据模型','#00685F','实体','<pi> 主标识符   ·   同组标识共同确定实体'],
  ['ldm','逻辑数据模型','#24539B','关系','PK 主键   ·   FK 外键   ·   AK 候选键   ·   NN 非空'],
  ['pdm_mysql80','物理数据模型','#674489','表','PK 主键   ·   FK 外键   ·   UQ 唯一键   ·   NN 非空']
];
const navy='#132F46', muted='#476374', rule='#C8D8E1';
const W=820, H=1050, q=JSON.stringify;
const at=(rows,t)=>rows.filter(r=>r.table_name===t);
const business=c=>!c.extra.includes('VIRTUAL');
const serial=subjects.flatMap(([,names])=>names.split(' '));
const num=n=>String(n).padStart(2,'0');
const expect=(ok,msg)=>{if(!ok) throw Error(msg)};
expect(serial.length===28 && data.tables.every(t=>serial.includes(t.table_name)),'entity list');
function layout(mode, selection) {
  const [id,title,accent,unit,legend]=mode, physical=id==='pdm_mysql80', conceptual=id==='cdm';
  const graph=['digraph model {','graph [bgcolor="white",pad=0.12,outputorder=nodesfirst];',
    'node [shape=box,fixedsize=true,fontname="Microsoft YaHei",style=filled,margin=0];'];
  let seq=0, ox=0,oy=0;
  function box(x,y,w,h,txt='',bg='transparent',color=navy,size=16,border=bg,key='n'+(++seq)) {
    graph.push(q(key)+' [pos="'+(ox+x+w/2)+','+(-oy-y-h/2)+'!",width='+(w/72)+',height='+(h/72)+
      ',label='+q(txt)+',fontsize='+size+',fontcolor="'+color+'",fillcolor="'+bg+'",color="'+border+'"];');
    return key;
  }
  function panel(i) {
    const [section,names]=subjects[i];
    box(0,0,W,60,num(i+1)+'     /     '+section+'      ·      '+title,accent,'white',24);
    box(0,60,W,40,legend,'#EBF2F6',navy,16);
    let top=118;
    for(const t of names.split(' ')){
      const cols=at(data.columns,t).filter(c=>physical||business(c));
      const fks=at(data.foreign_keys,t), keys=at(data.indexes,t).filter(k=>!k.non_unique);
      const pk=keys.find(k=>k.index_name==='PRIMARY').fields.split(',');
      const alt=keys.filter(k=>k.index_name!=='PRIMARY' && (physical||!k.fields.split(',').some(c=>pk.includes(c)||!cols.some(v=>v.column_name===c))));
      const h=Math.max(38+cols.length*25,56*fks.length+8);
      const target=box(320,top,500,h,'','#FFFFFF',navy,16,rule,t);
      box(321,top+1,498,35,num(serial.indexOf(t)+1)+'    '+t,navy,'white',19);
      cols.forEach((c,j)=>{
        const name=c.column_name;
        const tags=[];
        if(pk.includes(name)) tags.push(conceptual?'<pi>':'PK');
        if(!conceptual){
          fks.forEach((fk,n)=>{if(fk.child_columns.split(',').includes(name)) tags.push('FK'+(n+1))});
          alt.forEach((ak,n)=>{if(ak.fields.split(',').includes(name)) tags.push((physical?'UQ':'AK')+(n+1))});
          if(c.is_nullable==='NO') tags.push('NN');
        }
        const derived=c.generation_expression;
        if(derived) tags.push(business(c)?'计算':'辅助');
        const y=top+37+j*25;
        const bg=derived?'#FFF1D4':j%2?'#EEF4F7':'#FFFFFF';
        const type=c.column_type.toUpperCase();
        const widths=physical?[126,146,224]:[235,261];
        let x=322;
        const vals=[name,...(physical?[type]:[]),tags.join('  ')];
        if(!(physical && c.extra==='auto_increment')) vals.forEach((v,k)=>{box(x,y,widths[k],24,v,bg,k===0?navy:accent,k===0?17:15);x+=widths[k]});
        if(physical && c.extra==='auto_increment') box(322,y+1,496,22,name+'      '+type+'  AUTO_INCREMENT      '+tags.join('  '),bg,accent,15);
      });
      if (!fks.length) {
        box(0,top+h/2-19,278,38,'独立'+unit+'   /   无父级引用','#F4F7F9',muted,16);
      }
      fks.forEach((fk,n)=>{
        const parent=fk.referenced_table_name, fields=fk.child_columns.split(',');
        const left=cols.some(c=>fields.includes(c.column_name)&&c.is_nullable==='YES')?'0..1':'1';
        const right=keys.some(k=>k.fields.split(',').every(c=>fields.includes(c)))?'0..1':'0..N';
        const y=top+h/2+(n-(fks.length-1)/2)*56+7;
        const src=box(0,y-19,124,38,num(serial.indexOf(parent)+1)+'  '+parent,'#E7F1F4',navy,16,rule,parent+'__'+fk.constraint_name);
        const verb=verbs[t].split(' ')[n];
        expect(verb,'missing relationship '+t);
        box(126,y-27,44,23,left,'transparent',accent,16);
        box(169,y-27,93,23,verb,'transparent',navy,16);
        box(264,y-27,52,23,right,'transparent',accent,16);
        if(!conceptual) box(174,y+2,88,21,'FK'+(n+1),'transparent',muted,14);
        const coords=[319,125,185,243,309].map(x=>(ox+x)+','+(-oy-y));
        graph.push(q(src)+' -> '+q(target)+' [color="'+accent+'",penwidth=1.6,arrowsize=0.8,pos="e,'+coords.join(' ')+'",tooltip='+q(parent+' '+left+' → '+right+' '+t+' · '+verb+' · '+fk.parent_columns+' → '+fk.child_columns)+'];');
      });
      top+=h+17;
    }
    expect(top<H-16,'panel overflow '+section+' '+top);
    if(selection.length>1) box(0,H-33,W,28,'父级编号指向同名实体     /     '+(conceptual?'两端分别标注基数':'相同键号表示同一组字段'),'#F2F6F9',muted,15);
  }
  function guide() {
    box(0,0,W,104,'IEEE     /     竞赛项目管理系统',navy,'white',30);
    box(0,104,W,85,title+'     ·     '+id.split('_')[0].toUpperCase(),accent,'white',32);
    const lines=[
      '28 个'+unit+'     /     39 组引用     /     7 个业务主题',
      '按箭头从父级读到子级。左侧浅色节点是带编号的父级引用。',
      '每个深色标题下列出该实体的全部属性。父级编号可跨主题检索。',
      '1  恰好一个      0..1  至多一个      0..N  零个或多个',
      '认定规则  1    ⟶    0..N  实践申请',
      '每份申请必须引用一条规则，同一规则可用于多份申请。',
      legend,conceptual?'计算属性为评审得分，归档由报名状态与材料共同表示。':'同一表内编号相同的键共同构成复合键。NN 表示 NOT NULL。',
      '133 个业务属性，含按 40% / 40% / 20% 加权的评审得分。',
      ...(physical?['MySQL 8.0.46     /     InnoDB     /     utf8mb4',
        '137 列  =  133 个业务列  +  4 个 VIRTUAL 唯一性辅助列',
        '计算  =  STORED 得分     /     辅助  =  条件唯一索引的生成列',
        '8 个视图     13 个显式索引     31 个触发器     42 个 CHECK',
        '1 个存储过程     sp_review_practice_credit',
        '1 个存储函数     fn_student_effective_credits']:subjects.map(([s],i)=>num(i+1)+'    '+s+'     /     '+subjects[i][1]))
    ];
    lines.forEach((s,i)=>box(0,205+i*51,W,49,s,i%2?'#F2F6F9':'white',i===4?accent:navy,i===4?25:19));
  }
  selection.forEach((i,j)=>{
    ox=(j%4)*(W+30);oy=Math.floor(j/4)*(H+25);
    if(i<0)guide();else panel(i);
  });
  return graph.join('\n')+'\n}\n';
}

async function main(){
  const viz=await instance();
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try {
    const page=await browser.newPage();
    for(const mode of modes) {
      for (let i=-1;i<7;i++){
        const full=i===-1;
        const name=mode[0]+(full?'_full':'_'+num(i+1));
        const dot=layout(mode,full?[-1,0,1,2,3,4,5,6]:[i]);
        if(full)fs.writeFileSync(name+'.dot',dot);
        let svg=viz.renderString(dot,{engine:'nop2',format:'svg'});
        svg=svg.replace(/font-family="Microsoft YaHei[^"]*"/g,'font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif"');
        fs.writeFileSync(name+'.svg',svg);
        await page.goto(pathToFileURL(path.resolve(name+'.svg')).href);
        const qa=await page.evaluate(async()=>{
          await document.fonts.ready;
          const svg=document.querySelector('svg');
          const texts=[...svg.querySelectorAll('text')].filter(t=>t.textContent.trim());
          const r=svg.getBoundingClientRect(),bad=[];
          const blocks=texts.map(t=>t.getBoundingClientRect());
          for (const [i,t] of texts.entries()){
            const b=blocks[i];
            if(b.left<r.left||b.right>r.right||b.top<r.top||b.bottom>r.bottom)bad.push('clipped '+t.textContent);
            for(let j=0;j<i;j++){
              const a=blocks[j];
              if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 && Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1)
                bad.push(t.textContent+' / '+texts[j].textContent);
            }
          }
          const edges=[...svg.querySelectorAll('.edge path')].map(e=>e.getBoundingClientRect());
          for(const [i,b] of edges.entries()){
            for(const a of edges.slice(0,i))if(Math.abs(b.y-a.y)<2 && a.left<b.right && b.left<a.right)bad.push('edges');
            blocks.forEach((a,j)=>{if(a.top<b.y && a.bottom>b.y && a.left<b.right && b.left<a.right)bad.push('line '+texts[j].textContent)});
          }
          return {bad,nodes:[...svg.querySelectorAll('.node title')].map(n=>n.textContent),edges:edges.length,
            w:svg.viewBox.baseVal.width,h:svg.viewBox.baseVal.height};
        });
        expect(!qa.bad.length,name+' '+JSON.stringify(qa.bad.slice(0,16)));
        if(full){
          expect(qa.edges===39 && serial.every(t=>qa.nodes.includes(t)),name+' coverage');
          expect(svg.includes('认定规则 1 → 0..N 实践申请'),name+' cardinality');
          await page.goto('about:blank');
          await page.setContent('<style>@page{size:'+qa.w+'pt '+qa.h+'pt;margin:0}body{margin:0}svg{display:block;width:99.9%;height:auto}</style>'+svg.slice(svg.indexOf('<svg')));
          await page.pdf({path:name+'.pdf',printBackground:true,preferCSSPageSize:true});
          console.log(name,qa.w,qa.h,'28 entities / 39 edges / 0 collisions');
        }
      }
    }
  } finally { await browser.close(); }
}
main().catch(e=>{console.error(e);process.exitCode=1});
