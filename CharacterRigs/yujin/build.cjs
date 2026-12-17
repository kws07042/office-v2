const fs=require('fs'),{createCanvas,loadImage,Path2D}=require('@napi-rs/canvas'),sharp=require('sharp')
process.chdir(__dirname)
const Y=fs.existsSync('poses/yujin_office_pose03_neutral.png')
const poses=fs.readdirSync('poses').filter(n=>n.endsWith('.png')).sort()
const files={}
fs.mkdirSync('parts',{recursive:true})
async function save(c,k,part,web=false){
 const png=c.toBuffer('image/png')
 fs.writeFileSync('parts/'+part+'.png',png)
 const data=web?await sharp(png).webp({quality:98,alphaQuality:100,smartSubsample:true}).toBuffer():png
 files[k]='data:image/'+(web?'webp':'png')+';base64,'+data.toString('base64')
}
// Coordinates relative to (800,200) on each source portrait.
const bangs=Y?
'M139 -37 L303 -37 Q320 61 246 138 Q263 117 275 95 Q254 125 215 137 Q232 127 247 104 Q227 130 202 135 Q216 119 226 83 Q214 120 189 137 Q201 116 209 80 Q196 116 166 133 Q186 104 192 83 Q159 131 143 139 L124 57Z':
'M131 6 L332 6 Q371 76 374 196 Q340 178 307 105 L344 185 Q328 186 299 146 Q305 163 328 185 Q303 179 262 76 Q261 142 294 201 Q276 193 255 150 Q261 190 280 202 Q261 200 244 167 Q255 195 267 200 Q235 203 213 182 Q226 199 247 207 Q210 205 198 154 Q203 197 232 215 Q179 199 187 101 Q158 173 169 227 Q149 193 141 202 Q131 181 126 162Z'
function fringe(source){
 const c=createCanvas(480,440),g=c.getContext('2d')
 g.save();g.translate(0,100);g.clip(new Path2D(bangs));g.drawImage(source,-800,-200);g.restore()
 const tile=g.getImageData(0,0,480,440),d=tile.data,orig=d.slice()
 for(let y=10;y<235;y++)for(let x=120;x<375;x++){
  const j=4*((y+100)*480+x)
  if(!d[j+3])continue
  // The eyebrow on the original crosses a few locks. Sample pigment along the strand.
  const center=Y?85+.004*(x-211)**2:x>272?142+.0045*(x-317)**2:161+.008*(x-193)**2
  const slope=Y?-.38:x>265?.54:.15
  if(Math.abs(y-center)<8){
   const a=Math.round(center-8),b=Math.round(center+8)
   const k=4*((100+a)*480+Math.round(x+(a-y)*slope)),l=4*((100+b)*480+Math.round(x+(b-y)*slope))
   if(orig[k+3]&&orig[l+3]&&orig[j+1]<Math.min(orig[k+1],orig[l+1])-10)
     for(let z=0;z<3;z++)d[j+z]=orig[k+z]+(orig[l+z]-orig[k+z])*(y-a)/(b-a)
  }
 }
 for(let y=0;y<440;y++)for(let x=0;x<480;x++){
  const j=4*(y*480+x)
  const weight=Math.min(1,Math.max(0,(y-(Y?65:106))/(Y?59:68)))
  d[j+3]*=weight
 }
 g.putImageData(tile,0,0)
 g.save();g.translate(0,100);g.clip(new Path2D(bangs))
 const w=g.createLinearGradient(0,Y?49:101,0,Y?127:199)
 w.addColorStop(0,Y?'#c6b6b600':'#f4bca500')
 w.addColorStop(.42,Y?'#cfbfc070':'#f0ba9bfa')
 w.addColorStop(.78,Y?'#bca9adab':'#e6a28c')
 w.addColorStop(1,Y?'#b79fa6':'#e6a28c')
 g.fillStyle=w;g.fillRect(110,0,280,260)
 g.strokeStyle=Y?'#4a2c42':'#853a3d';g.lineWidth=2.55;g.lineJoin='round';g.lineCap='round';g.stroke(new Path2D(Y?
 'M301 8 Q298 88 246 138 Q263 117 275 95 Q254 125 215 137 Q232 127 247 104 Q227 130 202 135 Q216 119 226 83 Q214 120 189 137 Q201 116 209 80 Q196 116 166 133 Q186 104 192 83 Q159 131 143 139':
 'M320 98 Q365 151 374 196 Q340 178 307 105 L344 185 Q328 186 299 146 Q305 163 328 185 Q303 179 262 76 Q261 142 294 201 Q276 193 255 150 Q261 190 280 202 Q261 200 244 167 Q255 195 267 200 Q235 203 213 182 Q226 199 247 207 Q210 205 198 154 Q203 197 232 215 Q179 199 187 101 Q158 173 169 227'))
 const accents=Y?[
 'M142 135 Q140 78 161 32 Q142 82 144 133Z',
 'M168 116 Q181 102 202 52 Q186 105 168 116Z',
 'M189 131 Q206 83 218 35 Q214 79 189 131Z',
 'M202 135 Q224 92 234 23 Q228 86 202 135Z',
 'M217 137 Q257 99 273 49 Q260 102 217 137Z',
 'M245 138 Q275 96 288 38 Q278 103 245 138Z'
 ]:[
 'M169 227 Q150 164 190 66 Q153 159 169 227Z',
 'M190 76 Q184 187 221 205 Q181 186 190 76Z',
 'M233 193 Q213 176 210 109 Q214 170 233 193Z',
 'M255 155 Q267 193 294 201 Q269 193 255 155Z',
 'M289 101 Q322 176 345 185 Q324 168 289 101Z'
 ]
 g.fillStyle=Y?'#553244b3':'#88363ab8'
 for(let d of accents)g.fill(new Path2D(d))
 g.restore()
 return c
}
function clearFace(g,dx,dy,i){
 const mask=createCanvas(480,440),m=mask.getContext('2d')
 const areas=Y?[
 'M138 150 L151 65 L195 42 L292 34 Q286 66 303 65 L352 70 L372 94 L383 140 L379 167 Q366 226 322 226 L274 218 L263 181 L244 182 L236 226 Q187 239 153 219 L145 196Z',
 'M134 115 L172 116 L181 204 L139 181Z M372 141 L387 141 L395 153 L378 169 L365 165Z',
 'M225 155 L278 147 L277 183 L222 186Z',
 'M215 228 Q247 223 303 226 L295 250 Q251 260 213 248Z'
 ]:[
 'M139 190 L157 96 L220 83 L255 61 L325 56 L364 109 L374 182 L377 223 L367 261 L290 258 L276 234 L249 240 L225 277 L170 276 L142 254 L163 222Z',
 'M142 224 L187 218 L221 262 L208 281 L174 285 L154 265Z M357 193 L378 194 L378 232 L347 224Z',
 'M236 311 L319 300 L316 325 L281 344 L237 337Z'
 ]
 m.fillStyle='white'
 for(let path of areas)m.fill(new Path2D(path))
 const a=m.getImageData(0,0,480,440).data
 const tile=g.getImageData(800+dx,200+dy,480,440),d=tile.data,src=d.slice()
 for(let y=0;y<435;y++)for(let x=0;x<456;x++){
  const j=4*(y*480+x);let alpha=a[j+3]/255
  // Smooth the transition on bare skin, keeping the lash and frame masks solid.
  const onSkin=d[j]>245&&d[j+1]>166&&d[j+2]>156
  if(onSkin&&x>146&&x<374&&y>70&&y<348&&Math.abs(x-256)>12){
   const r=7
   let sum=0
   for(let v=-r;v<=r;v+=2)for(let u=-r;u<=r;u+=2)sum+=a[j+4*(u+480*v)+3]
   alpha= Math.max(alpha*.15,sum/(64*255))
  }
  if(!alpha)continue
  let left=x<251,cx=left?178:339,cy=Y?(left?190:180):(left?277:250)
  const cheek=Math.exp(-((x-cx)**2/2400+(y-cy)**2/1250))
  const shade=Math.max(0,Math.min(1,(Y?110-y:193-y)/85))
  let rgb=Y?[255-5*shade,222-32*cheek-14*shade,215-22*cheek-14*shade]:[255-3*shade,225-39*cheek-11*shade,219-28*cheek-9*shade]
  if(Y&&y>195){
   const fade=Math.min(1,(y-195)/36)
   rgb[1]+=fade*(220-rgb[1]);rgb[2]+=fade*(213-rgb[2])
  }else if(!Y&&y>304)rgb=[255,222,216]
  for(let z=0;z<3;z++)d[j+z]+=alpha*(rgb[z]-d[j+z])
 }
 // Reconnect the temple strands across the hinges using their unoccluded ends.
 function strand(x0,x1,y0,y1,slope){
  for(let y=y0;y<=y1;y++)for(let x=x0;x<x1;x++){
   const j=(y*480+x)*4,t=(y-y0)/(y1-y0)
   const a=4*(y0*480+Math.round(x+slope*(y0-y))),b=4*(y1*480+Math.round(x+slope*(y1-y)))
   for(let k=0;k<3;k++)d[j+k]=src[a+k]*(1-t)+src[b+k]*t
  }
 }
 if(Y){
  if(i!==1&&i!==3)strand(114,137,141,179,.21)
  strand(380,394,133,162,-.25)
 }else{
  strand(374,393,193,232,.02)
 }
 g.putImageData(tile,800+dx,200+dy)
 g.save();g.translate(800+dx,200+dy)
 function fill(path,col){g.fillStyle=col;g.fill(new Path2D(path))}
 if(Y){
  // Hair behind the two hinges stays opaque with the frame removed.
  const side=g.createLinearGradient(0,97,0,199)
  ;['#78677700','#6a5866','#8c7580','#69576700'].forEach((v,k)=>side.addColorStop(k/3,v))
  fill('M127 100 Q138 116 138 144 Q140 177 152 199 Q137 179 131 156Z',side)
  const lock=g.createLinearGradient(0,78,0,195)
  lock.addColorStop(0,'#b59d9e00');lock.addColorStop(.32,'#c8b6b6');lock.addColorStop(.82,'#b49c9f');lock.addColorStop(1,'#84677500')
  fill('M129 80 Q135 102 146 106 Q145 140 136 157 L146 195 Q134 169 129 80Z',lock)
  fill('M145 85 Q138 121 136 156 Q136 109 145 85Z','#614354')
  fill('M133 105 Q132 178 152 203 Q129 173 133 105Z','#45263c')
  fill('M373 112 Q388 135 403 142 Q386 150 372 176 Q384 152 373 112Z',side)
  fill('M373 178 Q381 149 373 112 Q385 147 373 178Z','#432637')
  fill('M371 187 Q385 137 408 142 Q388 149 371 187Z','#654654')
  fill('M371 187 Q389 150 406 143 Q389 148 371 187Z','#462438')
  fill('M375 171 Q395 132 409 145 Q396 140 375 171Z','#4a3440')
 }else{
  fill('M374 150 Q382 224 374 294 Q385 235 374 150Z','#69353b')
  fill('M128 175 Q144 188 168 229 L156 245 Q154 246 144 260 Q134 228 128 175Z','#a5685e')
  fill('M135 158 Q145 214 167 228 L152 198 Q146 189 135 158Z','#ecb39b')
  fill('M133 168 Q142 210 167 228 Q144 219 133 168Z','#632837')
  fill('M129 188 Q139 232 163 245 Q143 240 129 188Z','#652c39')
 }
 g.restore()
}
// Coordinates below use the same x origin as the rig (660 on the full canvas).
// Keep each outfit's unobstructed bob and jaw intact behind the moving fingers.
function headPlate(source,i){
 const c=createCanvas(600,600),g=c.getContext('2d')
 g.translate(-100,0)
 const jaw=[
  'M316 526 Q338 525 357 516 L357 495 Q395 517 404 512 L461 479 L461 522 L478 526',
  null,
  'M314 537 L355 519 L355 497 Q394 519 405 516 L459 486 L459 526 L482 530',
  null,
  'M316 540 L355 518 L355 497 Q394 519 405 516 L459 486 L459 521 L490 531'
 ][i]
 const edge=i===0?'L500 540 L700 540 L700 0 H100 V545 L305 545': 'L516 550 L700 550 L700 0 H100 V553 L302 553'
 g.save();g.clip(new Path2D(jaw+' '+edge+' Z'))
 g.drawImage(source,-660,0)
 g.restore()
 // The narrow chin shadow travels with the jaw rather than the collar.
 g.globalCompositeOperation='destination-over'
 g.fillStyle='#531f3357'
 g.fill(new Path2D(i===0?'M355 469 H457 L457 478 Q430 503 400 528 Q393 532 355 495Z':
  'M354 470 H458 L458 484 Q425 512 399 530 Q393 533 354 499Z'))
 return c
}
// The web of the thumb is occluded by the curled fingers. Keep just the
// narrow opening between them so the moving bob can show through.
function gripWeb(g,i){
 const office=i===3
 const path=s=>new Path2D(s)
 const wash=(d,paint)=>{g.fillStyle=paint;g.fill(path(d))}
 const ink=(d,paint,w)=>{g.lineCap='round';g.lineWidth=w;g.strokeStyle=paint;g.stroke(path(d))}
 function tint(x,y,u,v,stops){
  const f=g.createLinearGradient(x,y,u,v)
  for(const [t,rgb] of stops)f.addColorStop(t,rgb)
  return f
 }
 const joint=office?'M229 376 C222 385 213 395 212 404 Q211 414 219 413 C226 411 229 389 243 377Z':
  'M231 376 C224 385 214 390 215 398 Q218 406 217 412 Q224 415 231 396 Q235 381 244 376Z'
 const outside=office?'M270 362 Q275 363 270 373 C261 383 257 402 248 416 Q236 441 221 464 L217 468':
  'M271 365 Q275 365 272 371 C262 386 259 407 246 425 L232 455'
 g.save()
 // Keep the source nail, finger contours and palm highlights outside the grip.
 const folded=office?'M195 394 Q209 377 216 374 L237 376 Q227 388 225 403 L223 424 Q210 425 195 410Z':
  'M196 392 L216 374 L237 375 Q222 393 224 408 L218 425 Q212 420 207 411 Q211 404 196 392Z'
 wash(folded,tint(201,393,227,407,office?
  [[0,'#823f4b00'],[.24,'#934e59'],[.62,'#ac7073'],[1,'#773947']]:
  [[0,'#d99b9f00'],[.32,'#cb858c'],[.7,'#eeb0b2'],[1,'#ac6770']]))
 const thumb=outside+(office?' Q222 454 204 445 L184 415 Q207 418 214 409 C223 400 229 382 242 377 Q251 376 262 366Z':
  ' L215 439 L195 415 Q218 426 221 406 Q226 386 243 376 Q257 375 264 365Z')
 if(office)wash('M271 370 C260 386 257 402 248 416 Q236 441 221 464 L220 454 L238 408Z',
  tint(227,446,258,384,[[0,'#a76d73'],[.6,'#b87e7f'],[1,'#b67c7e']]))
 wash(thumb,tint(224,433,245,372,office?
  [[0,'#a2636a00'],[.24,'#ae7376'],[.53,'#ba7f80'],[.82,'#c38a88'],[1,'#83454e']]:
  [[0,'#f7c0be00'],[.26,'#efb1b3'],[.62,'#e8a9aa'],[.85,'#f3bcba'],[1,'#c17f86']]))
 const web=g.createRadialGradient(212,422,0,212,422,32)
 web.addColorStop(0,office?'#a96c71':'#e2a4a7')
 web.addColorStop(.56,office?'#ad7073':'#e6a8ab')
 web.addColorStop(1,office?'#ad707300':'#eeb1b300')
 // Limit blending to the inside of the palm, below the folded finger.
 g.save();g.clip(path('M180 394 L240 394 L237 434 L225 450 Q202 435 181 428Z'))
 g.fillStyle=web;g.fillRect(179,394,63,56);g.restore()
 g.save();g.clip(path(joint));g.clearRect(200,370,50,50);g.restore()
 ink(joint,office?'#3e1e32':'#5c263b',1.45)
 ink(outside,office?'#442235':'#57273d',1.65)
 wash(office?'M190 411 Q206 419 214 410 Q207 422 190 411Z':
  'M194 415 Q211 420 218 410 Q212 423 194 415Z','#7b3046bf')
 ink(office?'M263 365 Q255 375 241 377':'M265 365 Q257 375 242 376','#552036dc',1.48)
 g.restore()
}
// Trace the hand, including the opening between index finger and thumb.
function sleeve(src,i){
 const c=createCanvas(440,300),g=c.getContext('2d')
 g.translate(120,-290)
 const grip=i===1?
  'M153 380 Q170 371 189 351 C201 355 213 346 222 349 Q230 346 276 346 Q275 357 262 360 L266 364 L274 366 Q265 382 257 405 Q245 430 232 456 Q217 474 199 485 L184 491 M208 399 L230 376 L243 377 Q239 396 229 410 L217 430 L210 425 L213 415Z':
  'M155 380 L180 357 Q183 351 193 353 L213 346 Q230 346 280 349 Q276 362 261 366 L272 371 Q260 380 251 404 Q233 440 221 464 Q216 475 182 488 M207 423 Q211 398 224 389 L240 377 L250 376 Q236 404 219 425Z'
 const [top,hole]=grip.split(' M')
 const outline='M-120 590 V290 H190 L'+(i===1?'186 337 L161 350 ':'192 338 L163 351 ')+top.slice(1)+' L184 498 L204 518 L193 552 L159 578 L150 590 Z M'+hole
 g.save();g.clip(new Path2D(outline),'evenodd')
 g.drawImage(src,-660,0)
 g.strokeStyle=i===1?'#451d37bf':'#402136de';g.lineWidth=1.9
 g.stroke(new Path2D(i===1?'M232 456 Q217 474 199 485 L184 491':'M221 464 Q216 475 182 488'))
 g.restore()
 // Remove the old silhouette up to the palm crease before forming the new pad.
 if(i===3){
  g.save();g.clip(new Path2D('M269 369 L283 370 L283 471 L217 468 Q245 420 269 369Z'))
  g.clearRect(217,368,68,104);g.restore()
 }
 gripWeb(g,i)
 return c
}
function bodyPlate(src,i){
 const c=createCanvas(2080,3120),g=c.getContext('2d')
 g.translate(660,0)
 const touch=i===1||i===3
 // A sliver of back hair can be exposed by combined tilt and neck drag.
 const under=g.createLinearGradient(0,463,0,552)
 under.addColorStop(0,'#342433');under.addColorStop(1,'#655564')
 g.fillStyle=under
 g.fill(new Path2D('M315 433 H498 Q495 496 473 543 L348 547 Q316 518 315 433Z'))
 // Follow the open collar, extending the neck upwards under the jaw.
 const edge=[
  'M290 548 L334 519 L357 521 L461 525 L502 550',
  'M290 552 L337 525 L357 521 L462 527 L499 548',
  'M292 557 L333 538 L356 531 L459 529 L480 535 L508 551',
  'M294 552 L335 538 L356 530 L458 529 L482 539 L515 551',
  'M298 551 L332 539 L356 521 L459 523 L486 537 L513 553'
 ][i]
 g.save()
 g.clip(new Path2D(edge+' L670 555 H1420 V3120 H-660 V555 L160 555 L190 550 Z'))
 g.drawImage(src,-660,0);g.restore()
 g.save()
 g.clip(new Path2D('M351 439 H463 L'+(i<2?462:459)+' 534 L356 536Z'))
 g.drawImage(src,990,533,150,1,330,436,150,98)
 g.restore()
 if(!touch){g.resetTransform();return {c}}
 const hand=sleeve(src,i),dx=i===1?-5:0,dy=i===1?24:25
 // Move the cuff with the hand. Ease the offset out before the elbow.
 const tile=g.getImageData(480,540,465,280),d=tile.data,orig=d.slice()
 const ease=t=>t<=0?0:t>=1?1:t*t*(3-2*t)
 for(let y=0;y<280;y++)for(let x=0;x<465;x++){
  const w=(1-ease((y-41)/208))*(1-ease((x-362)/96))
  if(!w)continue
  const xx=x-dx*w,yy=y-dy*w,j=4*(465*y+x)
  if(yy<0){d[j+3]=0;continue}
  const k=4*(465*Math.floor(yy)+Math.floor(xx)),u=xx%1,v=yy%1
  for(let z=0;z<4;z++)d[j+z]=(1-v)*((1-u)*orig[k+z]+u*orig[k+4+z])+v*((1-u)*orig[k+1860+z]+u*orig[k+1864+z])
 }
 g.resetTransform()
 g.putImageData(tile,480,540)
 const front=createCanvas(440,300),f=front.getContext('2d')
 f.drawImage(hand,dx,dy-10)
 return {c,front}
}
// Restore the open placket with the cloth coming from the two sides of the V.
// All paths use the same coordinates as the head and the sleeve.
function fastenShirt(g){
 const base=g.getImageData(1010,640,130,285)
 const cloth=(d,paint)=>{g.fillStyle=paint;g.fill(new Path2D(d))}
 function shade(x,y,u,v,...stops){
  const gradient=g.createLinearGradient(x,y,u,v)
  stops.forEach((s,k)=>gradient.addColorStop(k/(stops.length-1),s))
  return gradient
 }
 g.save();g.translate(660,0)
 // The strap passes in front of both edges.
 const panel='M398 653 Q404 685 410 723 Q432 699 469 693 Q454 747 439 809 L402 840 L365 766 Q386 726 398 653Z'
 g.save();g.clip(new Path2D(panel))
 cloth(panel,shade(433,704,441,784,'#e6c8c2','#fff2e9','#f9e1dc','#e1c0bc','#f9e2d8'))
 cloth('M408 725 Q434 707 469 701 L449 720 Q425 715 408 725Z','#fff9f2')
 cloth('M407 730 Q446 711 467 717 L449 744 Q429 733 407 730Z',shade(414,733,453,720,'#a77a79','#ebccc5','#ac8988'))
 cloth('M408 744 Q432 742 455 752 L442 755Z','#fffcf3')
 cloth('M413 798 L450 754 L443 775Z','#b1898780')
 cloth('M410 723 Q432 699 469 693 Q432 702 410 726Z','#844850')
 cloth('M469 693 Q454 747 439 809 L437 809 Q453 747 468 693Z','#382636')
 cloth('M398 653 Q405 690 410 723 Q419 754 411 827 L354 810 V656Z',shade(388,702,409,778,'#c1a39e','#f6dad4','#fff5ef','#fff8ef','#ffefe8'))
 cloth('M399 661 Q403 687 410 722 Q417 743 413 793 Q416 750 408 724Z','#9b6160')
 cloth('M367 719 Q390 735 396 755 L375 743Z','#e6c9c4')
 cloth('M389 748 Q399 757 400 765 Q395 759 389 748Z','#fffefa')
 cloth('M373 774 Q399 776 412 791 Q396 784 373 774Z','#cfaba65c')
 g.restore()
 const region=g.getImageData(1010,640,130,285),px=region.data
 const smooth=t=>t<0?0:t>1?1:t*t*(3-2*t)
 for(let j=0;j<px.length;j+=4){
  const x=350+(j/4)%130,y=640+Math.floor(j/520)
  const feather=smooth((x-391+(y-706)*.29)/13)*smooth((823-y)/23)*smooth((y-660)/30)
  // Carry the placket through the original crease and soften its cast shadow.
  const crease=smooth((y-843)/26)*smooth((916-y)/22)*smooth((8-Math.abs(x-405))/4)
  const shadow=smooth((18-Math.hypot(x-390,(y-875)*.79))/7)
  for(let k=0;k<3;k++){
   const a=base.data[j+k],b=px[j+k]
   let v=a+(b-a)*feather
   if(crease)v+=(base.data[j-44+k]-v)*crease*.8
   v+=([255,239,231][k]-v)*shadow*.75
   px[j+k]=v
  }
 }
 g.save();g.resetTransform();g.putImageData(region,1010,640);g.restore()
 cloth('M412 779 Q411 807 405 860 L406 868 Q414 816 412 779Z','#8859584d')
 // Pearl buttons share one light direction and a soft cast shadow.
 function button(x,y,scale){
  g.save();g.translate(x,y);g.rotate(.13);g.scale(scale,scale)
  function oval(a,b,w,h,colour){
   g.fillStyle=colour;g.beginPath();g.ellipse(a,b,w,h,0,0,Math.PI*2);g.fill()
  }
  oval(-1,3,8.8,10,'#9e646641')
  oval(0,0,8,8.8,'#87595acd')
  oval(.3,-.9,7.6,7.8,shade(0,-8,2,8,'#fffaf3','#f1d5cc','#d9afaa','#ffede1'))
  oval(-1.5,0,.85,1.3,'#997373');oval(1.6,0,.85,1.3,'#997373')
  oval(-2.3,-4.7,2.6,1,'#ffffffdc');g.restore()
 }
 button(398,754,.96);button(390,872,1.04)
 g.restore()
}
function officeShirt(canvas,i,first,second){
 const g=canvas.getContext('2d')
 if(i!==2){
  // Use the first portrait for the collar, fabric, lanyard and button line.
  // The second portrait supplies only the small area hidden by the resting hand.
  const box=[888,540,350,490],tile=g.getImageData(...box),dst=tile.data
  const a=first.getContext('2d').getImageData(...box).data
  const b=second.getContext('2d').getImageData(...box).data
  const fade=(lo,hi,v)=>{const t=Math.min(1,Math.max(0,(v-lo)/(hi-lo)));return t*t*(3-2*t)}
  for(let k=0;k<dst.length;k+=4){
   const x=228+k/4%350,y=540+Math.floor(k/1400)
   const side=fade(574,668,y)
   const left=fade(325-68*side,338-57*side,x)
   const right=1-fade(478+56*side,493+70*side,x)
   const mask=left*right*fade(542,568,y)*(1-fade(981,1024,y))
   const hidden=(1-fade(376,394,x))*fade(608,638,y)*(1-fade(752,797,y))
   for(let c=0;c<3;c++)dst[k+c]+=mask*(a[k+c]+hidden*(b[k+c]-a[k+c])-dst[k+c])
  }
  g.putImageData(tile,box[0],box[1])
 }
 fastenShirt(g)
}
async function run(){
 const ref=await loadImage('poses/'+poses[4])
 const f=fringe(ref)
 await save(f,'fringe','fringe')
 const atlas=createCanvas(480,400),a=atlas.getContext('2d')
 // Isolate iris pigment only. No rims, temples, bangs or sclera are used.
 a.clip(new Path2D(Y?'M168 144 Q186 135 209 145 L213 169 L181 176 L167 171Z M305 137 Q324 126 348 134 L350 160 L342 166 L301 163Z':'M182 231 Q199 219 224 237 L227 262 L215 269 L198 274 L180 265Z M314 206 Q335 191 358 206 L357 240 L342 248 L316 247Z'))
 a.drawImage(ref,-800,-200)
 await save(atlas,'atlas','source_face')
 const bodies=[]
 for(let i=0;i<5;i++){
  const src=await loadImage('poses/'+poses[i])
  const c=createCanvas(2080,3120),g=c.getContext('2d')
  g.drawImage(src,0,0)
  const [x,y]=(Y?[[-2,4],[-1,4],[0,0],[0,0],[0,0]]:[[-2,16],[-2,15],[0,2],[0,1],[0,0]])[i]
  clearFace(g,x,y,i)
  if(i%2===0)await save(headPlate(c,i),'head'+i,'head_'+i)
  const body=bodyPlate(src,i)
  if(body.front)await save(body.front,'hand'+i,'fingers_'+i)
  bodies.push(body.c)
 }
 for(const i of [4,3,2])officeShirt(bodies[i],i,bodies[2],bodies[3])
 for(let i=0;i<5;i++){
  await save(bodies[i],'b'+i,poses[i].replace('_neutral.png','_base'),true)
 }
 files.bg='data:image/webp;base64,'+(await sharp('sunset.png').webp({quality:88}).toBuffer()).toString('base64')
 fs.writeFileSync('textures.js','const textures='+JSON.stringify(files)+';')
}
run()
