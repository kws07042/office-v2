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
const poses=['underwear_pose01','underwear_pose02']
const maps=[{"n":"ria_casual_pose01_everyday.png","i":2,"pivot":[540,294],"pins":[[339,301,82,87],[607,641,64,48]],"hair":[[664,474,96,130]],"d":"ria","k":0,"err":8.48,"a":1.0078125,"b":0.0018028846153846155,"x":-1.5447716346153846,"y":2.0600961538461537},{"n":"ria_office_pose01_everyday.png","i":3,"pivot":[536,288],"pins":[[357,350,52,59],[700,820,48,56]],"hair":[[692,466,77,148],[397,487,53,112]],"d":"ria","k":0,"err":9.5,"a":1.0093149038461537,"b":-0.0022536057692307695,"x":-2.018629807692288,"y":-5.196664663461504}]
const chinY=i=>590+offsets[i][1]
// Each rail tracks the centre of one hanging curl from temple to free end.
const curls=[
 [[[455,266],[567,277],[680,296],[740,252],[792,269]],[[451,534],[564,512],[678,498],[743,532],[793,488]]],
 [[[455,266],[567,277],[680,296],[740,252],[792,269]],[[451,534],[564,512],[678,498],[743,532],[793,488]]],
 [[[455,266],[570,274],[676,285],[732,243],[792,260]],[[451,533],[568,519],[689,520],[728,572],[779,523],[812,538]]],
 [[[455,266],[570,269],[663,287],[735,266],[785,302],[826,296]],[[451,542],[568,526],[687,521],[738,555],[795,507],[836,529]]],
 [[[455,264],[570,273],[676,282],[731,239],[793,257]],[[451,532],[568,514],[685,516],[728,562],[778,507],[813,530]]]
]
class Hair{
 constructor(){this.x=new Float32Array(18);this.v=new Float32Array(18);this.goals=new Float32Array(18)}
 step(dt,p,wind){
  const n=Math.ceil(dt*120)
  if(n<1)return
  const d=dt/n,x=this.x,v=this.v,g=this.goals,w=[16,14,17,12,8.3,6.4,11,7.9,6,10.2,10.8,10.6,9.1,11.8]
  const stiff=clamp(p.spring??1,.6,1.6),damp=clamp(p.damping??.78,.52,1.2)
  const a=p.tilt,t=p.hair||0,f=wind*(p.wind??1),bias=p.nod*.08
  for(let j=0;j<n;j++){
   const front=a*.42+t*.16
   g[0]=clamp(front+f*.28+p.bangL,-9,9)
   g[1]=clamp(front*.68+f*.16+p.bangC,-7.5,7.5)
   g[2]=clamp(front*.93+f*.32+p.bangR,-8.5,8.5)
   for(let s=0;s<2;s++){
    const k=s?6:3,side=s?'R':'L',dir=s?1:-1
    g[k]=clamp(-a*.55+t*.36+f*(s?.54:.67)+dir*bias+p['temple'+side],-18,18)
    g[k+1]=clamp(x[k]*.84+t*.32+f*(s?.9:.78)+p['length'+side],-29,29)
    g[k+2]=clamp(x[k+1]*.93+f*.78+dir*bias*2+p['tip'+side],-37,37)
    const mid=14+2*s
    g[9+s]=clamp(x[k]*.42+f*.18+p['lock'+side],-13,13)
    g[mid]=clamp(.58*x[9+s]+.16*x[k+1]+.15*f,-7,7)
    g[mid+1]=clamp(1.1*x[mid]+.12*x[k+2]+.15*f,-10,10)
   }
   // A lighter second joint per lock trails the driven upper section.
   for(let k=0;k<3;k++){
    const follow=x[k]-v[k]*.028
    g[11+k]=clamp(follow*1.18+f*(.38+.09*k)-bias*.36,-11,11)
   }
   for(let k=0;k<18;k++){
    const speed=(k<14?w[k]:k%2?7.4:9.2)*stiff
    v[k]+=((g[k]-x[k])*speed*speed-2*damp*speed*v[k])*d
    x[k]+=v[k]*d
   }
  }
 }
}

