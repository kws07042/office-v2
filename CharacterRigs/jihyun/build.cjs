const fs=require('fs'),{createCanvas,loadImage,Path2D}=require('@napi-rs/canvas'),sharp=require('sharp')
const hairline=require('./hairline.cjs')
const out='jihyun/', parts=out+'parts/'
fs.mkdirSync(parts,{recursive:true})
const src='jihyun/poses/',poses=fs.readdirSync(src).sort()
const files={}
async function save(c,name,key,quality=98){
 let raw=c.toBuffer('image/png')
 fs.writeFileSync(parts+name+'.png',raw)
 if(key)files[key]='data:image/webp;base64,'+(await sharp(raw).webp({quality,alphaQuality:100,smartSubsample:true}).toBuffer()).toString('base64')
}
const fringe=[
'M359 275 Q354 324 404 368 Q380 338 378 317 Q396 357 440 370 L418 353 Q433 360 456 362 L438 350 L462 357 L450 346 L454 352 Q466 328 461 226 L415 161 L364 179 Z',
'M358 271 Q358 330 406 369 Q383 345 378 313 Q391 352 439 369 L416 353 L457 368 L443 358 L465 364 Q451 344 445 311 L465 358 Q460 344 461 230 L414 148 L367 181 Z',
'M365 268 Q365 330 414 359 Q388 333 387 303 Q404 346 450 361 L421 339 Q442 354 473 352 L447 344 L474 347 L461 341 Q475 321 468 222 L421 153 L369 181Z',
'M363 268 Q365 327 417 364 Q394 340 387 302 Q406 344 445 358 L416 339 L459 360 L443 350 L470 355 Q454 328 448 304 L471 349 Q465 334 467 225 L421 153 L369 181Z',
'M366 268 Q366 332 416 360 Q390 334 389 304 Q405 346 452 361 L423 338 Q444 355 475 352 L450 344 L476 347 L462 341 Q477 318 469 222 L421 153 L369 181Z']
// Continue the two tapered ends of the coat's flyaway on the same deforming mesh.
function joinLock(g){
 g.save()
 let ink=g.createLinearGradient(0,402,0,488)
 ink.addColorStop(0,'#321b24');ink.addColorStop(.5,'#511e32');ink.addColorStop(1,'#442034')
 g.fillStyle=ink
 g.fill(new Path2D('M221.35 401 C219.2 429 218.3 453 224.8 484 L228.2 484 C220.7 451 221.1 431 224.8 401Z'))
 let light=g.createLinearGradient(0,401,0,484)
 light.addColorStop(0,'#883948');light.addColorStop(.56,'#a24857');light.addColorStop(1,'#fd9a9a')
 g.fillStyle=light
 g.fill(new Path2D('M222.08 401 C219.85 431 219.55 452 225.9 484 L227.2 484 C220.4 451 220.75 431 224.2 401Z'))
 g.restore()
}
// Interpolate along each hair strand across the baked-in brow, before splitting layers.
function cleanBrowCrossings(g,i,dx,dy){
 const tile=g.getImageData(490+dx,235+dy,300,155)
 const pixels=tile.data,orig=pixels.slice()
 function sample(x,y,k){
  const u=Math.floor(x),j=((y-235)*300+u-290)*4+k
  return orig[j]+(orig[j+4]-orig[j])*(x-u)
 }
 function bridge(x0,x1,line,radius,lean){
  for(let x=x0;x<=x1;x++){
   let mid=line(x), slope=lean(x)
   // Follow the diagonal contours at the temples instead of copying across the hairline.
   let top=Math.round(mid-radius),bottom=Math.round(mid+radius)
   for(let y=top+1;y<bottom;y++){
    let f=(y-top)/(bottom-top)
    let index=((y-235)*300+x-290)*4
    for(let k=0;k<3;k++){
     let p=sample(x+(top-y)*slope,top,k),q=sample(x+(bottom-y)*slope,bottom,k)
     pixels[index+k]=p*(1-f)+q*f
    }
   }
  }
 }
 bridge(309,352,x=>(i<2?326.5:325)+.0067*(x-378)**2,7,x=>x<328?-.19:-.32)
 bridge(352,398,x=>(i<2?326.5:325)+.005*(x-378)**2,6,x=>x<378?.48:.60)
 bridge(448,475,x=>(i<2?296:294)+.0054*(x-511)**2,7,()=>-.025)
 bridge(482,i===1?548:539,x=>(i<2?296:294)+.0038*(x-512)**2,7,x=>{
  const flow=i===3?.25:.63
  return 1.37+(flow-1.37)*Math.min(1,Math.max(0,(x-518)/11))
 })
 g.save();g.resetTransform();g.putImageData(tile,490+dx,235+dy);g.restore()
}
// Shared burgundy ramp sampled from the third suit. The per-pose curves map
// midtones, reflections and deep shadows separately to preserve line contrast.
const crown=[
 [0,24,50,80,106,128,137,181,204,255],
 [0,24,44,75,101,126,136,172,198,255],
 [0,22,47,69,88,111,119,155,183,212],
 [0,22,46,66,87,109,119,133,164,207],
 [0,22,38,65,87,112,121,139,164,207]
]
const lengths=[
 [0,24,48,65,78,113,152,175,225,255],
 [0,26,48,65,77,130,170,201,251,255],
 [0,27,54,60,75,127,142,147,191,229],
 [0,30,52,62,81,130,137,144,194,230],
 [0,27,43,63,86,133,138,145,173,209]
]
const dyes=[
 [0,0,5],[24,6,16],[45,14,28],[65,24,40],[87,36,51],[112,52,67],
 [121,57,69],[139,74,87],[165,95,102],[196,124,126],[225,159,155],[255,193,188]
]
const ends=[
 [0,0,5],[27,4,12],[43,11,22],[63,21,36],[86,30,48],[115,44,61],
 [133,49,68],[142,53,70],[170,81,89],[209,123,126],[255,174,169]
]
function mapShade(src,ref,v){
 let j=1
 while(j<src.length-1&&src[j]<v)j++
 const f=Math.min(1,(v-src[j-1])/(src[j]-src[j-1]))
 return ref[j-1]+f*(ref[j]-ref[j-1])
}
function lookup(keys,ramp,i){
 const anchors=ramp.map(p=>p[0])
 return Array.from({length:256},(_,v)=>{
  let r=mapShade(keys[i],keys[4],v)
  return [r,...[1,2].map(k=>mapShade(anchors,ramp.map(p=>p[k]),r))]
 })
}
// The boundaries avoid the blouse, scarf, hand and cuff even where their hue matches.
const limits=[
 'M122 559 L162 630 L247 594 L349 580 L396 544 L421 539 L410 482 L522 460 L524 528 L554 552 L603 583 L713 609 L729 480',
 'M117 540 L159 655 L232 603 L320 586 L389 549 L414 526 L405 480 L521 460 L526 521 L548 548 L634 588 L718 612 L748 475',
 'M100 563 L208 659 L288 627 L216 791 L256 810 L341 628 L345 577 L385 547 L390 449 L538 448 L539 512 L584 553 L744 671 L806 578',
 'M158 483 L229 550 L265 542 L275 579 L231 651 L290 647 L345 545 L384 533 L421 502 L412 473 L536 454 L534 504 L601 555 L743 587 L757 484',
 'M170 446 L221 558 L268 558 L264 618 L219 739 L232 817 L311 602 L320 560 L390 536 L424 508 L417 473 L535 454 L534 507 L589 551 L722 578 L740 464'
]
const tails=[
 'M114 844 L245 829 L277 928 L284 1025 L239 1098 L198 1117 L130 1049 L95 989 Z M-72 1146 L38 1146 L91 1120 L140 1090 L155 1116 L106 1154 L124 1199 L141 1211 L62 1417 L-70 1451 Z M746 750 L707 969 L721 1105 L746 1185 L780 1302 L816 1362 L911 1298 L903 867 Z',
 'M252 551 L176 796 L149 986 L71 1189 L47 1295 L82 1324 L75 1437 L-95 1447 L-90 676 Z M751 715 L716 962 L764 1209 L782 1338 L750 1361 L716 1345 L718 1458 L932 1460 L925 700Z',
 'M172 772 L130 1000 L191 1108 L100 1124 L73 1201 L148 1220 L74 1427 L-104 1420 L-104 797Z M830 766 L730 1029 L669 1122 L615 1213 L681 1446 L947 1446 L915 741Z',
 'M218 540 L177 739 L159 1042 L224 1102 L129 1216 L75 1448 L-121 1454 L-97 558 Z M774 643 L714 1035 L696 1124 L706 1274 L713 1458 L933 1470 L943 647Z',
 'M229 575 L151 837 L185 1046 L247 1092 L110 1421 L-108 1475 L-92 566 Z M753 704 L682 1063 L679 1262 L752 1450 L933 1450 L948 676Z'
]
function tintHair(g,i){
 const mask=createCanvas(1280,1500).getContext('2d')
 mask.translate(200,0)
 mask.fill(new Path2D(limits[i]+' L1010 0 L-100 0Z'))
 mask.fill(new Path2D(tails[i]))
 // Shield the facial features and ear. Forehead skin is excluded by its luminance.
 mask.globalCompositeOperation='destination-out'
 let dx=i<2?0:i===4?10:9,dy=i<2?0:-9
 mask.translate(dx,dy)
 mask.fill(new Path2D('M326 373 L345 352 L380 350 L410 366 L440 373 L468 357 L480 325 L531 319 L564 341 L588 323 L611 362 L573 415 L550 414 L527 466 L480 526 L406 509 L349 460 L366 449 L331 425Z'))
 const m=mask.getImageData(0,0,1280,1500).data
 const c=g.getImageData(0,0,1280,1500),a=c.data
 const top=lookup(crown,dyes,i),bottom=lookup(lengths,ends,i)
 const sat=t=>Math.max(0,Math.min(1,t))
 for(let y=0;y<1500;y++){
  const fall=sat((y-405)/362)
  for(let x=-120;x<958;x++){
   let j=(y*1280+200+x)*4
   if(!m[j+3]||!a[j+3])continue
   const r=a[j],green=a[j+1],b=a[j+2]
   let w=m[j+3]/255
   if(x>=317&&x<=609&&y>237&&y<542)w*=sat((137-green)/28)
   if(y>503){
    // Reject neutral jacket fabric, tan cloth and its cast shadows.
    if(i<2){
     if(x<751||y>=1085){
     const rim=(x<290&&y<1080||x<64&&y>1160)?sat((r-green-63)/22):0
     w*=Math.max(rim,sat((b-green-2)/9)*sat((r-1.55*green-7)/12))
     }
    }
    else w*=sat((r-green-3)/17)*sat((r-b+2)/13)
   }
   if(!w)continue
   for(let z=0;z<3;z++){
    const v=top[r][z]+fall*(bottom[r][z]-top[r][z])
    a[j+z]+=w*.94*(v-a[j+z])
   }
  }
 }
 g.save();g.resetTransform();g.putImageData(c,0,0);g.restore()
}
function trimTemple(g){
 // Cut only suit 2's pointed flyaway and keep a smooth outline up to the crown.
 g.save()
 g.globalCompositeOperation='destination-out'
 g.fill(new Path2D('M182 213 L265 213 C248.4 266 253.2 300 254.3 351 L252 398 L182 398 Z'))
 g.restore()
 g.save();g.globalCompositeOperation='source-atop'
 g.fillStyle='#391320'
 g.fill(new Path2D('M263 217 Q250 258 253.2 325 L254.6 352 Q252.8 270 263 217Z'))
 g.restore()
}
// Limit ink correction to the name inside the cropped office 01 card.
function softenBadgeInk(g,box){
 const [x,y,w,h]=box
 const tile=g.getImageData(x,y,w,h),out=tile.data,src=out.slice()
 // Normalized 3-tap Gaussian, sigma 0.43 px on the source grid.
 const side=Math.exp(-.5/(.43*.43)),norm=(1+2*side)**2
 for(let row=1;row<h-1;row++)for(let col=1;col<w-1;col++){
  const p=4*(row*w+col),stride=w*4
  for(let k=p;k<p+3;k++){
   const axial=src[k-4]+src[k+4]+src[k-stride]+src[k+stride]
   const diag=src[k-stride-4]+src[k-stride+4]+src[k+stride-4]+src[k+stride+4]
   const soft=(src[k]+side*(axial+side*diag))/norm
   // Pull the ink 6% toward the card stock. White pixels retain the paper grain.
   out[k]=soft+.06*Math.max(0,239-soft)
  }
 }
 g.putImageData(tile,x,y)
}
// Use the original office 01 card face, including its painted lettering.
// Capture before compositing; the pose build order puts office 01 first.
let cardFace
function placeBadge(g,i){
 const position=[[661,861],null,[661,818]][i-2]
 if(!position)return
 if(i===2){
  const print=g.getImageData(606,864,110,142)
  cardFace=createCanvas(print.width,print.height)
  const ink=cardFace.getContext('2d')
  ink.putImageData(print,0,0)
  softenBadgeInk(ink,[11,51,87,54])
 }
 const [cx,y]=position
 g.save()
 g.translate(cx-59,y)
 g.beginPath()
 g.roundRect(0,0,118,160,8)
 g.shadowColor='rgba(28,12,34,.32)'
 g.shadowOffsetY=2
 g.shadowBlur=4
 g.fillStyle='#191426'
 g.fill()
 g.shadowColor='transparent'
 g.beginPath()
 g.roundRect(2.25,2.25,113.5,155.5,6.5)
 g.clip()
 g.drawImage(cardFace,2,2,114,156)
 g.restore()
}
// Use the finished office 02 ear in face-local coordinates, before WebP
// compression. Keep the rim sharp and feather only into skin and hair.
function matchEar(g,dx,dy,reference,jawOffset){
 const x0=538,y0=310,w=76,h=120
 const tile=g.getImageData(200+dx+x0,dy+y0,w,h)
 if(!reference)return tile
 const d=tile.data,s=reference.data
 const ease=t=>t<=0?0:t>=1?1:t*t*(3-2*t)
 for(let row=0;row<h;row++){
  const y=row+y0
  // The jaw below the lobe sits 1 px farther right in 01, 2 px in 03.
  const shift=jawOffset*ease((y-389)/19)
  const left=546-7*ease((y-378)/30)
  const right=597+7*ease((y-321)/23)-32*ease((y-369)/47)
  for(let col=0;col<w;col++){
   const x=col+x0
   const top=321-7*ease((x-560)/16)
   const weight=ease((y-top)/6)*ease((429-y)/13)*ease((x-left)/9)*ease((right+9-x)/9)
   if(!weight)continue
   const j=4*(row*w+col),k=j-4*Math.ceil(shift),t=Math.ceil(shift)-shift
   for(let z=0;z<3;z++){
    const pigment=s[k+z]+t*(s[k+4+z]-s[k+z])
    d[j+z]+=weight*(pigment-d[j+z])
   }
  }
 }
 g.putImageData(tile,200+dx+x0,dy+y0)
}
async function build(i,officeEar){
 const img=await loadImage(src+poses[i]),c=createCanvas(1280,3120),g=c.getContext('2d'),n=poses[i].replace(/jihyun_|_neutral.png/g,'')
 g.drawImage(img,-460,0)
 g.translate(200,0)
 const dx=i<2?0:i===4?10:9,dy=i<2?0:-9
 if(i===0)joinLock(g)
 if(i===3)trimTemple(g)
 tintHair(g,i)
 cleanBrowCrossings(g,i,dx,dy)
 const h=createCanvas(320,280),k=h.getContext('2d'); k.translate(-290,-120)
 k.save();k.clip(new Path2D(fringe[i]));k.drawImage(c,-200,0);k.restore()
 // Remove skin pixels outside the tips.
 let m=k.getImageData(0,0,320,280)
 for(let j=0;j<m.data.length;j+=4){
  let a=m.data,x=(j/4)%320+290,y=Math.floor(j/1280)+120
  if(a[j+1]>128 && y>240)a[j+3]=0
 }
 hairline.fringe(m,i,dx,dy)
 k.save();k.resetTransform();k.putImageData(m,0,0);k.restore()
 if(i===3){
  k.save();k.clip(new Path2D('M534 254 Q562 337 544 410 Q573 342 549 253Z'))
  k.drawImage(c,-200,0);k.restore()
 }
 g.save();g.translate(dx,dy)
 function fill(p,col){g.fillStyle=col;g.fill(new Path2D(p))}
 let skin=i===1?'#fecac7':i===4?'#ffd0cb':'#ffceca'
 // Smooth cheek falloff under lids.
 function skinArea(path,x,y){
  const a=g.createRadialGradient(x,y,2,x,y,59)
  a.addColorStop(0,'#ffb8b8');a.addColorStop(.55,'#ffc0bf');a.addColorStop(1,skin)
  fill(path,a)
 }
 skinArea('M330 365 Q338 327 356 286 L371 259 L444 263 L457 359 L435 379 L412 380 L407 403 Q368 420 339 405 L329 389 Z',374,414)
 skinArea('M425 357 L445 260 L454 246 L467 263 Q516 315 556 329 L559 345 L545 375 L491 383 L461 383 Z',525,386)
 // Reconstruct the fine edges where eyelashes had overlapped dark hair.
 fill('M316 386 L316 379 L323 374 L329 364 L331 365 L325 387 L319 389Z','#552231')
 fill('M318 387 Q321 369 333 350 Q322 380 331 402 Q321 380 318 387Z','#341222')
 fill('M325 383 Q329 369 335 349 Q327 379 334 400 L328 390Z','#d48581')
 fill('M330 374 L334 363 L345 363 L351 402 L336 402 L331 394 L329 383Z','#ffc6c4')
 // Blend the swept hair into the sideburn without a notch at the lash.
 const sideburn=[566,563,559,563,559][i]
 fill(`M539 315 Q548 321 562 323 L${sideburn+1} 345 Q554 329 539 323Z`,'#461725')
 // Repaint thin old brow line in the skin and in the fringe shadow.
 fill('M459 299 Q476 288 499 291 L517 302 L520 307 L466 321 L452 323Z',skin)

 fill('M344 324 L371 309 L387 340 L334 349Z',skin)
 fill('M334 342 L345 314 L358 295 L344 341 L334 355Z','#f9b7b3')
 fill(`M511 298 Q531 314 554 325 Q${sideburn-1} 332 ${sideburn} 346 L548 346 L528 323Z`,skin)
 // The pointed lock on suit 2 belongs only to the animated fringe.
 if(i===3)skinArea('M534 372 L551 357 L555 363 L547 397 L538 422 L529 410Z',525,386)
 fill('M405 352 L454 345 L459 374 L420 378Z',skin)
 fill('M414 456 Q443 435 494 440 Q508 452 481 470 Q441 487 414 466Z',skin)
 g.restore()
 // Blend patch boundaries into the original cheek tones.
 let tile=g.getImageData(500+dx,250+dy,300,220),d=tile.data
 for(let y=0;y<220;y++)for(let x=0;x<300;x++){
  let j=(x+300*y)*4,xx=x+300,yy=y+250
  if(yy<285||yy>432)continue
  let right=xx>445,dist=Math.hypot(xx-(right?525:374),yy-(right?386:414))
  let q=Math.max(0,Math.min(1,(65-dist)/20,(d[j]-234)/16,(d[j+1]-154)/23,(right?557-xx:xx-327)/5))
  let f=Math.max(0,1-(dist/65)**1.6)**2
  for(let z=0;z<3;z++)d[j+z]=d[j+z]*(1-q)+([254,205,201][z]-f*[0,22,18][z])*q
 }
 // Feather small changes in skin tone while preserving the edges of hair and the nose.
 for(let pass=0;pass<3;pass++){
  const buffer=d.slice()
  for(let y=35;y<200;y++)for(let x=27;x<270;x++){
   let j=4*(y*300+x)
   if(d[j]<243||d[j+1]<175||d[j+1]>210||x>125&&x<162&&y>129&&y<188)continue
   let total=0,v=0,w=0
   for(let yy=y-4;yy<=y+4;yy++)for(let xx=x-4;xx<=x+4;xx++){
    let k=(yy*300+xx)*4
    if(buffer[k]<243||buffer[k+1]<175||buffer[k+1]>210)continue
    total++;v+=buffer[k+1];w+=buffer[k+2]
   }
   if(total){d[j+1]=v/total;d[j+2]=w/total}
  }
 }
 hairline.temple(tile,i)
 g.resetTransform();g.putImageData(tile,500+dx,250+dy)
 hairline.partingShadow(g,i,dx,dy)
 if(i===3)officeEar=matchEar(g,dx,dy)
 if(i===2||i===4)matchEar(g,dx,dy,officeEar,i===2?1:2)
 if(i>=2)require('./buttons.cjs')(g,i)
 // The tablet completely hides the badge in office 02.
 if(i>=2)placeBadge(g,i)
 await save(h,n+'_fringe','f'+i,100)
 await save(c,n+'_base','b'+i)
 // Standalone coordinate-matched head and torso masks for game engines.
 let split=createCanvas(1280,3120),s=split.getContext('2d')
 s.translate(200,0)
 let head=new Path2D('M0 0 H840 V384 L611 386 Q581 449 549 464 L481 522 L411 500 L354 475 L276 444 L210 434 L0 428Z')
 s.save();s.clip(head);s.drawImage(c,-200,0);s.restore()
 let small=createCanvas(720,560)
 small.getContext('2d').drawImage(split,-280,0)
 await save(small,n+'_head')
 s.clearRect(-200,0,1280,3120);s.drawImage(c,-200,0)
 s.globalCompositeOperation='destination-out';s.fill(head)
 await save(split,n+'_body')
 return officeEar
}
;(async()=>{
 // Office 02 supplies the ear. Office 01 still supplies the badge for 03.
 await build(0)
 await build(1)
 const officeEar=await build(3)
 await build(2,officeEar)
 await build(4,officeEar)
 files.bg='data:image/webp;base64,'+(await sharp('jihyun/sunset.png').webp({quality:92}).toBuffer()).toString('base64')
 fs.writeFileSync(out+'textures.js','const textures='+JSON.stringify(files)+';')
 console.log(Object.entries(files).map(([k,v])=>[k,v.length]))
})()
