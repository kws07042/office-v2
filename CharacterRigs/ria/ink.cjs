// Distance-weighted silhouette ink. Work inside the original alpha edge so
// hair wisps, gaps between fingers and the transparent background survive.
const smooth=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)}
module.exports=function ink(buf){
 const w=2080,stride=4*w
 const src=Buffer.from(buf)
 const taps=[]
 for(let y=-3;y<=3;y++)for(let x=-3;x<=3;x++){
  const d=Math.hypot(x,y)
  if(d>0&&d<=3)taps.push([4*x+stride*y,smooth(3.4,1,d)])
 }
 for(let j=stride*3;j<src.length-stride*3;j+=4){
  const a=src[j+3]
  if(a<2)continue
  const x=(j/4)%w,y=Math.floor(j/(4*w))
  let edge=0
  if(a<255||src[j+15]!==255||src[j-9]!==255||src[j+3*stride+3]!==255||src[j-3*stride+3]!==255){
   for(const [k,v] of taps)edge=Math.max(edge,v*(255-src[j+k+3])/255)
  }
  const R=src[j],G=src[j+1],B=src[j+2],warm=R>B+13
  const coverage=smooth(.03,.85,edge)
  const strong=warm?[68,31,41]:[34,27,53]
  const opacity=coverage*(.74+.2*(1-a/255))
  const body=smooth(527,643,y)
  let crease=0
  if(body&&a===255&&edge===0){
   const value=(R+2*G+B)/4
   // Darken existing valleys in the ink without outlining smooth gradients.
   const left=src[j-7],right=src[j+9],above=src[j-2*stride+1],below=src[j+2*stride+1]
   const ridge=Math.max(Math.min(left,right),Math.min(above,below))-G
   const contrast=Math.max(left,right,above,below)-G
   crease=(.23*smooth(3,37,ridge)+.085*smooth(15,86,contrast))*smooth(24,83,value)*body
  }
  for(let c=0;c<3;c++){
   const ink=strong[c],value=src[j+c]
   buf[j+c]=Math.round(value+(Math.min(value,ink)-value)*Math.min(.95,opacity+crease))
  }
  if(a<255&&a>24)buf[j+3]=Math.round(255*(1-Math.pow(1-a/255,1.34)))
 }
}
