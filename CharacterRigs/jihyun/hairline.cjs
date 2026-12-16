'use strict'
const {createCanvas,Path2D}=require('@napi-rs/canvas')

// Per-pose fringe edges in face-local coordinates. Only the lower mask
// changes. The root, UVs and three independent motion weights stay intact.
const tips=[
 'M360 248 C359 285 351 319 403 367 Q389 349 386 334 Q402 357 438 369 Q426 363 419 353 Q434 360 452 360 L437 350 Q448 355 458 356 Q447 341 444 319 Q454 339 454 349 C462 333 463 280 461 248Z',
 'M360 248 C356 292 356 325 405 368 Q389 349 386 334 Q402 357 438 369 Q425 360 418 354 Q436 363 454 365 L440 355 L463 363 Q449 341 445 311 Q454 338 463 352 Q460 339 461 248Z',
 'M357 248 C354 295 350 331 405 367 Q389 349 386 334 Q402 357 440 368 Q426 360 421 353 Q437 361 454 360 Q444 355 439 350 Q449 355 460 355 Q451 350 451 346 Q461 329 459 248Z',
 'M356 248 C351 293 348 326 407 371 Q389 349 386 334 Q402 357 438 362 Q424 356 415 347 Q433 356 456 359 Q445 344 439 313 Q451 339 460 352 Q457 337 458 248Z',
 'M357 248 C354 295 350 331 405 369 Q389 349 386 334 Q402 357 440 368 Q426 360 421 353 Q437 361 454 360 Q444 355 439 350 Q449 355 460 355 Q451 350 451 346 Q461 329 459 248Z'
]
const ease=t=>t<=0?0:t>=1?1:t*t*(3-2*t)
function fringe(tile,i,dx,dy){
 const mask=createCanvas(320,280).getContext('2d')
 mask.translate(dx-290,dy-120)
 mask.fill(new Path2D(tips[i]))
 const a=mask.getImageData(0,0,320,280).data,d=tile.data,src=d.slice()
 // Rebuild coverage from the path, not a binary skin-tone threshold.
 // Extend neighboring pigment into the subpixel edge to prevent pink specks.
 for(let y=248;y<=374;y++)for(let x=345;x<480;x++){
  const j=4*((y+dy-120)*320+x+dx-290),mix=ease((y-248)/10)
  d[j+3]+=mix*(a[j+3]-src[j+3])
  // Retain the broad painted shine near the root (especially office 02).
  if(!d[j+3]||y<282&&x>364&&x<450)continue
  // Feather into intact strands within two pixels of the old cut.
  let weight=0
  for(let v=-2;v<=2;v++)for(let u=-2;u<=2;u++){
   const k=j+4*(320*v+u)
   if(src[k+3]<239||src[k+1]>65)weight=Math.max(weight,1-(v*v+u*u)/8)
  }
  if(!weight)continue
  let r=0,g=0,b=0,w=0
  for(let v=-6;v<=3;v++)for(let u=-5;u<=5;u++){
   const k=j+4*(320*v+u)
   if(src[k+3]<239||!a[k+3]||src[k+1]>68)continue
   const wt=1/(4+v*v+u*u)**1.6
   w+=wt;r+=src[k]*wt;g+=src[k+1]*wt;b+=src[k+2]*wt
  }
  const pigment=w?[r/w,g/w,b/w]:[80,32,47]
  for(let z=0;z<3;z++)d[j+z]+=weight*(pigment[z]-d[j+z])
 }
 smoothParting(tile,i,dx,dy)
}

