// Coordinates measured on the unwarped shirt. Keep hardware in the same
// texture as the folds so the torso mesh carries both through every breath.
const {Path2D}=require('@napi-rs/canvas')

function pearl(g,x,y,r,aspect,angle){
 g.save()
 g.translate(x,y)
 g.rotate(angle)
 g.scale(r*aspect/7,r/7)
 const disk=(x,y,rx,ry,color)=>{
  g.fillStyle=color
  g.beginPath()
  g.ellipse(x,y,rx,ry,0,0,Math.PI*2)
  g.fill()
 }
 const fill=(path,color)=>{
  g.fillStyle=color
  g.fill(new Path2D(path))
 }
 // Fabric tension and contact shadow, then the dark engraved bevel.
 fill('M-6 -2 Q-7 3 -9 4 L-6 5 Q-4 11 5 8 L9 2 Z','#1b051a70')
 disk(-.65,1.35,7.75,7.5,'#20091b9c')
 disk(0,.48,7.2,7.4,'#280f21')
 const shell=g.createLinearGradient(2,-6,-2,6)
 shell.addColorStop(0,'#fff4e5')
 shell.addColorStop(.43,'#f4c3c0')
 shell.addColorStop(.77,'#c58b97')
 shell.addColorStop(1,'#95596d')
 disk(0,-.14,5.98,6.02,shell)
 disk(0,-.1,4.48,4.48,'#9348599c')
 disk(.04,.38,4.07,3.86,'#ffd9ceab')
 for(const dx of [-1.8,1.8]){
  disk(dx,.68,1.26,1.21,'#ffdfd1')
  disk(dx,.06,1.18,1.3,'#472037')
 }
 fill('M-2.06 .32 Q-1 -1.18 1.95 -.48 L1.8 .65 Q0 .18 -1.9 1Z','#893949')
 fill('M-1.65 -.35 Q0 -1 1.7 -.35 Q-.3 -.46 -1.65 .23Z','#f4918d')
 fill('M-3.9 -3.8 Q.4 -7.68 4.22 -4 Q3.84 -2.56 2.21 -3.38 Q.2 -5.14 -3.9 -3.8Z','#fffdf6')
 disk(3.95,-2.15,.85,.72,'#fffaf2')
 fill('M-5.5 1 Q-4.8 5 -1.1 5.36 Q-4.48 4.04 -5.5 1Z','#ffcdc8')
 g.restore()
}

