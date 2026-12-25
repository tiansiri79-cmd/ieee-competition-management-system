// Run from the repository root. Serve only files under the generated project site.
const {chromium}=require('./playwright.cjs')
const http=require('node:http'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const root=path.resolve(__dirname,'../site'),prefix='/ieee-competition-management-system/'
const shots=path.resolve(__dirname,'../docs/report/screenshots')
fs.mkdirSync(shots,{recursive:true})
const server=http.createServer((req,res)=>{
  const url=decodeURIComponent(new URL(req.url,'http://localhost').pathname)
  const file=path.resolve(root,url.slice(prefix.length)||'index.html')
  if(!url.startsWith(prefix)||!file.startsWith(root+path.sep)||!fs.existsSync(file)||!fs.statSync(file).isFile()){
    res.writeHead(404);res.end();return
  }
  const type={'.js':'text/javascript','.css':'text/css','.html':'text/html','.svg':'image/svg+xml','.json':'application/json','.png':'image/png','.pdf':'application/pdf'}
  res.setHeader('Content-Type',type[path.extname(file)]||'application/octet-stream')
  fs.createReadStream(file).pipe(res)
})
async function verify(){
  const browser=await chromium.launch({channel:'chrome'})
  try{
    const page=await browser.newPage({viewport:{width:1440,height:950},deviceScaleFactor:2})
    page.setDefaultTimeout(6000)
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
    page.on('requestfailed',r=>errors.push(r.url()))
    page.on('response',r=>{if(!r.ok())errors.push([r.status(),r.url()])})
    const base='http://127.0.0.1:'+server.address().port+prefix
    const click=sel=>page.locator(sel).first().click()
    const shot=async name=>{if(process.argv.includes("--check"))return;await page.evaluate(()=>document.fonts.ready);await page.screenshot({path:path.join(shots,name+'.png'),fullPage:name==='board'})}
    const formShot=async name=>{
      if(process.argv.includes('--check'))return
      await page.evaluate(()=>document.fonts.ready)
      const drawer=await page.locator('#drawer').boundingBox()
      const form=await page.locator('#drawer form').boundingBox()
      const clip={...drawer,height:Math.min(drawer.height,form.y+form.height-drawer.y+12)}
      await page.screenshot({path:path.join(shots,name+'.png'),clip})
    }
    const login=async(id,role)=>{
      await click('[data-login="'+id+'"]')
      await page.waitForSelector('#app:visible')
      assert((await page.innerText('#profile')).includes(role))
    }
    const logout=async()=>{await click('#logout');await page.waitForSelector('#gate:visible')}
    const action=async a=>click('#drawer [data-action="'+a+'"]')
    const submit=async()=>{await click('#drawer form button.primary');await page.waitForSelector('#drawer form',{state:'detached'})}
    const card=id=>click('.card[data-id="'+id+'"]')
    const count=async n=>{await page.waitForFunction(n=>document.querySelectorAll('.card').length===n,n)}
    try {
      await page.goto(base)
      await page.waitForSelector('#demo button')
      await shot('login')
      await login('admin','竞赛办')
      await count(9)
      await page.setViewportSize({width:1080,height:990})
      await shot('board')
      await page.setViewportSize({width:1440,height:950})
      await card(5);await click('[data-tab="4"]');await action('审核实践学分')
      await page.selectOption('[name="决定"]','通过')
      await page.fill('[name="意见"]','证书和成员名单一致，团队合计 3 分。')
      await formShot('credit')
      await submit()
      await page.waitForSelector('#drawer .block:has-text("已认定")')
      await click('#close')
      await click('nav a[href="?page=events"]')
      await page.waitForSelector('.event-card');await shot('events')
      await click('nav a[href="?page=query"]')
      await page.waitForSelector('.csv')
      const csv=page.waitForEvent('download')
      await click('.csv');assert.match((await csv).suggestedFilename(),/csv$/)
      await logout()
      await login('S1002','学生')
      await card(1);await action('撤回申报');await submit()
      await page.waitForSelector('#drawer [data-action="提交申报"]')
      await page.reload()
      await card(1);await action('提交申报');await submit()
      await page.waitForSelector('#drawer [data-action="撤回申报"]')
      await click('#close');await logout()
      await login('T003','指导教师')
      await card(1);await action('报名审核')
      await page.selectOption('[name="决定"]','通过')
      await page.fill('[name="意见"]','项目材料齐全，审核通过')
      await formShot('review');await submit()
      await page.waitForSelector('#drawer .intro:has-text("备赛中")')
      await page.reload()
      await page.waitForSelector('.card[data-id="1"]:has-text("备赛中")')
      await logout();await login('S1004','学生')
      await click('button[data-action="创建项目"]')
      await page.fill('[name="队名"]','回归测试队')
      await page.selectOption('[name="赛项"]','8')
      await page.fill('[name="项目名称"]','页面回归验证')
      await page.fill('[name="简介"]','测试跨角色持久化')
      await page.selectOption('[name="主导师"]','3')
      await submit();await page.waitForSelector('#drawer .intro:has-text("页面回归验证")')
      await click('#close');await logout();await login('admin','竞赛办');await count(10)
      await page.reload();await count(10)
      await click('#resetDemo');await login('admin','竞赛办');await count(9)
      await page.waitForSelector('.card[data-id="1"]:has-text("待审核")')
      await page.evaluate(async()=>{
        const {request}=await import('./static_backend.js')
        let uid=1
        const formShot=async name=>{
      if(process.argv.includes('--check'))return
      await page.evaluate(()=>document.fonts.ready)
      const drawer=await page.locator('#drawer').boundingBox()
      const form=await page.locator('#drawer form').boundingBox()
      const clip={...drawer,height:Math.min(drawer.height,form.y+form.height-drawer.y+12)}
      await page.screenshot({path:path.join(shots,name+'.png'),clip})
    }
    const login=async login=>{
          await request('/session',{login,password:'Demo@2026'})
          uid=(await request('/workspace')).uid
        }
        const act=(action,报名,data={})=>request('/action',{uid,action,data:{报名,...data}})
        const rejected=async promise=>{
          try{await promise}catch{return}
          throw Error('Invalid operation accepted')
        }
        const assert=(condition,msg)=>{if(!condition)throw Error(msg)}
        const attachment={附件:['演示.txt',btoa('demo')]}
        await act('登记经费',2,{用途:'交通',金额分:500})
        const fid=(await request('/detail?id=2')).expenses.at(-1).编号
        const trip={经费:fid,出发地:'深圳',目的地:'广州',事由:'决赛'}
        await rejected(act('登记差旅',3,trip))
        await act('登记差旅',2,trip)
        await login('S1002')
        await rejected(act('创建项目',null,{赛项:1,队名:'重复报名',项目名称:'测试',简介:'测试',主导师:3}))
        await act('提交作品',2,{名称:'版本二',说明:'匿名',来源说明:'原创',...attachment})
        for(const 分类 of ['答辩材料','参赛报告'])await act('提交归档材料',2,{分类,来源说明:'原创',...attachment})
        await login('admin')
        await rejected(act('指派盲评',2,{评委:3}))
        await act('指派盲评',2,{评委:11})
        await login('T011')
        const task=(await request('/workspace')).blind.at(-1).任务
        assert(await request('/file?table=盲评&id='+task)===btoa('demo'),'blind download')
        await act('专家评分',null,{任务:task,创新:100,技术:80,展示:70,意见:'通过'})
        await login('admin')
        assert((await request('/detail?id=2')).scores[0].得分===86,'weighted score')
        await act('登记或更正结果',2,{奖等:'一等奖'})
        await act('存档证书',2,{证书号:'TEST',...attachment})
        await login('S1002')
        await act('申请实践学分',2,{成果标识:'跨届作品',分配:{2:4,4:4}})
        await login('admin')
        await act('审核实践学分',2,{决定:'通过',意见:'通过'})
        await act('完成归档',2)
        await login('S1002')
        assert((await request('/workspace')).effectiveCredits===4,'credit approval')
        await request('/password',{uid,old:'Demo@2026',password:'demo-changed'})
        await rejected(login('S1002'))
      })
      await click('#resetDemo');await login('admin','竞赛办');await count(9)
      await page.goto(base+'report.html')
      await page.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())))
      assert.deepEqual(errors,[])
      console.log('PASS 4 logins / 9→10→9 / withdraw, resubmit, advisor and credit approvals, reload, CSV, reset / 0 console, page or load errors')
    }catch(e){console.error(errors,(await page.locator('body').innerText()).slice(-500),await page.locator('#toast').allTextContents());throw e}
  }finally{await browser.close()}
}
server.listen(0,'127.0.0.1',()=>verify().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>server.close()))
