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
// Outside of the right sleeve, sampled from each of the five source poses.
const shoulders=[
 [[525,548],[655,569],[698,632],[742,664],[872,691],[1020,685],[1130,709],[1275,723]],
 [[512,536],[654,556],[687,620],[759,678],[896,673],[1062,656],[1190,604]],
 [[512,539],[631,560],[690,649],[754,682],[990,691],[1110,704],[1210,736]],
 [[512,540],[630,560],[672,646],[731,732],[792,791],[868,870],[930,897],[1000,881],[1050,825],[1200,710]],
 [[513,534],[629,565],[679,647],[747,667],[832,679],[995,662],[1100,645],[1230,607]]
]
const chinY=i=>590+offsets[i][1]
function binding(x,y,i){
 const chin=chinY(i),a=x-(416+offsets[i][0]),b=y-chin
 const side=a<0?-1:1,d=Math.abs(a),shirt=i>=2
 const jawEdge=chin-(side<0?.45:.92)*Math.max(0,d-7)
 const neck=smooth(115,68,d)*smooth(jawEdge-5,jawEdge+26,y)
 const neckOffset=neck*Math.max(y-jawEdge,0)
 const socket=smooth(166,95,d),base=shirt?666:686
 const head=smooth(chin+150,chin-37,y),joint=smooth(base,jawEdge+4,y)
 const root=smooth(465,216,d)*(head+socket*(joint-head))
 const upper=1-smooth(715,1790,y)
 const ribs=smooth(chin+16,chin+166,y)*smooth(1190,877,y)
 const jaw=smooth(chin-81,chin,y)*smooth(chin+48,chin+4,y)*smooth(98,23,d)
 const temple=smooth(135,195,d)*smooth(266,415,y)*smooth(chin+80,chin-12,y)
 const sleeve=interp(shoulders[i],y,1)
 let outer=smooth(sleeve-12,sleeve+78,x)
 // Window between the arm and the waist in the fourth pose.
 if(i===3){
  const inner=smooth(514,640,x)*smooth(766,654,x)*smooth(869,968,y)*smooth(1211,1067,y)
  outer=Math.max(outer,inner)
 }
 const tails=side>0?outer*smooth(397,801,y)*smooth(1292,1166,y):0
 const fall=smooth(760,1150,y)
 const lockX=side<0?265-.00092*(y-568)**2:516+.13*(y-526)
 const lock=smooth(72,12,Math.abs(x-lockX))*smooth(chin-172,chin,y)*smooth(shirt?901:849,shirt?771:740,y)
 const wisp=side<0?smooth(70,10,Math.abs(x-261))*smooth(497,636,y)*smooth(788,653,y):0
 const end=side>0?smooth(70,17,Math.abs(x-548))*smooth(604,746,y)*smooth(900,798,y):smooth(72,16,Math.abs(x-241))*smooth(621,725,y)*smooth(862,763,y)
 const bangL=1-smooth(314,392,x),bangR=smooth(388,471,x)
 const capsule=(x0,y0,x1,y1,r)=>{
  const u=x1-x0,v=y1-y0,t=clamp(((x-x0)*u+(y-y0)*v)/(u*u+v*v))
  return smooth(r+88,r,Math.hypot(x-x0-u*t,y-y0-v*t))
 }
 let pin=0,px=0,py=0
 if((i===0||i===2||i===3)&&x<184&&y<1110){
  px=i===3?4:-44;py=747
  pin=capsule(px-79,662,px+13,821,123)
 }else if(i===3&&x>390&&y>900){
  px=609;py=1215
  pin=capsule(532,1236,636,1204,83)
 }else if((i===1||i===4)&&y>1130){
  px=420;py=1455
  pin=capsule(353,1360,494,1520,125)
 }else if((i===0||i===2)&&x>446&&y>1230){
  px=826;py=1570
  pin=capsule(770,1487,913,1652,99)
 }
 return {x,y,a,b,root,neckOffset,upper,ribs,temple,lock,side,tails,fall,wisp,end,jaw,bangL,bangR,pin,px,py}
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
  const {x,y,a,b,root,neckOffset,upper,ribs,temple,lock,side,tails,fall,wisp,end,jaw,bangL,bangR,pin,px,py}=v
  const k=side<0?3:6
  const tail=h[k+1]+fall*(h[k+2]-h[k+1])
  const hair=temple*h[k]*.66+lock*h[side<0?9:10]*.69+tails*tail*.86+wisp*h[4]*.32+end*h[k+2]*.32
  const local=h[1]+bangL*(h[0]-h[1])+bangR*(h[2]-h[1])
  const tip=h[12]+bangL*(h[11]-h[12])+bangR*(h[13]-h[12])
  const bang=fringe*(local+(tip-local)*smooth(325,409,y))
  // End the head rotation at the jaw. Keep both ends of the collar on the torso.
  let dx=p.sway*upper+root*(a*(c-1)-(b-neckOffset)*s)+hair+bang+p.breath*ribs*a*.008
  let dy=-7*p.breath*upper+root*(a*s+(b-neckOffset)*(c-1)+p.nod)+side*hair*.078-bang*bang/236+p.open*jaw*3.2
  if(pin){
   const follow=1-smooth(715,1790,py)
   dx+=pin*(p.sway*follow+p.breath*(px-416)*.006*smooth(1190,877,py)-dx)
   dy+=pin*(-7*p.breath*follow-dy)
  }
  out[j]=x+dx;out[j+1]=y+dy
  return out
 }
}
class PortraitRig{
 constructor(canvas){
  this.canvas=canvas;this.hair=new Hair();this.i=-1
  this.sheet=document.createElement('canvas');this.sheet.width=480;this.sheet.height=400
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
   bone.fringe=fringe?smooth(255,380,yy)*smooth(252,314,xx)*smooth(534,477,xx)*smooth(439,393,yy)*.64:0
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

  const keys=['b'+i,'fringe'+i,'atlas'+i]

  const imgs=await Promise.all(keys.map(k=>{let img=new Image();img.src=textures[k];return img.decode().then(()=>img)}))
  if(this.request!==i)return
  let gl=this.gl
  if(this.layers)for(let t of this.layers){gl.deleteTexture(t.texture);gl.deleteBuffer(t.buffer)}
  this.i=i
  this.drawFace=art((w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h}),imgs[2])
  const [x,y]=offsets[i]
  this.layers=[this.mesh(-660,0,2080,3120,130,195,imgs[0]),this.mesh(140+x,100+y,480,440,60,55,imgs[1],true),this.mesh(140,200,480,400,30,25,this.sheet)]
 }
 render(p,dt,wind,view){
  if(!this.layers)return
  p={...rest,...p}
  this.hair.step(dt,p,wind)
  const gl=this.gl,g=this.pen,fn=this.fn=transform(p,this.hair.x)
  g.setTransform(1,0,0,1,-140,-200);g.clearRect(140,200,480,400)
  this.drawFace(g,p,this.i)
  gl.viewport(0,0,this.canvas.width,this.canvas.height)
  gl.clear(gl.COLOR_BUFFER_BIT);gl.uniform4fv(this.view,view)
  for(let layer of this.layers){
   let {vertices,weights,buffer,texture,count}=layer
   for(let k=0;k<weights.length;k++)fn(weights[k],vertices,k*4,weights[k].fringe)
   gl.bindTexture(gl.TEXTURE_2D,texture)
   if(layer===this.layers[2])gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,this.sheet)
   gl.bufferData(gl.ARRAY_BUFFER,vertices,gl.DYNAMIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,buffer)
   gl.drawElements(gl.TRIANGLES,count,gl.UNSIGNED_SHORT,0)
  }

 }
 point(x,y,fringe=0){return this.fn(binding(x,y,this.i),[],0,fringe)}
}
