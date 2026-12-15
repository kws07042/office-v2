const fs=require('fs'),{createCanvas,loadImage,Path2D}=require('@napi-rs/canvas'),sharp=require('sharp')
const out='seoyun/', parts=out+'parts/'
fs.mkdirSync(parts,{recursive:true})
const src='seoyun/poses/',poses=fs.readdirSync(src).sort()
const files={}
async function save(c,name,key,quality=98){
 let raw=c.toBuffer('image/png')
 fs.writeFileSync(parts+name+'.png',raw)
 if(key)files[key]='data:image/webp;base64,'+(await sharp(raw).webp({quality,alphaQuality:100,smartSubsample:true}).toBuffer()).toString('base64')
}
// The portrait is registered to office 03. All paths below use x = original x - 600.
const offsets=[[2,21],[-2,13],[-2,0],[-2,1],[0,0]]
const curtain='M315 220 L321 148 L527 148 L514 213 Q504 322 454 346 Q477 325 484 290 Q465 332 432 342 Q447 329 454 317 Q434 333 411 336 Q401 334 404 323 Q421 293 429 258 Q420 301 382 332 Q394 303 399 278 Q382 316 356 336 Q360 309 360 296 Q357 323 345 341 L323 337 Z'
async function build(i){
 const img=await loadImage(src+poses[i]),c=createCanvas(1280,3120),g=c.getContext('2d'),n=poses[i].replace(/seoyun_|_neutral.png/g,'')
 g.drawImage(img,-460,0)
 const [dx,dy]=offsets[i]
 const h=createCanvas(320,280),k=h.getContext('2d')
 k.save();k.translate(dx-290,dy-120)
 k.clip(new Path2D(curtain))
 k.drawImage(img,-600-dx,-dy)
 // Interpolate across the painted eyebrow on each lock, preserving its edges.
 let tile=k.getImageData(0,0,320,280),d=tile.data,orig=d.slice()
 const isHair=j=>orig[j+3]>0&&orig[j]<144&&orig[j+1]<116
 for(let j=0;j<d.length;j+=4){
  let x=(j/4)%320+290-dx,y=Math.floor(j/1280)+120-dy
  if(!orig[j+3])continue
  if(x>345&&x<=451&&y>258){
   // The hair edge follows the designed silhouette where the original brow crossed it.
   const blend=Math.min(1,Math.max(0,(y-263)/20))*Math.min(1,(452-x)/18)
   let v=64-.21*(y-280)+4*Math.cos((x+y*.41)*.13)-9*Math.exp(-((x-362)**2)/44)
   if(y>308)v-=.45*(y-308)
   for(let z=0;z<3;z++)d[j+z]+=(v+[0,-4,13][z]-d[j+z])*(isHair(j)?blend:1)
   continue
  }
  if(y>232&&!isHair(j)){d[j+3]=0;continue}
 }
 k.restore();k.resetTransform();k.putImageData(tile,0,0)
 k.translate(dx-290,dy-120)
 k.clip(new Path2D(curtain))
 k.fillStyle='#171326b0'
 for(let line of [
  'M357 268 Q359 293 346 341 L344 340 Q357 296 357 268Z',
  'M388 254 Q377 294 356 336 Q380 297 388 254Z',
  'M409 252 Q402 302 382 332 Q405 299 409 252Z',
  'M428 256 Q422 306 401 331 Q425 304 428 256Z',
  'M433 261 Q431 302 405 332 Q433 303 433 261Z',
  'M402 332 Q437 331 468 296 Q440 332 404 335Z'
 ])k.fill(new Path2D(line))
 // Rebuild skin behind the moving layers. Keep the nose and the two beauty marks.
 const mask=createCanvas(300,250),m=mask.getContext('2d')
 m.translate(-290,-240)
 m.fillStyle='#fff'
 m.fill(new Path2D('M346 343 L353 272 L394 245 L511 225 Q508 322 471 357 L441 366 L375 366 Q353 360 347 340Z M482 337 L496 285 L549 287 L565 317 L584 361 L551 378 L498 368Z M413 430 Q450 420 499 433 L490 458 L420 458Z'))
 const alpha=m.getImageData(0,0,300,250).data
 const patch=g.getImageData(430+dx,240+dy,300,250),data=patch.data
 for(let y=240;y<490;y++)for(let x=290;x<590;x++){
  let j=4*((y-240)*300+x-290)
  let q=alpha[j+3]/255
  if(!q)continue
  let cheek=Math.exp(-(((x<450?382:543)-x)**2/2000+(y-381)**2/1800))
  let shade=Math.min(1,Math.max(0,(338-y)/70))*Math.min(1,Math.max(0,(496-x)/55))
  let skin=[255-6*shade,223-24*cheek-24*shade,218-18*cheek-19*shade]
  if(y>412)skin=i===2?[255,218,214]:[255,223,219]
    if(y>412)q*=Math.min(1,(y-426)/6,(459-y)/5)
  for(let z=0;z<3;z++)data[j+z]+=(skin[z]-data[j+z])*q
 }
 // Feather cheek edges with skin samples only.
 for(let pass=0;pass<4;pass++){
  const tmp=data.slice()
  for(let y=321;y<400;y++)for(let x=340;x<580;x++){
   let j=4*((y-240)*300+x-290)
   if(tmp[j]<244||tmp[j+1]<178||tmp[j+1]>229||Math.abs(x-459)<22)continue
   let n=0,b=0,c=0
   for(let u=-4;u<=4;u++)for(let v=-4;v<=4;v++){
    let k=j+4*u+1200*v
    if(tmp[k]<244||tmp[k+1]<178||tmp[k+1]>229)continue
    n++;b+=tmp[k+1];c+=tmp[k+2]
   }
   data[j+1]=b/n;data[j+2]=c/n
  }
 }
 g.putImageData(patch,430+dx,240+dy)
 g.translate(200,0)
 await save(h,n+'_fringe','f'+i,100)
 await save(c,n+'_base','b'+i)
 // Standalone coordinate-matched head and torso masks for game engines.
 let split=createCanvas(1280,3120),s=split.getContext('2d')
 s.translate(200,0)
 let head=new Path2D('M0 0 H840 V427 L552 442 L483 468 L444 510 L395 531 L336 498 L292 460 L193 421 L0 424Z')
 s.save();s.clip(head);s.drawImage(c,-200,0);s.restore()
 let small=createCanvas(720,560)
 small.getContext('2d').drawImage(split,-280,0)
 await save(small,n+'_head')
 s.clearRect(-200,0,1280,3120);s.drawImage(c,-200,0)
 s.globalCompositeOperation='destination-out';s.fill(head)
 await save(split,n+'_body')
}
;(async()=>{
 for(let i=0;i<5;i++)await build(i)
 files.bg='data:image/webp;base64,'+(await sharp('seoyun/sunset.png').webp({quality:92}).toBuffer()).toString('base64')
 fs.writeFileSync(out+'textures.js','const textures='+JSON.stringify(files)+';')
 console.log(Object.entries(files).map(([k,v])=>[k,v.length]))
})()