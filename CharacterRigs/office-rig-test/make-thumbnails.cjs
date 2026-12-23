const {chromium}=require('playwright')
const {pathToFileURL}=require('node:url')
const {resolve}=require('node:path')
const fs=require('node:fs')
const sharp=require('sharp')
const url=pathToFileURL(resolve('live.html')).href
;(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
  try {
    const page=await browser.newPage({viewport:{width:930,height:720}})
    for(const actor of ['jihyun','seoyun','ria','yujin']) for(const outfit of ['home','special']) {
   if(process.argv[3]&&process.argv[3]!==actor)continue
      await page.goto(url+'?preview='+actor+'-'+outfit+'#'+actor+'/'+outfit)
      await page.locator('canvas[data-state="neutral"]').waitFor()
      await page.locator('#rig-tab').click()
      await page.locator('#hold').click()
      await page.locator('[data-view=head]').click()
      await page.locator('[data-panel=express]').click()
      await page.locator('canvas[data-framed="head"]').waitFor()
      const dir=resolve('thumbs',actor,outfit)
      fs.mkdirSync(dir,{recursive:true})
      for(const button of await page.locator('#expressions button').all()) {
        const state=await button.getAttribute('data-state')
        await button.click()
        await page.locator('canvas[data-state="'+state+'"]').waitFor({timeout:3000})
        const png=await page.locator('canvas').evaluate(async canvas=>{
          while(canvas.dataset.settled!=='true')await new Promise(requestAnimationFrame)
          return canvas.toDataURL()
        })
        const data=Buffer.from(png.split(',')[1],'base64')
        const {width,height}=await sharp(data).metadata()
        const wide=['yujin','ria'].includes(actor)
        const close=wide?(actor==='ria'?741:655):632
        const viewH=Math.max(close,(wide?590:525)*height/width)
        const s=height/viewH,side=Math.min(width,height,Math.round((wide?620:565)*s))
        const cropW=side,cropH=side
        const top=Math.max(0,Math.min(height-side,Math.round((actor==='ria'?16:0)*s)))
        await sharp(data).extract({left:Math.floor((width-cropW)/2),top,width:cropW,height:cropH})
          .resize(224,222).webp({quality:93}).toFile(resolve(dir,state+'.webp'))
      }
      console.log(actor,outfit)
    }
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
