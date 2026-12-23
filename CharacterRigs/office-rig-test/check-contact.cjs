const {chromium}=require('playwright'),sharp=require('sharp')
const {pathToFileURL}=require('url'),{resolve}=require('path')
const url=pathToFileURL(resolve(__dirname,'index.html')).href
const tag=process.argv[2]||'contact',who=process.argv[3]||'jihyun'
;(async()=>{
 const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
 try{
  const page=await b.newPage({viewport:{width:1280,height:940}})
  const errors=[],tiles=[]
  page.on('pageerror',e=>errors.push(e.message))
  for(const [i,pose] of ['home/1','underwear/1','underwear/2'].entries()){
   const live=i===0
   await page.goto(url+'#'+who+'/'+pose)
   const panel=page.frameLocator('#viewer')
   await panel.locator(live?'canvas[data-state]':'#poses button canvas').first().waitFor()
   const f=page.frames()[1]
   await f.evaluate(live=>{document.getElementById(live?'hold':'zero').click()
    if(!live){Object.assign(current,target);rig.hair.x.fill(0);rig.hair.v.fill(0);rig.hair.travel=null}
   },live)
   for(const [j,angle] of [[1,0],[0,-9],[2,10]]){
    await f.evaluate(async({live,angle})=>{
     if(live){document.getElementById('hair-reset').click();const t=document.getElementById('tilt');t.value=angle;t.dispatchEvent(new Event('input'))}
     else {rig.bust?.reset();rig.hair.x.fill(0);rig.hair.v.fill(0);rig.hair.travel=null;current.tilt=target.tilt=angle}
     for(let k=0;k<12;k++)await new Promise(requestAnimationFrame)
     if(document.getElementById('actor').getContext('webgl').getError())throw Error('WebGL')
    },{live,angle})
    const wait=page.waitForEvent('download')
    await panel.locator(live?'#save-png':'#png').evaluate(el=>el.click())
    const file=await wait
    const input=await sharp(await file.path()).extract({left:who==='seoyun'?(i===2?959:676):i===1?663:866,top:who==='seoyun'?308:340,width:448,height:464}).flatten({background:'#f3dcd0'}).png().toBuffer()
    await file.delete()
    tiles.push({input,left:450*j,top:466*i})
   }
   console.log(pose,'OK')
  }
  if(errors.length)throw Error(errors.join('\n'))
  await sharp({create:{width:1348,height:1396,channels:3,background:'white'}}).composite(tiles).png().toFile(tag+'.png')
 } finally {await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
