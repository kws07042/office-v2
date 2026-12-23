// Rebind the indoor pose's 12-bit deformation coefficients. No source
// artwork or face/fringe grids are transformed. Preserve the unbound
// basis separately so repeating the fit never compounds the weights.
const fs=require('fs'),sharp=require('sharp')
const bind=require('./jihyun-contact.js'),seoyun=require('./seoyun-contact.js')
process.chdir(__dirname)
async function fit(who){
 const file='data/'+who+'/home.js'
 const pack=JSON.parse(fs.readFileSync(file,'utf8').trim().replace(/^window\.rigData = /,'').replace(/;$/,''))
 const l=pack.meta.layers[0],mesh=Buffer.from(pack.assets[l.mesh],'base64')
 const base=who+'-home-basis.png'
 if(!fs.existsSync(base)||process.argv.includes('--refresh')){
  if(pack.meta.contactVersion)throw Error('Expected an unmodified home rig')
  fs.writeFileSync(base,Buffer.from(pack.assets[l.basis],'base64'))
 }
 const {data,info}=await sharp(base).raw().toBuffer({resolveWithObject:true})
 if(info.channels!==3||info.width!==l.features.length*l.per_row||info.height!==l.tex_size[1])throw Error('Unexpected basis')
 for(let i=0;i<l.verts;i++){
  const x=mesh.readFloatLE(i*16)+660,y=mesh.readFloatLE(i*16+4)
  if(y>864)continue
  const {rx,ry,root,jaw,grip,strand,head}=who==='jihyun'?bind('home',x,y):seoyun('ear',x,y)
  if(who==='seoyun'&&!grip&&!strand)continue
  const offset=(Math.floor(i/l.per_row)*info.width+i%l.per_row*l.features.length)*3
  l.features.forEach((feature,j)=>{
   const name=pack.meta.names[feature],scale=l.scales[j],at=offset+j*3
   const oldX=((data[at]*16+(data[at+1]>>4))-2048)*scale/2047
   const oldY=(((data[at+1]&15)*256+data[at+2])-2048)*scale/2047
   const target={cm1:[rx,ry],sin:[-ry,rx],nod:[0,root],open:[0,3.45*jaw],breath:[oldX*(1-grip),oldY*(1-grip)-6.96*grip],sway:[oldX,oldY]}[name]
   const hand={cm1:[rx,ry],sin:[-ry,rx],nod:[0,.67],sway:[.992,0],breath:[0,-6.94]}[name]||[0,0]
   let [u,v]=target||[oldX*(1-grip),oldY*(1-grip)]
   if(who==='seoyun'){
    const skull={cm1:[x-1059,y-502],sin:[502-y,x-1059],nod:[0,.992]}[name]
    const retain=skull?(1-grip)*(1-strand):1-grip
    const neck=skull?strand*head:0,wrist=1-retain-neck
    u=retain*oldX+wrist*hand[0]+neck*(skull?.[0]||0)
    v=retain*oldY+wrist*hand[1]+neck*(skull?.[1]||0)
   }
   const quant=n=>Math.max(0,Math.min(4095,2048+Math.round(n*2047/scale)))
   const a=quant(u),b=quant(v)
   data.set([a>>4,(a&15)*16+(b>>8),b&255],at)
  })
 }
 pack.assets[l.basis]=(await sharp(data,{raw:info}).png().toBuffer()).toString('base64')
 pack.meta.contactVersion=1
 fs.writeFileSync(file,'window.rigData = '+JSON.stringify(pack)+';\n')
}
Promise.all(['jihyun','seoyun'].map(fit)).catch(e=>{console.error(e);process.exitCode=1})
