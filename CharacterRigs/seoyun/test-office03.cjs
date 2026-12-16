// Run with node seoyun/test-office03.cjs from the package root.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const source=['face.js','rig.js'].map(file=>fs.readFileSync(path.join(__dirname,file),'utf8')).join('\n')
const {rest,Hair,transform,binding}=Function(source+';return {rest,Hair,transform,binding}')()
function sample(breath,hair,sway=0){
 const params={...rest,breath,hair,sway}
 const dynamics=new Hair()
 dynamics.step(1.4,params,hair/3)
 const fn=transform(params,dynamics.x)
 return ([x,y])=>fn(binding(x,y,4),[])
}
function length([x,y],[u,v]){return Math.hypot(x-u,y-v)}
// Cross-sections from the shoulder through the cuff to the wrist.
const spans=[[[588,729],[700,628]],[[633,812],[754,688]],[[698,865],[812,745]],[[758,902],[879,836]],[[768,953],[898,962]],[[742,1012],[826,1078]],[[704,1060],[781,1127]],[[673,1101],[739,1161]]]
let largest=0
for(const segment of spans){
 const [a,b]=segment
 const min=sample(-1,0),max=sample(1,0)
 const change=Math.abs(length(min(a),min(b))-length(max(a),max(b)))
 largest=Math.max(largest,change)
 assert.ok(change<.35,'Width drift at '+a+' to '+b)
 for(const pt of segment)assert.ok(length(sample(0,-21)(pt),sample(0,21)(pt))<1e-6,'Hair pulled sleeve at '+pt)
}
console.log('Max width change:',largest.toFixed(3),'px')
for(const breath of [-1,1])for(const hair of [-21,21])for(const sway of [-36,36]){
 const pos=sample(breath,hair,sway)
 for(let x=472;x<984;x+=16)for(let y=544;y<1312;y+=16){
  const a=pos([x,y]),b=pos([x+16,y]),c=pos([x,y+16]),d=pos([x+16,y+16])
  for(const [u,v,w] of [[a,b,c],[d,c,b]]){
   const area=(v[0]-u[0])*(w[1]-u[1])-(v[1]-u[1])*(w[0]-u[0])
   assert.ok(area>0,'Inverted mesh at '+x+','+y)
  }
 }
}
