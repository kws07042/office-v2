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
const optical=Y?{glasses:1,frame:1,lenses:1,shadow:1,glassX:0,glassY:0,glassTilt:0,glassScale:1,frameStyle:1}:{}
const rest={...legacyRest,...eyeParams,...hairParams,...optical,neck:0,wrist:0}
const poses=['casual_pose01','casual_pose02','office_pose01','office_pose02','office_pose03']
const contact=i=>Y&&(i===1||i===3)
const headIndex=i=>i-i%2
const chinY=()=>537
function headFit(i){
 const scale=i<2?1.04:1
 return {scale,x:395*(1-scale),y:chinY(i)-(i<2?507:512)*scale}
}
function headPoint(i,x,y){
 const fit=headFit(i)
 return [fit.x+x*fit.scale,fit.y+y*fit.scale]
}
function fitContext(g,i){
 const {x,y,scale}=headFit(i)
 g.translate(x,y);g.scale(scale,scale)
}
// Shoulder line, bob endpoints and wrists measured in the 2080px poses.
const cuts=[
 [552,250,525,557,515,181,785],
 [551,252,525,555,514,183,480],
 [562,249,534,560,530,153,742],
 [561,252,527,565,524,168,481],
 [565,253,533,563,531,368,1474]
]
// Shoulder, elbow, cuff and frame hinge in source coordinates.
const armJoints={
 1:[[197,651],[-14,793],[136,515],[264,386]],
 3:[[210,649],[-12,785],[146,508],[270,383]]
}
function solveArm(p,i,c,s){
 const [[sx,sy],[ex,ey],[wx,wy],[hx,hy]]=armJoints[i]
 const dx=p.sway,dy=-7*p.breath,wear=p.glasses>=.5
 const scale=headFit(i).scale
 const gx=wear?p.glassX*scale:0,gy=wear?p.glassY*scale:0
 const u=hx-395,v=hy-chinY(i)+29
 const tx=hx+dx+p.neck+(c-1)*u-s*v+gx*c-gy*s
 const ty=hy+dy+p.nod+s*u+(c-1)*v+gx*s+gy*c
 const angle=(p.wrist-.15*p.tilt)*rad,ca=Math.cos(angle),sa=Math.sin(angle)
 const x=tx+ca*(wx-hx)-sa*(wy-hy),y=ty+sa*(wx-hx)+ca*(wy-hy)
 const ax=x-sx-dx,ay=y-sy-dy,d=Math.hypot(ax,ay)
 const a=Math.hypot(ex-sx,ey-sy),b=Math.hypot(wx-ex,wy-ey)
 const k=(a*a-b*b+d*d)/(2*d),h=Math.sqrt(Math.max(0,a*a-k*k))
 const bx=sx+dx+(k*ax+h*ay)/d,by=sy+dy+(k*ay-h*ax)/d
 function bone(x0,y0,x1,y1,r){
  const C=Math.cos(r),S=Math.sin(r)
  return {C,S,x:x1-C*x0+S*y0,y:y1-S*x0-C*y0}
 }
 return [bone(hx,hy,tx,ty,angle),
  bone(wx,wy,x,y,Math.atan2(by-y,bx-x)-Math.atan2(ey-wy,ex-wx)),
  bone(sx,sy,sx+dx,sy+dy,Math.atan2(by-sy-dy,bx-sx-dx)-Math.atan2(ey-sy,ex-sx))]
}
function binding(x,y,i){
 const chin=chinY(i),a=x-395,b=y-chin,side=a<0?-1:1,d=Math.abs(a),touch=contact(i)
 const [collar,lx,ly,rx,ry,wx,wy]=cuts[i]
 const tipX=side<0?lx:rx,tipY=side<0?ly:ry
 // Only the neck follows the head on the torso layer. Hair has its own mesh.
 const root=smooth(collar+38,chin-42,y)*smooth(126,54,d)*smooth(280,430,y)*.66
 const upper=1-smooth(730,1820,y)
 const ribs=smooth(chin+35,chin+217,y)*smooth(1190,865,y)*smooth(372,165,d)
 const jaw=smooth(chin-76,chin,y)*smooth(chin+45,chin+8,y)*smooth(81,20,d)
 const outer=smooth(89,145,d)
 const temple=smooth(139,194,d)*smooth(219,385,y)*smooth(492,377,y)
 const lock=smooth(78,15,Math.abs(x-tipX))*smooth(374,466,y)*outer
 const tips=outer*smooth(325,tipY-15,y)
 const tail=smooth(406,tipY,y)
 const bangL=1-smooth(302,352,x),bangR=smooth(349,409,x)
 const handEdge=180+98*smooth(275,347,y)-94*smooth(384,543,y)
 let pinch=0,palm=0,upperArm=0,shoulder=0
 if(touch){
  const [[sx,sy],[ex,ey],[wx,wy]]=armJoints[i]
  const edge=handEdge+21*smooth(520,635,y)-132*smooth(620,840,y)
  const width=82+30*smooth(405,524,y)+56*smooth(620,818,y)
  pinch=smooth(edge+width,edge-6,x)*smooth(197,301,y)*smooth(1060,889,y)
  const extra=110*smooth(95,-90,x)
  palm=smooth(65+extra,-50-extra,y-wy-.48*clamp(x-wx,-51,80))
  const across=x-ex-(wx-ex)*(ey-y)/(ey-wy)
  upperArm=smooth(12,134,across)
  pinch=Math.max(pinch,smooth(210,84,Math.hypot(x-ex,y-ey)))
  shoulder=smooth(90,0,Math.hypot(x-sx,y-sy))
  pinch*=1-shoulder
  upperArm*=1-palm
 }
 const pair=i===4
 const hand=touch?0:pair?smooth(201,114,d)*smooth(1270,1412,y)*smooth(1665,1550,y):
  smooth(85,157,x)*smooth(445,378,x)*smooth(wy-181,wy-120,y)*smooth(wy+142,wy+35,y)
 return {x,y,a,b,root,upper,ribs,pinch,palm,upperArm,shoulder,temple,lock,side,tips,tail,jaw,bangL,bangR,touch,hand,wx,wy,pair,i}
}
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
    g[k+1]=clamp(x[k]*.72+t*.29+f*(s?.75:.67)+p['length'+side],-26,26)
    g[k+2]=clamp(x[k+1]*.86-v[k+1]*.025+f*.65+dir*bias*1.45+p['tip'+side],-31,31)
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
 const theta=p.tilt*rad,c=Math.cos(theta),s=Math.sin(theta)
 const arms=[]
 const wrist=p.wrist*rad,handCos=Math.cos(wrist)-1,handSin=Math.sin(wrist)
 return (v,out,j=0,fringe=0,rigid=false)=>{
  const {x,y,a,b,root,upper,ribs,pinch,temple,lock,side,tips,tail,jaw,bangL,bangR,touch,hand,wx,wy,pair,i}=v
  const k=side<0?3:6
  const curl=h[k+1]*(1-tail)+h[k+2]*tail
  const hair=v.bob?h[k]*temple*.46+lock*h[side<0?9:10]*.56+tips*curl*.72:0
  const local=h[1]+bangL*(h[0]-h[1])+bangR*(h[2]-h[1])
  const end=h[12]+bangL*(h[11]-h[12])+bangR*(h[13]-h[12])
  const bang=fringe*(local+(end-local)*fringe)*.83
  const dx=p.sway*upper,dy=-7*p.breath*upper
  const w=rigid?1:root,lever=b+29
  let xx=x+dx+w*(a*(c-1)-lever*s+p.neck)+hair+bang+p.breath*ribs*a*.007
  let yy=y+dy+w*(a*s+lever*(c-1)+p.nod)+side*hair*.068-bang*bang/245+(v.bob?p.open*jaw*2.35:0)
  // Keep the sleeve pivot on the IK root, outside chest expansion and hair motion.
  if(v.shoulder&&!rigid){
   xx+=v.shoulder*(x+p.sway-xx)
   yy+=v.shoulder*(y-7*p.breath-yy)
  }
  if(pinch&&!rigid){
   const [palm,fore,upperBone]=arms[i]??=solveArm(p,i,c,s)
   const A=v.palm,B=v.upperArm,D=1-A-B
   const C=A*palm.C+B*upperBone.C+D*fore.C,S=A*palm.S+B*upperBone.S+D*fore.S
   xx+=pinch*(C*x-S*y+A*palm.x+B*upperBone.x+D*fore.x-xx)
   yy+=pinch*(S*x+C*y+A*palm.y+B*upperBone.y+D*fore.y-yy)
  }else if(hand){
   const pivot=pair?395:wx
   const move=pair?.12:1
   xx+=hand*(x+p.sway*move+(x-pivot)*handCos-(y-wy)*handSin-xx)
   yy+=hand*(y-7*p.breath*move+(x-pivot)*handSin+(y-wy)*handCos-yy)
  }
  out[j]=xx;out[j+1]=yy
  return out
 }
}
function drawSpecs(g,p,i){
 if(!Y||p.glasses<.5)return
 const [x,y]=offsets[i],hinge=contact(i)
 g.save();g.translate(140+x,200+y)
 const pivot=hinge?130:252
 g.translate(pivot+p.glassX,158+p.glassY);g.rotate(p.glassTilt*rad);g.scale(p.glassScale,p.glassScale);g.translate(-pivot,-158)
 for(let k of ['shadow','lenses','frame'])if(p[k]>0){g.globalAlpha=p[k];spectacles(g,k,p.tilt*.58+p.nod*.22,Math.round(p.frameStyle))}
 g.restore()
}
class PortraitRig{
 constructor(canvas){
  this.canvas=canvas;this.hair=new Hair();this.i=-1
  this.sheet=document.createElement('canvas');this.sheet.width=960;this.sheet.height=800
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
 mesh(x,y,w,h,n,m,image,part='body'){
  const fitted=part!=='body'&&part!=='hand'
  let gl=this.gl,texture=gl.createTexture(),buffer=gl.createBuffer()
  gl.bindTexture(gl.TEXTURE_2D,texture)
  for(let key of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,key,gl.CLAMP_TO_EDGE)
  for(let key of [gl.TEXTURE_MAG_FILTER,gl.TEXTURE_MIN_FILTER])gl.texParameteri(gl.TEXTURE_2D,key,gl.LINEAR)
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image)
  let indices=[],weights=[],vertices=new Float32Array((n+1)*(m+1)*4)
  for(let v=0;v<=m;v++)for(let u=0;u<=n;u++){
   let id=weights.length,xx=x+w*u/n,yy=y+h*v/m
   let bone=fitted?binding(...headPoint(this.i,xx,yy),this.i):binding(xx,yy,this.i)
   bone.bob=part==='bob'
   if(part==='hand'){
    // No falloff across fingertips or the opening between finger and thumb.
    const grip=smooth(545,471,yy)
    bone.pinch+=grip*(1-bone.pinch)
    bone.palm+=grip*(1-bone.palm)
    bone.upperArm*=1-grip
   }
   bone.fringe=part==='fringe'?smooth(222,332,yy)*smooth(259,311,xx)*smooth(454,401,xx):0
   weights.push(bone)
   vertices[id*4+2]=u/n;vertices[id*4+3]=v/m
   if(v<m&&u<n)indices.push(id,id+1,id+n+1,id+1,id+n+2,id+n+1)
  }
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,buffer)
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(indices),gl.STATIC_DRAW)
  return {texture,buffer,weights,vertices,cols:n,rows:m,count:indices.length,fitted}
 }
 async pose(i){
  if(i===this.i&&this.request===i)return
  this.request=i

  const keys=['b'+i,'fringe','atlas','head'+headIndex(i)]
  if(contact(i))keys.push('hand'+i)
  const imgs=await Promise.all(keys.map(k=>{let img=new Image();img.src=textures[k];return img.decode().then(()=>img)}))
  if(this.request!==i)return
  let gl=this.gl
  if(this.layers)for(let t of this.layers){gl.deleteTexture(t.texture);gl.deleteBuffer(t.buffer)}
  this.i=i
  this.drawFace=art((w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h}),imgs[2])
  const [x,y]=offsets[i]
  this.faceLayer=this.mesh(140,200,480,400,60,50,this.sheet,'face')
  this.layers=[this.mesh(-660,0,2080,3120,200,300,imgs[0]),
   this.mesh(100,0,600,600,75,75,imgs[3],'bob'),this.faceLayer,
   this.mesh(140+x,100+y,480,440,96,88,imgs[1],'fringe')]
  this.veil=Object.assign(document.createElement('canvas'),{width:260,height:180})
  this.browLayer=this.mesh(250,245,130,90,2,2,this.veil,'brow')
  this.layers.push(this.browLayer)
  if(Y){
   this.optics=Object.assign(document.createElement('canvas'),{width:960,height:800})
   this.specsLayer=this.mesh(140,200,480,400,30,25,this.optics,'optics')
   this.layers.push(this.specsLayer)
   this.cache=''
  }
  this.handLayer=imgs[4]?this.mesh(-120,300,440,300,55,38,imgs[4],'hand'):null
  if(this.handLayer)this.layers.push(this.handLayer)
 }
 render(p,dt,wind,view,eyewearOnly=false){
  if(!this.layers)return
  p={...rest,...p}
  this.hair.step(dt,p,wind)
  const gl=this.gl,g=this.pen,fn=this.fn=transform(p,this.hair.x)
  g.setTransform(2,0,0,2,-280,-400);g.clearRect(140,200,480,400)
  this.drawFace(g,p,this.i)
  const ink=this.veil.getContext('2d')
  ink.setTransform(2,0,0,2,-500,-490);ink.clearRect(250,245,130,90)
  this.drawFace(ink,p,this.i,'browVeil')
  const key=Object.keys(optical).map(k=>p[k]).join(',')+':'+Math.round((p.tilt*.58+p.nod*.22)*4)
  if(Y&&key!==this.cache){
   let ctx=this.optics.getContext('2d')
   ctx.setTransform(2,0,0,2,-280,-400);ctx.clearRect(140,200,480,400)
   drawSpecs(ctx,p,this.i)
  }
  gl.viewport(0,0,this.canvas.width,this.canvas.height)
  gl.clear(gl.COLOR_BUFFER_BIT);gl.uniform4fv(this.view,view)
  for(let layer of this.layers){
   if(layer===this.browLayer){
    if(eyewearOnly)continue
    gl.bindTexture(gl.TEXTURE_2D,layer.texture)
    gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,this.veil)
   }
   if(eyewearOnly&&layer!==this.specsLayer&&layer!==this.handLayer)continue
   if(layer===this.specsLayer&&p.glasses<.5)continue
   // Cut the silhouette of the foreground fingers from the exported overlay.
   if(eyewearOnly&&layer===this.handLayer)gl.blendFunc(gl.ZERO,gl.ONE_MINUS_SRC_ALPHA)
   let {vertices,weights,buffer,texture,count}=layer
   const rigid=layer.fitted
   for(let k=0;k<weights.length;k++)fn(weights[k],vertices,k*4,weights[k].fringe,rigid)
   gl.bindTexture(gl.TEXTURE_2D,texture)
   if(layer===this.faceLayer||layer===this.specsLayer&&key!==this.cache)gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,layer===this.faceLayer?this.sheet:this.optics)
   gl.bufferData(gl.ARRAY_BUFFER,vertices,gl.DYNAMIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,buffer)
   gl.drawElements(gl.TRIANGLES,count,gl.UNSIGNED_SHORT,0)
  }
  if(eyewearOnly)gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA)
  this.cache=key
 }
 point(x,y,fringe=0,head=false){
  const v=head?binding(...headPoint(this.i,x,y),this.i):binding(x,y,this.i)
  v.bob=head
  return this.fn(v,[],0,fringe,head)
 }
}