function fringeWeight(x,y,i){
 const u=x-140-offsets[i][0],v=y-200-offsets[i][1]
 // Keep full travel down to the drawn points. Fade in transparent padding.
 const end=240-20*smooth(170,207,u)-11*smooth(242,335,u)
 return smooth(45,178,v)*smooth(128,164,u)*smooth(379,339,u)*smooth(end+20,end-2,v)
}
// Body points are in the 2080 x 3120 stage. Face and fringe grids are mapped from their own authoring space.
function register(m,x,y){if(m.d==='yujin')y+=25
 return [m.a*x-m.b*y+2*m.x,m.b*x+m.a*y+2*m.y]}
'use strict'
// Measured on the 1040 x 1560 v006 source, relative to (340, 260).
// Rows trace the free area between the arms, side locks and underband.
const bustProfiles=[
 {center:217,top:60,low:243,gain:.93,rows:[[60,157,294],[110,139,308],[162,110,323],[210,119,308],[246,134,294]]},
 {center:232,top:71,low:242,gain:.85,rows:[[71,181,286],[110,155,307],[165,153,329],[210,152,315],[244,152,296]]},
 {center:177,top:116,low:268,gain:1,rows:[[115,154,219],[141,120,261],[165,90,276],[206,76,286],[249,106,258],[269,124,243]]},
 {center:171,top:116,low:261,gain:.98,rows:[[116,156,205],[139,117,236],[163,82,274],[202,72,290],[238,95,271],[261,111,250]]},
 {center:153,top:78,low:250,gain:1.02,rows:[[78,145,222],[111,116,250],[140,81,261],[168,61,269],[208,75,261],[250,97,246]]},
 {center:208,top:92,low:253,gain:.96,rows:[[92,149,210],[111,132,242],[138,112,272],[175,99,302],[210,114,289],[252,137,268]]},
 {center:188,top:63,low:261,gain:.97,rows:[[63,129,255],[98,111,269],[132,90,291],[168,74,302],[203,87,291],[253,113,270]]},
 {center:184,top:65,low:234,gain:.67,rows:[[65,115,252],[103,101,262],[136,86,282],[173,81,294],[199,87,281],[217,108,255],[234,118,199]]}
]
function bustWeights(id,x,y,hold){
 const {center,top,low,rows}=bustProfiles[id]
 x-=340;y-=260
 if(y<=top||y>=low)return null
 let k=1
 while(k<rows.length-1&&rows[k][0]<y)k++
 const [y0,l0,r0]=rows[k-1],[y1,l1,r1]=rows[k],a=clamp((y-y0)/(y1-y0))
 const left=l0+(l1-l0)*a,right=r0+(r1-r0)*a
 if(x<=left||x>=right)return null
 const side=smooth(center-36,center+36,x)
 const edge=smooth(0,36,x-left)*smooth(0,36,right-x)
 const lift=smooth(top,top+77,y)*smooth(low,low-56,y)
 const bridge=1-.22*smooth(34,0,Math.abs(x-center))
 const w=edge*lift*bridge*smooth(.93,.35,hold)
 return w>0?[w*(1-side),w*side]:null
}
const bustDefaults={bust:100,elasticity:100,decay:72}
class BustSpring{
 constructor(){this.reset()}
 reset(){this.last=null;this.x=[0,0,0,0];this.v=[0,0,0,0]}
 // Follow rib motion with a short inertial lag. No autonomous oscillation.
 step(dt,p,settings,id){
  const gain=clamp(settings.bust,0,200)*.01*bustProfiles[id].gain
  if(!gain){this.reset();return [0,0,0,0]}
  const next=[p.sway,p.breath,p.nod,p.tilt]
  if(!this.last||dt>.13||this.id!==id){
   this.reset();this.last=next;this.id=id
  }
  const count=Math.ceil(dt*120)
  if(count>0){
   const ds=dt/count,last=this.last,delta=next.map((z,i)=>(z-last[i])/count)
   const rate=Math.sqrt(clamp(settings.elasticity,55,150)/100)
   const damp=clamp(settings.decay,50,110)*.01
   for(let j=1;j<=count;j++){
    const b=last[1]+j*delta[1],t=last[3]+j*delta[3]
    for(let k=0;k<4;k++){
     const sign=k<2?-1:1,vertical=k%2
     const w=(vertical?13.6:11.9)*rate*(1+sign*.023)
     const aim=vertical?-4.45*b+sign*.153*t:.90*sign*b+.18*t
     const lag=vertical?5.4*delta[1]-.20*delta[2]:-.46*delta[0]-.16*delta[3]
     let x=this.x[k]+lag,v=this.v[k]
     v+=(w*w*(aim-x)-2*w*damp*v)*ds
     this.v[k]=v;this.x[k]=x+ds*v
    }
   }
   this.last=next
  }
  return this.x.map((z,k)=>{const max=k%2?11:8;return max*Math.tanh(gain*z/max)})
 }
}



