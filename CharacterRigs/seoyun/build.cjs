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
const curtain='M315 220 L321 148 L527 148 L514 213 Q504 322 454 346 Q477 325 484 290 Q465 332 432 342 Q447 329 454 317 Q431 334 392 341 C407 323 423 291 429 258 Q420 301 382 332 Q394 303 399 278 Q382 316 356 336 Q360 309 360 296 Q358 324 342 350 Q330 332 324 297 Z'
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
// The original office 01 supplies the silhouette, face, temples, long curls,
// and fringe for all office poses. The shoulder and arm mattes are relative
// to (650,450) in the original art. Composite before the mesh is split.
let office
function shareOffice(c,h,i){
 if(i<2)return
 if(i===2){office={c,h};return}
 const w=c.width,height=1340,buf=createCanvas(w,height),s=buf.getContext('2d')
 s.drawImage(office.c,0,0)
 s.translate(190,450)
 const third=i===4
 // Extend the hair behind the old sleeve where the new pose exposes it.
 s.save()
 s.globalCompositeOperation='source-atop'
 const fill=s.createLinearGradient(46,380,168,650)
 fill.addColorStop(0,'#171725');fill.addColorStop(.48,'#343241');fill.addColorStop(1,'#222131')
 s.fillStyle=fill
 s.fill(new Path2D('M121 291 L172 340 L239 533 L173 779 L104 847 L57 757 L60 631 L95 470Z'))
 const right=s.createLinearGradient(676,314,762,607)
 right.addColorStop(0,'#1e1e2d');right.addColorStop(.55,'#343345');right.addColorStop(1,'#434051')
 s.fillStyle=right
 s.fill(new Path2D('M641 155 L677 180 L743 339 L766 519 L682 631 L636 653 L521 598Z'))
 s.restore()
 // Blend from the jaw down to the individual neck shading.
 const torso=third?
  'M308 43 L481 43 L500 95 Q516 102 540 125 Q573 154 617 128 L626 127 Q646 128 663 142 L694 147 L741 155 L1000 357 L1000 568 L903 612 L855 617 L804 641 L731 715 L700 746 L667 782 L641 789 L616 795 L634 848 L710 869 L710 900 L100 900 L124 728 L93 662 L83 637 L45 520 L86 430 L112 389 L120 301 L180 287 L203 279 L253 236 L289 208 L295 150 L301 103Z':
  'M308 43 L481 43 L500 95 Q516 102 540 125 Q573 154 617 128 L626 127 Q646 128 663 142 L670 168 L672 215 L683 269 L717 498 L711 586 L638 674 L583 682 L603 751 L684 884 L691 901 L31 901 L55 782 L74 685 L67 622 L76 540 L90 466 L111 352 L127 285 L173 276 L219 252 L283 221 L296 176 L301 99Z'
 s.save();s.clip(new Path2D(torso))
 s.drawImage(c,-190,-450)
 s.restore()
 // Restore the first pose's forward lock above the left shoulder.
 s.save()
 s.clip(new Path2D(third?
  'M131 246 L283 139 Q282 203 256 237 Q213 263 198 284 Q163 332 183 410 L172 422 L142 426 L115 388 L119 310Z':
  'M128 240 L284 152 L245 245 Q158 288 183 375 L207 367 Q200 391 183 411 L188 439 Q173 434 181 455 L138 441 L123 391 L121 310Z'))
 s.drawImage(office.c,-190,-450)
 s.restore()
 const g=c.getContext('2d'),tile=s.getImageData(0,0,w,height)
 // Fade to the native shoulder as it emerges from below the curl.
 const src=g.getImageData(0,0,w,height).data
 const ramp=t=>t<0?0:t>1?1:t*t*(3-2*t)
 for(let y=89;y<164;y++)for(let x=486;x<676;x++){
  const j=4*((450+y)*w+x+190)
  const u=Math.max(0,x-630)
  const t=ramp((y-117-u*.06)/22)*ramp((x-607)/38)*ramp((676-x)/16)
  if(src[j+3]===255&&tile.data[j+3]===255)for(let k=j;k<j+3;k++)tile.data[k]+=(src[k]-tile.data[k])*t
 }
 // Only pose 03 reveals the underside of the hair behind the absent
 // left forearm. Preserve its inner return curl where 01 has no hair pixels.
 if(third){
  const curl=office.c.getContext('2d').getImageData(190,450+725,60,165).data
  for(let y=595;y<890;y++)for(let x=23;x<196;x++){
   const j=4*((450+y)*w+x+190)
   const mix=ramp((y-595)/48)*ramp((x-26)/32)
   for(let k=j;k<j+4;k++)tile.data[k]+=(src[k]-tile.data[k])*mix
   if(y>=725&&x<60){
    const q=((y-725)*60+x)*4
    const seam=y>814?ramp((x-57+.83*(y-814))/2):ramp((x-49)/11)
    for(let z=0;z<4;z++)tile.data[j+z]=curl[q+z]+(src[j+z]-curl[q+z])*seam
   }
   if(y>=740&&y<770&&x>137&&x<166&&tile.data[j+1]>43&&tile.data[j+3]>0){
    // Remove a few semitransparent source specks on the interior lock.
    tile.data.set([34,33,51,255],j)
   }
   if(y>=838&&y<=862&&x<128.3-.35*(y-838))tile.data[j+3]=0
  }
 }
 const orig=office.c.getContext('2d').getImageData(0,0,w,530).data
 for(let y=0;y<530;y++)for(let x=0;x<w;x++){
  const j=4*(y*w+x),t=Math.min(1,Math.max(0,(530-y)/26))
  // Match the two neck contours below the jaw before blending the tones.
  const delta=(third?4:1)*t*ramp((y-496)/8)*ramp((x-505)/20)*ramp((680-x)/18)
  const k=j+4*Math.floor(delta),a=delta%1
  for(let z=0;z<4;z++){
   const v=tile.data[k+z]+((tile.data[k+z+4]||0)-tile.data[k+z])*a
   tile.data[j+z]=v+(orig[j+z]-v)*t
  }
 }
 g.putImageData(tile,0,0)
 const k=h.getContext('2d')
 k.clearRect(0,0,h.width,h.height)
 k.drawImage(office.h,0,0)
}
// Registered local artwork on the fitted body, feathered into the original.
async function insertDetail(g,file,left,top,size,path){
 const tile=createCanvas(size,size),m=tile.getContext('2d')
 m.fillStyle='white';m.fill(new Path2D(path))
 const mask=await sharp(tile.toBuffer('image/png')).extractChannel('alpha').blur(4).raw().toBuffer()
 const rgb=await sharp(out+file).resize(size,size).removeAlpha().raw().toBuffer()
 const frame=g.getImageData(left,top,size,size),d=frame.data
 for(let i=0;i<mask.length;i++)if(mask[i]){
  for(let k=0;k<3;k++)d[4*i+k]+=(rgb[3*i+k]-d[4*i+k])*mask[i]/255
 }
 g.putImageData(frame,left,top)
}
// Keep the supplied fist in front of the fitted Office 02-style placket.
// Local origin (860,528) in the reference, after lifting the shoulder by 28 px.
function restoreHand(g,hand){
 const ctx=hand.getContext('2d')
 ctx.globalCompositeOperation='destination-in'
 const fade=ctx.createLinearGradient(0,22,0,53)
 fade.addColorStop(0,'transparent');fade.addColorStop(1,'black')
 ctx.fillStyle=fade;ctx.fillRect(0,0,350,350)
 g.save()
 g.translate(400,500)
 g.clip(new Path2D('M121 28 L141 17 L247 23 L258 54 Q255 83 241 113 Q233 125 227 133 C203 152 194 182 169 207 L143 225 L121 262 L98 317 L77 350 L0 350 L0 284 L55 262 L54 215 L76 182 L95 132 L106 104 Q106 99 116 98 Q118 83 135 85Z'))
 g.drawImage(hand,0,0)
 g.restore()
}
// Replace both legs below the skirt using Office 01. Its hanging hand
// overlaps the outer left thigh until y=1648, so retain that narrow edge.
function shareLegs(g){
 const w=1280,start=1480,height=3120-start
 const ref=office.c.getContext('2d').getImageData(0,start,w,height)
 const original=g.getImageData(0,start,w,220).data,d=ref.data
 const ease=t=>t<=0?0:t>=1?1:t*t*(3-2*t)
 for(let y=start;y<1700;y++)for(let x=0;x<w;x++){
  const j=4*((y-start)*w+x)
  // Transition inside the thigh, independently of its silhouette.
  const edge=324+0.35*(y-1650)
  const a=Math.max(ease((y-1648)/16),ease((y-1480)/48)*Math.max(ease((x-edge)/58),ease((y-1560)/88)*ease((x-edge+6)/12)))
  if(y>=1664||y>=1648&&x<317){
   if(x<317)d.fill(0,j,j+4)
   continue
  }
  // Narrow the outer contour by five pixels where the donor hand ends.
  const offset=5.6*ease((y-1580)/68)*(1-ease((x-320)/32))
  const u=j-4*Math.floor(offset),frac=offset%1
  for(let k=0;k<4;k++){
   const v=original[u+k]*(1-frac)+original[u+k-4]*frac
   d[j+k]=v+a*(d[j+k]-v)
  }
 }
 g.putImageData(ref,0,start)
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
// The left stocking is in cast shadow. Retain the scallops, embroidered
// pattern and silhouette while bringing up the nearly black thread and mesh.
function balanceLace(g,i){
 const left=310,top=1644,w=266,h=155
 const tile=g.getImageData(left,top,w,h),d=tile.data
 const fade=t=>t<=0?0:t>=1?1:t*t*(3-2*t)
 for(let row=0;row<h;row++){
  const y=top+row
  for(let col=2;col<w-2;col++){
   const j=4*(row*w+col),x=left+col
   if(!d[j+3]||d[j]>122)continue
   const edge=Math.min(d[j-5],d[j+3],d[j+11])/255
   const bottom=1795.5-.00163*(x-(i===3?434:440))**2
   const clip=fade((bottom+2-y)/7)*fade((y-1644)/19)
   // Preserve the strap and clasp through the top scallop.
   const clasp=(1-fade((Math.abs(x-(i===3?440:442))-14)/10))*(1-fade((y-1664)/28))
   const light=(d[j]*.3+d[j+1]*.55+d[j+2]*.15)
   const weight=edge*clip*(1-clasp)*(1-fade((light-52)/43))
   const lift=(16+17*fade(light/39))*weight
   d[j]+=lift
   d[j+1]+=lift*.73
   d[j+2]+=lift*.78
  }
 }
 g.putImageData(tile,left,top)
}
// Use the original office 01 card face, including its painted lettering.
// Capture before compositing; the pose build order puts office 01 first.
let cardFace
function placeBadge(g,i){
 const position=[[589,885],[571,872],[572,887]][i-2]
 if(!position)return
 if(i===2){
  const print=g.getImageData(534,889,109,152)
  cardFace=createCanvas(print.width,print.height)
  const ink=cardFace.getContext('2d')
  ink.putImageData(print,0,0)
  softenBadgeInk(ink,[6,57,96,55])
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
 if(i===4){
  // Keep the long clip connected to the slot on the taller card.
  g.fillStyle='#211b30'
  g.fillRect(55,0,8,14)
 }
 g.restore()
}
async function build(i){
 const img=await loadImage(i===4?out+'office03-reference.png':src+poses[i]),c=createCanvas(1280,3120),g=c.getContext('2d'),n=poses[i].replace(/seoyun_|_neutral.png/g,'')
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
  'M392 341 Q441 323 468 296 Q443 326 392 341Z'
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
 hairBacking(g,i)
 fitPose(c,i)
 if(i>=2)sealHair(g,180)
 toneHair(c,i);toneHair(h,i,true)
 shareCardigan(c,h,i)

 shareOffice(c,h,i)
 g.resetTransform()

 // Cover the narrow gap between the temple locks, including the old brow.
 g.save()
 g.fillStyle='#211e31'
 g.fill(new Path2D(i<2?
  'M692 297 C699 318 711 350 723 372 L730 362 Q710 326 693 299Z':
  'M691 289 Q707 325 721 356 L726 351 Q709 320 691 289Z'))
 g.restore()
 // Match the Office 02 placket and collar. Leave the badge and sleeve edges on the original pose.
 // Freeze the shared hair source before changing the first shirt.
 if(i===2){
  const source=createCanvas(c.width,c.height)
  source.getContext('2d').drawImage(c,0,0)
  office.c=source
 }
 if(i===2)await insertDetail(g,'shirt01.png',320,480,560,
  'M154 64 L199 25 L340 30 L420 93 L471 114 L461 194 L427 251 L394 308 L350 372 L302 397 L213 397 L131 339 L117 215 L166 154Z')
 if(i===4){
  const hand=createCanvas(350,350)
  hand.getContext('2d').drawImage(c,-400,-500)
  await insertDetail(g,'shirt03.png',320,480,560,
  'M155 73 L211 27 L332 30 L396 85 L483 124 L500 244 L432 346 L322 390 L274 420 L228 419 L155 378 L125 306 L142 198Z')
  restoreHand(g,hand)
  shareLegs(g)
 }
 require('./linework.cjs')(g,i)
 if(i>=2){
  placeBadge(g,i)
  balanceLace(g,i)
 }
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
