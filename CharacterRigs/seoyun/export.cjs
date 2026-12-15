const fs=require('fs'),{createCanvas,loadImage}=require('@napi-rs/canvas')
const path='seoyun/parts/',out=path+'expressions/'
fs.mkdirSync(out,{recursive:true})
eval(fs.readFileSync('seoyun/face.js','utf8')+';globalThis.library={features,moods,eyes,brows,lips,art}')
;(async()=>{
 const {features,moods,eyes,brows,lips,art}=library
 const draw=art(createCanvas,await loadImage(path+'source_atlas.png'))
 const records={}
 const base=features(moods.calm)
 function write(name,settings,layer){
  const c=createCanvas(330,270),g=c.getContext('2d')
  g.translate(-235,-240);draw(g,{...base,...settings},4,layer)
  fs.writeFileSync(out+name+'.png',c.toBuffer('image/png'));records[name]={layer,...settings}
 }
 for(let k of Object.keys(eyes)){
  let data=features([k,'calm','smile'])
  for(let s of ['L','R'])write('eye_'+s+'_'+k,data,'eye_'+s)
 }
 for(let k of Object.keys(brows))write('brows_'+k,features(['normal',k,'smile']),'brows')
 for(let k of Object.keys(lips))write('mouth_'+k,features(['normal','calm',k]),'mouth')
 for(let i=1;i<=3;i++)for(let s of ['L','R'])write('eye_'+s+'_blink'+i,{left:1-i*.25,right:1-i*.25},'eye_'+s)
 for(let i=1;i<=4;i++)write('mouth_talk'+i,{open:i*.22,smile:.54,width:.91},'mouth')
 write('blush',{blush:1},'blush')
 for(let k of Object.keys(moods))write('full_'+k,features(moods[k]),'all')
 const origins={casual_pose01:[897,261],casual_pose02:[893,253],office_pose01:[893,240],office_pose02:[893,241],office_pose03:[895,240]}
 fs.writeFileSync(path+'layout.json',JSON.stringify({canvas:[2080,3120],layers:['base','blush','eye_L','eye_R','brows','mouth','fringe'],base:[460,0],head:[740,0],body:[460,0],fringe:[890,120],expressions:origins,records},null,2))
 console.log('expressions',Object.keys(records).length)
})()