window.outfitFace = (() => {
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
 constructor(){this.x=new Float32Array(14);this.v=new Float32Array(14);this.goals=new Float32Array(14)}
 step(dt,p,wind){
  const n=Math.ceil(dt*120)
  if(n<1)return
  const d=dt/n,x=this.x,v=this.v,g=this.goals,w=[16,14,17,12,8.3,6.4,11,7.9,6,10.2,10.8,10.6,9.1,11.8]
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
   // A lighter second joint per lock trails the driven upper section.
   for(let k=0;k<3;k++){
    const follow=x[k]-v[k]*.028
    g[11+k]=clamp(follow*1.18+f*(.38+.09*k)-bias*.36,-11,11)
   }
   for(let k=0;k<14;k++){
    const speed=w[k]*stiff
    v[k]+=((g[k]-x[k])*speed*speed-2*damp*speed*v[k])*d
    x[k]+=v[k]*d
   }
  }
 }
}
return {art,features,eyes,brows,lips,moods,rest,Hair,atlases:{"atlas":"data:image/png;base64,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bCMMq4wM7abRrKOUi6NciqUWxkZCls6bxdFHLKdcq/HI44/zy/WPMDg2BqQTRRpjsUKDkU/XZ1khkTb9Ol2OLmFgZJShkTIthQI5T/31Vy647Lj3n3LKe75x443X7Ov9mwVWelqY2FWrBv2urnWFOG4dGy0vt1qoQNroVcsP+cb8KVNOW3nv2hn9oxUaYQMTJ4zuGVC3X3zZu19x2kn/Izq7RNK3wwI406YLgLivz6Y1ehIcwaSpk2lvCRirJCycPw0hFfXaKLJ3Bgpw3HRGUUc6KClxhES443NzWZcjjzkaA5RHRvH8HKCQjkIhaTYblMsjTJ/ay7y5c7AGlEjfaR0hyPkOjUaCFRYv55IvFvALBezIIH7Op1DMQRQT9/dbqSSqu+f3Xox582f/bf66i3949g3zL3j1qR897/oX+ji9GIjXvrb+y4sv+6v/+Pq3L961d5gp0yfzZN8u5s6excuPft3WSb29t/z42lvfu/6xzRSLJXzPxfcFxgqKRZ98oUScGBphI62xMunVQAChHIZGKsSJRiiBbmo836Neq1KtjmGNRRsHhTNewiLJ51vx/TwDe7YTRbXxSSMdpPTZ+mQfRx96EMcdeegnj1m+rDj8muqie9c9dNrta+5h0850Gi3luFjJ0zOSCGHSTi2TvjbT/rA00MphnXpTEXi57ktuuevqpVNmXPnOU08650Pf+c4+q+Pbr64S/il21SonCsMFI4ODR42NVJbKtPWrXOmEY824++4HfnX2pm07qMcJi5cuQub96DVven3btCWL67pWQyjFeMKMj0kUICTKcRDt7eJfz/s3u/jgpbzqtccRN2N+8J3rqDfztLa04fourlI4SiJdB+k4YAzGGOLxZb50oimPjuK4LlGjSVivM1weI2zUaGtv4YAF8/ByPkoIhErDcu/gINMmF7G41OuWRrPOyMgoD69/mB1PPklHq8NVt1wq9MBua3U6/MidPPWPvi52XLty6vTXnrjzhTsyLx43XvCNr3zma988LzRpV0CQ93j1SScOLD9o6UeFVNFd69b/8P/94Cp6Jk3FUYooThirV/BcH8/3aTbTYWNyvHI9jhOMSafjFgJGh/fyofP+lo+f/1GU69BoNPnYP32K6669g87OXoTycJxcOmZVOWm7SEiSJGRgbx/YGG019eoYujbE6088imOPftklSrlhS6llg1sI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"},browTint:1};
})();