function riaHold(j,x,y){
 // Quarter-scale landmarks relative to the 1400-wide portrait crop.
 const u=(x+320)/4,t=y/4
 if(j===3){
  const palm=smooth(119,111,u)*smooth(136,147,t)*smooth(216,184,t)
  const fore=smooth(22,12,Math.abs(u-85-.32*(t-206)))*smooth(159,190,t)*smooth(301,284,t)
  return Math.max(palm,fore)
 }
 // Arm on the hair side of the bent arm.
 const axis=t<261?234+.61*(t-190):278-.80*(t-261)
 return smooth(168,190,t)*smooth(325,306,t)*smooth(33,19,Math.abs(u-axis))
}
function bindNew(m,x,y,fringe=0,overlay=false){
 const v=bindBody(m,x,y,fringe,overlay)
 if(!overlay){
  const free=1-riaHold(m.i,x,y)
  v.root*=free;v.temple*=free;v.lock*=free;v.tips*=free;v.ribs*=free
  if(v.bust)v.bust=v.bust.map(z=>z*free)
 }
 return v
}
function bindBody(m,x,y,fringe=0,overlay=false){
 const X=(x+660)/2,Yp=y/2,[cx,cy]=m.pivot,dx=X-cx,dy=Yp-cy,D=Math.abs(dx),sgn=dx<0?-1:1,j=m.i
 const area=([u,v,w,h],r=1.55)=>smooth(r,.9,Math.hypot((X-u)/w,(Yp-v)/h))
 const hold=Math.max(0,...m.pins.map(q=>area(q,j===4?2.03:j===5||j===0?1.88:1.55)))
 const upper=1-smooth(415,995,Yp)
 const side=smooth(48,125,D)
 // Align the skull with the rigid expression layers and release rotation at
 // the nape before it reaches the collarbones. The jaw moves as a unit.
 const wide=smooth(51,119,D)
 const cap=smooth(56+19*wide,9-60*wide,dy)
 const face=smooth(105,66,D)*smooth(27,-5,dy)
 const cheek=smooth(-7,-47,dy)*smooth(117,77,D)
 let preserve=hold
 if(j===4)preserve*=smooth(176,230,Yp)*smooth(504,456,X)
 if(j===0||j===5)preserve*=smooth(239,306,Yp)
 let root=Math.max(face,cheek,cap)*(1-preserve)
 let rx=dx,ry=dy
 const jaw=smooth(-36,0,dy)*smooth(35,12,dy)*smooth(48,10,D)*(1-preserve)
 let grip=0,wx=0,wy=0,hand=0
 if(j===6){
  // Keep the hinge, thumb and index on the same transform. Taper along
  // the forearm, leaving the shoulder socket on the breathing layer.
  const roll=clamp(Yp-232,0,130)*.68
  grip=smooth(414,245,Yp)*smooth(487-roll,441-roll,X)
  const palm=smooth(280,243,Yp)*smooth(484,462,X)
  root=Math.max(root,grip,palm)
  const forearm=smooth(254,364,Yp)*grip
  rx+=forearm*(-99-rx);ry+=forearm*(17-ry)
  wx=(X-465)*2;wy=(Yp-185)*2
  hand=grip*smooth(461,420,X)
 }else if(j===1){
  // Transport the hand by the displacement of its contact point. Allow
  // just a fraction of the skull angle through to the fingers and wrist.
  grip=smooth(456,315,Yp)*smooth(407,466,X)*smooth(609,569,X)*(1-smooth(337,410,Yp)*smooth(475,535,X))
  const contact=grip*smooth(238,311,Yp)
  rx+=contact*(-9-rx)*.86;ry+=contact*(6-ry)*.86
  root=Math.max(root,grip)
 }else if(j===7){
  wx=(X-553)*2;wy=(Yp-510)*2
  hand=area([595,517,48,26],2.15)*.44
 }
 if(!overlay){
  const release=(1-grip)*smooth(1,50,dy)
  const shoulder=smooth(70,142,D)*smooth(18,63,dy)*(1-grip)
  root*=1-shoulder*.92
  ry*=1-.83*release
  rx*=1-.33*release
 }




 let ribs=smooth(16,103,dy)*smooth(585,432,Yp)*smooth(176,95,D)*(1-Math.max(hold,grip))
 let tip=Math.max(0,...m.hair.map(q=>area(q,1.41)))*smooth(92,184,D)
 const free=(1-hold)*(1-grip)*(j===4&&dx<0?smooth(-5,118,dy)*.59+.41:1), temple=smooth(71,106,D)*smooth(-166,-67,dy)*smooth(119,0,dy)
 let rail=0
 if(j===2||j===3){let z=dx<0?-73:54;rail=smooth(31,10,Math.abs(dx-z))*smooth(-78,-20,dy)*smooth(120,72,dy)}
 if(j===4||j===5)rail=smooth(34,10,Math.abs(dx+88))*smooth(-54,6,dy)*smooth(207,93,dy)
 if(j<=1)rail=smooth(29,7,Math.abs(dx+123))*smooth(-60,12,dy)*smooth(156,70,dy)
 if(j>=6){tip=smooth(57,99,D)*smooth(-99,-13,dy)*smooth(57,18,dy);rail=tip*.58}
 const k=sgn<0?3:6,bl=smooth(-3,-55,dx),br=smooth(1,50,dx)
 // Keep strands on the outside of the cheeks. Taper before pinned hands and sleeves.
 const cheekEdge=smooth(58,91,D)
 const follow=overlay?1:root
 return {bust:overlay?null:bustWeights(j,X,Yp,hold),x,y,rx:rx*2,ry:ry*2,dx:dx*2,dy:dy*2,root:follow,upper:overlay?1:upper,ribs:overlay?0:ribs,jaw:overlay?0:jaw,wx,wy,hand,
  k,side:sgn,temple:overlay?0:temple*.47*free*cheekEdge,lock:overlay?0:rail*.68*free*(.48+.52*cheekEdge),tips:overlay?0:tip*.73*free,lower:j>=6?smooth(-54,21,dy):smooth(72,j<2?347:285,dy),
  fringe,bl,br,arc:smooth(-126,-52,dy),grip,hold}
}
function deform(p,h){
 const s=Math.sin(p.tilt*rad),c=Math.cos(p.tilt*rad)-1,S=Math.sin((p.wrist||0)*rad),C=Math.cos((p.wrist||0)*rad)-1
 return (v,out,j=0)=>{
  const {x,y,dx,dy,root,upper,ribs,jaw,k,side,temple,lock,tips,lower,fringe,bl,br,arc,wx,wy,hand}=v
  let q=0
  if(fringe){
   const a=bl*h[0]+(1-bl-br)*h[1]+br*h[2],b=h.length>=14?bl*h[11]+(1-bl-br)*h[12]+br*h[13]:a
   q=.84*fringe*(a+(b-a)*arc)
  }
  let strand=h[k===3?9:10]
  if(h.length===18){const z=k===3?14:16;strand+=(h[z]+(h[z+1]-h[z])*lower-strand)*arc}
  const flow=(temple*h[k]+lock*strand+tips*(h[k+1]+(h[k+2]-h[k+1])*lower))*.78
  out[j]=x+root*(v.rx*c-v.ry*s+(p.neck||0))+p.sway*upper+p.breath*ribs*dx*.008+q*(1+c)+flow+hand*(wx*C-wy*S)
  out[j+1]=y+root*(v.rx*s+v.ry*c+p.nod)-7*p.breath*upper+p.open*jaw*2.65+side*flow*.081+q*s+hand*(wx*S+wy*C)
  if(v.bust&&p.bustXY){
   const [l,r]=v.bust,b=p.bustXY
   out[j]+=l*b[0]+r*b[2];out[j+1]+=l*b[1]+r*b[3]
  }
  return out
 }
}


