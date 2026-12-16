const {Path2D}=require('@napi-rs/canvas')
// Contours are authored at twice the fitted texture resolution.
function linework(g,i){
 function local(x,y){g.save();g.translate(x,y);g.scale(.5,.5);g.lineCap='round';g.lineJoin='round'}
 function stroke(d,width,color){g.lineWidth=width;g.strokeStyle=color;g.stroke(new Path2D(d))}
 const edge='#4b1425e0',crease='#772b38bd'
 if(i===0){
  local(540,460)
  stroke('M196 242 C174 198 143 147 132 107 Q120 61 133 51 Q145 44 157 89 C170 115 211 205 267 245',3.3,edge)
  stroke('M197 242 Q163 234 143 228 Q135 225 131 233 C111 266 102 314 125 359 Q121 386 147 396 Q167 406 195 435 Q201 437 203 417 Q205 406 184 383 L189 359 C214 382 209 407 280 461 Q306 488 333 489 Q363 478 397 415 Q403 404 389 393 Q345 345 327 310 Q299 248 285 244 L267 245',3.2,edge)
  stroke('M125 359 Q121 328 131 284 C137 252 208 303 265 260 M149 394 Q142 381 153 328 C157 304 206 328 245 293 M189 359 Q223 358 241 347',2.3,crease)
  g.restore()
 }
 if(i===4){
  // Office 03: retain the supplied finger silhouette. Local coordinates
  // use the 4x detail view, with the fitted chest at (500,520).
  local(500,520)
  g.scale(.5,.5)
  function wash(path,from,to,stops){
   const shade=g.createLinearGradient(...from,...to)
   for(const [at,color] of stops)shade.addColorStop(at,color)
   g.fillStyle=shade
   g.fill(new Path2D(path))
  }
  // Feather the cast shadow below the neck, leaving both collar edges intact.
  wash('M153 64 Q365 27 588 68 Q612 115 643 141 Q633 225 576 347 L483 353 L456 295 Q442 253 415 230 L341 150 Q312 126 280 147 L139 257 Q111 198 99 142 Q132 111 153 64Z',
   [0,65],[0,336],[[0,'#da999600'],[.29,'#e4aaa5fc'],[.56,'#f8ccc4'],[.82,'#ffe2d9'],[1,'#ffe2d900']])
  // Keep a softer palm tone under the curled fingers.
  wash('M169 577 L197 530 Q215 551 220 584 Q235 639 269 602 L314 553 L317 532 L348 518 L361 504 L396 485 Q410 478 412 408 Q440 366 484 353 Q544 336 554 370 Q532 414 476 470 Q414 517 376 581 Q331 662 289 721 Q259 759 170 805 L155 821 Q171 727 169 577Z',
   [190,529],[323,724],[[0,'#edb1a600'],[.28,'#f4bbaf99'],[.66,'#ffcec1'],[1,'#f2b6acfe']])
  // Cover the old nail crease with the local skin tone and close the contour once.
  wash('M406 263 Q420 259 430 263 C443 285 472 315 480 340 Q483 351 465 354 Q427 352 406 334Z',
   [411,308],[478,311],[[0,'#ffdfd8'],[.67,'#ffded4'],[1,'#f5bdb2']])
  stroke('M144 263 L282 153 Q311 129 342 155 C375 198 423 217 443 272 Q456 298 474 330 Q486 350 465 351 Q434 353 407 331',6.3,edge)
  // Match the thumb pad to the existing hand. Taper into the wrist line
  // and leave a gap between the thumb and the edge of the shirt.
  stroke('M406 409 C425 385 445 363 473 352 C505 338 546 338 557 362 C563 375 546 401 524 428 C487 476 424 510 379 585',6.5,'#531829ed')
  stroke('M379 585 Q360 619 337 656',4.6,'#692132ab')
  stroke('M410 408 Q403 423 403 438',3.4,'#94374294')
  stroke('M433 438 Q457 440 478 431',2.7,'#c3726f73')
  g.restore()
  local(400,500)
  stroke('M121 494 Q127 478 132 457 Q135 442 149 434 L168 414 C181 355 199 299 212 237 Q214 199 233 199 Q234 171 252 172 L272 172 M346 405 Q329 424 282 451 Q276 461 260 480',3.4,edge)
  stroke('M272 172 Q294 169 319 175 L345 175 Q363 174 391 175 Q406 177 404 201 Q401 245 401 262 Q401 282 374 291 M337 174 L351 163 L366 174',2.7,crease)
  stroke('M281 207 Q310 205 364 210 Q386 210 382 234 L373 292 Q368 302 355 309 M275 246 Q308 244 343 244 Q365 245 358 279 L354 308 Q351 316 341 321 L324 345 Q307 342 314 309 L318 291 Q292 297 274 288 M314 310 L321 294 L329 305 M371 294 L381 319 M199 495 Q238 505 269 469',2.7,crease)
  g.restore()
  local(610,1030)
  stroke('M440 258 Q380 232 346 215 C323 204 327 192 301 188 Q277 181 244 162 Q231 153 221 161 L191 186 L130 228 Q114 242 134 246 Q178 242 225 207 Q250 209 279 228 L288 239 L222 262 Q210 264 198 278 C167 313 134 333 106 366 Q96 381 118 381 L136 377 Q129 396 148 396 C191 395 255 347 327 330 L341 345 Q308 358 280 383 L237 407 Q213 425 231 428 Q273 430 301 413 L351 386 Q370 379 393 384 L463 397 Q481 398 492 386 L570 314',3.3,edge)
  stroke('M174 357 Q198 338 224 315 C241 299 272 305 306 280 M326 331 L344 327 M341 345 L359 332 M280 228 L300 224 M289 239 L300 232 M440 258 L462 272 M374 381 Q412 380 426 341',2.4,crease)
  g.restore()
 }
 if(i<2)return
 local(400,500)
 // The raised forearm occludes most of the right edge in Office 01.
 if(i===2)g.clip(new Path2D('M480 410 H606 C641 487 661 610 683 720 H480Z'))
 const [rim,fold,body]=[
  ['M522 458 Q626 452 714 492','M523 495 Q621 490 715 530','M522 458 Q524 534 532 605 Q533 614 541 620 L627 667 Q636 672 646 666 L711 621 L714 492'],
  ['M536 417 Q645 402 739 465','M536 457 Q645 451 741 506','M536 417 Q536 517 546 581 Q547 591 555 597 L646 649 Q655 654 664 649 L727 610 Q747 600 739 465'],
  ['M535 444 Q635 425 742 462','M535 477 Q648 462 746 499','M535 444 Q535 525 545 589 Q546 598 555 604 L650 654 Q659 658 668 653 L739 602 Q759 591 742 462']
 ][i-2]
 const panel=new Path2D(body)
 g.fillStyle='#ece8ff12';g.fill(panel)
 stroke(body,2.5,'#4b416caa')
 stroke(rim,3,'#44395fcb')
 stroke(fold,2.1,'#594d76b8')
 g.translate(2.8,3.3)
 stroke(rim,1.8,'#fffaff99')
 stroke(body,1.6,'#fffaff66')
 g.restore()
}
module.exports=linework
