const fs=require('fs'),{createCanvas,loadImage,Path2D}=require('@napi-rs/canvas')
process.chdir(__dirname)
const read=n=>fs.readFileSync(n,'utf8')
const {Y,art,rest,offsets,poses,moods,eyes,brows,lips,features,specs}=new Function('Path2D',read('face.js')+'\n'+read('rig.js')+'\nreturn {Y,art,rest,offsets,poses,moods,eyes,brows,lips,features,specs:Y?spectacles:null}')(Path2D)
const textures=new Function(read('textures.js')+';return textures')()
const name=Y?'yujin':'ria',root='parts/',out=root+'expressions/'
const write=(file,c)=>fs.writeFileSync(file+'.png',c.toBuffer('image/png'))
async function exportParts(){
 fs.mkdirSync(out,{recursive:true})
 fs.mkdirSync('renders',{recursive:true})
 const face=art(createCanvas,await loadImage(textures.atlas)),fringe=await loadImage('parts/fringe.png')
 const records={},layout={}
 function layer(key,settings,part){
  const c=createCanvas(480,400),g=c.getContext('2d')
  g.translate(-140,-200);face(g,{...rest,...settings},4,part)
  write(out+key,c);records[key]={part,...settings}
 }
 for(let k of Object.keys(eyes))for(let s of ['L','R'])layer('eye_'+s+'_'+k,features([k,'calm','smile']),'eye_'+s)
 for(let k of Object.keys(brows))layer('brows_'+k,features(['normal',k,'smile']),'brows')
 for(let k of Object.keys(lips))layer('mouth_'+k,features(['normal','calm',k]),'mouth')
 for(let i=1;i<=3;i++)for(let s of ['L','R'])layer('eye_'+s+'_blink'+i,{left:1-i*.25,right:1-i*.25},'eye_'+s)
 for(let i=1;i<=4;i++)layer('mouth_talk'+i,{open:i*.22,smile:.54,width:.91},'mouth')
 layer('blush',{blush:1},'blush')
 for(let k of Object.keys(moods))layer('full_'+k,features(moods[k]),'all')
 for(let i=0;i<5;i++){
  const key=poses[i],stem=name+'_'+key,[dx,dy]=offsets[i],x=800+dx,y=200+dy
  const c=createCanvas(2080,3120),g=c.getContext('2d')
  const base=stem+'_base.png'
  g.drawImage(await loadImage(root+base),0,0)
  g.save();g.translate(660,0);face(g,rest,i);g.restore()
  g.drawImage(fringe,x,y-100)
  const finger=textures['hand'+i]?await loadImage(textures['hand'+i]):null
  layout[key]={base,expressions:[x,y],fringe:[x,y-100]}
  if(!Y){write('renders/'+stem,c);continue}
  const dir='glasses/'+key+'/'
  fs.mkdirSync(root+dir,{recursive:true})
  const glass=createCanvas(2080,3120),ctx=glass.getContext('2d')
  ctx.translate(x,y)
  for(let p of ['arms','pads','bridge','rims','shadow','lenses','frame','all']){
   ctx.clearRect(-x,-y,2080,3120);specs(ctx,p)
   write(root+dir+p,glass)
  }
  const rec=layout[key]
  rec.glasses=dir;rec.glassesOrigin=[0,0]
  if(finger){
   rec.fingers=['fingers_'+i+'.png',820,270]
   g.drawImage(finger,820,270)
   ctx.globalCompositeOperation='destination-out'
   ctx.drawImage(finger,820-x,270-y)
  }
  write('renders/'+stem+'_off',c)
  write(root+dir+'overlay',glass)
  g.drawImage(glass,0,0)
  write('renders/'+stem+'_on',c)
 }
 const layers=['base','blush','eye_L','eye_R','brows','mouth','fringe']
 if(Y)layers.push('shadow','lenses','frame','fingers')
 fs.writeFileSync(root+'layout.json',JSON.stringify({canvas:[2080,3120],layers,layout,records},null,2))
 console.log(name,Object.keys(records).length,'expression images,',Object.keys(layout).length,'poses')
}
exportParts()