module.exports=function shirtButtons(g,i){
 g.save()
 g.translate(400,492)
 const fold=(d,color)=>{g.fillStyle=color;g.fill(new Path2D(d))}
 const buttonhole=(x,y,angle,scale=1)=>{
  g.save()
  g.translate(x,y)
  g.rotate(angle)
  g.scale(scale,scale)
  fold('M-1.7 -7 Q-1 -8.7 1.55 -7.5 L1.85 7.1 Q0 8.7 -1.7 7Z','#411629')
  fold('M1 -7.2 Q1.9 -5 1.7 6.8 L-1.4 7.25 L-1.6 8 Q.5 8.55 2.1 7.75 Q2.85 -1 1 -7.2Z','#b56873')
  fold('M-.95 -6.25 Q.2 -7.4 .85 -6.3 L1 6.3 Q-.4 7.5 -1 5.8Z','#190917')
  fold('M-2.1 -7.8 L2 -7.8 L1.8 -6.9 L-2 -7Z M-2 6.7 L2 6.7 L1.9 7.5 L-2 7.6Z','#93465a')
  g.restore()
 }
 // A tapered warm half-tone under the collar, in the shirt mesh's coordinates.
 // Clip to the actual neckline so the shade cannot cross onto the placket.
 const neckline=(outline,x,y,width,height)=>{
  g.save()
  g.clip(new Path2D(outline))
  g.translate(x,y)
  g.scale(width,height)
  // Both the penumbra and the tapered ink line share one vertical axis.
  const tone=(stops)=>{
   const gradient=g.createLinearGradient(0,-59,0,0)
   for(const [at,color] of stops)gradient.addColorStop(at,color)
   return gradient
  }
  g.save()
  g.scale(1,1.78)
  const warmth=g.createRadialGradient(0,-6,0,0,-6,27)
  // Softer skin shadows. Keep the V7 contours and the vertical taper.
  warmth.addColorStop(0,'#a35057c9')
  warmth.addColorStop(.38,'#d886817a')
  warmth.addColorStop(.76,'#ecada11e')
  warmth.addColorStop(1,'#efb6af00')
  g.globalAlpha*=.78
  g.fillStyle=warmth
  g.fillRect(-28,-34,56,44)
  g.restore()
  const opacity=g.globalAlpha
  g.globalAlpha=opacity*.78
  fold('M-7 4 Q-4 -37 0 -59 Q4 -37 7 4Z',
    tone([[0,'#e1a89d00'],[.45,'#d8908953'],[1,'#ae5b5b97']]))
  g.globalAlpha=opacity*.8
  fold('M-1.62 4 L-.98 -34 L0 -59 L.98 -34 L1.62 4Z',
    tone([[0,'#b46f6800'],[.22,'#a457589a'],[.5,'#8f4448ea'],[1,'#6c323b']]))
  g.restore()
 }
 if(i===2){
  // The raised hand covers the collar. The blue strap crosses the closure.
  fold('M330 155 Q320 161 300 174 L302 180 Q314 171 330 155Z','#44122783')
  fold('M334 177 Q328 206 303 232 Q326 203 334 177Z','#c1657194')
  fold('M225 177 Q227 210 237 227 Q224 210 225 177Z','#a658695e')
  buttonhole(231.8,194,-.25)
  buttonhole(241,265,-.38,.93)
  neckline('M240 233 L304 233 C289 252 270 300 265 323 L263 320 Q256 278 241 246Z',265,319,1.04,1.29)
  pearl(g,316,184,7.6,.91,.21)
  pearl(g,296.5,265,6.55,.8,.45)
  pearl(g,118.5,300,7.8,.94,-.48)
  pearl(g,165.4,651.5,8.25,.97,-.17)
 }else if(i===3){
  // Only the collar stand and cuffs are exposed above and below the folder.
  fold('M242 87 Q228 106 246 150 Q232 107 242 87Z','#bc6b7775')
  fold('M304 95 Q311 121 320 138 Q309 122 304 95Z','#cd798674')
  // Cover the baked-in stud with the local fabric gradient before sewing the slit.
  const cloth=g.createLinearGradient(242,98,247,114)
  cloth.addColorStop(0,'#5e243c')
  cloth.addColorStop(1,'#632c3f')
  g.fillStyle=cloth
  g.beginPath()
  g.ellipse(244.2,105.7,6.4,8.7,.08,0,Math.PI*2)
  g.fill()
  buttonhole(245,106,.28)
  neckline('M244 130 L291 130 L291 150 C281 163 270 184 259 195 L256 195 Q243 179 243 148Z',258.5,195,.96,.86)
  pearl(g,306.1,108.3,6.8,.68,-.35)
  pearl(g,245,449,6.25,.84,-.12)
  pearl(g,236,618,5.65,.87,.27)
 }else if(i===4){
  fold('M303 109 Q329 147 312 183 Q326 148 303 109Z','#b466727f')
  fold('M260 244 Q284 267 304 224 Q285 264 260 244Z','#3c112340')
  buttonhole(246,122,.35)
  buttonhole(232.5,183,-.47,1.02)
  // Match the original skin ramp beneath the angled line in pose 3.
  const skin=g.createLinearGradient(0,174,0,224)
  skin.addColorStop(0,'#fedbd700')
  skin.addColorStop(.17,'#fedbd7')
  skin.addColorStop(.62,'#ffddd7')
  skin.addColorStop(.84,'#ffc5c0')
  skin.addColorStop(1,'#ff9797')
  fold('M259 174 L284.4 174 L282 196 L270 221 L266 221 L260 210Z',skin)
  neckline('M241 161 L291 161 L290 178 L268 225 L241 180Z',268,225,1.02,1.02)
  pearl(g,304,112,6.9,.78,-.35)
  pearl(g,316.5,182.4,7.45,.91,.29)
  pearl(g,273.1,253.3,7.15,.93,-.31)
  pearl(g,263,294,7.22,.96,.14)
  pearl(g,341,471,6.65,.88,.13)
 }
 g.restore()
}
