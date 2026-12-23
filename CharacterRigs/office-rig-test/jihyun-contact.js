'use strict'
// Positions in the 2080 x 3120 neutral art. Blend coordinates only on
// surrounding hair / skin and below the wrist, never across the fingers.
function jihyunContact(pose,x,y){
 const ramp=(a,b,z)=>{const t=Math.max(0,Math.min(1,(z-a)/(b-a)));return t*t*(3-2*t)}
 if(pose==='lock'){
  // Hand holding the lock of hair. This grip follows the torso alone.
  const across=ramp(995,943,x)*ramp(918,813,y)
  const grip=ramp(404,538,y)*across
  // A continuous falloff over the whole side lock keeps the hair above
  // the fingertip from buckling when the head turns toward the hand.
  const hair=ramp(290,382,y)*across
  return {grip,hair,follow:ramp(540,365,y)}
 }
 const home=pose==='home'
 const pivotX=home?1129.4:1126,pivotY=home?504.3:512
 const tx=1107,ty=522
 const d=Math.abs(x-pivotX)
 const left=Math.max(904,1040-.84*(y-520))
 // Trace the ascending index to its contact and clear the jaw on the
 // other side. The thumb lower down is still on the same hand transform.
 const top=514+.73*Math.max(0,1084-x)+56*ramp(1104,1135,x)
 const grip=ramp(left-62,left-6,x)*ramp(1203,1148,x)*ramp(top-39,top,y)*ramp(830,719,y)
 // Use the same pivot as the face. Keep the skull rigid through the jaw,
 // releasing the rotation before the collar and shoulder seams.
 const outer=ramp(42,192,d)
 const skull=ramp(611-36*outer,535-113*outer,y)
 const head=skull*(1-grip)
 const rx=(x-pivotX)*head+(tx-pivotX)*grip
 const ry=(y-pivotY)*head+(ty-pivotY)*grip
 const jaw=grip+head*ramp(385,486,y)*ramp(98,36,d)
 return {grip,rx,ry,root:head+grip,jaw}
}
if(typeof module!=='undefined')module.exports=jihyunContact
