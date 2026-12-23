'use strict';
// All coordinates are in the pose's drawing space. Parameters are continuous.
const eyes={relaxed:[1,1,0,0],normal:[1.05,1.05,0,-.5],soft:[.7,.7,.17,0],wide:[1.11,1.11,0,0],happy:[0,0,.79,0],wink:[0,.94,.88,0],shut:[0,0,0,0],down:[.64,.64,0,4]}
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
const offsets=Y?[[-2,4],[-2,4],[0,0],[0,0],[0,0]]:[[-2,16],[-2,15],[0,2],[0,1],[0,0]]
const irisCenters=Y?[[190,155,21,22],[328,148,21,22]]:[[203,250,21,25],[336,224,22,26]]
// Original lid and wing coordinates, measured separately for each eye.
const lids=[
 [[151,158,158],[154,154,165],[159,150,170],[166,146,173],[177,141.5,174],[189,140,173],[201,141,171],[207,143,169],[214,147,163],[221,152,152]],
 [[293,149,149],[299,143,156],[306,139,161],[313,136,163],[326,132,164],[337,132,165],[349,136,164],[357,140,162],[362,143,158],[365,147,153],[366,149,149]]
]
// Cubic control points: x, y, ink height above the closed seam.
const fans=[
 [[221,152,0],[218,142,1,200,129,4,181,131,5],
 [174,131,5,168,128,7,163,126,9],[165,130,6,167,131,5,169,132,5],
 [161,135,5,154,135,6,149,131,11],[150,135,7,152,138,6,154,139,5],
 [150,142,5,144,144,6,136,143,10],[139,145,7,143,146,5,144,147,4],
 [140,150,4,134,151,4,127,153,6],[132,152,3,137,153,3,140,153,2],
 [139,156,1,138,158,1,139,161,0],[146,165,0,154,169,0,159,170,0],
 [155,166,0,152,162,0,151,158,0]],
 [[293,149,0],[300,132,2,319,124,5,335,124,5],
 [341,124,5,345,120,8,348,116,11],[347,120,7,346,122,6,345,123,5],
 [353,124,5,361,124,6,366,120,11],[365,123,8,362,125,6,361,127,5],
 [367,130,5,375,133,6,382,131,10],[380,134,7,377,136,6,376,136,5],
 [380,140,5,385,142,5,388,142,7],[379,148,3,367,155,1,359,160,0],
 [363,156,0,366,152,0,366,149,0]]
]
function lidSample(table,x,col){
 let k=1
 while(k<table.length-1&&x>table[k][0])k++
 const a=table[k-1],b=table[k],l=table[Math.max(0,k-2)],r=table[Math.min(k+1,table.length-1)]
 const w=b[0]-a[0],t=clamp((x-a[0])/w)
 return a[col]+(b[col]-a[col])*t*t*(3-2*t)+w*t*(1-t)*((1-t)*(b[col]-l[col])/(b[0]-l[0])-t*(r[col]-a[col])/(r[0]-a[0]))
}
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
  g.save();g.globalCompositeOperation='source-atop'
  const amber=g.createRadialGradient(0,0,8,0,0,22)
  amber.addColorStop(0,'#ffba7200');amber.addColorStop(.68,'#ffc38935');amber.addColorStop(1,'#ffc08000')
  g.fillStyle=amber;g.beginPath();g.moveTo(-17,7);g.quadraticCurveTo(0,22,17,6);g.quadraticCurveTo(1,30,-17,7);g.fill()
  g.restore()
  g.beginPath();g.ellipse(0,0,w-.3,h-.3,0,0,7);g.strokeStyle='#411825af';g.lineWidth=1.3;g.stroke()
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
   if(show('brows')||part==='browVeil'){
    if(part==='browVeil')g.globalAlpha=.32
    const x=ix-6,y=Y?(s?83:91):(s?143:165)
    if(part==='browVeil'&&s)continue
    g.save();g.translate(x,y+p.rise+dir*p.asym-q('brow'));g.rotate(dir*(p.slope+q('arch'))*.022+(Y?(s?.11:-.24):(s?.15:-.38)))
    g.scale(dir,1)
    const pigment=g.createLinearGradient(-45,0,38,0)
    pigment.addColorStop(0,Y?'#40213666':'#8034327d');pigment.addColorStop(.67,Y?'#57313fdb':'#993e3cf0');pigment.addColorStop(1,Y?'#59303c90':'#943638b5')
    fill('M-42 5 Q4 -8 39 1 Q40 4 34 4 Q0 -3 -42 5Z',pigment)
    fill('M-38 4 Q-5 -5 26 0 Q-7 -4 -38 4 M4 1 Q23 -1 37 3 Q22 1 4 1','#34132272')
    g.restore()
   }
   if(!show('eye_'+side))continue
   const open=clamp(p[s?'right':'left'],0,1.24),blink=clamp(1-open)
   const curve=clamp(p.arc+q('curve'),-1,1)
   const table=lids[s],left=table[0][0],right=table.at(-1)[0],span=right-left
   function warp(x,y,upper,height=0){
    const t=clamp((x-left)/span),wt=4*t*(1-t),outside=s?t:1-t
    const seam=iy+5-(t-.5)*3+(6.7-14*curve)*wt
    const lid=upper?q('lid'):q('lower')
    const tip=clamp(x,left,right)
    return [x+(tip-x)*blink*.52,seam+(y-seam)*open-height*blink-q('corner')*outside**2-lid*wt*open]
   }
   function edge(t,upper){
    const x=left+t*span
    return warp(x,lidSample(table,x,upper?1:2),upper)
   }
   const upper=new Path2D(),both=new Path2D(),low=new Path2D()
   for(let n=0;n<=48;n++){
    const a=edge(n/48,true),b=edge(n/48,false)
    upper.lineTo(...a);both.lineTo(...a);low.lineTo(...b)
   }
   for(let n=48;n>=0;n--)both.lineTo(...edge(n/48,false))
   both.closePath()
   if(open>.02){
    g.save();g.clip(both)
    const white=g.createLinearGradient(ix-40,iy,ix+40,iy)
    white.addColorStop(0,'#deb4b4');white.addColorStop(.25,'#fff9fa');white.addColorStop(.74,'#fff9fa');white.addColorStop(1,'#eac2bc')
    g.fillStyle=white;g.fill(both)
    const cx=ix+p.look+q('gazeX'),cy=iy+p.dy+p.lookY+q('gazeY'),k=p.iris
    g.drawImage(iris[s],cx-24*k,cy-28*k,48*k,56*k)
    if(p.shine<1){g.save();g.globalAlpha=1-p.shine;glow(cx+(s?-1:2)*k,cy-11*k,10,11,'#462331');g.restore()}
    g.strokeStyle='#4e223927';g.lineWidth=14;g.stroke(upper)
    g.strokeStyle='#44182830';g.lineWidth=6;g.stroke(upper)
    g.restore()
    g.save();g.globalAlpha=smooth(.08,.64,open)
    const water=g.createLinearGradient(left,0,right,0)
    water.addColorStop(s?0:1,'#96344200');water.addColorStop(.49,'#622132c2');water.addColorStop(s?1:0,'#85344667')
    g.lineWidth=1.25;g.strokeStyle=water;g.stroke(low)
    for(const [u,w,h] of (s?[[.13,5,2],[.18,3,3],[.24,4,2],[.34,2,3]]:[[.14,4,3],[.19,3,3],[.23,3,2],[.29,2,3],[.36,1,2]])){
     const [x,y]=edge(s?1-u:u,false)
     const tip=x-dir*w
     fill(`M${x-dir*.9} ${y-.35} Q${x-dir*w*.62} ${y+h*.75} ${tip} ${y+h+.45} Q${x-dir*w*.28} ${y+h*.64} ${x+dir*1.25} ${y}Z`,'#531e30d6')
    }
    g.restore()
   }
   const color=g.createLinearGradient(left,0,right,0)
   color.addColorStop(s?0:1,'#763344');color.addColorStop(.42,'#180a16');color.addColorStop(s?1:0,'#340f1d')
   const band=new Path2D()
   for(const segment of fans[s]){
    const pts=[]
    for(let j=0;j<segment.length;j+=3)pts.push(...warp(segment[j],segment[j+1],true,segment[j+2]))
    if(pts.length===2)band.moveTo(...pts)
    else band.bezierCurveTo(...pts)
   }
   for(let n=0;n<=48;n++)band.lineTo(...edge(s?1-n/48:n/48,true))
   band.closePath();g.fillStyle=color;g.fill(band)
   g.save();g.globalAlpha=p.foldOpacity*(.24+.76*clamp(open))
   const fold=new Path2D()
   const foldPoints=s?[[292,132],[303,118],[331,110],[358,122]]:[[150,138],[169,118],[199,120],[218,138]]
   const pts=foldPoints.flatMap(([x,y])=>warp(x,y-q('fold'),true,19+q('fold')))
   fold.moveTo(...pts.slice(0,2));fold.bezierCurveTo(...pts.slice(2))
   const pigment=g.createLinearGradient(left,0,right,0)
   pigment.addColorStop(0,'#a0525520');pigment.addColorStop(.5,'#70283ae0');pigment.addColorStop(1,'#9f505530')
   g.strokeStyle=pigment;g.lineWidth=1.45;g.stroke(fold);g.restore()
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
// Trace in face coordinates. The top wire is much finer than the lower rim.
function spectacles(g,part='all',reflection=0,style=0){
 const show=k=>part==='all'||part===k
 const paths=style===1?[
  ['M136 161 C136 135 158 124 188 124 C221 124 242 137 242 161','M242 161 C242 184 220 202 190 202 C158 202 136 187 136 161'],
  ['M274 159 C273 134 295 118 326 118 C357 118 379 130 379 151','M379 151 C379 177 356 195 325 196 C294 197 275 183 274 159']
 ]:style===2?[
  ['M136 161 C134 136 133 127 145 125 Q190 118 230 126 Q243 128 242 160','M242 160 C241 184 235 190 220 192 Q180 198 154 192 Q138 190 136 161'],
  ['M274 158 C272 132 275 125 286 122 Q332 112 371 119 Q382 120 379 151','M379 151 C376 180 373 184 360 186 Q323 193 291 186 Q275 184 274 158']
 ]:style===3?[
  ['M136 161 C135 142 138 128 160 125 Q199 120 227 130 Q243 135 242 162','M242 162 C240 186 224 196 200 198 Q142 203 136 161'],
  ['M274 158 C272 136 287 126 312 121 Q344 114 367 122 Q381 126 379 151','M379 151 C375 182 355 191 323 192 Q277 193 274 158']
 ]:[
  ['M136 161 C138 139 157 130 183 130 C215 130 243 140 242 163',
   'M242 163 C241 193 222 214 189 214 C156 215 138 197 136 161'],
  ['M274 158 C274 138 299 127 325 124 C357 121 377 131 379 148',
   'M379 148 C376 181 358 207 321 207 C290 206 275 187 274 158']
 ]
 const wire=paths.map(([a,b])=>new Path2D(a+b.slice(b.indexOf(' C'))+'Z'))
 const bridge=new Path2D('M242 159 Q257 153 274 158 L274 164 Q257 157 242 165Z')
 const arms=new Path2D('M122 156 Q128 160 137 158 L138 171 L125 170 Q122 169 122 156Z M379 151 L389 150 Q397 144 404 141 Q396 149 390 162 L378 164Z')
 function stroke(path,color,w){g.strokeStyle=color;g.lineWidth=w;g.stroke(path)}
 g.save();g.lineJoin='round';g.lineCap='round'
 const gold=style===1,dark=style===2,bare=style===3
 const span=new Path2D('M242 162 C251 154 263 153 274 159')
 const alloy=g.createLinearGradient(0,118,0,202)
 for(const [t,col] of [[0,'#88604f'],[.19,'#efd6a6'],[.42,'#a16b4a'],[.67,'#edcca0'],[1,'#9e6851']])alloy.addColorStop(t,col)
 if(show('shadow')){
  g.save();g.translate(.65,3)
  for(const path of wire)stroke(path,bare?'#8e5d6011':'#a1455422',gold?2.2:4)
  stroke(style?span:bridge,'#a1455429',style?2.8:2.2);g.restore()
 }
 if(show('lenses'))for(const path of wire){
  g.save();g.clip(path)
  const light=g.createLinearGradient(0,114+reflection,24,215+reflection)
  for(const [t,v] of [[0,'#fff8ef22'],[.26,'#fffbf603'],[.68,'#f8d7d900'],[1,'#ffedea16']])light.addColorStop(t,v)
  g.fillStyle=light;g.fill(path)
  g.translate(1.2*reflection,.48*reflection)
  g.fillStyle='#fff7e728'
  g.fill(new Path2D('M149 175 Q151 186 161 192 Q153 183 149 175 M285 167 Q287 181 295 185 Q288 176 285 167'))
  g.restore()
 }
 if(show('frame')||part==='arms'){
  if(style){
   const temples=new Path2D('M122 159 L137 162 M379 153 L389 151 L404 142')
   stroke(temples,dark?'#241e2c':'#5f3941',dark?8:4)
   stroke(temples,gold?alloy:dark?'#49414e':'#c7afb0',dark?4:2.5)
  }else{
  g.fillStyle='#734c56';g.fill(arms);stroke(arms,'#442532',1.55)
  stroke(new Path2D('M124 158 Q128 161 135 160 M380 153 L389 152'),'#dea492',1.5)
  }
 }
 if(show('frame')||part==='pads'){
  // Match both pad arms to the slope of the bridge. No wires across the lenses.
  for(const side of [-1,1]){
   g.save();g.translate(258,160.5);g.rotate(-.093);g.scale(side,1)
   const arm=new Path2D('M16 2 Q12 3 11.5 7')
   stroke(arm,'#67323c98',1.6)
   stroke(arm,gold?'#f2d19f':'#ddafa3',.78)
   const pad=new Path2D('M11 5 C13 5 14 12 13 14 C11 15 9 10 9.5 7 Q10 5 11 5Z')
   g.fillStyle='#fff0df5c';g.fill(pad);stroke(pad,'#9b57564a',.88)
   g.restore()
  }
 }
 if(show('frame')||part==='bridge'){
  if(style){
   stroke(span,dark?'#26202e':'#623c44',dark?6:3.6)
   stroke(span,gold?alloy:dark?'#554350':'#dbc7bb',dark?2.5:1.9)
  }else{
  g.fillStyle='#905358';g.fill(bridge);stroke(bridge,'#4d1c30',1.65)
  stroke(new Path2D('M243 160 Q257 155 273 159'),'#e4a596',1.3)
  }
 }
 if(show('frame')||part==='rims'){
  if(style){
   for(const path of wire){
    stroke(path,bare?'#79566760':dark?'#271e2b':'#724439',bare?.88:dark?5.1:2.6)
    if(!bare)stroke(path,gold?alloy:'#443545',gold?1.45:2.6)
   }
   for(const [x,y] of [[137,161],[242,162],[274,159],[378,153]]){
    g.fillStyle=dark?'#e0bc9e':'#755058';g.beginPath();g.ellipse(x,y,dark?2.3:2.1,dark?1.1:2.1,0,0,7);g.fill()
    g.fillStyle='#ffe6c9';g.fillRect(x-1,y-1.2,1.6,1)
   }
   g.restore();return
  }
  const metal=g.createLinearGradient(0,149,0,216)
  for(const [t,v] of [[0,'#663040'],[.32,'#964f55'],[.67,'#522637'],[.9,'#78404d'],[1,'#59273b']])metal.addColorStop(t,v)
  for(const [a,b] of paths){
   const top=new Path2D(a),low=new Path2D(b)
   const tint=g.createLinearGradient(133,0,380,0)
   for(const [pos,col] of [[0,'#502131aa'],[.18,'#592136e6'],[.56,'#542236e0'],[.73,'#642333ad'],[.96,'#43162844']])tint.addColorStop(pos,col)
   stroke(top,tint,1.65)
   g.save();g.translate(0,-1.05);stroke(top,'#a86e7044',.85);g.restore()
   stroke(low,'#451525',4.7);stroke(low,metal,3)
   g.save();g.translate(0,-.8);stroke(low,'#edb7a381',.85);g.restore()
  }
 }
 g.restore()
}
