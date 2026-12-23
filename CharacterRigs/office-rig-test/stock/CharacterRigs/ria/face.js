'use strict';
// All coordinates are in the pose's drawing space. Parameters are continuous.
const eyes={relaxed:[1,1,0,0],normal:[1.08,1.08,0,-.5],soft:[.7,.7,.17,0],wide:[1.11,1.11,0,0],happy:[0,0,.73,0],wink:[0,.94,1,0],shut:[0,0,0,0],down:[.64,.64,0,4]}
const brows={calm:[0,0,0],up:[-9,1,0],sad:[-3,-9,0],stern:[2,9,0],one:[-4,2,-6],gentle:[-3,0,0]}
const lips={smile:[1,0,1],plain:[0,0,.81],laugh:[1,.69,1.08],oh:[0,.67,.43],sad:[-.68,0,.78],small:[.3,.21,.8]}
const moods={
 calm:['relaxed','calm','smile',0,0,0],
 joy:['happy','gentle','laugh',.6,-3,1],
 shy:['down','sad','smile',1,4,-4],
 curious:['wide','one','small',0,7,2],
 wow:['wide','up','oh',.1,4,0],
 worry:['soft','sad','sad',.18,-2,-3],
 stern:['normal','stern','plain',0,2,0],
 wink:['wink','one','smile',.55,-4,2]
}
function features([e,b,m,blush=0,tilt=0,look=0]){
 const [left,right,arc,dy]=eyes[e],[rise,slope,asym]=brows[b],[smile,open,width]=lips[m]
 return {left,right,arc,dy,foldScale:e==='happy'?.42:1,rise,slope,asym,smile,open,width,blush,tilt,look}
}

