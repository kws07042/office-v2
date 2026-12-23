const sharp=require('sharp')
const tests={
 jihyun:[[[230,191],[210,197],[170,225],[262,285],[230,310],[180,285]],[[253,224],[191,217],[162,236],[196,260],[253,295],[230,331]],[[230,191],[210,197],[170,225],[263,285],[230,310],[180,285]]],
 seoyun:[[[208,132],[218,149],[220,174],[302,182],[284,211],[188,244]],[[208,132],[218,149],[220,174],[302,182],[284,211],[188,244]],[[179,309],[220,310],[162,367],[198,409],[295,335],[252,370]]]
}
async function measure(file,who){
 const {data,info:{width}}=await sharp(file).greyscale().raw().toBuffer({resolveWithObject:true})
 for(let i=0;i<3;i++){
  const out=[]
  for(const angle of [-1,1]){
   const vectors=[]
   for(const [x,y] of tests[who][i]){
    const orig=(y+466*i)*width+450+x
    let best=Infinity,vector
    for(let dx=-25;dx<=25;dx++)for(let dy=-25;dy<=25;dy++){
     const diff=angle*450+dy*width+dx
     let score=0
     for(let v=-9;v<=9&&score<best;v++)for(let u=-9;u<=9;u++){
      const k=orig+v*width+u
      score+=Math.abs(data[k]-data[k+diff])
     }
     if(score<best){best=score;vector=[dx,dy]}
    }
    vectors.push(vector)
   }
   const distance=Math.max(...vectors.flatMap(([x,y])=>vectors.map(([u,v])=>Math.hypot(x-u,y-v))))
   out.push(distance.toFixed(1)+' px '+vectors.map(v=>v.join(',')).join(' '))
  }
  console.log(file,i,out.join(' / '))
 }
}
;(async()=>{for(const file of process.argv.slice(2))await measure(file,require('path').basename(file).startsWith('s')?'seoyun':'jihyun')})()
