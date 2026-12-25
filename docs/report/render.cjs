// Generate vector-model previews, then check and print the expanded A4 report.
const {chromium}=require('../../scripts/playwright.cjs')
const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url')
const root=path.resolve(__dirname,'../..'),doc='深圳大学数据库系统实验4报告_2024401045_田希睿'
const href=f=>pathToFileURL(path.resolve(root,f)).href
async function main(){
  const browser=await chromium.launch({channel:'chrome'})
  try {
    if(process.argv.includes('--images')){
      const page=await browser.newPage({viewport:{width:1800,height:1300},deviceScaleFactor:3})
      for(const model of ['cdm_full','ldm_full','pdm_mysql80_full','cdm_03','cdm_05','cdm_07','ldm_02','pdm_mysql80_05']){
        await page.goto(href('docs/models/'+model+'.svg'))
        await page.evaluate(async()=>{
          const svg=document.querySelector('svg')
          svg.style.width=svg.viewBox.baseVal.width>2000?'1760px':'920px'
          svg.style.height='auto'
          await document.fonts.ready
        })
        await page.locator('svg').screenshot({path:path.join(__dirname,'screenshots',model+'.png')})
      }
      return
    }
    const p=await browser.newPage()
    await p.emulateMedia({media:'print'})
    for (const file of ['课程设计报告.html','site/report.html']){
      await p.goto(href(file))
      const qa=await p.evaluate(async()=>{
        await document.fonts.ready
        await Promise.all([...document.images].map(i=>i.decode()))
        return [...document.querySelectorAll('.sheet')].map(s=>{
          const area=s.querySelector('main')
          const overflow=[...area.querySelectorAll('*')].filter(el=>el.clientWidth&&el.scrollWidth-el.clientWidth>2)
          return {free:Math.round(s.getBoundingClientRect().bottom-area.getBoundingClientRect().bottom),overflow:overflow.map(el=>el.tagName)}
        })
      })
      console.log(file,qa.map((v,i)=>[i+1,v.free,...v.overflow]))
      const links=['https://github.com/tiansiri79-cmd/ieee-competition-management-system',
                   'https://tiansiri79-cmd.github.io/ieee-competition-management-system/']
      for(const url of links){
        if(await p.locator('.cover a[href="'+url+'"]').count()!==1 ||
           await p.locator('main a[href="'+url+'"]').count()!==2)throw Error('Missing review link '+url)
      }
      if(await p.locator('main img').count()!==12 ||
         await p.locator('.sheet:last-child img[alt="田希睿手写签名"]').count()!==1)throw Error('Unexpected figure or signature count')
      if(qa.length!==22||qa.some(x=>x.free<50||x.overflow.length))throw Error('A4 layout failed')
      if(file.startsWith('site'))continue
      await p.evaluate(()=>{
        for(const a of document.links)if(a.protocol==='file:')a.href='https://tiansiri79-cmd.github.io/ieee-competition-management-system/'+a.getAttribute('href').replace(/^docs\/(report\/)?/,'')
      })
      const pdf=await p.pdf({path:path.resolve(root,'docs',doc+'.pdf'),printBackground:true,preferCSSPageSize:true})
      for(const url of links){
        if(pdf.toString('latin1').split('/URI ('+url+')').length<3)throw Error('Missing PDF link '+url)
      }
      if((pdf.toString('latin1').match(/\/Type\s*\/Page\b/g)||[]).length!==22||pdf.includes('file:///'))throw Error('PDF audit failed')
    }
    console.log('PASS 22 A4 pages / no broken images or overflow')
  }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