const Y=false
const offsets=[[-2,15],[-2,15],[0,2],[0,1],[0,0]]
const irisCenters=[[203,250,21,25],[336,224,22,26]]
const eyeScaleX=.91,eyeScaleY=.84
// Each column stores x, the underside of the upper lash, and the lower waterline.
const contours=[
 [[139,256,256],[151,256,256],[163,252,252],[165,248,256],[169,242,261],[175,235,267],[181,231,270],[188,228,272],[196,227,273],[202,228,273],[208,230,271],[214,233,269],[219,239,265],[222,246,261],[224,252,254],[226,244,244],[235,245,245]],
 [[286,224,224],[299,224,224],[302,221,228],[307,212,235],[310,208.5,238],[314,205.4,241],[318,203.3,243.3],[321,202,245],[329,200.2,247],[336,200,247],[344,200,247],[351,202,245],[358,205,242],[364,210,237],[368,215,230],[369,219,224],[371,219,219],[377,214,214],[397,210,210]]
]
function interp(table,x,k){
 for(let i=1;i<table.length;i++){
  const a=table[i-1],b=table[i]
  if(x<=b[0])return a[k]+clamp((x-a[0])/(b[0]-a[0]))*(b[k]-a[k])
 }
 return table.at(-1)[k]
}
// Read the isolated source part in premultiplied space, including its fine tips.
function sample(out,j,part,x,y,opacity=1){
 const {w,h,src}=part
 x-=part.x;y-=part.y
 if(x<0||x>=w-1||y<0||y>=h-1)return
 const a=x|0,b=y|0,k=4*(a+b*w),l=k+w*4,f=x-a,t=y-b
 const m=src[k+3]*(1-f)*(1-t),n=src[k+7]*f*(1-t),o=src[l+3]*(1-f)*t,r=src[l+7]*f*t,q=m+n+o+r
 if(q<.01)return
 for(let z=0;z<3;z++)out[j+z]=(src[k+z]*m+src[k+4+z]*n+src[l+z]*o+src[l+4+z]*r)/q
 out[j+3]=q*opacity
}
function buffer(canvas,x,y,w,h){
 const c=canvas(w,h),ctx=c.getContext('2d'),tile=ctx.createImageData(w,h)
 return {w,x,y,d:tile.data,paint(g){ctx.putImageData(tile,0,0);g.drawImage(c,x,y)}}
}
// Work in iris coordinates so the lower reflection follows gaze and blinks.
function irisFinish(data,j,u,v){
 const r=Math.hypot(u,v)
 if(r>=1.01||!data[j+3])return
 const light=smooth(222,148,Math.min(data[j],data[j+1],data[j+2]))
 const mask=light*smooth(1.01,.9,r)
 const ring=smooth(.76,.91,r)
 const pupil=smooth(.47,.26,Math.hypot(u*1.28,v+.04))
 const arc=smooth(.138,0,Math.abs(v-.65+.53*u*u+.08*u))*smooth(.8,.29,Math.abs(u))
 const depth=.12*ring+.13*pupil+.065*smooth(.05,-.62,v)
 const angle=Math.atan2(v,u)
 const fibre=(Math.sin(31*angle+3*r)+.55*Math.sin(53*angle-2*r))*smooth(.32,.58,r)*smooth(.93,.73,r)*smooth(-.42,.28,v)
 const glint=smooth(.095,0,Math.hypot(u-.46,v-.35))
 const shine=.32*arc+.66*glint
 for(let z=0;z<3;z++){
  const c=data[j+z],tone=c+([18,25,63][z]-c)*depth+fibre*[4,8,9][z]
  data[j+z]+=mask*(tone+([187,246,255][z]-tone)*shine-c)
 }
}
function eyeRig(canvas,atlas,parts){
 const patch=canvas(290,120).getContext('2d')
 patch.drawImage(atlas,0,278,290,120,0,0,290,120)
 const original=patch.getImageData(0,0,290,120).data
 const eyes=contours.map((table,s)=>{
  const [ix,iy,rx,ry]=irisCenters[s]
  const globe={x:120,y:170,w:290,h:120,src:original.slice()}
  const still=parts[s],ctx=still.c.getContext('2d')
  const tile=ctx.getImageData(0,0,still.w,still.h)
  // Complete the concealed arc. The moving lids crop this texture at native scale.
  for(let x=ix-32;x<=ix+32;x++){
   const top=interp(table,x,1),base=interp(table,x,2)
   for(let y=iy-33;y<=iy+33;y++){
    const j=4*((y-170)*290+x-120)
    const dy=(y-iy)/ry,rad=((x-ix-dy*(s?0:1.3))/rx)**2+dy*dy
    const u=smooth(.6,1,rad),depth=smooth(-.6,.93,dy)
    // Exclude the original dark limbus from the moving upper lash.
    const rim=s?4*smooth(312,318,x)*smooth(332,322,x):0
    const fade=clamp(Math.max(top+1.25+rim-y,y-base+1.8))
    if(fade){
     for(let z=0;z<3;z++){
      const v=[35,43,75][z]+depth*[116,168,179][z]
      globe.src[j+z]+=fade*(v+u*([35,36,65][z]-v)-original[j+z])
     }
    }
    const u0=(x-ix-dy*(s?0:1.3))/rx
    irisFinish(globe.src,j,u0,dy)
    if(y>top&&y<base){
     const k=4*((y-still.y)*still.w+x-still.x)
     irisFinish(tile.data,k,u0,dy)
     const shade=.14*smooth(9,0,y-top)*smooth(228,142,tile.data[k+1])
     for(let z=0;z<3;z++)tile.data[k+z]+=shade*([34,22,54][z]-tile.data[k+z])
    }
   }
  }
  ctx.putImageData(tile,0,0)
  still.src=tile.data
  const columns=[]
  for(let x=table[0][0];x<=table.at(-1)[0];x++){
   const top=interp(table,x,1),base=interp(table,x,2),cx=s?335:193
   const bell=clamp(1-((x-cx)/(s?37:32))**2)
   const wing=smooth(9,42,(s?1:-1)*(x-cx))
   const seam=iy+4-.192*(x-ix)
   columns.push({x,top,base,bell,wing,seam})
  }
  return {columns,globe,frame:buffer(canvas,s?280:130,s?148:175,132,140)}
 })
 return function eye(g,p,s,q){
  const source=parts[s],{columns,globe,frame}=eyes[s],{d,w}=frame
  const [ix,iy,rx,ry]=irisCenters[s],iris=p.iris
  const opening=clamp(p[s?'right':'left'],0,1.24),close=1-opening
  const curve=clamp(p.arc+q('curve'),-1,1)
  const look=p.look+q('gazeX'),dy=p.dy+p.lookY+q('gazeY')
  const lid=q('lid'),lower=q('lower'),corner=q('corner'),fold=q('fold')
  if(!s&&opening===1&&!look&&!dy&&!lid&&!lower&&!corner&&!fold&&iris===1&&p.foldOpacity===1&&p.shine===1){
   g.drawImage(source.c,source.x,source.y);return
  }
  const travel=smooth(0,.20,Math.abs(close)+.1*(Math.abs(lid)+Math.abs(lower)+Math.abs(corner)))
  const globeMotion=smooth(0,1.9,Math.abs(look)+Math.abs(dy)+Math.abs(close)*12+Math.abs(iris-1)*40+(1-p.shine)*7+Math.abs(lid)+Math.abs(lower))
  d.fill(0)
  for(const {x,top,base,bell,wing,seam} of columns){
   const meet=seam+bell*(7-18*curve)
   const bend=corner*wing,span=base-top
   const a=top+(meet-top)*close-bend-lid*bell*Math.min(1,opening)
   const b=Math.max(a,base+(meet-base)*close-bend-lower*bell*Math.min(1,opening))
   const height=1-.45*clamp(close),thick=1-.22*clamp(close)
   const u=ix+(x-ix-look)/iris
   const crease=s?184+.009*(x-332)**2:208+.009*(x-192)**2
   const upperLimit=s?interp([[293,209],[302,202],[314,195],[326,190],[337,188],[351,188],[359,185],[362,182],[364,193],[377,197],[394,206]],x,1):interp([[141,247],[148,231],[152,219],[159,224],[173,217],[178,213],[185,211],[197,213],[213,222],[227,235]],x,1)
   const creaseWeight=smooth(37,22,Math.abs(x-(s?327:194)))
   for(let y=Math.floor(a-44);y<=b+24;y++){
    const j=4*((y-frame.y)*w+x-frame.x)
    if(y<a){
     const v=top+(y-a)/height
     const foldMask=creaseWeight*smooth(6.5,2,Math.abs(v-crease))
     sample(d,j,source,x,v+fold*foldMask,1-foldMask*(1-p.foldOpacity*(1-.8*clamp(close))))
     // Leave the hair ends behind as the lashes descend.
     if(travel&&d[j+3]){
      const edge=smooth(5,15,top-v)

      const coverage=smooth(upperLimit-1,upperLimit+1,v)
      const light=smooth(85,185,d[j+1])
      d[j+3]*=1-travel*(1-coverage*(1-edge*light))
      if(close>.28){
       const dark=smooth(.28,.78,close)
       if(d[j+1]>120)d[j+3]*=1-dark*smooth(105,185,d[j+1])
       if(v>top-3&&d[j+2]>d[j]){
        d[j]+=(54-d[j])*dark;d[j+1]+=(15-d[j+1])*dark;d[j+2]+=(32-d[j+2])*dark
       }
      }
      if(d[j+3]&&d[j+1]<80)d[j+3]*=thick+.2*clamp(close)
     }
    }else if(y>=b){
     const v=base+(y-b)
     sample(d,j,source,x,v,span<2?1-.83*clamp(close):smooth(0,.47,opening))
     if(travel&&d[j+3])d[j+3]*=1-travel*smooth(1,7,v-base)*smooth(86,175,d[j+1])
    }else{
     const edge=top+(y-a)*span/(b-a)
     sample(d,j,source,x,edge)
     const lock=globeMotion*Math.min(clamp((y-a)/1.3),clamp((b-y)/1.25),clamp(span*.3))
     if(lock<=0)continue
     const v=iy+(y-iy-dy)/iris
     const vy=(v-iy)/ry,vx=(u-ix-(s?0:1.3)*vy)/rx,radius=vx*vx+vy*vy
     const inside=smooth(1.08,.93,radius)
     const shade=smooth(11,0,y-a)
     const shine=(1-p.shine)*smooth(7,3,Math.hypot(u-ix-1,v-iy+14))
     const r=d[j],green=d[j+1],blue=d[j+2],alpha=d[j+3]
     if(inside)sample(d,j,globe,u,v)
     for(let z=0;z<3;z++){
      const white=[255,251,252][z]-shade*[46,59,54][z]
      const color=(d[j+z]*(1-shine)+[44,65,101][z]*shine)*(1-shade*.15*smooth(228,142,d[j+1]))
      const start=z===0?r:z===1?green:blue
      d[j+z]=start+lock*(white+(color-white)*inside-start)
     }
     const vanish=smooth(.2,.045,opening)
     if(vanish){
      d[j]+=vanish*(63-d[j]);d[j+1]+=vanish*(23-d[j+1]);d[j+2]+=vanish*(36-d[j+2])
     }
     d[j+3]=(alpha+(255-alpha)*lock)*smooth(0,.145,opening)
    }
   }
  }
  const shut=smooth(.26,.045,opening)
  g.save()
  g.globalAlpha=1-shut
  frame.paint(g)
  g.restore()
  if(shut){
   // A continuous ink stroke replaces the folded lash pixels at closure.
   const dir=s?1:-1,cx=s?335:194,cy=iy+4-.192*(cx-ix)
   const point=(u,h=0)=>[cx+dir*u,cy-.192*dir*u+(7-18*curve)*(1-(u/38)**2)-corner*smooth(9,42,u)+h]
   g.save();g.globalAlpha=shut
   const ink=g.createLinearGradient(...point(-38),...point(42))
   ink.addColorStop(0,'#763745');ink.addColorStop(.42,'#411829');ink.addColorStop(.84,'#290f21');ink.addColorStop(1,'#562030')
   g.fillStyle=ink
   g.beginPath()
   g.moveTo(...point(-37,-1))
   for(let u=-36;u<=38;u++)g.lineTo(...point(u,-1-5.7*smooth(-37,19,u)*smooth(43,28,u)))
   g.quadraticCurveTo(...point(41,-2),...point(45,-4))
   g.quadraticCurveTo(...point(42,-.5),...point(36,0))
   for(let u=35;u>=-37;u--)g.lineTo(...point(u,-1+1.7*smooth(-37,1,u)))
   g.fill()
   for(const [u,h] of [[15,9],[26,12],[32,8]]){
    g.beginPath();g.moveTo(...point(u-6,-3))
    g.quadraticCurveTo(...point(u,-5),...point(u+3,-h))
    g.quadraticCurveTo(...point(u+3,-5),...point(u+1,-2));g.fill()
   }
   g.restore()
  }
  if(s&&shut<1){
   // The roots track the same lid curve as the sampled upper lash.
   g.save();g.globalAlpha=1-shut
   for(const [x,depth,height,reach] of [[325,10,7,3],[344,10,12,5],[357,11,14,7],[367,12,10,7]]){
    const {top,seam,bell,wing}=columns[x-columns[0].x]
    const meet=seam+bell*(7-18*curve)
    const y=top+(meet-top)*close-corner*wing-lid*bell*Math.min(1,opening)-(depth-2)*(1-.45*clamp(close))
    const h=height*(1-.31*clamp(close)),w=reach*(1-.2*clamp(close))
    g.fillStyle=x<350?'#26111f':'#351120'
    g.beginPath();g.moveTo(x-w*1.55,y+2)
    g.quadraticCurveTo(x+w*.38,y-1,x+w,y-h)
    g.quadraticCurveTo(x+w*.93,y-1,x+1,y+3)
    g.fill()
   }
   g.restore()
  }
  // The crease stays nearer to the brow than the lash through a blink.
  if((s||travel)&&p.foldOpacity){
   g.save()
   const cx=s?330:194,cy=s?187:209
   g.globalAlpha=(s?1:travel)*p.foldOpacity*(p.foldScale??1)*(.26+.62*clamp(opening))
   g.translate(cx,cy+close*(16-6*curve)-.73*lid-fold)
   g.rotate((s?-1:1)*corner*.011)
   const color=g.createLinearGradient(-31,0,31,0)
   color.addColorStop(0,'#af4b5420');color.addColorStop(.46,'#9b4147bf');color.addColorStop(1,'#a83a5031')
   g.fillStyle=color
   g.fill(new Path2D(s?'M-33 19 Q-13 -12 29 1 Q-11 -8 -33 19Z':'M-26 5 Q-5 -10 28 10 Q-5 -5 -26 5Z'))
   g.restore()
  }
 }
}
function mouthRig(canvas,source){
 const frame=buffer(canvas,213,275,132,100)
 return (g,p)=>{
  if(!p.open&&p.width===1&&p.smile===1){g.drawImage(source.c,source.x,source.y);return}
  const {d,w}=frame
  d.fill(0)
  const open=p.open*26,width=p.width,round=smooth(.72,.53,width)
  for(let x=220;x<337;x++){
   const u=277+(x-277)/width,z=(u-277)/31.8
   if(Math.abs(z)>1.55)continue
   const line=326.7-.211*(u-277)-7.25*z*z
   const lift=(1-p.smile)*(8.3*Math.min(1.3,z*z)-1.7)+.211*(u-x)
   const gap=open*Math.max(0,1-z*z)**(1.12-round*.52)
   const top=line+lift-gap*(.32+round*.25),bottom=top+gap
   for(let y=279;y<369;y++){
    const j=4*((y-frame.y)*w+x-frame.x)
    const v=line+y-(y<=top+.45?top:bottom)
    sample(d,j,source,u,v)
    if(gap>0&&y>top-.6&&y<bottom+.65){
     const mix=clamp(Math.min(y-top+.6,bottom-y+.65,gap))
     const t=clamp((y-top)/gap)
     const teeth=(1-round)*smooth(4,12,gap)*smooth(.24,.12,t)*smooth(0,1.3,y-top)
     const tongue=smooth(.52,.76,t-.15*z*z)
     const edge=smooth(.5,1.7,y-top)
     const shade=1-.32*(1-edge)
     const color=[87+52*t+84*tongue,20+12*t+64*tongue,45+17*t+57*tongue]
     for(let k=0;k<3;k++){
      const c=color[k]*shade
      const tint=c+([255,242,236][k]-c)*teeth
      d[j+k]+=mix*(tint-d[j+k])
     }
     d[j+3]+=mix*(255-d[j+3])
    }
   }
  }
  frame.paint(g)
 }
}
// Keep the same tapered brow pigment at rest and in motion.
// The two hand-fitted curves follow Ria's original asymmetric brow ridges.
const browDrop=6,browTint=.30
function browPigment(canvas,s){
 const x=s?270:130,y=s?125:145,w=s?104:82,h=s?48:62
 const sheet=canvas(w*4,h*4),g=sheet.getContext('2d')
 g.scale(4,4);g.translate(-x,-y)
 const shape=new Path2D(s?
 'M272 151 C289 136 308 134 326 138 C341 141 354 149 365 156 Q346 146 324 143 C305 140 290 144 272 151Z':
 'M138 195 C152 176 170 162 186 157 Q196 155 204 161 C195 159 188 162 182 165 Q157 175 138 195Z')
 const stain=g.createLinearGradient(s?272:204,0,s?365:138,0)
 for(const [p,c] of [[0,'#883d41bd'],[.15,'#834040eb'],[.45,'#884540f2'],[.72,'#9a5448d6'],[1,'#7430325c']])stain.addColorStop(p,c)
 g.save();g.translate(0,1.25);g.fillStyle='#bd56502c';g.fill(shape);g.restore()
 g.fillStyle=stain;g.fill(shape)
 const edge=g.createLinearGradient(s?272:204,0,s?365:138,0)
 edge.addColorStop(0,'#68263893');edge.addColorStop(.28,'#4d2333d2');edge.addColorStop(.8,'#643038aa');edge.addColorStop(1,'#6c353638')
 g.lineJoin='round';g.lineWidth=.88;g.strokeStyle=edge;g.stroke(shape)
 g.clip(shape)
 // Fine tapered strokes follow the arch and stay on the moving brow.
 const hairs=s?[
  'M273 151 Q290 138 304 138 Q291 140 273 151',
  'M285 147 Q301 136 320 139 Q302 138 285 147',
  'M302 141 Q320 136 353 150 Q323 139 302 141',
  'M309 136 Q334 138 361 155 Q336 141 309 136'
 ]:[
  'M204 161 Q191 154 178 163 Q191 156 204 161',
  'M202 160 Q187 158 169 172 Q186 156 202 160',
  'M192 161 Q172 164 143 190 Q170 164 192 161',
  'M182 159 Q157 174 141 194 Q160 172 182 159'
 ]
 hairs.forEach((line,k)=>{g.fillStyle=k===1?'#ffc89683':'#4811248a';g.fill(new Path2D(line))})
 const lines=s?[
  'M279 149 Q305 132 339 144','M284 146 Q302 138 314 138','M305 141 Q326 138 351 151','M278 151 Q299 140 320 142'
 ]:[
  'M202 160 Q179 156 150 185','M198 161 Q183 159 169 169','M189 161 Q173 165 149 186','M194 156 Q176 160 157 176'
 ]
 lines.forEach((path,k)=>{g.lineWidth=k===0?1:.64;g.strokeStyle=k%2?'#561d2f8a':'#efaf8169';g.stroke(new Path2D(path))})
 // Premultiplied 4x box sampling keeps thin strokes stable on both renderers.
 const out=canvas(w,h),ctx=out.getContext('2d'),tile=ctx.createImageData(w,h)
 const src=g.getImageData(0,0,w*4,h*4).data,d=tile.data
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){
  const o=4*(j*w+i),sum=[0,0,0];let a=0
  for(let v=0;v<4;v++)for(let u=0;u<4;u++){
   const k=4*((j*4+v)*w*4+i*4+u)
   a+=src[k+3]
   for(let z=0;z<3;z++)sum[z]+=src[k+z]*src[k+3]
  }
  if(!a)continue
  for(let z=0;z<3;z++)d[o+z]=sum[z]/a
  d[o+3]=a/16
 }
 ctx.putImageData(tile,0,0)
 return {x,y,w,h,sheet:out}
}

