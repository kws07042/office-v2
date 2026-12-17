const fs=require('fs'),sharp=require('sharp'),{createCanvas,loadImage,Path2D}=require('@napi-rs/canvas')
process.chdir(__dirname)
const read=n=>fs.readFileSync(n,'utf8')
const {art,rest,offsets,poses,moods,eyes,brows,lips,features,browTint}=new Function('Path2D',read('face.js')+'\n'+read('rig.js')+'\nreturn {art,rest,offsets,poses,moods,eyes,brows,lips,features,browTint}')(Path2D)
const root='parts/',records={},layout={}
async function render(i){
 const key=poses[i],stem='ria_'+key,[dx,dy]=offsets[i],x=800+dx,y=200+dy
 const suffix=i===4?'':'_'+key
 const dir='expressions/'+(i===4?'':key+'/'),out=root+dir
 fs.mkdirSync(out,{recursive:true})
 const atlas='source_face'+suffix+'.png',fringe='fringe'+suffix+'.png',base=stem+'_base.png'
 const face=art(createCanvas,await loadImage(root+atlas))
 function layer(name,settings,part){
  const c=createCanvas(480,400),g=c.getContext('2d')
  g.translate(-140-dx,-200-dy);face(g,{...rest,...settings},i,part)
  fs.writeFileSync(out+name+'.png',c.toBuffer('image/png'));records[name]={part,...settings}
 }
 for(let k of Object.keys(eyes))for(let s of ['L','R'])layer('eye_'+s+'_'+k,features([k,'calm','smile']),'eye_'+s)
 for(let k of Object.keys(brows))layer('brows_'+k,features(['normal',k,'smile']),'brows')
 for(let k of Object.keys(lips))layer('mouth_'+k,features(['normal','calm',k]),'mouth')
 for(let i=1;i<=3;i++)for(let s of ['L','R'])layer('eye_'+s+'_blink'+i,{left:1-i*.25,right:1-i*.25},'eye_'+s)
 for(let i=1;i<=4;i++)layer('mouth_talk'+i,{open:i*.22,smile:.54,width:.91},'mouth')
 layer('blush',{blush:1},'blush')
 for(let k of Object.keys(moods))layer('full_'+k,features(moods[k]),'all')
 layout[key]={base,atlas,expressionFolder:dir,fringeFile:fringe,expressions:[x,y],fringe:[x,y-100]}
 const tint=createCanvas(480,400),ctx=tint.getContext('2d')
 ctx.translate(-140-dx,-200-dy);ctx.globalAlpha=browTint;face(ctx,rest,i,'brows')
 await sharp(root+base).composite([{input:out+'full_calm.png',left:x,top:y},
  {input:root+fringe,left:x,top:y-100},{input:tint.toBuffer('image/png'),left:x,top:y}]).png().toFile('renders/'+stem+'.png')
}
;(async()=>{
 fs.mkdirSync('renders',{recursive:true})
 for(let i=0;i<poses.length;i++)await render(i)
 const layers=['base','blush','eye_L','eye_R','brows','mouth','fringe']
 fs.writeFileSync(root+'layout.json',JSON.stringify({canvas:[2080,3120],layers,layout,records},null,2))
 console.log(poses.length,Object.keys(records).length)
})()
