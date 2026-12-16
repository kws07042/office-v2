const fs=require("fs"),{createCanvas,loadImage,Path2D}=require('@napi-rs/canvas')
;(async()=>{
const img=await loadImage('jihyun/poses/jihyun_office_pose03_neutral.png')
const target='Jihyun/parts/'
const atlas=createCanvas(300,240),g=atlas.getContext('2d')
for(const [key,path] of Object.entries({
 eye_L:'M314 388 L324 383 L333 377 L323 374 L325 369 L337 370 L347 362 L346 354 Q371 348 387 356 L399 366 L407 381 L397 396 L365 414 L344 406 L335 396 L329 390Z',
 eye_R:'M471 350 Q482 322 504 320 L514 314 L517 322 L535 313 L532 323 L546 318 L542 326 L558 324 L558 330 L547 342 L544 360 L524 374 L482 374 L471 362Z',
 lip:'M419 460 Q460 451 495 441 L495 450 Q466 483 422 468Z',
 brow_L:'M317 350 C336 333 364 320 386 324 Q391 325 393 328 C367 324 339 335 317 350Z',
 brow_R:'M453 315 C460 299 499 287 533 297 C508 292 476 300 453 315Z'
})){
 let sheet=createCanvas(300,240),c=sheet.getContext('2d')
 // Trace the brow silhouettes separately so their taper contains no hair pixels.
 if(key.startsWith('brow')){
  c.save();c.translate(-290,-240)
  let left=key==='brow_L'
  let pigment=c.createLinearGradient(left?318:533,0,left?393:453,0)
  pigment.addColorStop(0,'#42101f40');pigment.addColorStop(.35,'#371220')
  pigment.addColorStop(.76,'#531b2a');pigment.addColorStop(1,'#631f32b5')
  c.fillStyle=pigment;c.fill(new Path2D(path));c.restore()
  g.drawImage(sheet,0,0);fs.writeFileSync(target+'source_'+key+'.png',sheet.toBuffer('image/png'))
  continue
 }
 c.save();c.translate(-290,-240);c.clip(new Path2D(path));c.drawImage(img,-670,9);c.restore()
 let tile=c.getImageData(0,0,300,240),d=tile.data
 for(let j=0;j<d.length;j+=4){
  const x=(j/4)%300+290,y=Math.floor(j/1200)+240
  let alpha=1
  if(key==='eye_L'||key==='eye_R'){
   let skin=Math.max(0,Math.min(1,(d[j+1]-104)/80,(235-d[j+1])/23,(d[j]-170)/50))
   alpha=1-skin
   if(key==='eye_L'&&x<327&&y<383)alpha=0
   if(key==='eye_R'&&x>536&&y<326&&d[j+1]>70)alpha=0
   // Creases are drawn on the live lid. Keep the lash tips in the texture.
   // The detached ink above the left lash (row 357) belongs to the old fold.
   if(key==='eye_L'&&x>=339&&y<356.8+.010*(x-366)**2&&!(x<358&&x>=348&&y>=358))alpha=0
   if(key==='eye_R'&&x<505&&y<324+.011*(x-507)**2)alpha=0
   if(key==='eye_R'&&x>=505&&x<510&&y<326-(x-505)*1.52)alpha=0
   if(key==='eye_L'&&x>377&&y<355+(x-377)*.51)alpha=0
   if(key==='eye_R'&&x>533&&y<317+(x-533)*.43)alpha=0
  }else if(key==='lip')alpha=Math.min(1,(205-d[j+1])/18)
  else alpha=(170-d[j+1])/125
  d[j+3]*=Math.max(0,Math.min(1,alpha))
 }
 c.putImageData(tile,0,0);g.drawImage(sheet,0,0)
 fs.writeFileSync(target+'source_'+key+'.png',sheet.toBuffer('image/png'))
}
let raw=atlas.toBuffer('image/png')
fs.writeFileSync(target+'source_atlas.png',raw)
fs.writeFileSync('Jihyun/source.js',"textures.atlas='data:image/png;base64,"+raw.toString('base64')+"'")
})()
