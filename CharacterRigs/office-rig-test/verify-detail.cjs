const {chromium}=require('playwright')
const {pathToFileURL}=require('node:url')
const {resolve}=require('node:path')
const sharp=require('sharp')
const url=pathToFileURL(resolve('index.html')).href
const actors=['jihyun','seoyun','ria','yujin']
const visibility={state:'visible',timeout:12000}
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
 try {
  const page=await browser.newPage({viewport:{width:1200,height:850}})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  for(const actor of actors) for(const [category,pose] of [['home',1],['special',1],['underwear',1],['underwear',2]]) {
   await page.goto(url+'#'+[actor,category,pose].join('/'))
   const frame=page.frameLocator('#viewer')
   const looks=frame.locator('#actor')
   const capture=()=>looks.evaluate(canvas=>canvas.toDataURL())
   if(category==='underwear') {
      await frame.locator('#poses button canvas').first().waitFor(visibility)
      await frame.locator('#tabs button').nth(1).click()
      const eyes=frame.locator('#part0 button'), lips=frame.locator('#part2 button')
      await eyes.filter({hasText:'감기'}).click()
      await lips.filter({hasText:'시무룩'}).click()
      if(!await eyes.filter({hasText:'감기'}).evaluate(el=>el.classList.contains('sel')))throw Error('Eye part not retained')
      await frame.locator('#hairShortcut').click()
      await frame.locator('#bangControls input').first().waitFor(visibility)
      await frame.locator('#bangControls input').first().fill('5')
   } else {
      await frame.locator('canvas[data-state=neutral]').waitFor(visibility)
      await frame.locator('#rig-tab').click()
      await frame.locator('#hold').click()
      const still=await capture()
      await frame.locator('[data-panel=parts]').click()
      await frame.locator('#part-eyes').selectOption('shut')
      const retainedEye=await frame.locator('#part-eyes').inputValue()
      await frame.locator('#part-lips').selectOption('oh')
      if(await frame.locator('#part-eyes').inputValue()!==retainedEye)throw Error('Eye part not retained')
      let mixed=await capture()
      if(still===mixed){await frame.locator('#part-lips').evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));mixed=await capture()}
      if(still===mixed)throw Error('Face combination has no visible effect')
      await frame.locator('#rig-tab').click()
      await frame.locator('[data-rig=hair]').click()
      await frame.locator('#bangC').fill('5')
      await frame.locator('#bangC').evaluate(()=>new Promise(resolve=>{let n=12;function tick(){if(--n)requestAnimationFrame(tick);else resolve()}requestAnimationFrame(tick)}))
      const styled=await capture()
      if(styled===mixed)throw Error('Hair control has no visible effect')
      await frame.locator('[data-side=R]').click()
      await frame.locator('#lengthR').fill('15')
      await frame.locator('#hair-reset').click()
      if(await frame.locator('#lengthR').inputValue()!=='0')throw Error('Hair reset failed')
      if(await looks.evaluate(c=>c.getContext('webgl').getError()))throw Error('WebGL error')
      if(actor==='yujin'||actor==='ria'){
        await frame.locator('[data-panel=parts]').click()
        await frame.locator('#part-eyes').selectOption('soft')
        await frame.locator('#part-lips').selectOption('smile')
        await frame.locator('[data-view=head]').click()
        await page.screenshot({path:'detail-'+actor+'-'+category+'.png'})
      }
      if(actor==='yujin'&&category==='special') {
        const event=page.waitForEvent('download')
        await frame.locator('#save-png').click()
        const picture=await (await event).path()
        const {width,height,hasAlpha}=await sharp(picture).metadata()
        if(width!==2080||height!==3120||!hasAlpha)throw Error('Unexpected PNG export')
      }
   }
   console.log(actor,category,pose,'OK')
  }
  if(errors.length)throw Error(errors.join('\n'))
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
