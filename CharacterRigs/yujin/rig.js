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
const optical=Y?{glasses:1,frame:1,lenses:1,shadow:1,glassX:0,glassY:0,glassTilt:0,glassScale:1}:{}
const rest={...legacyRest,...eyeParams,...hairParams,...optical}
const poses=['casual_pose01','casual_pose02','office_pose01','office_pose02','office_pose03']
const contact=i=>Y&&(i===1||i===3)
const chinY=i=>(Y?509:590)+offsets[i][1]
function binding(x,y,i){
 const chin=chinY(i),pivot=Y?395:421,a=x-pivot,b=y-chin
 const side=x<pivot?-1:1,d=Math.abs(a),touch=contact(i)
 const neck=smooth(chin-16,chin+(Y?74:88),y)
 const root=(1-neck)*smooth(Y?335:340,205,d)
 const upper=1-smooth(730,1820,y)
 const ribs=smooth(chin+25,chin+190,y)*(1-smooth(845,1220,y))
 const jaw=smooth(chin-86,chin,y)*smooth(chin+54,chin+8,y)*smooth(97,24,d)
 // Finger and wrist follow the frame hinge. Blend through the forearm only.
 const pinch=touch?smooth(287,264,x)*smooth(670,459,y)*smooth(-155,25,x):0
 const lockX=Y?(side<0?218:568):(side<0?260:514)
 const lock=smooth(54,11,Math.abs(x-lockX))*smooth(chin-155,chin,y)*smooth(chin+246,chin+95,y)
 const temple=smooth(130,200,d)*smooth(260,395,y)*smooth(chin+66,chin-8,y)
 const tips=Y?smooth(114,162,d)*smooth(386,515,y)*smooth(599,543,y):
  side>0?smooth(551,706,x)*smooth(355,755,y)*smooth(1240,1095,y)*(i===3?1-.94*smooth(562,755,y)*smooth(1290,1110,y):1):smooth(170,44,Math.abs(x-260))*smooth(520,684,y)*smooth(816,694,y)
 const tail=Y?smooth(420,550,y):smooth(652,1150,y)
 const bangL=1-smooth(Y?287:314,Y?354:392,x),bangR=smooth(Y?346:388,Y?405:471,x)
 return {x,y,a,b,root,upper,ribs,pinch,temple,lock,side,tips,tail,jaw,bangL,bangR,touch}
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
 const theta=p.tilt*rad,c=Math.cos(theta),s=Math.sin(theta)
 return (v,out,j=0,fringe=0)=>{
  const {x,y,a,b,root,upper,ribs,pinch,temple,lock,side,tips,tail,jaw,bangL,bangR,touch}=v
  let k=side<0?3:6
  const hair=(h[k]*temple*.53+lock*h[side<0?9:10]*.72+tips*(h[k+1]*(1-tail)+h[k+2]*tail))*(touch&&side<0?smooth(375,530,y):1)
  const local=h[1]+bangL*(h[0]-h[1])+bangR*(h[2]-h[1])
  const end=h[12]+bangL*(h[11]-h[12])+bangR*(h[13]-h[12])
  const bang=fringe*(local+(end-local)*fringe)*.81
  const dx=p.sway*upper,dy=-7*p.breath*upper
  // Use one rigid transform for the face, eyes and eyewear.
  let xx=x+dx+root*(a*(c-1)-b*s)+hair+bang+p.breath*ribs*a*.008
  let yy=y+dy+root*(a*s+b*(c-1)+p.nod)+side*hair*.08-bang*bang/230+p.open*jaw*2.8
  if(pinch){
   const u=263-395,w=-155
   const tx=(c-1)*u-s*w+p.sway,ty=s*u+(c-1)*w+p.nod-7*p.breath
   const r=theta*.45,cc=Math.cos(r)-1,ss=Math.sin(r)
   xx+=pinch*(x+tx+(x-263)*cc-(y-354)*ss-xx)
   yy+=pinch*(y+ty+(x-263)*ss+(y-354)*cc-yy)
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
 for(let k of ['shadow','lenses','frame'])if(p[k]>0){g.globalAlpha=p[k];spectacles(g,k)}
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
   bone.fringe=fringe?smooth(Y?239:305,Y?339:412,yy)*smooth(256,294,xx):0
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

  const keys=['b'+i,'fringe','atlas']
  if(contact(i))keys.push('hand'+i)
  const imgs=await Promise.all(keys.map(k=>{let img=new Image();img.src=textures[k];return img.decode().then(()=>img)}))
  if(this.request!==i)return
  let gl=this.gl
  if(this.layers)for(let t of this.layers){gl.deleteTexture(t.texture);gl.deleteBuffer(t.buffer)}
  this.i=i
  this.drawFace=art((w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h}),imgs[2])
  const [x,y]=offsets[i]
  this.layers=[this.mesh(-660,0,2080,3120,130,195,imgs[0]),this.mesh(140,200,480,400,30,25,this.sheet),this.mesh(140+x,100+y,480,440,48,44,imgs[1],true)]
  if(Y){
   this.optics=Object.assign(document.createElement('canvas'),{width:960,height:800})
   this.layers.push(this.mesh(140,200,480,400,30,25,this.optics))
   this.cache=''
  }
  if(imgs[3])this.layers.push(this.mesh(160,270,190,140,19,14,imgs[3]))
 }
 render(p,dt,wind,view,eyewearOnly=false){
  if(!this.layers)return
  p={...rest,...p}
  this.hair.step(dt,p,wind)
  const gl=this.gl,g=this.pen,fn=this.fn=transform(p,this.hair.x)
  g.setTransform(2,0,0,2,-280,-400);g.clearRect(140,200,480,400)
  this.drawFace(g,p,this.i)
  const key=Y?Object.keys(optical).map(k=>p[k]).join(','):''
  if(Y&&key!==this.cache){
   let ctx=this.optics.getContext('2d')
   ctx.setTransform(2,0,0,2,-280,-400);ctx.clearRect(140,200,480,400)
   drawSpecs(ctx,p,this.i)
  }
  gl.viewport(0,0,this.canvas.width,this.canvas.height)
  gl.clear(gl.COLOR_BUFFER_BIT);gl.uniform4fv(this.view,view)
  for(let layer of this.layers){
   if(eyewearOnly&&layer!==this.layers[3]&&layer!==this.layers[4])continue
   if(Y&&layer===this.layers[3]&&p.glasses<.5)continue
   // Cut the silhouette of the foreground fingers from the exported overlay.
   if(eyewearOnly&&layer===this.layers[4])gl.blendFunc(gl.ZERO,gl.ONE_MINUS_SRC_ALPHA)
   let {vertices,weights,buffer,texture,count}=layer
   for(let k=0;k<weights.length;k++)fn(weights[k],vertices,k*4,weights[k].fringe)
   gl.bindTexture(gl.TEXTURE_2D,texture)
   if(layer===this.layers[1]||Y&&layer===this.layers[3]&&key!==this.cache)gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,layer===this.layers[1]?this.sheet:this.optics)
   gl.bufferData(gl.ARRAY_BUFFER,vertices,gl.DYNAMIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,buffer)
   gl.drawElements(gl.TRIANGLES,count,gl.UNSIGNED_SHORT,0)
  }
  if(eyewearOnly)gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA)
  this.cache=key
 }
 point(x,y,fringe=0){return this.fn(binding(x,y,this.i),[],0,fringe)}
}
