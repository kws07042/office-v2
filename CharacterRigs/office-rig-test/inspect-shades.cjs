const {chromium}=require('playwright')
const sharp=require('sharp')
const url=require('url').pathToFileURL(require('path').resolve(__dirname,'index.html')).href
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
 try{
  const page=await browser.newPage({viewport:{width:1280,height:920}})
  const errors=[],tiles=[]
  page.on('pageerror',e=>errors.push(e.message))
  await page.goto(url+'#seoyun/special/1')
  const view=page.frameLocator('#viewer')
  await view.locator('canvas[data-state]').waitFor()
  await view.locator('#rig-tab').click()
  await view.locator('#hold').click()
  await view.locator('[data-view=head]').click()
  await view.locator('[data-rig=hair]').click()
  await view.locator('canvas[data-framed="head"]').waitFor()
  for(const [i,angle] of [-9,0,10].entries()){
   const output=await page.frames()[1].evaluate(async tilt=>{
    const byId=id=>document.getElementById(id)
    for(const [k,v] of Object.entries({tilt,bangL:Math.sign(tilt)*6,bangC:Math.sign(tilt)*5,bangR:Math.sign(tilt)*6})){
     const el=byId(k)
     el.value=v;el.dispatchEvent(new Event('input'))
    }
    for(let j=0;j<22;j++)await new Promise(requestAnimationFrame)
    if(byId('actor').getContext('webgl').getError())throw Error('GL error')
    return byId('actor').toDataURL().split(',')[1]
   },angle)
   const img=sharp(Buffer.from(output,'base64'))
   const {width,height}=await img.metadata()
   const input=await img.extract({left:Math.floor(width/2)-325,top:0,width:650,height:675}).flatten({background:'#f1dfd8'}).resize(440).png().toBuffer()
   tiles.push({input,left:i*444,top:0})
  }
  if(errors.length)throw Error(errors.join(', '))
  await sharp({create:{width:1328,height:457,channels:3,background:'#fff'}}).composite(tiles).png().toFile('seoyun-shades.png')
  console.log('Seoyun tilt and fringe extremes OK')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
