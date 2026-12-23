// Compare feature distances in the exported 1:1 images from check-sleeves.
// Coordinates below are quarter-scale, relative to the centre crop.
const sharp=require('sharp')
const wave=[[82,119],[112,140],[54,150],[84,180],[95,266]]
const hip=[[197,313],[207,337],[238,312],[290,263]]
const tests={
 ria0:[[[107,151],[103,172],[80,163],[73,199],[98,294]],[[250,398],[265,388],[261,366],[263,304]]],
 ria1:[wave,hip],ria2:[wave,hip],
 ria3:[[[108,151],[103,172],[80,163],[73,197],[110,281]],[[248,398],[258,380],[249,335],[224,290]]],
 yujin0:[[[247,255],[239,277],[202,255],[105,262]],[[109,267],[122,292],[158,282],[242,280]]],
 yujin1:[[[149,95],[128,92],[113,102],[120,132],[80,229]],[[206,308],[219,331],[250,317],[299,248]]],
 yujin2:[[[148,94],[132,88],[112,102],[113,135],[80,225]],[[206,308],[219,331],[250,317],[296,250]]],
 yujin3:[[[247,255],[239,277],[202,255],[111,262]],[[110,267],[122,292],[158,282],[242,280]]]
}
function track(a,b,[x,y]){
 const index=4*(1400*y+x)
 let best=Infinity,tx=0,ty=0
 function step(dx,dy){
  const d=1400*dy+dx
  let score=.02*(dx*dx+dy*dy)
  for(let v=-16;v<=16&&score<best;v+=2)for(let u=-16;u<=16;u+=2){
   const i=index+v*1400+u
   score+=Math.abs(a[i]-b[i+d])
  }
  if(score<best){best=score;tx=dx;ty=dy}
 }
 for(let y=-60;y<=60;y+=2)for(let x=-60;x<=60;x+=2)step(x,y)
 const r=tx,t=ty
 for(let j=t-2;j<=t+2;j++)for(let i=r-2;i<=r+2;i++)step(i,j)
 return [tx,ty]
}
;(async()=>{
 for(const [key,arms] of Object.entries(tests)){
  if(process.argv[3]&&!key.startsWith(process.argv[3]))continue
  const frames=await Promise.all([0,1,2].map(i=>sharp('motion-'+process.argv[2]+'/'+key+'-'+i+'.png').greyscale().raw().toBuffer()))
  for(const [side,points] of arms.entries()){
   const results=[0,2].map(i=>{
    const delta=points.map(q=>track(frames[1],frames[i],q))
    const changes=points.slice(1).map(([x,y],k)=>{
     const u=4*(x-points[k][0]),v=4*(y-points[k][1])
     return Math.hypot(u+delta[k+1][0]-delta[k][0],v+delta[k+1][1]-delta[k][1])-Math.hypot(u,v)
    })
    return Math.max(...changes.map(Math.abs)).toFixed(1)+' px ('+delta.join(' ')+')'
   })
   console.log(key,side,...results)
  }
 }
})().catch(e=>{console.error(e);process.exitCode=1})
