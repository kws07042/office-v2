const sharp=require('sharp')
const {createCanvas,Path2D}=require('@napi-rs/canvas')
const clamp=t=>Math.max(0,Math.min(1,t))
function ramp(a,b,x){const t=clamp((x-a)/(b-a));return t*t*(3-2*t)}
function row(points,y){
 let i=1
 while(i<points.length-1&&y>points[i][0])i++
 const a=points[i-1],b=points[i],t=clamp((y-a[0])/(b[0]-a[0]))
 return a.map((v,j)=>v+t*(b[j]-v))
}
// Local shirt origin (720,520). Each section tracks the left seam, lanyard and right seam.
const material=[
 [60,220,368,452],[100,226,364,456],[144,226,360,463],[180,185,357,487],[210,159,350,536],
 [250,149,343,520],[280,137,335,528],[310,114,324,530],[347,98,313,537],[385,91,302,539],
 [425,96,295,536],[460,107,289,524],[490,123,285,509],[515,143,283,494],[535,139,282,485],[553,137,282,485],[570,158,282,497],[592,159,282,477]]
// The first coordinate is the target height, the last the matching material height.
const fit=[
 [[60,220,368,452,60],[100,226,364,456,100],[144,226,360,463,144],[180,185,357,487,180],[210,159,350,536,210],[250,149,343,520,250],[280,137,335,528,280],[310,112,324,530,310],[347,96,313,537,347],[385,89,302,539,385],[425,94,295,536,425],[460,108,289,522,460],[490,124,285,504,490],[515,139,283,486,515],[535,138,282,478,535],[553,139,282,486,553],[570,158,282,498,570],[592,159,282,477,592]],
 [[52,226,361,464,56],[82,226,354,460,96],[121,226,353,460,144],[163,213,355,463,173],[191,200,354,486,194],[220,180,352,515,211],[260,177,352,533,238],[300,165,350,538,272],[343,147,347,538,321],[380,132,342,539,362],[409,129,337,540,393],[435,133,334,537,419],[465,142,331,528,449],[490,155,329,516,473],[518,166,328,495,501],[542,180,327,476,526],[558,195,327,466,549],[577,223,327,460,570],[596,245,327,433,588]],
 [[52,218,366,457,60],[80,223,362,456,90],[121,226,358,454,144],[168,190,351,466,179],[205,159,345,502,210],[245,147,337,501,246],[280,130,328,485,281],[311,115,320,498,312],[350,106,311,508,353],[384,105,304,510,394],[420,113,300,502,427],[450,128,297,486,454],[478,154,295,467,479],[503,184,295,433,505],[525,201,295,416,526],[540,204,295,406,549],[555,218,295,400,570],[605,229,295,386,588]]
]
const cut=[
 'M204 79 L243 78 L259 145 L337 79 L427 72 L475 70 L495 146 L534 180 L549 273 L542 345 L538 435 L481 536 L498 576 L456 584 L349 572 L339 567 H230 L218 563 L152 564 L136 547 L139 517 L95 434 L89 375 L103 321 L158 253 L149 197 L199 159 Z',
 'M208 62 L246 62 L246 128 L271 126 Q311 76 327 74 L428 60 L473 67 L475 137 L493 162 L530 208 L552 304 L538 354 L540 441 L526 476 L455 571 L432 587 L384 593 L373 572 H256 L248 583 L190 562 L161 520 L126 422 L130 376 L151 314 L155 235 L200 158 Z',
 'M204 65 L240 65 L242 129 L275 127 L336 74 L471 59 L487 135 L524 161 L530 235 L499 324 L514 376 L502 426 L452 493 L423 506 L393 557 L384 596 L352 598 L343 552 H228 L209 540 L195 523 L146 471 L103 417 L102 347 L137 252 L146 183 L193 148 Z'
]
// Repair the open placket once in material space before the three pose fits.
async function shirtMaterial(){
 const source=await require('@napi-rs/canvas').loadImage('shirt-material.png')
 const c=createCanvas(source.width,source.height),g=c.getContext('2d')
 g.drawImage(source,0,0)
 g.scale(source.width/1343,source.height/1171)
 const fold=new Path2D('M452 261 L474 297 Q471 353 483 391 L507 446 Q491 422 475 435 L436 287 Z')
 const under=g.createLinearGradient(442,325,457,409)
 under.addColorStop(0,'#7f869f');under.addColorStop(.54,'#9ea4bb');under.addColorStop(1,'#d1d3e4')
 g.fillStyle=under
 g.fill(new Path2D('M458 324 L475 420 L437 382 L441 358 L450 328Z'))
 const satin=g.createLinearGradient(442,337,480,327)
 for(const [t,color] of [[0,'#939bb5'],[.37,'#e3e6f4'],[.64,'#fafaff'],[1,'#c9cce0']])satin.addColorStop(t,color)
 g.fillStyle=satin;g.fill(fold)
 g.strokeStyle='#393350';g.lineWidth=1.5
 g.stroke(new Path2D('M452 261 L436 287 L475 436'))
 g.stroke(new Path2D('M452 261 L474 297 Q471 353 483 391'))
 g.strokeStyle='#ffffffbf';g.lineWidth=1
 g.stroke(new Path2D('M439 289 L477 432'))
 return sharp(c.toBuffer('image/png')).ensureAlpha().raw().toBuffer({resolveWithObject:true})
}
let donor
async function uniform(buf,i){
 if(i<2)return
 const id=i-2
 if(!donor)donor=await shirtMaterial()
 const {width,height}=donor.info,src=donor.data
 const mask=createCanvas(860,750).getContext('2d')
 mask.fillStyle='white';mask.fill(new Path2D(cut[id]))
 const feather=await sharp(mask.getImageData(0,0,860,750).data,{raw:{width:860,height:750,channels:4}}).extractChannel(3).blur(3.6).raw().toBuffer()
 for(let y=48;y<630;y++){
  const [,l,m,r,v]=row(fit[id],y),[,left,mid,right]=row(material,v)
  const yy=(v+.5)*height/750-.5,b=Math.floor(yy),t=yy-b
  for(let x=50;x<798;x++){
   const j=((y+520)*2080+720+x)*4
   if(!buf[j+3])continue
   let mix=feather[y*860+x]/255
   // Ease the seams in from the outside. Keep the existing ink at the armholes.
   if(y>292)mix*=1-ramp(292,340,y)*(1-ramp(0,13,Math.min(x-l,r-x)))
   const side=x<m?mid+(x-m)*(mid-left)/(m-l):mid+(x-m)*(right-mid)/(r-m)
   let offset=0
   if(id===1){
    offset=-12+57*ramp(75,560,y)
    offset+=ramp(325,210,x)*(10*ramp(90,185,y)+22*ramp(154,246,y))*(1-ramp(268,370,y))
    offset-=ramp(340,450,x)*(5+13*ramp(150,300,y))*(1-ramp(304,410,y))
   }else if(id===2)offset=-6+19*ramp(240,543,y)-9*ramp(351,454,x)*ramp(100,219,y)*(1-ramp(285,405,y))
   if(id){
    const leftLock=(1-ramp(238,300,x))*(1-ramp(128,215,y))
    const rightLock=ramp(407,447,x)*(1-ramp(132,220,y))
    offset+=leftLock*((id===1?2:-1)-offset)
    offset+=rightLock*((id===1?3:0)-offset)
    mix*=ramp(106,145,y)+(1-ramp(106,145,y))*ramp(230,279,x)*(1-ramp(363,419,x))
   }
   const center=x-offset
   const shape=Math.max(ramp(Math.min(l+114,m-65),l+2,x),ramp(Math.max(r-106,m+67),r-3,x))
   const u=center+(side-center)*shape*ramp(251,365,y)
   // The fabric ends at the waistband behind the badge.
   if(y>488){
    const stop=id===2?548:id===1?571:565
    mix*=ramp(stop+1,stop-11,y)
   }
   if(y<320){
    if(x>475)mix*=ramp(553,530,x)
    const top=id===1?123:id===2?128:152
    mix*=1-(1-ramp(top-7,top+22,y))*Math.max(1-ramp(194,212,x),ramp(459,488,x))
    if(id===1)mix*=1-(1-ramp(118,157,y))*ramp(450,471,x)
   }
   const xx=(u+.5)*width/860-.5,a=Math.floor(xx),f=xx-a
   const k=(b*width+a)*4,o=k+4*width
   const get=z=>(src[k+z]*(1-f)+src[k+4+z]*f)*(1-t)+(src[o+z]*(1-f)+src[o+4+z]*f)*t
   mix*=ramp(175,254,get(3))*ramp(54,98,y)
   if(y<280)mix*=ramp(88,128,y)
   if(id===0&&x<253)mix*=ramp(128,166,y)
   // Cool the warm cast on the original white sleeves and at the seam allowance.
   const [R,G,B]=[buf[j],buf[j+1],buf[j+2]]
   let cool=0
   if((y>165||x<195||x>497)&&y<(id===2?594:510)){
    cool=ramp(172,228,G)*ramp(43,6,Math.abs(R-B))*ramp(45,8,Math.abs(R-G))
   }
   const midtone=.24*R+.51*G+.25*B
   for(let z=0;z<3;z++){
    const c=buf[j+z]+cool*(Math.min(255,midtone+[-3,-2,6][z])-buf[j+z])
    buf[j+z]=Math.round(c+mix*(get(z)-c))
   }
  }
 }
}
module.exports={uniform}

