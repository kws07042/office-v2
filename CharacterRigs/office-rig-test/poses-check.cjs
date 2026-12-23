const {chromium}=require('playwright')
const {pathToFileURL}=require('node:url')
const {resolve}=require('node:path')
const sharp=require('sharp')
const url=pathToFileURL(resolve('index.html')).href
const tag=process.argv[2]
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
 try{
  const page=await browser.newPage({viewport:{width:1280,height:960}})
  page.setDefaultTimeout(9000)
  const errors=[]
  page.on('pageerror',e=>{errors.push(e.message);console.error(e)})
  for(const actor of ['yujin','jihyun','seoyun','ria']){
   if(process.argv[3]&&process.argv[3]!==actor)continue
   const tiles=[]
   for(const [j,o] of ['home/1','special/1','underwear/1','underwear/2'].entries()){
    await page.goto(url+'#'+actor+'/'+o)
    const live=j<2,frame=page.frameLocator('#viewer'),looks=frame.locator('#actor')
    await frame.locator(live?'canvas[data-state]':'#poses button canvas').first().waitFor()
    const f=page.frames()[1]
    await f.evaluate(live=>document.getElementById(live?'hold':'zero').click(),live)
    for(const [r,angle] of [-8,10].entries()){
     const png=await f.evaluate(async ({angle,live})=>{
      const canvas=document.getElementById('actor')
      if(live){document.getElementById('tilt').value=angle}
      else{target.tilt=current.tilt=angle}
      for(let i=0;i<10;i++)await new Promise(requestAnimationFrame)
      const g=canvas.getContext('webgl')
      if(g.getError())throw Error('gl error')
      return canvas.toDataURL().split(',')[1]
     },{angle,live})
     const buf=Buffer.from(png,'base64'),{width,height}=await sharp(buf).metadata()
     const input=await sharp(buf).extract({left:Math.round((width-470)/2),top:15,width:470,height:545}).flatten({background:'#dfcdbf'}).resize(380).png().toBuffer()
     tiles.push({input,left:380*j,top:441*r})
    }
   }
   await sharp({create:{width:1520,height:882,channels:3,background:'white'}}).composite(tiles).png().toFile(tag+'-'+actor+'.png')
   console.log(actor)
  }
  if(errors.length)throw Error(errors.join('; '))
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
