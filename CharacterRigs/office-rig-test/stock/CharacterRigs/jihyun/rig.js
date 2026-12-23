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
 [[525,385,548],[605,226,706],[711,90,750],[843,-105,773],[935,103,789],[1050,135,791],[1150,56,786],[1400,47,803]],
 [[528,385,548],[610,218,713],[850,145,748],[1000,98,761],[1140,92,768],[1350,64,766],[1440,57,756]],
 [[526,392,554],[605,175,733],[805,146,786],[996,102,773],[1082,93,748],[1135,169,738],[1210,120,706],[1450,65,675]],
 [[498,408,533],[562,218,710],[720,187,759],[882,155,750],[996,163,737],[1095,215,710],[1204,131,700],[1400,86,704]],
 [[498,408,533],[561,219,715],[735,173,747],[920,169,747],[1022,174,730],[1112,205,693],[1222,172,713],[1480,114,711]]
]
function binding(x,y,i){
 let profile=profiles[i],l=profile[0][1],r=profile[0][2]
 for(let j=1;j<profile.length;j++){
  let [Y,L,R]=profile[j],a=smooth(profile[j-1][0],Y,y)
  l+=a*(L-l);r+=a*(R-r)
 }
 // Suit 01 pivots under the actual chin at x=475, just above the hand.
 const a=x-456,b=y-485,side=x<450?-1:1
 // The first coat has hair between a bent arm and the torso. Bind that
 // window to the left length while the hand and elbow remain on the torso.
 let loose=Math.max(smooth(l+22,l-57,x),smooth(r-22,r+57,x))
 if(i===0&&x<400){
  const inner=smooth(807,933,y)*smooth(1100,986,y)*smooth(113,182,x)*smooth(300,218,x)
  loose=Math.max(inner,loose*smooth(1090,1190,y))
 }
 if(i===1&&x<400)loose=Math.max(loose,smooth(160,84,x)*smooth(730,941,y)*smooth(1150,990,y))
 if(i<2&&x>650)loose=Math.max(loose,smooth(721,807,x)*smooth(745,903,y)*smooth(1120,984,y))

 const head=(1-smooth(462,607,y))*smooth(270,145,Math.abs(a))
 const outline=1-smooth(367,594,y)
 // Suit 01: the jawline is a rigid part of the head. The index is drawn
 // separately in front. Only skin below the jaw may interpolate to the
 // hand, which starts at y=533 below the chin.
 let root=Math.max(head,outline),palm=0
 if(i===2){
  const jawEdge=Math.min(512,490+.40*(x-400),512-.99*(x-485))
  const hold=smooth(305,370,x)*smooth(632,568,x)
  const follow=1-smooth(jawEdge,jawEdge+84,y)
  root+=hold*(follow-root)
  const wrist=smooth(260,348,x)*smooth(586,512,x)*smooth(795,690,y)
  // A linear fade here avoids pinching the narrowest part of the neck.
  palm=wrist*clamp((y-jawEdge)/(532-jawEdge))
  root+=wrist*(1-smooth(532,565,y))*(1-root)
 }
 const upper=1-smooth(720,1860,y)
 const ribs=Math.exp(-((y-708)**2)/162000)
 const jaw=smooth(390,485,y)*smooth(548,491,y)*smooth(126,39,Math.abs(x-468))
 const temple=smooth(246,447,y)*(1-smooth(462,645,y))*smooth(135,203,Math.abs(a))
 const tips=loose*smooth(532,919,y)*(1-smooth(1330,1540,y))
 const lower=smooth(886,1340,y)
 // The curtain of hair and each narrow lock have different attachment points.
 const lockX=x<450?(i>=2?304-.17*(y-508):283):613+.24*(y-470)
 const strand=smooth(348,538,y)*smooth(i===3||i<2?673:817,567,y)*smooth(61,15,Math.abs(x-lockX))
 const frontL=1-smooth(376,414,x),frontR=smooth(421,458,x)
 return {suit1:i===2,x,y,a,b,palm,root,upper,ribs,jaw,side,temple,tips,strand,lower,frontL,frontR}
}
// Three weighted bang sections and one chain per side (temple, length and tip).
// The locks over the shoulders respond sooner than the hair behind the arms.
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
function transform(p,h){
 const cos=Math.cos(p.tilt*rad),sin=Math.sin(p.tilt*rad)
 return ({suit1,x,y,a,b,palm,root,upper,ribs,jaw,side,temple,tips,strand,lower,frontL,frontR},out,j=0,fringe=0)=>{
  const k=side<0?3:6
  const mid=h[k+1]+(h[k+2]-h[k+1])*lower
  const flow=h[k]*temple+tips*mid+strand*h[side<0?9:10]
  const bang=fringe*(h[1]+(h[0]-h[1])*frontL+(h[2]-h[1])*frontR)
  // Manual nod can be combined with idle offsets. Ease the extra travel
  // at the bottom of that range so the chin never folds into the finger.
  const nod=(suit1&&p.nod>8?8+1.6*Math.tanh((p.nod-8)/1.6):p.nod)*root
  const rx=suit1?a-19:a
  out[j]=x+root*(rx*(cos-1)-b*sin)+p.sway*upper+p.breath*ribs*a*.009+flow+bang
  out[j+1]=y+root*(rx*sin+b*(cos-1))+nod-7*p.breath*upper+3.5*p.open*jaw+side*flow*.105-Math.abs(bang)*.15
  if(palm){
   out[j]+=palm*(x+p.sway-.48*p.breath-out[j])
   out[j+1]+=palm*(y-7*p.breath-out[j+1])
  }
  return out
 }
}
// Suit 01. Cut out the part of the index that overlaps the cheek and
// restore the jaw underneath from the registered suit 02 portrait.
function separateIndex(pose,cleanJaw){
 const make=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h})
 const base=make(1280,3120),g=base.getContext('2d')
 g.drawImage(pose,0,0)
 const finger=make(60,114),f=finger.getContext('2d')
 // (370,444) in the rig, (570,444) in the base texture.
 const silhouette=new Path2D('M15 112 Q22 92 21 66 Q21 39 17 13 Q16.6 10 20 11.6 C28 14 32 21 37 35 Q43 58 40 85 L35 112 Z')
 f.clip(silhouette)
 f.drawImage(pose,-570,-444)
 const patch=make(60,114),m=patch.getContext('2d')
 m.drawImage(cleanJaw,-570,-444)
 m.globalCompositeOperation='destination-in'
 function feather(x,y,stops){
  const gradient=m.createLinearGradient(0,0,x,y)
  for(const [t,v] of stops)gradient.addColorStop(t,'rgba(0,0,0,'+v+')')
  m.fillStyle=gradient;m.fillRect(0,0,60,114)
 }
 feather(60,0,[[0,0],[.21,1],[.76,1],[1,0]])
 feather(0,114,[[0,0],[.075,1],[.73,1],[.90,0]])
 g.drawImage(patch,570,444)
 return {base,finger}
}
class JihyunRig{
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
  // Subdivide just the contact region. Keep the original UVs at every
  // existing vertex and add rows that land exactly on the hand boundary.
  const detail=this.i===2&&w===1280
  function axis(start,size,count,from,to){
   const positions=[]
   for(let i=0;i<count;i++){
    const value=start+size*i/count
    positions.push(value)
    if(detail&&value>=from&&value<to)positions.push(value+4,value+8,value+12)
   }
   positions.push(start+size)
   return positions
  }
  const xs=axis(x,w,n,312,600),ys=axis(y,h,m,432,576)
  n=xs.length-1;m=ys.length-1
  let indices=[],weights=[],vertices=new Float32Array((n+1)*(m+1)*4)
  for(let v=0;v<=m;v++)for(let u=0;u<=n;u++){
   let id=weights.length,xx=xs[u],yy=ys[v]
   let bone=binding(xx,yy,this.i)
   bone.fringe=fringe?smooth(239,367,yy)*(1+.33*smooth(490,535,xx)):0
   weights.push(bone)
   vertices[id*4+2]=(xx-x)/w;vertices[id*4+3]=(yy-y)/h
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
  if(i===2)keys.push('b3')
  const imgs=await Promise.all(keys.map(k=>{let img=new Image();img.src=textures[k];return img.decode().then(()=>img)}))
  if(this.request!==i)return
  let gl=this.gl
  if(this.layers)for(let t of this.layers){gl.deleteTexture(t.texture);gl.deleteBuffer(t.buffer)}
  this.i=i
  this.drawFace=art((w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h}),imgs[2])
  const split=i===2?separateIndex(imgs[0],imgs[3]):null
  if(split)imgs[0]=split.base
  this.layers=[this.mesh(-200,0,1280,3120,80,195,imgs[0]),this.mesh(270,200,360,280,24,20,this.sheet),this.mesh(290,120,320,280,48,36,imgs[1],true)]
  if(split){
   const layer=this.mesh(370,444,60,114,1,1,split.finger)
   for(const bone of layer.weights)bone.palm=1
   this.layers.push(layer)
  }
 }
 render(p,dt,wind,view){
  if(!this.layers)return
  p={...rest,...p}
  this.hair.step(dt,p,wind)
  const gl=this.gl,g=this.pen,fn=this.fn=transform(p,this.hair.x)
  g.setTransform(2,0,0,2,-540,-400);g.clearRect(270,200,360,280)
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
