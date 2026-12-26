const fs=require('fs'),sharp=require('sharp'),root='Source/game/images/characters/'
const poses=['jihyun','ria','seoyun','yujin'].flatMap(w=>fs.readdirSync(root+w+'/live').sort().map(k=>[w,k]))
const smooth=(a,b,x)=>{let v=Math.min(1,Math.max(0,(x-a)/(b-a)));return v*v*(3-2*v)}
async function decode(dir,l){
const b=fs.readFileSync(dir+l.mesh),data=await sharp(dir+l.basis).removeAlpha().raw().toBuffer()
const point=i=>[b.readFloatLE(16*i)/2+330,b.readFloatLE(16*i+4)/2]
const offset=(i,k)=>3*(Math.floor(i/l.per_row)*l.tex_size[0]+i%l.per_row*l.features.length+k)
const xy=(i,k)=>{let a=offset(i,k),v=data.readUIntBE(a,3);return [(v>>12)-2048,(v&4095)-2048].map(t=>t*l.scales[k]/2047)}
const nearest=(x,y)=>{let [a,b]=point(0),[c,d]=point(l.verts-1);return Math.round((y-b)/(d-b)*(l.rows-1))*l.cols+Math.round((x-a)/(c-a)*(l.cols-1))}
return {data,point,offset,xy,nearest}
}
module.exports={fs,sharp,root,poses,smooth,decode}
