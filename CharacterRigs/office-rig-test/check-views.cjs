const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const url=require('url').pathToFileURL(require('path').resolve(__dirname,'index.html')).href
;(async()=>{
 const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
 try{
  const page=await b.newPage({viewport:{width:1366,height:850}})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  for(const who of ['yujin','seoyun','ria','jihyun']){
   for(const outfit of ['home/1','special/1','underwear/1','underwear/2']){
    const live=!outfit.startsWith('underwear')
    await page.goto(url+'#'+who+'/'+outfit)
    const frame=page.frameLocator('#viewer')
    await frame.locator(live?'canvas[data-state]':'#poses button canvas').first().waitFor()
    const f=page.frames()[1]
    assert.deepEqual(await f.locator('#zoom button').allTextContents(),['얼굴','상반신','전신',({ria:'포니테일',yujin:'단발'})[who]||'긴 머리'])
    for(const i of [0,2,3,1]){
     const btn=f.locator('#zoom button').nth(i)
     await btn.click({timeout:4500})
     if(live)await f.waitForFunction(mode=>document.getElementById('actor').dataset.framed===mode,['head','torso','body','hair'][i],{timeout:7000})
     else await f.waitForFunction(j=>zoom===j&&document.querySelectorAll('#zoom button')[j].classList.contains('sel')&&Number.isFinite(view[3]),i,{timeout:4000})
     assert.equal(await f.locator('#actor').evaluate(c=>c.getContext('webgl').getError()),0)
    }
    console.log(who,outfit,'4 views OK')
   }
  }
  assert.deepEqual(errors,[])
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