class PortraitRig{
 constructor(canvas){
  this.canvas=canvas;this.hair=new Hair();this.i=-1
  this.sheet=document.createElement('canvas');this.sheet.width=480;this.sheet.height=400
  this.pen=this.sheet.getContext('2d')
  this.browSheet=this.sheet.cloneNode()
  this.browPen=this.browSheet.getContext('2d')
  const gl=this.gl=canvas.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false,preserveDrawingBuffer:true})
  if(!gl)throw Error('WebGL을 켠 Chrome 또는 Edge에서 열어 주세요.')
  let program=gl.createProgram()
  function shader(kind,code){
   let s=gl.createShader(kind);gl.shaderSource(s,code);gl.compileShader(s)
   if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s))
   gl.attachShader(program,s)
  }
  shader(gl.VERTEX_SHADER,'attribute vec4 pt; varying vec2 uv;uniform vec4 view;void main(){uv=pt.zw;gl_Position=vec4(((pt.xy-view.xy)/view.zw*2.-1.)*vec2(1.,-1.),0.,1.);}')
  const aa=gl.getExtension('OES_standard_derivatives')
  shader(gl.FRAGMENT_SHADER,aa?rigCoverage('img','size'):'precision highp float; varying vec2 uv;uniform sampler2D img;void main(){gl_FragColor=texture2D(img,uv);}')
  gl.linkProgram(program);gl.useProgram(program)
  this.size=gl.getUniformLocation(program,'size')
  this.pt=gl.getAttribLocation(program,'pt');this.view=gl.getUniformLocation(program,'view')
  gl.enableVertexAttribArray(this.pt);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true)
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA)
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer())
  gl.vertexAttribPointer(this.pt,4,gl.FLOAT,false,0,0)
 }
 mesh(x,y,w,h,n,m,image,part='body'){
  const gl=this.gl,texture=gl.createTexture(),buffer=gl.createBuffer()
  gl.bindTexture(gl.TEXTURE_2D,texture)
  for(const key of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,key,gl.CLAMP_TO_EDGE)
  for(const key of [gl.TEXTURE_MAG_FILTER,gl.TEXTURE_MIN_FILTER])gl.texParameteri(gl.TEXTURE_2D,key,gl.LINEAR)
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image)
  const indices=[],weights=[],vertices=new Float32Array((n+1)*(m+1)*4)
  const overlay=part!=='body'&&part!=='hand'
  for(let v=0;v<=m;v++)for(let u=0;u<=n;u++){
   const id=weights.length,xx=x+w*u/n,yy=y+h*v/m
   const [X,Yp]=overlay?register(this.map,xx,yy):[xx,yy]
   const f=part==='fringe'?fringeWeight(xx,yy,this.i):0
   weights.push(bindNew(this.map,X,Yp,f,overlay))
   vertices[id*4+2]=u/n;vertices[id*4+3]=v/m
   if(v<m&&u<n)indices.push(id,id+1,id+n+1,id+1,id+n+2,id+n+1)
  }
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,buffer)
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(indices),gl.STATIC_DRAW)
  return {tw:image.width,th:image.height,texture,buffer,weights,vertices,count:indices.length,part,cols:n,rows:m}
 }
 async pose(slot){
  if(slot===this.slot){this.request=slot;return}
  this.request=slot
  const map=maps[slot],i=map.k,keys=['base'+slot,'bangs','atlas']
  if(map.i===6)keys.push('contact')
  const imgs=await Promise.all(keys.map(async k=>{const img=new Image();img.src=textures[k];await img.decode();return img}))
  if(this.request!==slot)return
  const gl=this.gl
  if(this.layers)for(let t of this.layers){gl.deleteTexture(t.texture);gl.deleteBuffer(t.buffer)}
  this.hair=new Hair();this.slot=slot;this.map=map;this.i=i;this.bust=new BustSpring()
  this.drawFace=art((w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h}),imgs[2])
  const [x,y]=offsets[i]
  this.layers=[this.mesh(-660,0,2080,3120,200,300,imgs[0])]
  this.faceLayer=this.mesh(...[140,200,480,400],48,40,this.sheet,'face')
  this.layers.push(this.faceLayer,this.mesh(...[140+x,100+y,480,440],90,78,imgs[1],'fringe'))
  this.layers.push(this.mesh(140,200,480,400,30,25,this.browSheet,'brow'))
 }


 render(p,dt,wind,view){
  if(!this.layers)return
  p={...rest,...p}
  p.bustXY=this.bust.step(dt,p,this.morphSettings||bustDefaults,this.map.i)
  driveHair(this.hair,dt,{...p,gripping:this.map.i===6},wind,'ria')
  const gl=this.gl,g=this.pen,fn=this.fn=deform(p,this.hair.x)
  g.setTransform(1,0,0,1,-140,-200);g.clearRect(140,200,480,400)
  const bg=this.browPen
  bg.setTransform(1,0,0,1,-140,-200);bg.clearRect(140,200,480,400)
  // A faint brow tint through the pale hair keeps expression readable.
  bg.globalAlpha=browTint
  this.drawFace(bg,p,this.i,'brows')
  // The waving reference has a slightly parted smile.
  const softSmile=this.slot===0?smooth(.82,1,p.smile)*smooth(.44,0,p.open):0
  this.drawFace(g,{...p,open:p.open+.29*softSmile},this.i)
  gl.viewport(0,0,this.canvas.width,this.canvas.height)
  gl.clear(gl.COLOR_BUFFER_BIT);gl.uniform4fv(this.view,view)
  for(let layer of this.layers){
   let {vertices,weights,buffer,texture,count}=layer
   for(let k=0;k<weights.length;k++)fn(weights[k],vertices,k*4,weights[k].fringe)
   gl.bindTexture(gl.TEXTURE_2D,texture)
   if(layer===this.layers[1]||layer===this.layers[3])
    gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,layer===this.layers[3]?this.browSheet:this.sheet)
   gl.bufferData(gl.ARRAY_BUFFER,vertices,gl.DYNAMIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,buffer)
   gl.uniform2f(this.size,layer.tw,layer.th)
   gl.drawElements(gl.TRIANGLES,count,gl.UNSIGNED_SHORT,0)
  }

 }
 point(x,y,f=0){
  const [u,v]=register(this.map,x,y)
  return this.fn(bindNew(this.map,u,v,f),[])
 }
}
