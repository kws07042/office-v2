const fs=require('fs'),{createCanvas,loadImage,Path2D}=require('@napi-rs/canvas'),sharp=require('sharp')
process.chdir(__dirname)
const Y=fs.existsSync('poses/yujin_office_pose03_neutral.png')
const poses=fs.readdirSync('poses').filter(n=>n.endsWith('.png')).sort()
const files={}
fs.mkdirSync('parts',{recursive:true})
async function save(c,k,part,web=false){
 const png=c.toBuffer('image/png')
 fs.writeFileSync('parts/'+part+'.png',png)
 const data=web?await sharp(png).webp({quality:98,alphaQuality:100,smartSubsample:true}).toBuffer():png
 files[k]='data:image/'+(web?'webp':'png')+';base64,'+data.toString('base64')
}
// Coordinates relative to (800,200) on each source portrait.
const bangs=Y?
'M139 -37 L303 -37 Q320 61 246 138 Q263 117 275 95 Q254 125 215 137 Q232 127 247 104 Q227 130 202 135 Q216 119 226 83 Q214 120 189 137 Q201 116 209 80 Q196 116 166 133 Q186 104 192 83 Q159 131 143 139 L124 57Z':
'M131 6 L332 6 Q371 76 374 196 Q340 178 307 105 L344 185 Q328 186 299 146 Q305 163 328 185 Q303 179 262 76 Q261 142 294 201 Q276 193 255 150 Q261 190 280 202 Q261 200 244 167 Q255 195 267 200 Q235 203 213 182 Q226 199 247 207 Q210 205 198 154 Q203 197 232 215 Q179 199 187 101 Q158 173 169 227 Q149 193 141 202 Q131 181 126 162Z'
function fringe(source){
 const c=createCanvas(480,440),g=c.getContext('2d')
 g.save();g.translate(0,100);g.clip(new Path2D(bangs));g.drawImage(source,-800,-200);g.restore()
 const tile=g.getImageData(0,0,480,440),d=tile.data,orig=d.slice()
 for(let y=10;y<235;y++)for(let x=120;x<375;x++){
  const j=4*((y+100)*480+x)
  if(!d[j+3])continue
  // The eyebrow on the original crosses a few locks. Sample pigment along the strand.
  const center=Y?85+.004*(x-211)**2:x>272?142+.0045*(x-317)**2:161+.008*(x-193)**2
  const slope=Y?-.38:x>265?.54:.15
  if(Math.abs(y-center)<8){
   const a=Math.round(center-8),b=Math.round(center+8)
   const k=4*((100+a)*480+Math.round(x+(a-y)*slope)),l=4*((100+b)*480+Math.round(x+(b-y)*slope))
   if(orig[k+3]&&orig[l+3]&&orig[j+1]<Math.min(orig[k+1],orig[l+1])-10)
     for(let z=0;z<3;z++)d[j+z]=orig[k+z]+(orig[l+z]-orig[k+z])*(y-a)/(b-a)
  }
 }
 for(let y=0;y<440;y++)for(let x=0;x<480;x++){
  const j=4*(y*480+x)
  const weight=Math.min(1,Math.max(0,(y-(Y?65:106))/(Y?59:68)))
  d[j+3]*=weight
 }
 g.putImageData(tile,0,0)
 g.save();g.translate(0,100);g.clip(new Path2D(bangs))
 const w=g.createLinearGradient(0,Y?49:101,0,Y?127:199)
 w.addColorStop(0,Y?'#c6b6b600':'#f4bca500')
 w.addColorStop(.42,Y?'#cfbfc0f9':'#f0ba9bfa')
 w.addColorStop(1,Y?'#b79fa6':'#e6a28c')
 g.fillStyle=w;g.fillRect(110,0,280,260)
 g.strokeStyle=Y?'#4a2c42':'#853a3d';g.lineWidth=2.55;g.lineJoin='round';g.lineCap='round';g.stroke(new Path2D(Y?
 'M301 8 Q298 88 246 138 Q263 117 275 95 Q254 125 215 137 Q232 127 247 104 Q227 130 202 135 Q216 119 226 83 Q214 120 189 137 Q201 116 209 80 Q196 116 166 133 Q186 104 192 83 Q159 131 143 139':
 'M320 98 Q365 151 374 196 Q340 178 307 105 L344 185 Q328 186 299 146 Q305 163 328 185 Q303 179 262 76 Q261 142 294 201 Q276 193 255 150 Q261 190 280 202 Q261 200 244 167 Q255 195 267 200 Q235 203 213 182 Q226 199 247 207 Q210 205 198 154 Q203 197 232 215 Q179 199 187 101 Q158 173 169 227'))
 const accents=Y?[
 'M142 135 Q140 78 161 32 Q142 82 144 133Z',
 'M168 116 Q181 102 202 52 Q186 105 168 116Z',
 'M189 131 Q206 83 218 35 Q214 79 189 131Z',
 'M202 135 Q224 92 234 23 Q228 86 202 135Z',
 'M217 137 Q257 99 273 49 Q260 102 217 137Z',
 'M245 138 Q275 96 288 38 Q278 103 245 138Z'
 ]:[
 'M169 227 Q150 164 190 66 Q153 159 169 227Z',
 'M190 76 Q184 187 221 205 Q181 186 190 76Z',
 'M233 193 Q213 176 210 109 Q214 170 233 193Z',
 'M255 155 Q267 193 294 201 Q269 193 255 155Z',
 'M289 101 Q322 176 345 185 Q324 168 289 101Z'
 ]
 g.fillStyle=Y?'#553244b3':'#88363ab8'
 for(let d of accents)g.fill(new Path2D(d))
 g.restore()
 return c
}
function clearFace(g,dx,dy,i){
 const mask=createCanvas(480,440),m=mask.getContext('2d')
 const areas=Y?[
 'M138 150 L151 65 L195 42 L292 34 Q286 66 303 65 L352 70 L372 94 L383 140 L379 167 Q366 226 322 226 L274 218 L263 181 L244 182 L236 226 Q187 239 153 219 L145 196Z',
 'M134 115 L172 116 L181 204 L139 181Z M372 141 L387 141 L395 153 L378 169 L365 165Z',
 'M225 155 L278 147 L277 183 L222 186Z',
 'M215 228 Q247 223 303 226 L295 250 Q251 260 213 248Z'
 ]:[
 'M139 190 L157 96 L220 83 L255 61 L325 56 L364 109 L374 182 L377 223 L367 261 L290 258 L276 234 L249 240 L225 277 L170 276 L142 254 L163 222Z',
 'M142 224 L187 218 L221 262 L208 281 L174 285 L154 265Z M357 193 L378 194 L378 232 L347 224Z',
 'M236 311 L319 300 L316 325 L281 344 L237 337Z'
 ]
 m.fillStyle='white'
 for(let path of areas)m.fill(new Path2D(path))
 const a=m.getImageData(0,0,480,440).data
 const tile=g.getImageData(800+dx,200+dy,480,440),d=tile.data,src=d.slice()
 for(let y=0;y<435;y++)for(let x=0;x<456;x++){
  const j=4*(y*480+x);let alpha=a[j+3]/255
  // Smooth the transition on bare skin, keeping the lash and frame masks solid.
  const onSkin=d[j]>245&&d[j+1]>166&&d[j+2]>156
  if(onSkin&&x>146&&x<374&&y>70&&y<348&&Math.abs(x-256)>12){
   const r=7
   let sum=0
   for(let v=-r;v<=r;v+=2)for(let u=-r;u<=r;u+=2)sum+=a[j+4*(u+480*v)+3]
   alpha= Math.max(alpha*.15,sum/(64*255))
  }
  if(!alpha)continue
  let left=x<251,cx=left?178:339,cy=Y?(left?190:180):(left?277:250)
  const cheek=Math.exp(-((x-cx)**2/2400+(y-cy)**2/1250))
  const shade=Math.max(0,Math.min(1,(Y?110-y:193-y)/85))
  let rgb=Y?[255-5*shade,222-32*cheek-14*shade,215-22*cheek-14*shade]:[255-3*shade,225-39*cheek-11*shade,219-28*cheek-9*shade]
  if(Y&&y>195){
   const fade=Math.min(1,(y-195)/36)
   rgb[1]+=fade*(220-rgb[1]);rgb[2]+=fade*(213-rgb[2])
  }else if(!Y&&y>304)rgb=[255,222,216]
  for(let z=0;z<3;z++)d[j+z]+=alpha*(rgb[z]-d[j+z])
 }
 // Reconnect the temple strands across the hinges using their unoccluded ends.
 function strand(x0,x1,y0,y1,slope){
  for(let y=y0;y<=y1;y++)for(let x=x0;x<x1;x++){
   const j=(y*480+x)*4,t=(y-y0)/(y1-y0)
   const a=4*(y0*480+Math.round(x+slope*(y0-y))),b=4*(y1*480+Math.round(x+slope*(y1-y)))
   for(let k=0;k<3;k++)d[j+k]=src[a+k]*(1-t)+src[b+k]*t
  }
 }
 if(Y){
  if(i!==1&&i!==3)strand(114,137,141,179,.21)
  strand(380,394,133,162,-.25)
 }else{
  strand(374,393,193,232,.02)
 }
 g.putImageData(tile,800+dx,200+dy)
 g.save();g.translate(800+dx,200+dy)
 function fill(path,col){g.fillStyle=col;g.fill(new Path2D(path))}
 if(Y){
  // Hair behind the two hinges stays opaque with the frame removed.
  const side=g.createLinearGradient(0,97,0,199)
  ;['#78677700','#6a5866','#8c7580','#69576700'].forEach((v,k)=>side.addColorStop(k/3,v))
  fill('M127 100 Q138 116 138 144 Q140 177 152 199 Q137 179 131 156Z',side)
  const lock=g.createLinearGradient(0,78,0,195)
  lock.addColorStop(0,'#b59d9e00');lock.addColorStop(.32,'#c8b6b6');lock.addColorStop(.82,'#b49c9f');lock.addColorStop(1,'#84677500')
  fill('M129 80 Q135 102 146 106 Q145 140 136 157 L146 195 Q134 169 129 80Z',lock)
  fill('M145 85 Q138 121 136 156 Q136 109 145 85Z','#614354')
  fill('M133 105 Q132 178 152 203 Q129 173 133 105Z','#45263c')
  fill('M373 112 Q388 135 403 142 Q386 150 372 176 Q384 152 373 112Z',side)
  fill('M373 178 Q381 149 373 112 Q385 147 373 178Z','#432637')
  fill('M371 187 Q385 137 408 142 Q388 149 371 187Z','#654654')
  fill('M371 187 Q389 150 406 143 Q389 148 371 187Z','#462438')
  fill('M375 171 Q395 132 409 145 Q396 140 375 171Z','#4a3440')
 }else{
  fill('M374 150 Q382 224 374 294 Q385 235 374 150Z','#69353b')
  fill('M128 175 Q144 188 168 229 L156 245 Q154 246 144 260 Q134 228 128 175Z','#a5685e')
  fill('M135 158 Q145 214 167 228 L152 198 Q146 189 135 158Z','#ecb39b')
  fill('M133 168 Q142 210 167 228 Q144 219 133 168Z','#632837')
  fill('M129 188 Q139 232 163 245 Q143 240 129 188Z','#652c39')
 }
 g.restore()
}
async function run(){
 const ref=await loadImage('poses/'+poses[4])
 const f=fringe(ref)
 await save(f,'fringe','fringe')
 const atlas=createCanvas(480,400),a=atlas.getContext('2d')
 // Isolate iris pigment only. No rims, temples, bangs or sclera are used.
 a.clip(new Path2D(Y?'M168 144 Q186 135 209 145 L213 169 L181 176 L167 171Z M305 137 Q324 126 348 134 L350 160 L342 166 L301 163Z':'M182 231 Q199 219 224 237 L227 262 L215 269 L198 274 L180 265Z M314 206 Q335 191 358 206 L357 240 L342 248 L316 247Z'))
 a.drawImage(ref,-800,-200)
 await save(atlas,'atlas','source_face')
 for(let i=0;i<5;i++){
  const src=await loadImage('poses/'+poses[i])
  const c=createCanvas(2080,3120),g=c.getContext('2d')
  g.drawImage(src,0,0)
  const [x,y]=(Y?[[-2,4],[-1,4],[0,0],[0,0],[0,0]]:[[-2,16],[-2,15],[0,2],[0,1],[0,0]])[i]
  if(Y&&(i===1||i===3)){
   const finger=createCanvas(190,140),ctx=finger.getContext('2d')
   ctx.translate(-20,-70)
   const path=i===1?'M25 211 L25 157 L69 150 L87 147 L134 145 Q139 155 119 161 L126 165 Q119 173 108 175 L89 208Z':'M22 208 L22 162 L60 142 L139 149 Q138 157 127 161 L132 165 L113 178 L84 207Z'
   ctx.clip(new Path2D(path));ctx.drawImage(src,-800,-200)
   await save(finger,'hand'+i,'fingers_'+i)
  }
  clearFace(g,x,y,i)
  await save(c,'b'+i,poses[i].replace('_neutral.png','_base'),true)
 }
 files.bg='data:image/webp;base64,'+(await sharp('sunset.png').webp({quality:88}).toBuffer()).toString('base64')
 fs.writeFileSync('textures.js','const textures='+JSON.stringify(files)+';')
}
run()
