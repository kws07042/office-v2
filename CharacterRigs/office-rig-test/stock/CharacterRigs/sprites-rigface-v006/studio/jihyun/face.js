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
