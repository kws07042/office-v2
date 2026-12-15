const fs=require("fs"),{createCanvas,loadImage,Path2D}=require('@napi-rs/canvas')
;(async()=>{
const img=await loadImage('seoyun/poses/seoyun_office_pose03_neutral.png')
const target='seoyun/parts/'
const atlas=createCanvas(300,240),g=atlas.getContext('2d')
for(const [key,path] of Object.entries({
 eye_L:'M339 337 L355 336 L352 329 L367 331 L364 321 L375 326 L384 325 L381 316 L393 323 Q425 330 433 352 L421 359 L407 363 L373 365 L354 346Z',
 eye_R:'M493 357 Q503 342 530 336 L539 329 L538 337 L549 337 L563 328 L557 339 L573 339 L566 346 L587 360 L565 367 L561 377 L539 375 L506 368Z',
 lip:'M420 431 Q455 430 493 435 L493 443 Q460 466 420 441Z',
 brow_L:'M350 303 C371 287 420 283 439 304 C415 299 384 294 350 303Z',
 brow_R:'M493 311 C503 297 535 300 570 316 C543 310 522 309 493 311Z'
})){
 let sheet=createCanvas(300,240),c=sheet.getContext('2d')
 // Trace the brow silhouettes separately so their taper contains no hair pixels.
 if(key.startsWith('brow')){
  c.save();c.translate(-290,-240)
  let left=key==='brow_L'
  let pigment=c.createLinearGradient(left?350:567,0,left?438:493,0)
  pigment.addColorStop(0,'#28243955');pigment.addColorStop(.35,'#37334bea')
  pigment.addColorStop(.76,'#44415c');pigment.addColorStop(1,'#49405bbd')
  c.fillStyle=pigment;c.fill(new Path2D(path));c.restore()
  g.drawImage(sheet,0,0);fs.writeFileSync(target+'source_'+key+'.png',sheet.toBuffer('image/png'))
  continue
 }
 c.save();c.translate(-290,-240);c.clip(new Path2D(path));c.drawImage(img,-600,0);c.restore()
 let tile=c.getImageData(0,0,300,240),d=tile.data
 for(let j=0;j<d.length;j+=4){
  const x=(j/4)%300+290,y=Math.floor(j/1200)+240
  let alpha=1
  if(key.startsWith('eye')){
   if(d[j]>d[j+2]+9&&d[j+1]>107&&d[j+1]<228)alpha=Math.max(0,Math.min(1,(194-d[j+1])/85))
   // Exclude the reddish skin caught between the two outer lash points.
   if(key==='eye_R'&&x>=554&&y<=343&&d[j]>d[j+2]+24)alpha=0
   // Remove the detached two-pixel lash tip above the right outer corner.
   if(key==='eye_R'&&x>=569&&y<=341)alpha=0
   if(key==='eye_L'&&x>396&&y<325+.35*(x-396))alpha=0
   if(key==='eye_R'&&x<529&&y<336+.014*(x-530)**2)alpha=0
  }else alpha=Math.max(0,Math.min(1,(222-d[j+1])/23))
  d[j+3]*=Math.max(0,Math.min(1,alpha))
 }
 c.putImageData(tile,0,0);g.drawImage(sheet,0,0)
 fs.writeFileSync(target+'source_'+key+'.png',sheet.toBuffer('image/png'))
}
let raw=atlas.toBuffer('image/png')
fs.writeFileSync(target+'source_atlas.png',raw)
fs.writeFileSync('seoyun/source.js',"textures.atlas='data:image/png;base64,"+raw.toString('base64')+"'")
})()