// Match the painted line weight at the two collar/lock intersections.
function finishJoin(buf,i){
 if(i<3)return
 const g=createCanvas(860,340).getContext('2d')
 function fill(path,paint){g.fillStyle=paint;g.fill(new Path2D(path))}
 const edge='#462638',seam='#35304e'
 if(i===3){
  const fold=g.createLinearGradient(426,112,429,150)
  fold.addColorStop(0,'#91859a');fold.addColorStop(.67,'#f6f6fd');fold.addColorStop(1,'#f8f7ff00')
  fill('M408 136 C410 119 419 122 430 111 Q432 119 444 132 L445 158 L405 157Z',fold)
  fill('M406 144 C410 110 423 126 430 109 C423 124 411 114 406 144Z',seam)
  fill('M429 109 Q435 127 444 132 Q436 125 429 109Z','#463249')
  fill('M448 98 Q440 138 447 176 Q442 146 448 98Z',edge)
  fill('M462 88 Q458 118 466 146 Q457 122 462 88Z',edge)
  fill('M214 93 Q219 131 213 157 Q222 131 214 93Z',edge)
  fill('M232 99 Q237 131 236 153 Q239 128 232 99Z',edge)
 }else{
  fill('M411 142 Q414 122 440 104 Q417 126 411 142Z',seam)
  fill('M453 89 Q442 130 445 155 Q441 131 453 89Z',edge)
  fill('M217 100 Q222 128 212 150 Q224 129 217 100Z',edge)
 }
 const d=g.getImageData(0,0,860,340).data
 for(let y=83;y<179;y++)for(let x=196;x<471;x++){
  const k=(y*860+x)*4,j=((520+y)*2080+x+720)*4
  for(let c=0;c<3;c++)buf[j+c]=Math.round(buf[j+c]+(d[k+c]-buf[j+c])*d[k+3]/255)
 }
}
module.exports.finishJoin=finishJoin