// Continue the moving lock past the parting. The old color key cut into
// the diagonal shadow at the exact row where the lower mask started.
function smoothParting(tile,i,dx,dy){
 const d=tile.data
 const end=[461.8,460.9,459.2,457.9,459.2][i]
 for(let y=230;y<286;y++){
  const blend=ease((y-230)/8)*ease((286-y)/16)
  const edge=end-.0019*Math.max(0,269-y)**2
  const tone=ease((y-237)/42)
  const ink=[33+43*tone,8+19*tone,21+22*tone]
  for(let x=450;x<470;x++){
   const j=4*((y+dy-120)*320+x+dx-290)
   const dist=edge-x-.5
   const matte=ease((dist+.84)/1.68)
   d[j+3]+=blend*(255*matte-d[j+3])
   if(!matte)continue
   const weight=blend*(1-ease((dist-1.1)/2.1))
   for(let k=0;k<3;k++)d[j+k]+=weight*(ink[k]-d[j+k])
  }
 }
}

// Smooth the painted shadow under the parting separately from the moving hair.
// The side lock's ink stays intact above the shadow.
function partingShadow(g,i,dx,dy){
 const x0=452,y0=238,w=36,h=50
 const tile=g.getImageData(200+dx+x0,dy+y0,w,h),d=tile.data
 const skin=i===1?[254,202,199]:i===4?[255,208,203]:[255,206,202]
 const shade=[[191,115,117],[185,108,110],[216,147,141],[208,133,131],[205,132,130]][i]
 for(let col=0;col<w;col++){
  const x=col+x0+.5,u=x-456
  const edge=249+1.12*u-.003*u*u
  for(let row=0;row<h;row++){
   const dist=row+y0+.5-edge
   const wgt=ease((dist+6)/4)*ease((9-dist)/5)*ease((x-452)/4)*ease((487-x)/14)
   if(!wgt)continue
   const j=(row*w+col)*4,light=ease((dist+1.5)/3)
   for(let k=0;k<3;k++){
    const color=shade[k]+(skin[k]-shade[k])*light
    d[j+k]+=(color-d[j+k])*wgt
   }
  }
 }
 g.putImageData(tile,200+dx+x0,dy+y0)
}

// A single continuous temple edge replaces the overlap of the old lash,
// brow and skin patches. Preserve painted texture away from the seam.
function temple(tile,i){
 const d=tile.data,src=d.slice()
 // At full swing the opposite side can reveal a sliver of the old fringe.
 for(let y=271;y<299;y++){
  const edge=(i<2?357:353)-.43*(y-280)
  const mix=ease((y-271)/6)*ease((299-y)/10)
  for(let x=346;x<=370;x++){
   const dist=x+.5-edge
   const weight=mix*ease((dist+.5)/1.7)
   if(!weight)continue
   const shadow=1-ease(dist/(i<2?2.6:5))
   const j=4*((y-250)*300+x-300),skin=4*((y-250)*300+74)
   for(let z=0;z<3;z++)d[j+z]+=weight*(src[skin+z]-shadow*[38,74,70][z]-src[j+z])
  }
 }
 for(let y=283;y<409;y++){
  const blend=ease((y-283)/30)*ease((409-y)/16)
  const edge=325.7+.00344*(383-y)**2-(i>=2?2.9:0)*ease((343-y)/45)
  const shade=ease((y-307)/52)
  const cheek=4*((y-250)*300+45+Math.round(27*ease((353-y)/34)))
  for(let x=314;x<356;x++){
   const j=4*((y-250)*300+x-300),dist=x+.5-edge
   const strength=blend*ease((dist+13)/5)*ease((10-dist)/6)
   if(!strength)continue
   const skin=ease((dist+.7)/1.4)
   const shadow=1-ease(dist/4)
   const clean=ease((y-323)/22)*ease((402-y)/18)*ease((dist+11)/4)
   const ink=1-ease((-dist-1.1)/3)
   for(let z=0;z<3;z++){
    const inside=src[j+z]+clean*(src[j-44+z]-src[j+z])
    const hair=inside+([47,12,24][z]-inside)*ink
    const face=src[cheek+z]-(1+shade)*[6,16,13][z]*shadow
    d[j+z]+=strength*(hair+(face-hair)*skin-src[j+z])
   }
  }
 }
}
module.exports={fringe,temple,partingShadow}
