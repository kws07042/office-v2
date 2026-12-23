'use strict'
// The two dark gaps between palm and fingertips are one crossing lock.
// Both sides of the gap belong to the very same hand, including the thumb.
function seoyunContact(pose,x,y){
 const ramp=(a,b,z)=>{const t=Math.max(0,Math.min(1,(z-a)/(b-a)));return t*t*(3-2*t)}
 if(pose==='shoulder'){
  // The right hand in the second pose rests on the shoulder.
  const grip=ramp(1035,1102,x)*ramp(498,575,y)*ramp(983,837,y)
  const strand=ramp(1180,1260,x)*ramp(245,318,y)*ramp(607,540,y)
  return {grip,rx:0,ry:0,follow:0,strand,head:ramp(565,334,y)}
 }
 const slope=Math.max(0,x-904)
 const end=Math.min(486,414+.84*slope)
 const start=316+120*ramp(860,960,x)+.79*Math.max(0,x-958)
 const nearCheek=ramp(Math.min(start,end-22),end,y)
 const arm=ramp(973,797,y+Math.max(0,856-x)*.77)
 const grip=nearCheek*ramp(1026,990,x)*arm
 // Share a small displacement with the contact behind the cheek.
 // Apply no rotation gradient between knuckles, palm and fingertips.
 const strand=ramp(958,915,x)*ramp(222,302,y)*ramp(595,519,y)
 return {grip,rx:-53,ry:-22,follow:.67,strand,head:ramp(end,275,y)}
}
if(typeof module!=='undefined')module.exports=seoyunContact
