'use strict';
// All coordinates are in the pose's drawing space. Parameters are continuous.
const eyes={relaxed:[.82,.80,0,-.6],normal:[1,1,0,0],soft:[.7,.7,.17,0],wide:[1.2,1.2,0,0],happy:[0,0,1,0],wink:[0,.94,1,0],shut:[0,0,0,0],down:[.64,.64,0,4]}
const brows={calm:[0,0,0],up:[-9,1,0],sad:[-3,-9,0],stern:[2,9,0],one:[-4,2,-6]}
const lips={smile:[1,0,1],plain:[0,0,.81],laugh:[1,.69,1.08],oh:[0,.67,.43],sad:[-.68,0,.78],small:[.3,.21,.8]}
const moods={
 calm:['relaxed','calm','smile',0,0,0],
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

// Reference pose is office 03. The atlas origin is (890,240) on the original.
const offsets=[[-2,13],[-2,13],[-2,0],[-2,0],[-2,0]]
const contour=[
 [[339,340,340],[361,341,341],[366,340,345],[372,337,352],[381,334,355],[390,333,356],[400,333,356],[410,335,356],[417,338,355],[423,343,352],[430,349,349],[433,351,351]],
 [[493,357,357],[500,353,356],[507,349,363],[514,346,364],[521,345,366],[531,345,368],[539,346,369],[547,349,370],[554,352,367],[560,356,363],[564,359,359],[587,360,360]]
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
const irisCenters=[[399.5,345,19.2,19.4],[527.2,354,19.3,19.8]]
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
    const color=[49+112*glow,47+107*glow,79+121*glow]
    for(let z=0;z<3;z++){
     let v=color[z]+([49,43,72][z]-color[z])*edge
     globe[j+z]=pixels[j+z]+(v-pixels[j+z])*fade
    }
    globe[j+3]=255
   }
   if(radius>=1||!globe[j+3])continue
   // The atlas includes white sclera at the outer edge of the iris cutout.
   // Keep the highlight shape but let the limbal ring show through there.
   const light=feather((Math.min(globe[j],globe[j+1],globe[j+2])-162)/47)
   const glintWeight=light*(1-.78*feather((radius-.64)/.19))
   // Retain the blue-grey palette, allowing more of the atlas texture through.
   const t=feather((y-cy+6)/13),rim=feather((radius*radius-.69)*4)
   const pupil=feather(2-((x-cx-1)/3.7)**2-((y-cy+.5)/5.6)**2)
   const color=[65+75*t,64+83*t,89+106*t]
   for(let z=0;z<3;z++){
    const original=globe[j+z]
    let value=color[z]*.6+original*.4
    value+=([54,43,60][z]-value)*rim
    value+=([19,12,19][z]-value)*pupil
    globe[j+z]=value+(original-value)*glintWeight
   }
   const ring=feather((radius-.78)/.12)*(1-feather((radius-.95)/.05))
   const core=1-feather((Math.hypot(dx,dy)-.15)/.22)
   const shade=(1-light)*(.055*core+.068*ring)
   const band=dy-(.40-.32*dx*dx+.055*dx)
   const arc=(1-feather(Math.abs(band)/.14))*(1-feather((Math.abs(dx)-.37)/.39))
   const reflect=.20*arc*(1-light)*(1-core)
   const tint=[193,216,255]
   for(let z=0;z<3;z++){
    const baseTone=globe[j+z]*(1-shade)
    globe[j+z]=baseTone+(tint[z]-baseTone)*reflect
   }
  }
 })
 return globe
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
   let top=pathY(table,x,1),base=pathY(table,x,2),c=i?531:396
   let bell=Math.max(0,1-((x-c)/37)**2)
   list.push({x,top,base,bell,span:base-top})
  }
  return list
 })
 return function face(ctx,p,i,layer='all'){
  const use=name=>layer==='all'||name===layer
  out.fill(0)
  ctx.save();ctx.translate(offsets[i][0]-60,offsets[i][1])
  for(let s=0;s<2;s++){
   const cx=s?531:396,cy=s?355:346
   const side=s?'R':'L',param=key=>p[key+side]||0
   const lift=param('lid'),squint=param('lower'),corner=param('corner')
   const [ix,iy,rx,ry]=irisCenters[s]
   const scale=(p.iris??1)*.96,shine=p.shine??1
   const mx=ix+(s?-1.2:1.3)+p.look+param('gazeX'),my=iy+p.dy+(p.lookY||0)+param('gazeY')+.065*(mx-ix)
   if(use('blush')&&p.blush>.01){
    ctx.save();ctx.translate(cx,cy+33);ctx.rotate(.065);ctx.scale(1,.62)
    ctx.globalAlpha*=p.blush
    let grad=ctx.createRadialGradient(0,0,0,0,0,48)
    grad.addColorStop(0,'#ff4d627a');grad.addColorStop(.65,'#f9536637');grad.addColorStop(1,'#ff627800')
    ctx.fillStyle=grad;ctx.fillRect(-48,-48,96,96);ctx.restore()
   }
   if(use('brows')){
    const dir=s?-1:1
    ctx.save()
    ctx.beginPath();ctx.moveTo(347,265);ctx.lineTo(545,265)
    ctx.lineTo(567,330);ctx.lineTo(346,334);ctx.closePath();ctx.clip()
    ctx.translate(cx,cy-47+p.rise+dir*p.asym-param('brow'));ctx.rotate((p.slope+param('arch'))*dir*.019);ctx.translate(-cx,47-cy)
    const x=s?488:347,y=s?297:284
    ctx.drawImage(src,x-290,y-240,94,26,x,y,94,26)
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
   let crease=ctx.createLinearGradient(s?493:365,0,s?560:430,0)
   crease.addColorStop(0,'#973e5525');crease.addColorStop(.4,'#924254c0');crease.addColorStop(1,'#9c405618')
   ctx.fillStyle=crease;ctx.beginPath()
   if(s){
    ctx.moveTo(495,340);ctx.bezierCurveTo(509,321,541,323,562,336)
    ctx.bezierCurveTo(542,328,513,325,495,340)
   }else{
    ctx.moveTo(364,329);ctx.bezierCurveTo(377,316,414,315,430,335)
    ctx.bezierCurveTo(415,320,383,316,364,329)
   }
   ctx.fill();ctx.restore()
   for(let {x,top,base,bell,span} of columns[s]){
    let seam=(s?356:347)+.09*(x-cx)+bell*(9-17*curve)
    let limit=seam-top
    let outer=Math.min(1,Math.max(0,((x-cx)*(s?1:-1)+10)/48))
    let bend=(corner-(s?3.3:.8)*open)*outer*outer*(3-2*outer)
    let a=top+close*limit-bend-eyelidShift*bell
    let b=base+close*(limit-span)-bend-squint*bell*Math.min(1,open)
    b=Math.max(a,b)
    let ht=1-.24*Math.max(0,close)
    for(let y=Math.floor(a-25);y<=b+9;y++){
     if(y<a){
      let v=top+(y-a)/ht
      if(v<(s?327:315))continue
      put(x,y,x,v,1-Math.max(0,close)*Math.max(0,1-(a-y)))
      const k=4*(x-290+(y-240)*300)
      if(out[k+3]){out[k]+=7;out[k+1]*=.79;out[k+2]*=.6}
     }else if(y>=b){
      let v=base+(y-b)
      if(span<2)put(x,y,x,v,1-Math.max(0,close))
      else put(x,y,x,v,Math.min(1,open*2.2))
      const k=4*(x-290+(y-240)*300)
      if(span>=2&&out[k+3]){
       out[k]=out[k]*.45+114;out[k+1]=out[k+1]*.48+57;out[k+2]=out[k+2]*.41+52
       out[k+3]*=.9
      }
     }else{
      const u=ix+(x-mx)/scale,v=iy+(y-my)/scale
      const radius=((u-ix)/rx)**2+((v-iy)/ry)**2
      const edge=top+(y-a)*span/(b-a)
      const iris=Math.min(1,Math.max(0,(1.055-radius)*9))
      const j=4*(x-290+(y-240)*300)
      const lock=Math.min(1,Math.max(0,(y-a)*.95),Math.max(0,(b-y)*.6),span*.21)
      // The whites stay attached to the socket. Lash shadow follows the upper lid.
      const shade=1-feather((y-a-4.8)/5.4)
      const white=[250-45*shade,240-70*shade,238-70*shade]
      if(iris>0){
       put(x,y,u,v,1,globe)
       const dx=u-ix,dy=v-iy
       const glint=Math.max(0,Math.min(1,(10-(dx-.7)**2-(dy+4.6)**2)/5))*shine
       // The original catchlight and moving glint share the brightness control.
       const fade=(1-shine)*feather((out[j+1]-161)/55)*feather((8-Math.abs(dx))/3)
       for(let z=0;z<3;z++){
        const value=out[j+z]
        out[j+z]=value+(255-value)*glint+([49,43,72][z]-value)*fade
       }
      }
      const r=white[0]+(out[j]-white[0])*iris,g=white[1]+(out[j+1]-white[1])*iris,bl=white[2]+(out[j+2]-white[2])*iris
      if(lock<1){
       put(x,y,x,edge)
       if(y-a<1.1&&Math.abs(x-ix)<9&&out[j+1]>80){out[j]=37;out[j+1]=30;out[j+2]=53}
      }
      out[j]=r*lock+out[j]*(1-lock)
      out[j+1]=g*lock+out[j+1]*(1-lock)
      out[j+2]=bl*lock+out[j+2]*(1-lock)
      // A short contact shadow follows the upper lash and fades on closure.
      const contact=.14*lock*feather(open/.65)*(1-feather((y-a)/5.2))
      if(contact>0){
       const shadow=contact*(1-feather((out[j+1]-163)/49)*iris)
       out[j]+=(42-out[j])*shadow
       out[j+1]+=(30-out[j+1])*shadow
       out[j+2]+=(55-out[j+2])*shadow
      }
      out[j+3]=(255*lock+out[j+3]*(1-lock))*Math.min(1,open*9)
     }
    }
   }
  }
  if(use('mouth')){
   let w=p.width,h=24*p.open
   // Fade the reflected pink away from the seam, leaving the ink in place.
   for(let x=405;x<510;x++){
    let u=(x-456)/w+456,z=(u-456)/34
    if(Math.abs(z)>1.18)continue
    let line=437.8+.06*(u-456)-1.5*z*z
    let lift=(1-p.smile)*(6*z*z-1.5)+.06*(x-u)
    let gap=h*Math.max(0,1-z*z)**(w<.65?.6:1)
    let a=line+lift-gap*(w<.65?.6:.32),b=a+gap
    for(let y=Math.floor(a-7);y<Math.min(507,b+18);y++){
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
  g.putImageData(frame,0,0);ctx.drawImage(sheet,290,240)
  if(use('mouth')&&(p.open>0||p.smile>0)){
   ctx.save()
   const opening=Math.min(1,p.open*8)
   function edge(lower){
    ctx.beginPath()
    for(let j=-33;j<=33;j++){
     let z=j/34,x=456+j*p.width
     let y=437.8+.06*(x-456)-1.5*z*z+(1-p.smile)*(6*z*z-1.5)
     let gap=24*p.open*Math.max(0,1-z*z)**(p.width<.65?.6:1)
     ctx.lineTo(x+.5,y+.58+gap*(lower-(p.width<.65?.6:.32)))
    }
    ctx.save()
    ctx.globalAlpha*=lower?opening:Math.max(opening,.58*Math.max(0,p.smile))
    ctx.strokeStyle=lower?'#b5425090':'#442632'
    ctx.lineWidth=lower?.78:.82+.18*opening
    ctx.lineCap='round';ctx.stroke();ctx.restore()
   }
   edge(0);if(opening>0)edge(1);ctx.restore()
  }
  ctx.restore()
 }
}
