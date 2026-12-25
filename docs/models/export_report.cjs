// Print from the repository root using the installed Chrome.
const {chromium}=require('playwright');
const path=require('node:path');
const fs=require('node:fs');
const {pathToFileURL}=require('node:url');
(async()=>{
  const browser=await chromium.launch({channel:'chrome'});
  try{
    const page=await browser.newPage({viewport:{width:1100,height:1300}});
    const errors=[];
    page.on('requestfailed',r=>errors.push(r.url()));
    await page.emulateMedia({media:'print'});
    await page.goto(pathToFileURL(path.resolve(__dirname,'../../课程设计报告.html')).href);
    const qa=await page.evaluate(async()=>{
      await document.fonts.ready;
      await Promise.all([...document.images].map(img=>img.decode()));
      const bad=[];
      const sections=[...document.querySelectorAll('section')];
      for(const section of sections){
        const foot=section.querySelector('footer').getBoundingClientRect();
        const main=section.querySelector('main').getBoundingClientRect();
        const delta=Math.round(foot.top-main.bottom);
        if(delta<5)bad.push([section.id,'footer clearance',delta]);
        for(const el of section.querySelectorAll('main *:not(svg *)')){
          const b=el.getBoundingClientRect();
          if(b.right>main.right+2||b.left<main.left-2||b.bottom>foot.top||
             (el.clientWidth>0&&el.scrollWidth-el.clientWidth>2))bad.push([section.id,el.tagName,el.scrollWidth-el.clientWidth]);
        }
      }
      for(const a of document.querySelectorAll('a[href^="#"]'))if(!document.querySelector(a.hash))bad.push(a.hash);
      return {pages:sections.length,images:document.images.length,bad};
    });
    console.log(qa,errors);
    if(qa.bad.length||errors.length||qa.images!==21)throw Error('Print preflight failed');
    // Keep local HTML references portable and avoid exporting absolute Windows paths.
    await page.evaluate(()=>{
      for(const a of document.links){
        const ref=a.getAttribute('href');
        if(ref.startsWith('docs/')||ref.startsWith('sql/'))
          a.href='https://gitee.com/siri-tian/ieee-competition-management-system/blob/master/'+ref;
      }
    });
    const buf=await page.pdf({path:path.resolve(__dirname,'../课程设计报告_MySQL80.pdf'),
      preferCSSPageSize:true,printBackground:true,tagged:true,outline:true});
    if(buf.includes('file:///'))throw Error('Local path in exported PDF');
    const count=(buf.toString('latin1').match(/\/Type\s*\/Page\b/g)||[]).length;
    if(count!==qa.pages)throw Error('PDF pagination '+count);
    for(const name of ['cdm','ldm','pdm_mysql80']){
      const file=path.resolve(__dirname,name+'_full.pdf');
      if((fs.readFileSync(file,'latin1').match(/\/Type\s*\/Page\b/g)||[]).length!==1)throw Error(file);
    }
    console.log(count+' A4 pages, 3 single-sheet vector posters');
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
