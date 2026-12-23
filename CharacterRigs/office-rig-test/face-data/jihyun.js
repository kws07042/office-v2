window.outfitFace = (() => {
'use strict';
// All coordinates are in the pose's drawing space. Parameters are continuous.
const eyes={normal:[1,1,0,0],soft:[.7,.7,.17,0],wide:[1.2,1.2,0,0],happy:[0,0,1,0],wink:[0,.94,1,0],shut:[0,0,0,0],down:[.64,.64,0,4]}
const brows={calm:[0,0,0],up:[-9,1,0],sad:[-3,-9,0],stern:[2,9,0],one:[-4,2,-6]}
const lips={smile:[1,0,1],plain:[0,0,.81],laugh:[1,.69,1.08],oh:[0,.67,.43],sad:[-.68,0,.78],small:[.3,.21,.8]}
const moods={
 calm:['normal','calm','smile',0,0,0],
 joy:['happy','up','laugh',.6,-3,1],
 shy:['down','sad','smile',1,4,-4],
 curious:['wide','one','small',0,7,2],
 wow:['wide','up','oh',.1,4,0],
 worry:['soft','sad','sad',.18,-2,-3],
 stern:['normal','stern','plain',0,2,0],
 wink:['wink','one','smile',.55,-4,2]
}
function features([e,b,m,blush=0,tilt=0,look=0]){
 const [left,right,arc,dy]=eyes[e],[rise,slope,asym]=brows[b],[smile,open,width]=lips[m]
 return {left,right,arc,dy,rise,slope,asym,smile,open,width,blush,tilt,look}
}

// Source texels are from the supplied office pose. Coordinates are aligned to the casual pose.
const contour=[
 [[314,388,388],[337,388,388],[344,381,398],[350,377,402],[358,373,404],[364,371,404],[373,370,401],[382,370,398],[391,372,395],[395,374,393],[400,377,388],[404,381,381],[409,383,383]],
 [[470,364,364],[474,360,361],[480,353,368],[488,344,370],[495,339.5,369],[501,336.6,369],[509,334,368],[517,333.6,366],[526,334,362],[534,335,356],[538,336,350],[540,337,344],[544,338,338],[562,330,330]]
]
function pathY(set,x,k){
 for(let j=1;j<set.length;j++){
  let a=set[j-1],b=set[j]
  if(x<=b[0])return a[k]+(b[k]-a[k])*(x-a[0])/(b[0]-a[0])
 }
 return set[set.length-1][k]
}
// Extend the portion of each iris behind the eyelid. The real highlights and
// texture stay on the iris as the lids cross it, instead of stretching with the lid.
const irisCenters=[[374,379,20.7,23.6],[504.7,346.2,20.8,24.3]]
// Work in iris UVs, not screen space. The arc moves with the real grain
// and is occluded by the existing lid mask. Keep bright catchlights intact.
function feather(t){
 t=Math.max(0,Math.min(1,t))
 return t*t*(3-2*t)
}
function prepareIrises(pixels){
 const globe=pixels.slice()
 irisCenters.forEach(([cx,cy,rx,ry],s)=>{
  for(let y=Math.floor(cy)-34;y<=cy+34;y++)for(let x=Math.floor(cx)-32;x<=cx+32;x++){
   let j=((y-240)*300+x-290)*4,dx=(x-cx)/rx,dy=(y-cy)/ry
   let top=pathY(contour[s],x,1),base=pathY(contour[s],x,2)
   let fade=Math.min(1,Math.max(0,top+.6-y,y-base+1))
   const radius=Math.sqrt(dx*dx+dy*dy)
   if(radius>1.17)continue
   if(fade){
    const edge=Math.min(1,Math.max(0,(radius-.83)*7))
    const glow=Math.max(0,Math.min(1,dy+.15))
    const color=[57+176*glow,18+80*glow,43+72*glow]
    for(let z=0;z<3;z++){
     let v=color[z]+([50,11,29][z]-color[z])*edge
     globe[j+z]=pixels[j+z]+(v-pixels[j+z])*fade
    }
    globe[j+3]=255
   }
   if(radius>=1||!globe[j+3])continue
   const light=feather((Math.min(globe[j],globe[j+1],globe[j+2])-162)/47)
   const ring=feather((radius-.78)/.12)*(1-feather((radius-.95)/.05))
   const core=1-feather((Math.hypot(dx,dy-.05)-.15)/.22)
   const shade=(1-light)*(.055*core+.068*ring)
   const band=dy-(.615-.43*dx*dx-.145*dx)
   const arc=(1-feather(Math.abs(band)/.14))*(1-feather((Math.abs(dx)-.37)/.39))
   const reflect=.22*arc*(1-light)*(1-core)
   const tint=[255,176,183]
   for(let z=0;z<3;z++){
    const baseTone=globe[j+z]*(1-shade)
    globe[j+z]=baseTone+(tint[z]-baseTone)*reflect
   }
  }
 })
 return globe
}
// Construct the round and worried mouths in the same tilted frame as the
// face. The corners, lower lip and opening share one axis and one center.
function drawLipCurve(ctx,p,amount,round){
 const w=34*p.width*(1-.17*round-.052*Math.max(0,-p.smile)),h=24*p.open*(1+.09*round)
 const curve=(1-round)*(-6.6+(1-p.smile)*7.65)
 const lift=h*(.35+.15*round)
 const top=-lift,base=h-lift
 const y0=457.9+1.6*p.smile
 ctx.save()
 ctx.translate(458.4,y0);ctx.rotate(-.189)
 ctx.globalAlpha*=amount
 function arc(lower,reverse=false){
  const edge=curve,mid=lower?base:top
  const x=reverse?-w:w
  const span=.28*(1-round),height=mid+(edge-mid)*(.36+.10*round),t=.34+.21*round
  ctx.bezierCurveTo(-x*(1-span),height,-x*t,mid,0,mid)
  ctx.bezierCurveTo(x*t,mid,x*(1-span),height,x,edge)
 }
 function pigment(y1,y2,c1,c2){
  let grad=ctx.createLinearGradient(0,y1,0,y2)
  grad.addColorStop(0,c1);grad.addColorStop(1,c2);return grad
 }
 // Soft reflected pink, narrowed at both corners.
 ctx.save();ctx.globalAlpha*=.65
 ctx.beginPath();ctx.moveTo(-w,curve);arc(false)
 ctx.bezierCurveTo(w*.46,top-5.8,-w*.46,top-5.8,-w,curve)
 ctx.fillStyle=pigment(top-6,top+2,'#ff93851a','#d54d62a0');ctx.fill()
 ctx.beginPath();ctx.moveTo(-w,curve);arc(true)
 ctx.bezierCurveTo(w*.53,base+10-round*2,-w*.53,base+10-round*2,-w,curve)
 ctx.fillStyle=pigment(base-1,base+10,'#e56b7687','#ff999865');ctx.fill()
 ctx.restore()
 if(h>.01){
  ctx.save()
  ctx.beginPath();ctx.moveTo(-w,curve);arc(false);arc(true,true);ctx.closePath()
  ctx.fillStyle=pigment(top,base,'#48122b','#b53d52');ctx.fill();ctx.clip()
  ctx.fillStyle=pigment(top+h*.6,base,'#df6477','#ff9791')
  ctx.beginPath();ctx.ellipse(0,base+.18*h,w*.84,.47*h,0,0,Math.PI*2);ctx.fill()
  ctx.restore()
  ctx.beginPath();ctx.moveTo(-w,curve);arc(true)
  ctx.lineWidth=.8;ctx.strokeStyle='#8b2c42a0';ctx.stroke()
 }
 const line=ctx.createLinearGradient(-w,0,w,0)
 for(const [t,c] of [[0,'#481025'],[.26,'#773040'],[.5,'#a34b53'],[.74,'#773040'],[1,'#481025']])line.addColorStop(t,c)
 ctx.beginPath();ctx.moveTo(-w,curve);arc(false)
 ctx.lineCap='round';ctx.lineWidth=1.36;ctx.strokeStyle=line;ctx.stroke()
 if(p.open>0||p.smile>0){
  ctx.save();ctx.globalAlpha*=.65*Math.min(1,p.open*8+Math.max(0,p.smile))
  ctx.lineWidth=.86;ctx.strokeStyle='#4a2328';ctx.stroke()
  ctx.restore()
 }
 ctx.fillStyle='#fff5ea79'
 for(const [x,r] of [[.12,.10],[.32,.045]]){
  ctx.beginPath();ctx.ellipse(w*x,base+4.1-round+.13*curve,w*r,.56,.02,0,Math.PI*2);ctx.fill()
 }
 ctx.restore()
}
function art(canvas,img){
 const src=canvas(300,240),input=src.getContext('2d')
 input.drawImage(img,0,0)
 const pixels=input.getImageData(0,0,300,240).data
 const globe=prepareIrises(pixels)
 const sheet=canvas(300,270),g=sheet.getContext('2d'),frame=g.createImageData(300,270),out=frame.data
 function put(x,y,u,v,alpha=1,pixelsIn=pixels){
  const pixels=pixelsIn
  const a=Math.floor(u),b=Math.floor(v),k=4*(a-290+(b-240)*300),j=4*(x-290+(y-240)*300),f=u-a,t=v-b
  let m=pixels[k+3]*(1-f)*(1-t),n=pixels[k+7]*f*(1-t),o=pixels[k+1203]*(1-f)*t,r=pixels[k+1207]*f*t,q=m+n+o+r
  if(q>0){
   out[j+3]=q*alpha
   for(let z=0;z<3;z++)out[j+z]=(pixels[k+z]*m+pixels[k+4+z]*n+pixels[k+1200+z]*o+pixels[k+1204+z]*r)/q
  }
 }
 const columns=contour.map((table,i)=>{
  const list=[]
  for(let x=table[0][0];x<=table[table.length-1][0];x++){
   let top=pathY(table,x,1),base=pathY(table,x,2),c=i?510:371
   let bell=Math.max(0,1-((x-c)/37)**2)
   list.push({x,top,base,bell,span:base-top})
  }
  return list
 })
 return function face(ctx,p,i,layer='all'){
  const use=name=>layer==='all'||name===layer
  out.fill(0)
  ctx.save();ctx.translate(i<2?0:i===4?10:9,i<2?0:-9)
  for(let s=0;s<2;s++){
   const cx=s?512:371,cy=s?347:381
   const side=s?'R':'L',param=key=>p[key+side]||0
   const lift=param('lid'),squint=param('lower'),corner=param('corner')
   const [ix,iy,rx,ry]=irisCenters[s]
   const scale=p.iris??1,shine=p.shine??1
   const mx=ix+p.look+param('gazeX'),my=iy+p.dy+(p.lookY||0)+param('gazeY')-.18*(mx-ix)
   if(use('blush')&&p.blush>.01){
    ctx.save();ctx.translate(cx,cy+33);ctx.rotate(-.24);ctx.scale(1,.62)
    ctx.globalAlpha*=p.blush
    let grad=ctx.createRadialGradient(0,0,0,0,0,48)
    grad.addColorStop(0,'#ff4d627a');grad.addColorStop(.65,'#f9536637');grad.addColorStop(1,'#ff627800')
    ctx.fillStyle=grad;ctx.fillRect(-48,-48,96,96);ctx.restore()
   }
   if(use('brows')){
    const dir=s?-1:1
    // Fixed temple locks occlude the brows. The moving fringe is composited last.
    ctx.save();ctx.beginPath()
    if(s){
     ctx.moveTo(448,250);ctx.lineTo(459,250)
     ctx.bezierCurveTo(479,277,520,311,557,330)
     ctx.lineTo(557,350);ctx.lineTo(448,350)
    }else{
     ctx.moveTo(360,272);ctx.quadraticCurveTo(342,309,329,363)
     ctx.lineTo(401,363);ctx.lineTo(401,272)
    }
    ctx.closePath();ctx.clip()
    ctx.translate(cx,cy-47+p.rise+dir*p.asym-param('brow'));ctx.rotate((p.slope+param('arch'))*dir*.019);ctx.translate(-cx,47-cy)
    const x=s?453:311,y=s?283:318
    const height=33
    // Keep the high outer lash out of the independently moving brow.
    if(s){
     ctx.beginPath();ctx.moveTo(449,280);ctx.lineTo(541,280);ctx.lineTo(541,304)
     ctx.lineTo(477,306);ctx.lineTo(458,320);ctx.lineTo(449,320);ctx.clip()
    }
    ctx.drawImage(src,x-290,y-240,86,height,x,y,86,height)
    ctx.restore()
   }
   if(!use(s?'eye_R':'eye_L'))continue
   const open=s?p.right:p.left,close=1-open
   const eyelidShift=lift*Math.min(1,open),curve=Math.max(0,Math.min(1,p.arc+param('curve')))
   // A tapered eyelid fold follows the lid with less travel than the lash.
   // It softens into the skin in a blink without ever moving the brow.
   ctx.save()
   ctx.globalAlpha*=Math.min(1,.15+.86*open)*(p.foldOpacity??1)
   ctx.translate(cx,cy+close*(12-7*curve)-eyelidShift*.83-param('fold'))
   ctx.rotate((s?-1:1)*corner*.012);ctx.translate(-cx,-cy)
   let crease=ctx.createLinearGradient(s?466:341,0,s?513:400,0)
   crease.addColorStop(0,s?'#ae516976':'#ad4f6508')
   crease.addColorStop(s?.24:.66,'#792034df')
   crease.addColorStop(1,s?'#a0445105':'#9c405632')
   ctx.fillStyle=crease;ctx.beginPath()
   if(s){
    ctx.moveTo(466.8,345.7)
    ctx.bezierCurveTo(469.8,332.3,493.5,320.8,513,320.1)
    ctx.bezierCurveTo(491.6,322.2,475.6,332.2,466.8,345.7)
   }else{
    ctx.moveTo(340,365)
    ctx.bezierCurveTo(352,353.2,386.7,347.4,400,361.8)
    ctx.bezierCurveTo(383.2,350.9,353.5,354.6,340,365)
   }
   ctx.fill();ctx.restore()
   for(let {x,top,base,bell,span} of columns[s]){
    // Move the two lids independently. Only the sclera and iris between them track gaze.
    let seam=(s?355:389)-.215*(x-cx)+bell*(10-20*curve)
    let diff=seam-top,limit=span===0?Math.max(-10,Math.min(12,diff)):diff
    if(s===0&&x<338)limit=(seam-top)*Math.max(0,(x-314)/24)
    if(s===1&&x>544)limit=(seam-top)*Math.max(0,(562-x)/18)
    if(s===0&&x>404)limit=seam-top
    if(s===1&&x<474)limit=seam-top
    let outer=Math.min(1,Math.max(0,((x-cx)*(s?1:-1)+10)/48))
    let bend=corner*outer*outer*(3-2*outer)
    let a=top+close*limit-bend-eyelidShift*bell
    let b=base+close*(limit-span)-bend-squint*bell*Math.min(1,open)
    b=Math.max(a,b)
    let ht=1-.24*Math.max(0,close)
    for(let y=Math.floor(a-25);y<=b+9;y++){
     if(y<a){
      let v=top+(y-a)/ht
      if(v<(s?316:353))continue
      put(x,y,x,v,1-Math.max(0,close)*Math.max(0,1-(a-y)))
     }else if(y>=b){
      let v=base+(y-b)
      if(span<2)put(x,y,x,v,1-Math.max(0,close))
      else put(x,y,x,v,Math.min(1,open*2.2))
     }else{
      const u=ix+(x-mx)/scale,v=iy+(y-my)/scale
      const radius=((u-ix)/rx)**2+((v-iy)/ry)**2
      const edge=top+(y-a)*span/(b-a)
      const iris=Math.min(1,Math.max(0,(1.055-radius)*9))
      const j=4*(x-290+(y-240)*300)
      const lock=Math.min(1,Math.max(0,(y-a)*.95),Math.max(0,(b-y)*.6),span*.21)
      // The whites stay attached to the socket. Lash shadow follows the upper lid.
      const shade=1-feather((y-a-4.8)/5.4)
      const white=[255-27*shade,248-65*shade,246-58*shade]
      if(iris>0){
       put(x,y,u,v,1,globe)
       if(shine!==1&&Math.abs(u-ix)<11&&Math.abs(v-iy)<14){
        let glint=Math.min(1,Math.max(0,(out[j+1]-45)/75))
        for(let z=0;z<3;z++)out[j+z]+=(shine-1)*glint*(out[j+z]-[69,18,43][z])
       }
      }
      const r=white[0]+(out[j]-white[0])*iris,g=white[1]+(out[j+1]-white[1])*iris,bl=white[2]+(out[j+2]-white[2])*iris
      if(lock<1){
       put(x,y,x,edge)
       if(y-a<1.1&&Math.abs(x-ix)<9&&out[j+1]>80){out[j]=50;out[j+1]=15;out[j+2]=37}
      }
      out[j]=r*lock+out[j]*(1-lock)
      out[j+1]=g*lock+out[j+1]*(1-lock)
      out[j+2]=bl*lock+out[j+2]*(1-lock)
      // A short contact shadow follows the upper lash and fades on closure.
      const contact=.14*lock*feather(open/.65)*(1-feather((y-a)/5.2))
      if(contact>0){
       const shadow=contact*(1-feather((out[j+1]-163)/49)*iris)
       out[j]+=(47-out[j])*shadow
       out[j+1]+=(15-out[j+1])*shadow
       out[j+2]+=(33-out[j+2])*shadow
      }
      out[j+3]=(255*lock+out[j+3]*(1-lock))*Math.min(1,open*9)
     }
    }
   }
  }
  const ease=n=>n<=0?0:n>=1?1:n*n*(3-2*n)
  const round=ease((.69-p.width)/.20)
  const aligned=use('mouth')?Math.max(round,ease(-p.smile/.55)):0
  if(use('mouth')&&aligned<1){
   let w=p.width,h=24*p.open
   // Fade the reflected pink away from the seam, leaving the ink in place.
   for(let x=405;x<510;x++){
    let u=(x-458)/w+458,z=(u-458)/34
    if(Math.abs(z)>1.18)continue
    let line=459.5-.245*(u-458)-6.6*z*z
    let lift=(1-p.smile)*(9*z*z-2)+.245*(u-x)
    let gap=h*Math.max(0,1-z*z)**(w<.65?.6:1)
    let a=line+lift-gap*(w<.65?.6:.32),b=a+gap
    for(let y=Math.floor(a-7);y<Math.min(507,b+15);y++){
     if(y<a+.5||y>b){
      const d=y-(y<a+.5?a:b)
      put(x,y,u,line+d,1-.35*feather((Math.abs(d)-.65)/1.5))
     }
     else{
      let j=4*(x-290+300*(y-240)),t=(y-a)/gap
      let teeth=w>.66?Math.max(0,Math.min(1,(gap*.21-(y-a))*1.35))*Math.min(1,Math.max(0,(gap-6)/6)):0
      let tongue=Math.max(0,Math.min(1,(t-.63-z*z*.2)*10))
      let lip=Math.min(1,b-y)
      out[j]=76+88*t+61*tongue+teeth*149
      out[j+1]=17+25*t+63*tongue+teeth*202
      out[j+2]=38+34*t+56*tongue+teeth*186
      out[j+3]=208+47*lip
     }
    }
   }
  }
  if(aligned>0&&aligned<1){
   for(let y=429;y<508;y++)for(let x=405;x<510;x++)out[4*(x-290+300*(y-240))+3]*=1-aligned
  }
  g.putImageData(frame,0,0);ctx.drawImage(sheet,290,240)
  if(use('mouth')&&(p.open>0||p.smile>0)&&aligned<1){
   ctx.save();ctx.globalAlpha*=1-aligned
   const opening=Math.min(1,p.open*8)
   function edge(lower){
    ctx.beginPath()
    for(let j=-33;j<=33;j++){
     let z=j/34,x=458+j*p.width
     let y=459.5-.245*(x-458)-6.6*z*z+(1-p.smile)*(9*z*z-2)
     let gap=24*p.open*Math.max(0,1-z*z)**(p.width<.65?.6:1)
     ctx.lineTo(x+.5,y+.58+gap*(lower-(p.width<.65?.6:.32)))
    }
    ctx.save()
    ctx.globalAlpha*=lower?opening:Math.max(opening,.58*Math.max(0,p.smile))
    ctx.strokeStyle=lower?'#b5425090':'#4a2328'
    ctx.lineWidth=lower?.78:.82+.18*opening
    ctx.lineCap='round';ctx.stroke();ctx.restore()
   }
   edge(0);if(opening>0)edge(1);ctx.restore()
  }
  if(aligned>0)drawLipCurve(ctx,p,aligned,round)
  ctx.restore()
 }
}

const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(x,b))
function smooth(a,b,x){let t=clamp((x-a)/(b-a));return t*t*(3-2*t)}
const rad=Math.PI/180
const legacyRest={...features(moods.calm),sway:0,breath:0,nod:0,hair:0}
const eyeParams={lookY:0,iris:1,shine:1,foldOpacity:1,blinkSpeed:1}
const hairParams={bangL:0,bangC:0,bangR:0,wind:1,spring:1,damping:.78}
for(let side of ['L','R']){
 for(let key of ['lid','lower','corner','curve','fold','brow','arch','gazeX','gazeY'])eyeParams[key+side]=0
 for(let key of ['temple','length','tip','lock'])hairParams[key+side]=0
}
const rest={...legacyRest,...eyeParams,...hairParams}

class Hair{
 constructor(){this.x=new Float32Array(11);this.v=new Float32Array(11);this.goals=new Float32Array(11)}
 step(dt,p,wind){
  const n=Math.ceil(dt*120)
  if(n<1)return
  const d=dt/n,x=this.x,v=this.v,g=this.goals,w=[16,14,17,12,8.3,6.4,11,7.9,6,10.2,10.8]
  const stiff=clamp(p.spring??1,.6,1.6),damp=clamp(p.damping??.78,.52,1.2)
  const a=p.tilt,t=p.hair||0,f=wind*(p.wind??1),bias=p.nod*.08
  for(let j=0;j<n;j++){
   const front=a*.32+t*.125
   g[0]=clamp(front+f*.28+p.bangL,-9,9)
   g[1]=clamp(front*.83+f*.17+p.bangC,-7.5,7.5)
   g[2]=clamp(front*.93+f*.32+p.bangR,-8.5,8.5)
   for(let s=0;s<2;s++){
    const k=s?6:3,side=s?'R':'L',dir=s?1:-1
    g[k]=clamp(-a*.55+t*.36+f*(s?.54:.67)+dir*bias+p['temple'+side],-18,18)
    g[k+1]=clamp(x[k]*.84+t*.32+f*(s?.9:.78)+p['length'+side],-29,29)
    g[k+2]=clamp(x[k+1]*.93+f*.78+dir*bias*2+p['tip'+side],-37,37)
    g[9+s]=clamp(x[k]*.69+f*.33+p['lock'+side],-17,17)
   }
   for(let k=0;k<11;k++){
    const speed=w[k]*stiff
    v[k]+=((g[k]-x[k])*speed*speed-2*damp*speed*v[k])*d
    x[k]+=v[k]*d
   }
  }
 }
}
return {art,features,eyes,brows,lips,moods,rest,Hair,atlases:{"atlas":"data:image/png;base64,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"},browTint:1};
})();
