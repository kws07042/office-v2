'use strict'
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
const poses=['casual_pose01','casual_pose02','office_pose01','office_pose02','office_pose03']
// Shoulder and sleeve profiles in head-local space. Each point gives Y, left edge, right edge.
const profiles=[
 [[535,350,455],[613,156,638],[718,125,674],[974,117,705],[1100,96,611],[1320,47,632]],
 [[535,350,455],[610,161,634],[711,133,665],[978,96,650],[1116,92,605],[1310,55,637]],
 [[520,332,453],[612,160,643],[760,112,690],[960,87,735],[1080,75,683],[1140,59,587],[1300,50,617]],
 [[520,332,453],[612,160,643],[760,112,675],[950,84,700],[1030,71,693],[1140,72,598],[1300,50,617]],
 [[518,333,463],[608,158,634],[721,110,724],[920,61,907],[1010,58,906],[1110,130,797],[1250,116,652]]
]
// Office 03, screen right. Trace the sleeve and the exposed forearm in
// mesh space. The margin covers the vertices of the 16 px boundary cells.
const sleeve03=[
 [560,591],[594,565],[644,586],[721,681],[741,683],[755,713],
 [837,798],[888,855],[906,895],[907,955],[903,996],[858,1052],
 [645,1250],[593,1172],[636,1153],[698,1080],[750,995],[740,978],
 [763,937],[736,880],[698,880],[675,849],[596,791],[587,741],[563,674]
]
function sleeveWeight03(x,y){
 if(x<456||x>1012||y<461||y>1354)return 0
 let inside=false,distance2=104*104
 let [ax,ay]=sleeve03[sleeve03.length-1]
 for(const [bx,by] of sleeve03){
  const dx=bx-ax,dy=by-ay
  if((ay>y)!==(by>y)&&x<ax+(y-ay)*dx/dy)inside=!inside
  const u=clamp(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy))
  distance2=Math.min(distance2,(x-ax-u*dx)**2+(y-ay-u*dy)**2)
  ax=bx;ay=by
 }
 return inside?1:1-smooth(20,104,Math.sqrt(distance2))
}
function anchorMotion(p,x,y){
 const u=1-smooth(720,1860,y)
 return [p.sway*u+p.breath*(x-395)*.009*Math.exp(-((y-735)**2)/162000),-7*p.breath*u]
}
// Solve the elbow as the outward intersection of two circles. Both bones
// rotate around that joint, so breathing never scales the sleeve or wrist.
function solveArm03(p,hipMotion){
 const sx=613,sy=646,ex=831,ey=929,wx=636,wy=1180
 const [mx,my]=anchorMotion(p,sx,sy)
 const dx=wx+hipMotion[0]-sx-mx,dy=wy+hipMotion[1]-sy-my
 const len=Math.hypot(dx,dy)
 const upper2=(ex-sx)**2+(ey-sy)**2,lower2=(wx-ex)**2+(wy-ey)**2
 const along=(upper2-lower2+len*len)/(2*len)
 const across=Math.sqrt(Math.max(0,upper2-along*along))
 const ax=(along*dx+across*dy)/len,ay=(along*dy-across*dx)/len
 const upper=Math.atan2(ay,ax)-Math.atan2(ey-sy,ex-sx)
 const lower=Math.atan2(dy-ay,dx-ax)-Math.atan2(wy-ey,wx-ex)
 return {ex,ey,x:sx+mx+ax,y:sy+my+ay,uc:Math.cos(upper),us:Math.sin(upper),lc:Math.cos(lower),ls:Math.sin(lower)}
}
function binding(x,y,i){
 // Sample body weights at the original shoulder height after fitting the neck.
 const bodyY=y+[20,23,27,29,28][i]*smooth(504,566,y)*(1-smooth(760,1340,y))
 let profile=profiles[i],l=profile[0][1],r=profile[0][2]
 for(let j=1;j<profile.length;j++){
  let [Y,L,R]=profile[j],a=smooth(profile[j-1][0],Y,bodyY)
  l+=a*(L-l);r+=a*(R-r)
 }
 const a=x-395,b=y-492,side=x<395?-1:1
 let loose=Math.max(smooth(l+5,l-55,x),smooth(r-5,r+55,x))
 // Office 03 has a bent elbow crossing the right curtain.
 if(i===4&&x>480)loose=Math.max(loose,smooth(606,689,x)*smooth(840,941,bodyY)*smooth(1125,1004,bodyY)*smooth(819,735,x))
 const head=(1-smooth(476,601,y))*smooth(260,136,Math.abs(a))
 const outline=1-smooth(387,601,y)
 // The upper edge of the raised hand belongs to the torso even when nodding.
 const knuckles=i===4?smooth(116,62,Math.abs(x-366))*smooth(505,554,y):0
 // Stop rotating the neck below the jaw. Its top follows the contact
 // point, while its lower edge stays registered to the collar and shoulders.
 const chin=i<2?516:505
 const jawY=chin-.49*Math.abs(a)
 const neck=smooth(119,72,Math.abs(a))*smooth(jawY-6,jawY+14,y)
 const baseY=i<2?568:550
 const root=Math.max(head,outline)*(1-knuckles)*(1-neck*smooth(jawY,baseY,y))
 const neckOffset=neck*Math.max(0,y-jawY)
 const upper=1-smooth(720,1860,y)
 const ribs=Math.exp(-((y-735)**2)/162000)
 const jaw=smooth(413,492,y)*smooth(i===4?554:571,514,y)*smooth(124,33,Math.abs(a))
 const temple=smooth(254,438,y)*(1-smooth(447,615,y))*smooth(138,207,Math.abs(a))
 const tips=loose*smooth(538,896,bodyY)*(1-smooth(1260,1330,y))
 const lower=smooth(850,1210,bodyY)
 const lockX=side<0?(i<2?281:263)-smooth(600,826,bodyY)*110:541+.26*(bodyY-451)
 const strand=smooth(359,545,y)*smooth(side<0?933:655,side<0?825:537,bodyY)*smooth(54,12,Math.abs(x-lockX))
 const frontL=1-smooth(304,350,x),frontR=smooth(358,414,x)
 // Keep all vertices inside the finger silhouette on one rigid transform.
 function capsule(x1,y1,x2,y2,r){
  const dx=x2-x1,dy=y2-y1,t=clamp(((x-x1)*dx+(y-y1)*dy)/(dx*dx+dy*dy))
  return smooth(r+85,r,Math.hypot(x-x1-t*dx,y-y1-t*dy))
 }
 const grip=i===0&&y>510&&y<900?smooth(510,543,y)*Math.max(
  capsule(406,486,454,591,28),
  capsule(415,607,495,606,48),
  capsule(447,630,509,666,55)
 ):0
 // Both Office 03 hands travel with their respective torso anchors.
 const fist=i===4&&y>500&&y<900?Math.max(capsule(374,615,357,677,78),capsule(321,675,296,742,51))*smooth(507,545,y):0
 const hip=i===4&&y>940&&y<1410?capsule(508,1184,633,1180,95):0
 const sleeve=i===4?sleeveWeight03(x,y):0
 const elbow=sleeve?smooth(879,978,y):0
 return {contact:i===0,sleeve,elbow,fist,hip,grip,x,y,a,b,neckOffset,root,upper,ribs,jaw,side,temple,tips,strand,lower,frontL,frontR}
}
// Three weighted bang sections and one chain per side (temple, length and tip).
// The locks over the shoulders respond sooner than the hair behind the arms.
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
function transform(p,h){
 const cos=Math.cos(p.tilt*rad),sin=Math.sin(p.tilt*rad)
 // Cardigan 01 rotates behind a stationary fingertip at (407,487).
 const hipMotion=anchorMotion(p,570,1180),fistMotion=anchorMotion(p,360,650)
 let arm
 return ({contact,sleeve,elbow,fist,hip,grip,x,y,a,b,neckOffset,root,upper,ribs,jaw,side,temple,tips,strand,lower,frontL,frontR},out,j=0,fringe=0)=>{
  const k=side<0?3:6
  const mid=h[k+1]+(h[k+2]-h[k+1])*lower
  const flow=h[k]*temple+tips*mid+strand*h[side<0?9:10]
  let bang=0,lift=0
  if(fringe){
   const upperBang=h[1]+(h[0]-h[1])*frontL+(h[2]-h[1])*frontR
   const tip=h[12]+(h[11]-h[12])*frontL+(h[13]-h[12])*frontR
   const arc=smooth(266,344,y)
   bang=fringe*(upperBang+(tip-upperBang)*arc)
   lift=bang*bang/244+fringe*arc*(tip-upperBang)*.22
  }
  const nod=p.nod*root
  const rx=contact?x-407:a,ry=(contact?y-487:b)-neckOffset
  out[j]=x+root*(rx*(cos-1)-ry*sin)+p.sway*upper+p.breath*ribs*a*.009+flow+bang
  out[j+1]=y+root*(rx*sin+ry*(cos-1))+nod-7*p.breath*upper+3.5*p.open*jaw+side*flow*.105-lift
  if(sleeve){
   if(!arm)arm=solveArm03(p,hipMotion)
   const c=arm.uc+elbow*(arm.lc-arm.uc),s=arm.us+elbow*(arm.ls-arm.us)
   const u=x-arm.ex,v=y-arm.ey
   out[j]+=sleeve*(arm.x+c*u-s*v-out[j])
   out[j+1]+=sleeve*(arm.y+s*u+c*v-out[j+1])
  }
  if(fist||hip){
   const weight=fist||hip,motion=fist?fistMotion:hipMotion
   out[j]+=weight*(x+motion[0]-out[j])
   out[j+1]+=weight*(y+motion[1]-out[j+1])
  }
  if(grip){
   out[j]+=grip*(x+p.sway+.08*p.breath-out[j])
   out[j+1]+=grip*(y-7*p.breath-out[j+1])
  }
  return out
 }
}
class SeoyunRig{
 constructor(canvas){
  this.canvas=canvas;this.hair=new Hair();this.i=-1
  this.sheet=document.createElement('canvas');this.sheet.width=720;this.sheet.height=560
  this.pen=this.sheet.getContext('2d')
  const gl=this.gl=canvas.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false,preserveDrawingBuffer:true})
  if(!gl)throw Error('WebGL을 켠 Chrome 또는 Edge에서 열어 주세요.')
  let program=gl.createProgram()
  function shader(kind,code){
   let s=gl.createShader(kind);gl.shaderSource(s,code);gl.compileShader(s)
   if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s))
   gl.attachShader(program,s)
  }
  shader(gl.VERTEX_SHADER,'attribute vec4 pt; varying vec2 uv;uniform vec4 view;void main(){uv=pt.zw;gl_Position=vec4(((pt.xy-view.xy)/view.zw*2.-1.)*vec2(1.,-1.),0.,1.);}')
  shader(gl.FRAGMENT_SHADER,'precision highp float; varying vec2 uv;uniform sampler2D img;void main(){gl_FragColor=texture2D(img,uv);}')
  gl.linkProgram(program);gl.useProgram(program)
  this.pt=gl.getAttribLocation(program,'pt');this.view=gl.getUniformLocation(program,'view')
  gl.enableVertexAttribArray(this.pt);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true)
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA)
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer())
  gl.vertexAttribPointer(this.pt,4,gl.FLOAT,false,0,0)
 }
 mesh(x,y,w,h,n,m,image,fringe=false){
  let gl=this.gl,texture=gl.createTexture(),buffer=gl.createBuffer()
  gl.bindTexture(gl.TEXTURE_2D,texture)
  for(let key of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,key,gl.CLAMP_TO_EDGE)
  for(let key of [gl.TEXTURE_MAG_FILTER,gl.TEXTURE_MIN_FILTER])gl.texParameteri(gl.TEXTURE_2D,key,gl.LINEAR)
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image)
  let indices=[],weights=[],vertices=new Float32Array((n+1)*(m+1)*4)
  for(let v=0;v<=m;v++)for(let u=0;u<=n;u++){
   let id=weights.length,xx=x+w*u/n,yy=y+h*v/m
   let bone=binding(xx,yy,this.i)
   bone.fringe=fringe?smooth(215,343,yy)*smooth(264,300,xx):0
   weights.push(bone)
   vertices[id*4+2]=u/n;vertices[id*4+3]=v/m
   if(v<m&&u<n)indices.push(id,id+1,id+n+1,id+1,id+n+2,id+n+1)
  }
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,buffer)
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(indices),gl.STATIC_DRAW)
  return {texture,buffer,weights,vertices,count:indices.length}
 }
 async pose(i){
  if(i===this.i&&this.request===i)return
  this.request=i
  const keys=['b'+i,'f'+i,'atlas']
  if(i===0)keys.push('b1')
  const imgs=await Promise.all(keys.map(k=>{let img=new Image();img.src=textures[k];return img.decode().then(()=>img)}))
  if(this.request!==i)return
  let gl=this.gl
  if(this.layers)for(let t of this.layers){gl.deleteTexture(t.texture);gl.deleteBuffer(t.buffer)}
  this.i=i
  this.drawFace=art((w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h}),imgs[2])
  // Cardigan 02 is registered to the same head. Use its clean jaw behind
  // the finger, without disturbing the original thumbnail or resting art.
  let tip
  if(i===0){
   const canvas=(width,height)=>Object.assign(document.createElement('canvas'),{width,height})
   const base=canvas(1280,3120),b=base.getContext('2d')
   b.drawImage(imgs[0],0,0)
   tip=canvas(100,100)
   const f=tip.getContext('2d')
   f.clip(new Path2D('M21 26 C20 3 31 4 36 19 L40 30 L65 73 L78 97 L50 97 L31 55 Q23 40 22 26Z'))
   f.drawImage(imgs[0],-580,-475)
   const clean=canvas(100,100),ctx=clean.getContext('2d')
   ctx.drawImage(imgs[3],-580,-475)
   const fade=ctx.createLinearGradient(0,60,0,80)
   fade.addColorStop(0,'black');fade.addColorStop(1,'transparent')
   ctx.globalCompositeOperation='destination-in'
   ctx.fillStyle=fade;ctx.fillRect(0,0,100,100)
   const sides=ctx.createLinearGradient(0,0,100,0)
   sides.addColorStop(0,'transparent');sides.addColorStop(.2,'black')
   sides.addColorStop(.66,'black');sides.addColorStop(1,'transparent')
   ctx.fillStyle=sides;ctx.fillRect(0,0,100,100)
   b.drawImage(clean,580,475)
   imgs[0]=base
  }
  this.layers=[this.mesh(-200,0,1280,3120,80,195,imgs[0]),this.mesh(230,220,360,280,24,20,this.sheet),this.mesh(230,120,320,280,48,36,imgs[1],true)]
  if(tip){
   const finger=this.mesh(380,475,100,100,1,1,tip)
   for(const bone of finger.weights)bone.grip=1
   this.layers.push(finger)
  }
 }
 render(p,dt,wind,view){
  if(!this.layers)return
  p={...rest,...p}
  this.hair.step(dt,p,wind)
  const gl=this.gl,g=this.pen,fn=this.fn=transform(p,this.hair.x)
  g.setTransform(2,0,0,2,-460,-440);g.clearRect(230,220,360,280)
  this.drawFace(g,p,this.i)
  gl.viewport(0,0,this.canvas.width,this.canvas.height)
  gl.clear(gl.COLOR_BUFFER_BIT);gl.uniform4fv(this.view,view)
  for(let layer of this.layers){
   let {vertices,weights,buffer,texture,count}=layer
   for(let k=0;k<weights.length;k++)fn(weights[k],vertices,k*4,weights[k].fringe)
   gl.bindTexture(gl.TEXTURE_2D,texture)
   if(layer===this.layers[1])gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,this.sheet)
   gl.bufferData(gl.ARRAY_BUFFER,vertices,gl.DYNAMIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,buffer)
   gl.drawElements(gl.TRIANGLES,count,gl.UNSIGNED_SHORT,0)
  }
 }
 point(x,y,fringe=0){return this.fn(binding(x,y,this.i),[],0,fringe)}
}
