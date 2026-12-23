const {chromium}=require('playwright')
const sharp=require('sharp')
const assert=require('node:assert/strict')
const url=require('url').pathToFileURL(require('path').resolve('index.html')).href
;(async()=>{
 const b=await chromium.launch({channel:'chrome',args:['--enable-gpu','--enable-unsafe-swiftshader']})
 try{
  const page=await b.newPage({viewport:{width:1190,height:900}})
  page.setDefaultTimeout(15000)
  const errors=[]
  page.on('pageerror',e=>{errors.push(e.message);console.error(e)})
  const tiles=[]
  const people=['seoyun','ria','jihyun','yujin']
  for(const [i,who] of people.entries())for(const [j,kind] of ['home/1','special/1','underwear/1','underwear/2'].entries()){
   const live=j<2
   await page.goto(url+'#'+who+'/'+kind)
   const frame=page.frameLocator('#viewer')
   await frame.locator(live?'canvas[data-state]':'#poses button canvas').first().waitFor()
   const f=page.frames()[1]
   await f.evaluate(async live=>{
    const id=key=>document.getElementById(key)
    id(live?'hold':'zero').click()
    if(!live){Object.assign(current,target);rig.hair.x.fill(0);rig.hair.v.fill(0);rig.hair.travel=null}
    for(let i=0;i<7;i++)await new Promise(requestAnimationFrame)
   },live)
   const saving=page.waitForEvent('download')
   await frame.locator(live?'#save-png':'#png').evaluate(el=>el.click())
   const download=await saving
   const path=await download.path()
   const {width,height,hasAlpha}=await sharp(path).metadata()
   assert.deepEqual([width,height,hasAlpha],[2080,3120,true])
   const input=await sharp(path).extract({left:825,top:42,width:480,height:568}).flatten({background:'#f4dfd7'}).resize(360).png().toBuffer()
   tiles.push({input,left:360*j,top:426*i})
   await download.delete()
   if(live){
    const check=await f.evaluate(async ()=>{
     const $=key=>document.getElementById(key)
     const render=async()=>{for(let i=0;i<3;i++)await new Promise(requestAnimationFrame);return $('actor').toDataURL()}
     $('hair-reset').click()
     const slider=(key,v)=>{const el=$(key);el.value=v;el.dispatchEvent(new Event('input'))}
     const neutral=await render()
     slider('lidL',-6);slider('cornerR',5)
     const detail=await render()
     $('eye-reset').click()
     const reset=await render()
     $('talk').checked=true;$('blink').checked=true
     $('time').value=1.74;$('time').dispatchEvent(new Event('input'))
     const blink=await render()
     $('blink').checked=false
     const talk=await render()
     $('talk').checked=false
     const closed=await render()
     slider('nod',6);slider('sway',-17)
     return {different:detail!==neutral,reset:reset===neutral,blink:blink!==talk,talk:talk!==closed,pose:closed!==await render()}
    })
    assert.ok(Object.values(check).every(Boolean),who+kind+JSON.stringify(check))
   }
   assert.equal(await frame.locator('#actor').evaluate(c=>c.getContext('webgl').getError()),0)
   console.log(who,kind,'OK')
  }
  assert.deepEqual(errors,[])
  await sharp({create:{width:1440,height:1704,channels:3,background:'white'}}).composite(tiles).png().toFile('studio-hd.png')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
