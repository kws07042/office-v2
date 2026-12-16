'use strict';
// All coordinates are in the pose's drawing space. Parameters are continuous.
const eyes={relaxed:[1,1,0,0],normal:[1.08,1.08,0,-.5],soft:[.7,.7,.17,0],wide:[1.2,1.2,0,0],happy:[0,0,1,0],wink:[0,.94,1,0],shut:[0,0,0,0],down:[.64,.64,0,4]}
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

const Y=true
const offsets=Y?[[-2,4],[-1,4],[0,0],[0,0],[0,0]]:[[-2,16],[-2,15],[0,2],[0,1],[0,0]]
const irisCenters=Y?[[190,155,21,22],[328,148,21,22]]:[[203,250,21,25],[336,224,22,26]]
// Each original eye has its own lid curvature and inclination, in source pixels.
const eyeShapes=Y?[
 [[150,158],[159,143],[185,137],[207,145],[222,153],[207,169],[178,174],[160,171]],
 [[294,148],[305,136],[326,131],[351,136],[367,149],[352,164],[324,165],[304,163]]
]:[
 [[163,253],[170,235],[192,226],[214,230],[226,241],[218,268],[197,273],[171,264]],
 [[298,226],[306,207],[328,199],[351,201],[369,215],[357,242],[333,248],[311,245]]
]
function art(canvas,atlas){
 // Extend the upper iris behind the moving lid with a dark limbal ring.
 const iris=irisCenters.map(([x,y,w,h],s)=>{
  const c=canvas(96,112),g=c.getContext('2d')
  g.scale(2,2);g.translate(24,28)
  const ramp=g.createLinearGradient(0,-h,0,h)
  ramp.addColorStop(0,Y?'#231220':'#131c38');ramp.addColorStop(.56,Y?'#663631':'#30568b');ramp.addColorStop(1,Y?'#f3b381':'#94dcfa')
  g.beginPath();g.ellipse(0,0,w,h,0,0,7);g.fillStyle=ramp;g.fill()
  g.save();g.clip()
  const mask=(Y?[
   'M169 145 Q185 137 208 146 L211 168 L183 174 L169 170Z',
   'M306 138 Q324 128 347 135 L349 159 L342 165 L302 162Z'
  ]:[
   'M183 232 Q199 221 223 238 L226 261 L215 268 L198 273 L181 264Z',
   'M315 207 Q335 193 357 207 L356 239 L342 247 L317 246Z'
  ])[s]
  g.translate(-x,-y);g.clip(new Path2D(mask));g.drawImage(atlas,0,0);g.restore()
  g.beginPath();g.ellipse(0,0,w-.3,h-.3,0,0,7);g.strokeStyle=Y?'#431b26ae':'#17335bca';g.lineWidth=1.4;g.stroke()
  return c
 })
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
   if(show('brows')){
    const x=ix-6,y=Y?(s?83:91):(s?143:165)
    g.save();g.translate(x,y+p.rise+dir*p.asym-q('brow'));g.rotate(dir*(p.slope+q('arch'))*.022+(Y?(s?.11:-.24):(s?.15:-.38)))
    g.scale(dir,1)
    const pigment=g.createLinearGradient(-45,0,38,0)
    pigment.addColorStop(0,Y?'#40213666':'#8034327d');pigment.addColorStop(.67,Y?'#57313fdb':'#993e3cf0');pigment.addColorStop(1,Y?'#59303c90':'#943638b5')
    fill('M-42 5 Q4 -8 39 1 Q40 4 34 4 Q0 -3 -42 5Z',pigment);g.restore()
   }
   if(!show('eye_'+side))continue
   const open=clamp(p[s?'right':'left'],0,1.24),blink=clamp(1-open)
   const curve=clamp(p.arc+q('curve'),-1,1)
   const pt=eyeShapes[s]
   const at=(n,up)=>{
    const [x,y]=pt[n],t=(x-pt[0][0])/(pt[4][0]-pt[0][0]),bell=4*t*(1-t)
    const closed=iy+4+(s?-1:1)*(t-.5)*3+(6-18*curve)*bell
    const corner=q('corner')*(s?t:1-t)**2
    return [x,closed+(y-closed)*open-corner-q(up?'lid':'lower')*bell*open]
   }
   const [a,b,c,d,e]=[0,1,2,3,4].map(n=>at(n,true))
   const [f,h,j]=[5,6,7].map(n=>at(n,false))

   const curveTo=(a,b,c,d,e)=>'M'+a+' C'+b+' '+[c[0]-12,c[1]]+' '+c+' C'+[c[0]+12,c[1]]+' '+d+' '+e
   const lid=curveTo(a,b,c,d,e)
   const low=' C'+[f[0]+4,f[1]+3]+' '+[h[0]+10,h[1]]+' '+h+' C'+[h[0]-10,h[1]]+' '+[j[0]-4,j[1]+4]+' '+a
   const outline=lid+low+'Z'
   if(open>.015){
    g.save();g.clip(new Path2D(outline))
    g.fillStyle='#fffafa';g.fillRect(ix-70,iy-64,140,136)
    const cx=ix+p.look+q('gazeX'),cy=iy+p.dy+p.lookY+q('gazeY'),k=p.iris
    g.drawImage(iris[s],cx-24*k,cy-28*k,48*k,56*k)
    const highlightX=cx+(Y?(s?-1:2):(s?0:2))*k,highlightY=cy-(Y?11:14)*k
    if(p.shine<.99){g.save();g.globalAlpha=1-p.shine;glow(highlightX,highlightY,10,11,Y?'#462331':'#223762');g.restore()}
    g.save();g.translate(0,3);line(lid,'#4e22393a',7);g.restore()
    g.restore()

    g.save();g.globalAlpha=clamp(open*2)
    line('M'+e+low,'#84333e9c',.88)
    for(let z=0;z<4;z++){
     const t=.17+z*.083,aa=s?e:a,bb=s?f:j,x=(1-t)**2*aa[0]+2*t*(1-t)*bb[0]+t*t*h[0],y=(1-t)**2*aa[1]+2*t*(1-t)*bb[1]+t*t*h[1]
     fill('M'+x+' '+y+' q'+(-dir*3)+' 0 '+(-dir*4)+' 4 q'+(dir*2)+' -3 '+(dir*5)+' -3Z','#682439bf')
    }
    g.restore()
   }
   const thick=2.4+6.3*open
   const color=g.createLinearGradient(a[0],0,e[0],0)
   color.addColorStop(s?0:1,'#713040');color.addColorStop(.5,Y?'#1d0e1a':'#321422');color.addColorStop(s?1:0,Y?'#34111e':'#521a2c')
   const v=(pt,dy)=>[pt[0],pt[1]+dy]
   const outer=s?e:a
   const wing=[outer[0]-dir*(9+8*open),outer[1]-5-open*2]
   const start=s?a:wing,end=s?wing:e
   const top=curveTo(start,v(b,-thick),v(c,-thick),v(d,-thick),end)
   fill(top+' L'+e+' C'+d+' '+[c[0]+12,c[1]]+' '+c+' C'+[c[0]-12,c[1]]+' '+b+' '+a+'Z',color)
   g.save();g.translate(...outer);g.scale(dir,1)
   fill('M-10 -6 Q-5 -7 -9 -13 Q-2 -8 9 -12 L3 -4Z',color)
   g.restore()
   if(open>.15){
    const t=s?.65:.31,u=s?c:a,vv=s?e:c
    const px=u[0]+t*(vv[0]-u[0]),py=s?c[1]-thick+3:b[1]-thick+1
    fill('M'+px+' '+py+' q'+(-dir*5)+' -1 '+(-dir*8)+' -9 q'+(-dir*1)+' 7 '+(dir*3)+' 12Z',color)
    g.save();g.globalAlpha*=clamp(p.foldOpacity*open)
    g.translate(0,-thick-5-q('fold'));line(lid,'#a1515aa9',1.4);g.restore()
   }
  }
  if(show('mouth')){
   g.save();g.translate(Y?260:278,Y?241:328);g.rotate(Y?-.045:-.21);g.scale(p.width,1)
   const a=Y?34:32,y=-p.smile*5.5,b=-y*.89,op=p.open*27
   const top='M'+(-a)+' '+y+' Q0 '+(b-op*.7)+' '+a+' '+y
   const shape=top+' Q0 '+(b+op*1.3)+' '+(-a)+' '+y+'Z'
   glow(1,5+op*.51,34,8,'#ff7a8f58')
   if(op>.4){
    fill(shape,'#64192e');g.save();g.clip(new Path2D(shape))
    g.fillStyle='#f57c89';g.beginPath();g.ellipse(2,op*.67,26,op*.38,0,0,7);g.fill()
    if(p.width>.68)line(top,'#fff5ef',op*.33)
    g.restore()
   }
   line(shape,'#8d3344',1.1);line(top,'#5d172e',1.55)
   line('M-2 '+(4+op*.57)+' l7 -.5','#fff9f3cb',1.5);g.restore()
  }
  g.restore()
 }
}
// Independent optical layers. Coordinates are relative to the unrotated face.
function spectacles(g,part='all'){
 const show=k=>part==='all'||part===k
 const rims=[
 'M136 157 C136 136 155 128 187 128 C221 128 242 139 241 163 C240 195 219 215 187 215 C153 215 137 190 136 157Z',
 'M274 160 C271 136 293 122 325 121 C356 119 380 126 378 148 C375 183 362 205 325 207 C296 208 276 190 274 160Z'
 ].map(d=>new Path2D(d))
 const bridge=new Path2D('M241 160 Q256 151 274 158')
 const pads=new Path2D('M241 165 Q252 178 238 187 M273 162 Q265 174 277 185')
 const arms=new Path2D('M138 151 Q128 154 122 151 L124 160 Q126 163 138 163Z M377 151 L388 148 L401 140 L405 142 L388 160 L376 163Z')
 function stroke(path,color,w){g.strokeStyle=color;g.lineWidth=w;g.stroke(path)}
 g.save();g.lineJoin='round'
 if(show('shadow')){
  g.save();g.translate(1,3.2)
  for(let path of [...rims,bridge])stroke(path,'#96374933',5)
  g.restore()
 }
 if(show('lenses')){
  for(let path of rims){
   g.save();g.clip(path)
   g.fillStyle='#ffd5db0b';g.fill(path)
   let reflection=g.createLinearGradient(0,117,33,203)
   reflection.addColorStop(0,'#fff5f440');reflection.addColorStop(.35,'#fff5f400');reflection.addColorStop(1,'#fff8f61c')
   g.fillStyle=reflection;g.fill(path);g.restore()
  }
 }
 if(show('frame')||part==='arms'){
  g.fillStyle='#573342';g.fill(arms);stroke(arms,'#402436',1.3)
  stroke(new Path2D('M124 153 L136 155 M379 152 L389 149'),'#c99392',1.4)
 }
 if(show('frame')||part==='pads')stroke(pads,'#864353b0',1.9)
 if(show('frame')||part==='bridge'||part==='rims'){
  const metal=g.createLinearGradient(0,122,0,213)
  for(let [t,v] of [[0,'#ac666b'],[.28,'#552333'],[.57,'#7d3e51'],[.78,'#532939'],[1,'#a05a68']])metal.addColorStop(t,v)
  for(let path of [bridge,...rims]){
   if(part==='bridge'&&path!==bridge||part==='rims'&&path===bridge)continue
   const w=path===bridge?6:3.8
   stroke(path,'#4a1928',w+1.2);stroke(path,metal,w)
   g.save();g.translate(0,-.95);stroke(path,'#f9bbafae',.95);g.restore()
  }
 }
 g.restore()
}
