const fs=require('fs'),sharp=require('sharp'),{createCanvas,Path2D}=require('@napi-rs/canvas')
process.chdir(__dirname)
const {offsets,poses,regions}=new Function(fs.readFileSync('face.js','utf8')+'\n'+fs.readFileSync('rig.js','utf8')+'\nreturn {offsets,poses,regions}')()
const {uniform,finishJoin}=require('./wardrobe.cjs'),ink=require('./ink.cjs')
const textures={}
const clamp=t=>Math.min(1,Math.max(0,t))
function fade(a,b,x){const t=clamp((x-a)/(b-a));return t*t*(3-2*t)}
function sample(points,x){
 let i=1
 while(i<points.length-1&&x>points[i][0])i++
 const [a,b]=points[i-1],[c,d]=points[i]
 return b+(d-b)*clamp((x-a)/(c-a))
}
const arcs=[
 [[138,195],[145,186],[150,181],[159,174],[169,167],[180,162],[190,159],[197,160],[204,161]],
 [[277,149],[282,146],[289,143],[299,140],[307,139.5],[318,140],[328,141.5],[340,145],[351,150],[364,156]]
]
// Sample both sides along the direction of the underlying locks.
const flow=[[[130,-.08],[155,-.08],[169,-.23],[181,-.26],[185,.24],[203,.35]],[[274,.55],[301,.68],[315,.43],[330,.57],[350,.46],[367,.3]]]
const masks=[
 'M142 256 L149 250 L144 231 L154 230 L148 217 Q155 225 167 217 L170 205 Q188 192 221 212 L235 232 L229 264 Q210 289 178 282 L166 271 L159 262Z',
 'M292 201 Q309 176 326 176 L347 178 L353 181 L366 177 L371 187 L375 193 L377 204 L394 208 L375 221 Q376 262 321 256 Q295 249 290 221Z',
 'M236 313 L319 299 L319 324 Q280 349 235 339Z'
]
// Continue only the occluded tips of the two temple locks, under the lash.
const hidden=createCanvas(480,400).getContext('2d')
function under(d,col){hidden.fillStyle=col;hidden.fill(new Path2D(d))}
under('M304 165 Q319 183 334 194 Q319 189 304 165Z','#edaaa1')
under('M305 164 Q320 183 334 194 Q317 185 305 164Z','#773540')
under('M307 164 Q322 181 337 193 Q320 182 307 164Z','#f3bc9d')
under('M312 164 Q326 184 339 193 Q323 186 312 164Z','#b86259')
under('M315 168 Q338 193 366 205 Q349 190 336 164Z','#f0bc9e')
under('M333 159 Q344 190 366 206 Q346 196 333 159Z','#8f4c4c')
under('M349 164 Q364 186 377 196 Q372 191 351 183Z','#de9582')
under('M350 164 Q360 184 377 196 Q360 182 350 164Z','#773740')
under('M146 207 Q157 234 168 236 Q157 232 146 207Z','#71303d')
under('M157 205 Q158 225 167 235 L163 214Z','#efb399')
under('M161 209 Q162 225 169 237 Q161 229 161 209Z','#944b49')
const back=hidden.getImageData(0,0,480,400).data
const mask=createCanvas(480,400).getContext('2d')
for(let p of masks)mask.fill(new Path2D(p))
const cover=mask.getImageData(0,0,480,400).data
async function write(name,key,buf,width,height){
 const png=await sharp(buf,{raw:{width,height,channels:4}}).png().toBuffer()
 fs.writeFileSync('parts/'+name+'.png',png)
 const data=width===2080?await sharp(png).webp({lossless:true,effort:2}).toBuffer():png
 textures[key]='data:image/'+(width===2080?'webp':'png')+';base64,'+data.toString('base64')
}
async function split(key,i){
 const [dx,dy]=offsets[i],stem='ria_'+key
 const base=await sharp('poses/'+stem+'_neutral.png').ensureAlpha().raw().toBuffer()
 await uniform(base,i)
 finishJoin(base,i)
 ink(base)
 const hair=Buffer.alloc(480*440*4),atlas=Buffer.alloc(480*400*4)
 const at=(x,y)=>4*((200+dy+y)*2080+800+dx+x)
 const ref=Buffer.from(base)
 // Source-over factorization keeps original edge antialiasing and pigment.
 function separate(n,x,y,rgb,weight,opacity){
  const [x0,y0,w,h,u,v]=regions[n]
  if(x<x0||x>=x0+w||y<y0||y>=y0+h)throw Error('part bounds')
  const j=at(x,y),k=4*((v+y-y0)*480+u+x-x0)
  let a=0,d=0
  for(let z=0;z<3;z++){
   const orig=ref[j+z],val=Math.round(orig+(rgb[z]-orig)*weight)
   base[j+z]=val
   a=Math.max(a,(orig-val)/(orig>val?255-val||1:-val||-1))
   d=Math.max(d,Math.abs(orig-val))
  }
  if(!d)return
  a=Math.ceil(255*Math.max(a,Math.min(opacity,d/55)))/255
  atlas[k+3]=Math.round(a*255)
  for(let z=0;z<3;z++)atlas[k+z]=Math.round(255*clamp((base[j+z]+(ref[j+z]-base[j+z])/a)/255))
 }
 for(let s=0;s<2;s++){
  const arc=arcs[s],start=arc[0][0],end=arc.at(-1)[0]
  for(let x=start;x<=end;x++){
   const mid=sample(arc,x),slope=sample(flow[s],x)
   const edge=fade(start,start+4,x)*fade(end,end-5,x)
   const lo=Math.floor(mid-5),hi=Math.ceil(mid+5)
   for(let y=lo;y<=hi;y++){
    const r=(y-lo)/(hi-lo)

    const get=(u,v,z)=>{
     const k=at(Math.floor(u),v)
     return ref[k+z]+(ref[k+4+z]-ref[k+z])*(u-Math.floor(u))
    }
    const col=[0,1,2].map(z=>get(x+(lo-y)*slope,lo,z)*(1-r)+get(x+(hi-y)*slope,hi,z)*r)
    // Dark strand edges stay with the fringe, including both brow intersections.
    const strength=fade(5,3,Math.abs(y-mid))*edge

    separate(2+s,x,y,col,strength,.87)
   }
  }
 }
 for(let y=175;y<350;y++)for(let x=132;x<398;x++){
  let weight=cover[4*(y*480+x)+3]/255
  if(!weight)continue
  const mouth=y>295,left=x<250
  const blush=Math.exp(-((x-(left?174:359))**2/2200+(y-(left?282:254))**2/1120))
  let skin=[255,225-37*blush,219-26*blush]
  if(mouth)skin=[255,222,216]
  if(left&&x<169){
   const t=fade(165,146,x)
   skin=skin.map((c,j)=>c*(1-t)+[177,102,95][j]*t)
  }
  if(!left&&x>=375){
   const k=at(x,234)
   skin=[0,1,2].map(z=>ref[k+z])
  }
  const j=at(x,y)
  if(!mouth&&ref[j]>242&&ref[j+1]>178&&ref[j+2]>162&&!(left&&y<220)&&!(!left&&y<214)){
   let count=0
   for(let v=-5;v<=5;v+=2)for(let u=-5;u<=5;u+=2)count+=cover[4*((y+v)*480+x+u)+3]
   weight*=fade(.52,.97,count/(36*255))
  }
  if(!mouth&&left&&x<171&&y<240){
   const k=at(Math.round(x-.24*(y-214)),214)
   const m=fade(239,218,y)*fade(168,160,x)
   skin=skin.map((c,z)=>c+(ref[k+z]-c)*m)
  }
  if(!mouth&&!left&&x<376&&y<207){
   const u=fade(361,379,x),t=fade(187,202,y)
   const k=at(Math.round(x-.76*(y-178)),178)
   skin=skin.map((c,z)=>c+(ref[k+z]-c)*u*(1-t))
  }
  const offset=(480*y+x)*4
  if(back[offset+3])skin=skin.map((c,z)=>c+(back[offset+z]-c)*back[offset+3]/255)
  if(!left&&x>=303&&x<375&&y<207){
   const border=sample([[303,187],[326,180],[344,182],[354,185],[365,181],[368,192],[375,193]],x)
   weight*=fade(border-4,border+3,y)
  }
  separate(mouth?4:left?0:1,x,y,skin,weight,1)
 }
 // Forehead patch is copied per pose, including wisps, highlight edges and shadows.
 for(let y=-88;y<242;y++)for(let x=105;x<396;x++){
  const w=fade(-88,23,y)*fade(105,138,x)*fade(396,371,x)*fade(242,218,y)
  const k=4*((y+100)*480+x),j=at(x,y)
  for(let z=0;z<3;z++)hair[k+z]=base[j+z]
  hair[k+3]=Math.round(base[j+3]*w*fade(0,54,y))
  if(w===1&&y>92&&y<218&&x>148&&x<369){
   const a=fade(92,145,y)*fade(218,207,y)*fade(148,167,x)*fade(369,344,x)
   for(let z=0;z<3;z++)base[j+z]=Math.round(base[j+z]*(1-a)+a*[255,220,214][z])
  }
 }
 // Store the unblended iris texture separately from the translucent eyelid edges.
 for(let y=170;y<290;y++){
  const start=at(120,y)
  ref.copy(atlas,(y-170+278)*480*4,start,start+290*4)
 }
 const suffix=i===4?'':'_'+key
 await write('fringe'+suffix,'fringe'+i,hair,480,440)
 await write('source_face'+suffix,'atlas'+i,atlas,480,400)
 await write(stem+'_base','b'+i,base,2080,3120)
}
;(async()=>{
 fs.mkdirSync('parts',{recursive:true})
 for(let i=0;i<poses.length;i++)await split(poses[i],i)
 textures.bg='data:image/webp;base64,'+(await sharp('sunset.png').webp({quality:88}).toBuffer()).toString('base64')
 fs.writeFileSync('textures.js','const textures='+JSON.stringify(textures)+';')
})()
