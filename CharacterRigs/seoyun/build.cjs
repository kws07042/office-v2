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
// Paint only behind the office hair. The alpha boundary outside the curls
// stays open, while a darker underlayer moves with the same mesh as the locks.
function hairBacking(g,i){
 if(i<2)return
 g.save()
 g.translate(-460,0)
 g.globalCompositeOperation='destination-over'
 if(i===3){
  const crown=g.createLinearGradient(1050,84,1100,94)
  crown.addColorStop(0,'#252432');crown.addColorStop(1,'#49485d')
  g.fillStyle=crown
  g.fill(new Path2D('M1051 92 Q1062 82 1079 84 Q1095 85 1105 94 L1117 108 L1052 116Z'))
 }
 const path=[
  'M785 651 Q785 663 772 672 Q655 779 652 857 L672 877 L804 716 L811 646Z',
  'M790 675 Q780 701 754 726 Q726 758 717 802 L780 820 L800 685Z',
  'M802 659 Q709 750 692 836 L748 841 L825 666Z'
 ][i-2]
 const back=[
  // Upper and lower locks are separate so the trailing curl keeps its notch.
  path,
  ['M1246 413 C1261 484 1306 508 1306 622 L1244 620Z',
   'M1230 387 C1259 449 1292 509 1294 605 L1242 619Z',
   'M1242 403 C1264 465 1307 536 1309 620 L1240 628Z'][i-2],
  'M602 977 Q619 889 759 877 L760 1064 Q660 1113 605 1040Z'
 ]
 if(i===2)back.push('M1373 781 Q1443 832 1498 908 L1464 917 L1380 837Z',
  'M676 1102 L759 1095 L740 1145 L694 1128Z M1212 1099 L1305 1080 L1293 1154 L1233 1154Z M1389 1018 L1440 1021 L1420 1166 L1385 1167 L1370 1098Z')
 if(i<4)back.push('M1403 868 Q1510 927 1526 966 Q1575 1023 1527 1057 L1454 1066Z')
 if(i===4)back.push('M1242 1052 L1310 1050 L1301 1154 L1244 1156Z M770 1116 L838 1112 L834 1230 Q808 1217 781 1193Z')
 let layer=g.createLinearGradient(0,420,0,1230)
 for(let [t,color] of [[0,'#242437'],[.23,'#302f42'],[.5,'#151527'],[.66,'#28273b'],[.81,'#141425'],[1,'#26253b']])layer.addColorStop(t,color)
 g.fillStyle=layer
 for(let p of back)g.fill(new Path2D(p))
 g.restore()
 sealHair(g)
}
// Find enclosed gaps without covering any part of the silhouette that
// connects to the exterior. Only process the hair down to the last curl.
function sealHair(g,limit=135){
 const w=1160,h=1320
 const tile=g.getImageData(0,0,w,h),data=tile.data
 const labels=new Uint8Array(w*h),queue=new Int32Array(w*h)
 for(let start=0;start<w*h;start++){
  if(labels[start]||data[4*start+3]>limit)continue
  let edge=false,end=1
  queue[0]=start;labels[start]=1
  for(let n=0;n<end;n++){
   let pos=queue[n],x=pos%w,y=Math.floor(pos/w)
   if(!x||x===w-1||!y||y===h-1)edge=true
   for(const k of [pos-1,pos+1,pos-w,pos+w]){
    if(labels[k]||data[4*k+3]>limit||k<0||k>=w*h)continue
    queue[end++]=k;labels[k]=1
   }
  }
  if(edge)continue
  for(let n=0;n<end;n++){
   const p=queue[n]*4,t=1-data[p+3]/255
   for(let j=0;j<3;j++)data[p+j]+=([26,26,43][j]-data[p+j])*t
   data[p+3]=255
  }
 }
 g.putImageData(tile,0,0)
}
// Bake the rest-pose mesh into the base so PNG and WebGL have matching
// proportions. Keep the face anchors and shoe positions fixed in all poses.
function fitPose(c,i){
 const g=c.getContext('2d'),w=c.width,h=1370
 const tile=g.getImageData(0,0,w,h),d=tile.data,src=d.slice()
 const step=t=>t<0?0:t>1?1:t*t*(3-2*t)
 const lift=[20,23,27,29,28][i],chin=[524,514,504,504,504][i]
 const ox=460
 for(let row=0;row<h;row++){
  let y=row
  let z=lift*Math.min(1,Math.max(0,(y-chin)/(589-lift-chin)))*(1-step((y-760)/580))
  if(!z)continue
  for(let col=0;col<w;col++){
   let x=ox+col
   let shift=z
   if(i===0&&z){
    // Preserve the contact between the index finger and chin.
    const atFinger=1-step((Math.abs(x-1067-(y-487)*.49)-14)/56)
    shift*=1-atFinger*(1-step((y-524)/154))
   }
   if(i===4&&z){
    // Avoid compressing the uppermost fingertip against the collar.
    const tip=1-step((Math.abs(x-1042)-35)/45)
    shift+=tip*(lift-z)*step((y-chin)/50)*(1-step((y-560)/24))
   }
   const u=col
   let v=Math.max(0,Math.min(h-1.001,row+shift))
   const a=Math.floor(u),b=Math.floor(v),j=4*(row*w+col),k=4*(b*w+a),dy=v-b
   const weights=[1-dy,dy]
   let r=0,s=0,t=0,alpha=0
   for(let q=0;q<2;q++){
    const l=k+4*q*w,m=weights[q]*src[l+3]
    r+=m*src[l];s+=m*src[l+1];t+=m*src[l+2];alpha+=m
   }
   if(alpha){d[j]=r/alpha;d[j+1]=s/alpha;d[j+2]=t/alpha}
   d[j+3]=alpha
  }
 }
 g.putImageData(tile,0,0)
}
// Preserve the actual hand pixels. The source has two overlapping exposures
// on the index finger. Remove the rear trace using nearby clean neck texels.
function restoreHand(g){
 const tile=g.getImageData(403,500,300,300),d=tile.data,src=d.slice()
 const clamp=t=>Math.min(1,Math.max(0,t))
 const at=(x,y,c)=>src[4*(300*y+x)+c]
 const knots=[[132,111],[140,103],[151,90],[160,79],[165,75],[168,73.8],[171,73.6],[174,74.5],[177,76],[186,81],[199,89],[206,94],[213,101],[218,106],[220,110]]
 for(let x=132;x<=226;x++){
  let j=1
  while(j<knots.length-1&&x>knots[j][0])j++
  const [u,a]=knots[j-1],[v,b]=knots[j]
  const edge=a+(b-a)*(x-u)/(v-u)
  for(let y=62;y<=114;y++){
   const z=y-edge,exposure=clamp((x-132)/9)*clamp((222-x)/3)
   let lower=x<164?111-(x-132)*.17:x<178?106-(x-164)*.53:98+(x-178)*.45
   for(let c=0;c<3;c++){
    const k=4*(y*300+x)+c
    const neck=at(x,58,c)+(y-58)*.08
    // The trailing diagonal belongs to the duplicate, not the knuckle.
    if(x>=198&&y>70&&y<114&&z<0){
     let t=clamp((x-199)/7)*clamp((y-70)/7)*clamp((226-x)/2)
     if(x<220)t*=clamp(-z+.1)
     d[k]+=(neck-d[k])*t
    }
    if(x>219||z< -2||y>lower)continue
    const lit=at(159,118,c)
    const t=clamp((z-1)/4)*clamp((lower-y)/3)*exposure
    const color=src[k]+(lit-src[k])*(.52*t)
    const ink=Math.min(at(195,110,c),at(142,112,c),at(210,115,c),at(181,105,c))
    const line=clamp((Math.abs(z)-.25)/1.45)
    d[k]=color+(Math.min(ink,color)-color)*exposure*(1-line)*.93
   }
  }
 }
 // Suppress just the pale diagonal crossing the lower fingers.
 for(let y=131;y<=171;y++){
  const x0=Math.round(141+(y-131)*.48)
  if(Math.abs(y-151)<1)continue
  for(let x=x0-3;x<=x0+3;x++)for(let c=0;c<3;c++){
   let k=4*(300*y+x)+c
   if(src[4*(300*y+x)+1]<159)continue
   const avg=(at(x0-4,y,c)+at(x0+4,y,c))/2
   d[k]+=(avg-d[k])*.85
  }
 }
 g.putImageData(tile,403,500)
}
// Only the small protrusion on the left edge of the folded hand is masked.
// Reuse neck color and extend the lit collarbone edge beneath the contour.
function cleanFold(g){
 const tile=g.getImageData(565,480,150,145),d=tile.data,copy=d.slice()
 const clip=t=>Math.min(1,Math.max(0,t))
 const at=(x,y,z)=>copy[(y*150+x)*4+z]
 for(let y=93;y<=129;y++){
  const edge=y<=103?36.5:y<=105?36.5-.91*(y-103):29.18+.155*(125-y)+.006*(125-y)**2
  for(let x=10;x<37;x++){
   let t=clip((x-10)/3)*clip((y-93)/4)*clip((130-y)/3)*clip(edge-x)
   if(t<=0)continue
   let light=clip(y-(124.4-.91*x+.012*x*x)+.6)
   for(let z=0;z<3;z++){
    let neck=at(x,92,z)+(y-92)*[.02,-.19,-.18][z]
    const fill=neck+(at(17,126,z)-neck)*light
    const k=4*(y*150+x)+z
    d[k]+=(fill-d[k])*t
   }
  }
 }
 g.putImageData(tile,565,480)
}
// Register both cardigan poses to one head, preserving the raised finger
// on top of the chin. The two sleeves still use their own body geometry.
let cardigan
function shareCardigan(c,h,i){
 if(i===1){cardigan={base:c,fringe:h};return}
 if(i!==0)return
 const g=c.getContext('2d'),w=c.width
 const tile=g.getImageData(0,0,w,1320),data=tile.data
 const ref=cardigan.base.getContext('2d').getImageData(0,0,w,1320).data
 const mask=createCanvas(w,1320),m=mask.getContext('2d')
 m.translate(-460,0)
 m.fillStyle='#fff'
 // Follow the original index fingertip until it reaches the neck shadow.
 m.fill(new Path2D('M1062 502 C1060 481 1069 479 1073 489 L1081 508 L1095 529 L1110 570 L1084 570 L1066 517 Z'))
 const finger=m.getImageData(0,0,w,1320).data
 const ramp=n=>n<=0?0:n>=1?1:n*n*(3-2*n)
 for(let y=0;y<1320;y++)for(let u=0;u<w;u++){
  const x=u+460,j=4*(y*w+u)
  const neck=ramp((y-525)/21)
  const transition=ramp((y-531)/28)
  const weight=ramp((Math.abs(x-1058)-48)/34)
  let keep=Math.max(finger[j+3]/255,neck+(transition-neck)*weight)
  if(y>=525){
   // Switch at a seam inside the two locks rather than across a sleeve.
   // Below the forearm, retain pose 01 just inside the cardigan outline.
   const left=966-60*ramp((y-625)/124)-24*ramp((y-746)/140)
   const right=1225+112*ramp((y-552)/102)+29*ramp((y-708)/130)-40*ramp((y-1010)/90)
   const useLeft=ramp((x-left+7)/16)
   const outer=ramp((right-x+6)/12)
   keep*=useLeft*outer
   if(y>693&&x<990){
    const line=779-26*ramp((y-858)/90)-47*ramp((y-1010)/216)
    let arm=ramp((x-line+28)/28)
    if((data[j+3]<250||ref[j+3]<250)&&x<780)arm=0
    if(y>1230&&x>702&&data[j]>90&&data[j]-data[j+2]>12)arm=1
    if(y>=1280)arm=1
    const lock=ramp((x-797)/13)*(1-ramp((x-884)/21))*(1-ramp((y-888)/44))
    const fade=ramp((y-693)/104)
    keep+=(arm*(1-lock)-keep)*fade
   }
   if(y>575&&x>1300&&(data[j+3]<230||ref[j+3]<230))keep=0
  }
  for(let z=0;z<4;z++)data[j+z]=ref[j+z]+(data[j+z]-ref[j+z])*keep
 }
 g.putImageData(tile,0,0)
 cleanFold(g)
 const k=h.getContext('2d')
 k.clearRect(0,0,h.width,h.height)
 k.drawImage(cardigan.fringe,0,0)
}
// Hair-only tone curve measured on cardigan 02. Preserve ink and value
// variation, keeping the highlights cooler than the shadowed lengths.
function toneHair(canvas,i,fringe=false){
 const w=canvas.width,h=Math.min(canvas.height,1320)
 const g=canvas.getContext('2d'),tile=g.getImageData(0,0,w,h),d=tile.data
 const ramp=x=>Math.max(0,Math.min(1,x))
 for(let row=0;row<h;row++)for(let col=0;col<w;col++){
  let j=(row*w+col)*4
  if(!d[j+3])continue
  const x=col+(fringe?890:460),y=row+(fringe?120:0)
  const r=d[j],v=d[j+1],b=d[j+2]
  if(r>b+3||b<v||v>145)continue
  const back=y>570&&(x<(i===4?705:750)||x>(i===4?1515:1396))
  const locks=x<965&&x>765&&y<905||x>1150&&x<1290&&y<595
  if(!fringe&&y>507&&!back&&!locks)continue
  if(y>520&&!back&&v>90||i===4&&x>1360&&y>631&&y<1040)continue
  let length=ramp((y-450)/310),high=ramp((v-75)/35)
  const light=v+ramp(v/22)*(1-high)*([2,0,2.3,2.4,4][i]+length*[6,0,5,4,6][i])
  const pigment=[light+2.5-8*high,light,light+13+6*ramp(v/62)+24*high-5*length]
  let weight=ramp((v-6)/17)*ramp((144-v)/32)*.86
  for(let z=0;z<3;z++)d[j+z]+=(pigment[z]-d[j+z])*weight
 }
 g.putImageData(tile,0,0)
}
async function build(i){
 const img=await loadImage(src+poses[i]),c=createCanvas(1280,3120),g=c.getContext('2d'),n=poses[i].replace(/seoyun_|_neutral.png/g,'')
 g.drawImage(img,-460,0)
 const [dx,dy]=offsets[i]
 const bangShape=i<2?curtain:curtain.replace('429 258','424 281').replace('399 278','394 296')
 const h=createCanvas(320,280),k=h.getContext('2d')
 k.save();k.translate(dx-290,dy-120)
 k.clip(new Path2D(bangShape))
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
 k.restore();k.resetTransform();k.putImageData(tile,0,0);k.save()
 k.translate(dx-290,dy-120)
 k.clip(new Path2D(bangShape))
 k.fillStyle='#171326b0'
 for(let line of [
  'M357 268 Q359 293 346 341 L344 340 Q357 296 357 268Z',
  'M388 254 Q377 294 356 336 Q380 297 388 254Z',
  'M409 252 Q402 302 382 332 Q405 299 409 252Z',
  'M428 256 Q422 306 401 331 Q425 304 428 256Z',
  'M433 261 Q431 302 405 332 Q433 303 433 261Z',
  'M402 332 Q437 331 468 296 Q440 332 404 335Z'
 ])k.fill(new Path2D(line))
 k.restore()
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
  if(y>412)skin=i===2?[255,218,214]:i===1?[255,222,218]:[255,223,219]
    if(y>412)q*=Math.max(0,Math.min(1,(y-426)/6,(459-y)/5,(x-415)/7,(497-x)/6))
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
 if(i===4)restoreHand(g)
 hairBacking(g,i)
 fitPose(c,i)
 if(i>=2)sealHair(g,180)
 toneHair(c,i);toneHair(h,i,true)
 shareCardigan(c,h,i)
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
 for(let i of [1,0,2,3,4])await build(i)
 files.bg='data:image/webp;base64,'+(await sharp('seoyun/sunset.png').webp({quality:92}).toBuffer()).toString('base64')
 fs.writeFileSync(out+'textures.js','const textures='+JSON.stringify(files)+';')
 console.log(Object.entries(files).map(([k,v])=>[k,v.length]))
})()