function art(canvas,atlas){
 const browsInk=[0,1].map(s=>browPigment(canvas,s))
 const parts=regions.map(([x,y,w,h,u,v])=>{
  const c=canvas(w,h),g=c.getContext('2d',{willReadFrequently:true})
  g.drawImage(atlas,u,v,w,h,0,0,w,h)
  return {x,y,w,h,c,src:g.getImageData(0,0,w,h).data}
 })
 const eye=eyeRig(canvas,atlas,parts),mouth=mouthRig(canvas,parts[4])
 return function draw(g,p,i,part='all'){
  const [dx,dy]=offsets[i],show=k=>part==='all'||part===k
  g.save();g.translate(140+dx,200+dy)
  function fill(d,color){g.fillStyle=color;g.fill(new Path2D(d))}
  function line(d,color,w){g.strokeStyle=color;g.lineWidth=w;g.stroke(new Path2D(d))}
  function glow(cx,cy,w,h,color){
   g.save();g.translate(cx,cy);g.scale(w,h)
   const c=g.createRadialGradient(0,0,0,0,0,1)
   c.addColorStop(0,color);c.addColorStop(1,'rgba(255,153,153,0)')
   g.fillStyle=c;g.fillRect(-1,-1,2,2);g.restore()
  }
  for(let s=0;s<2;s++){
   const side=s?'R':'L',dir=s?-1:1,[ix,iy]=irisCenters[s],q=k=>p[k+side]||0
   if(show('blush')&&p.blush>0){
    g.save();g.globalAlpha=p.blush;glow(ix,iy+39,58,32,'#ff677394');g.restore()
   }
   if(show('eye_'+side)){
    g.save()
    // Scale lids, lashes, crease and iris together around the resting gaze.
    g.translate(ix,iy);g.scale(eyeScaleX,eyeScaleY);g.translate(-ix,-iy)
    // Keep the outer lash under the cheek-side hair throughout a blink.
    g.clip(new Path2D(s?'M275 142 H370 Q383 202 378 282 H275Z':'M142 162 H248 V304 H162 Q134 259 142 162Z'))
    eye(g,p,s,q)
    g.restore()
   }
   if(show('brows')){
    const {x,y,w,h,sheet}=browsInk[s],px=s?319:175,py=s?141:166
    const shift=clamp(p.rise+dir*p.asym-q('brow'),-19,16),angle=dir*(p.slope+q('arch'))*.019
    g.save();g.translate(px,py+browDrop+shift);g.rotate(angle);g.translate(-px,-py)
    g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high'
    g.drawImage(sheet,x,y,w,h)
    g.restore()
   }
  }
  if(show('mouth'))mouth(g,p)
  g.restore()
 }
}
// Original crop in face coordinates, followed by its packed texture origin.
const regions=[[130,195,112,95,0,0],[280,170,125,96,150,0],[130,145,82,62,0,120],[270,125,104,48,150,120],[225,290,100,68,0,200]]
