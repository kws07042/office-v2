// 리그(WebGL)를 헤드리스 Chromium에서 열어 Ren'Py 실시간 리그용 재료를 뽑는다. 파일 밖 요청은 모두 막는다.
// node export.cjs <CharacterRigs 폴더> <인물> <포즈 번호> <출력 폴더>
//   textures/body.png, fringe.png         몸·앞머리 원본 텍스처 (리그가 쓰는 그대로)
//   sheets/<표정>[_blink1|_blink|_talk1|_talk2].png, brows_<...>.png   얼굴·눈썹 시트(480x400)
//   fields.json                            세 메쉬의 꼭짓점 가중치(binding, fringeWeight)
//   reference/<이름>.png + reference.json  검증용 기준 프레임(파라미터와 함께)
const {chromium}=require('playwright'),path=require('path'),fs=require('fs')
const [ROOT,who,poseArg,OUT]=process.argv.slice(2)
const pose=Number(poseArg)
const EXPR={ // Source/tools/rig_faces/render.cjs와 같은 대응
 neutral:['@calm'],
 smile:['soft','@gentle','smile',.35,1],
 laugh:['happy','@gentle','laugh',.6,1],
 blush:['down','sad','smile',1,-4],
 sad:['soft','sad','sad',.18,-3],
 serious:['normal','stern','plain',0,0],
 surprise:['wide','up','oh',.1,0],
 pout:['normal','stern','small',.45,-2],
 teary:['down','sad','sad',.5,-3],
}
// 검증용 파라미터: 고개·끄덕임·상체·호흡·입과 머리카락 관절 값
const REFS={
 rest:{p:{},h:[]},
 tilt:{p:{tilt:8,nod:4},h:[]},
 sway:{p:{sway:24,breath:1},h:[]},
 breath_in:{p:{breath:-1,nod:-5,tilt:-6},h:[]},
 hair:{p:{tilt:3},h:[6,-4,7,10,18,-22,-9,14,25,8,-7,6,-5,4,3,-6,5,-4]},
}
;(async()=>{
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']})
 const pg=await b.newPage()
 await pg.route('**/*',r=>r.request().url().startsWith('file://')?r.continue():r.abort())
 pg.on('pageerror',e=>console.log('pageerror:',e.message))
 const dir=path.join(ROOT,who)
 const files=['textures.js','source.js','face.js','rig.js'].filter(f=>fs.existsSync(path.join(dir,f)))
 const harness=path.join(dir,'_live_harness.html')
 fs.writeFileSync(harness,'<!doctype html><body>'+files.map(f=>`<script src="${f}"></script>`).join('')+'<canvas id=c width=2080 height=3120></canvas></body>')
 for(const d of ['textures','sheets','reference'])fs.mkdirSync(path.join(OUT,d),{recursive:true})
 await pg.exposeFunction('save',(name,url)=>fs.writeFileSync(path.join(OUT,name),Buffer.from(url.split(',')[1],'base64')))
 await pg.exposeFunction('saveText',(name,text)=>fs.writeFileSync(path.join(OUT,name),text))
 await pg.goto('file://'+harness)
 const info=await pg.evaluate(async([EXPR,REFS,i])=>{
  const C=typeof JihyunRig!=='undefined'?JihyunRig:typeof SeoyunRig!=='undefined'?SeoyunRig:PortraitRig
  const cv=document.getElementById('c'),rig=new C(cv)
  await rig.pose(i)
  const view=[-660,0,2080,3120]
  // 1) 원본 텍스처를 PNG로 (리그가 쓰는 이미지 그대로)
  const toPng=async src=>{const img=new Image();img.src=src;await img.decode();const c=document.createElement('canvas');c.width=img.width;c.height=img.height;c.getContext('2d').drawImage(img,0,0);return [c.toDataURL('image/png'),img.width,img.height]}
  const [body,bw,bh]=await toPng(textures['b'+i]);await save('textures/body.png',body)
  const [fr,fw,fh]=await toPng(textures['fringe'+i]);await save('textures/fringe.png',fr)
  // 2) 꼭짓점 가중치: 리그의 mesh()와 같은 격자
  const [ox,oy]=offsets[i]
  const meshes={
   body:[-660,0,2080,3120,130,195,false],
   face:[140,200,480,400,30,25,false],
   fringe:[140+ox,100+oy,480,440,120,110,true],
  }
  const keys=['root','follow','neckOffset','upper','ribs','temple','lock','side','tails','fall','wisp','end','jaw','bangL','bangR','pin','px','py','a','b']
  const fields={}
  for(const [name,[x,y,w,h,n,m,fringe]] of Object.entries(meshes)){
   const rows=[]
   for(let v=0;v<=m;v++)for(let u=0;u<=n;u++){
    const xx=x+w*u/n,yy=y+h*v/m,bone=binding(xx,yy,i)
    rows.push(keys.map(k=>+bone[k].toFixed(5)).concat([fringe?+fringeWeight(xx,yy,i).toFixed(5):0]))
   }
   fields[name]={rect:[x,y,w,h],grid:[n,m],keys:keys.concat(['fringe']),rows}
  }
  await saveText('fields.json',JSON.stringify({pose:i,offsets:[ox,oy],chin:chinY(i),fields}))
  // 3) 얼굴·눈썹 시트: 리그의 render가 시트에 그린 결과를 그대로 저장
  const sheetShot=async(name,f)=>{
   rig.hair.x.fill(0);rig.hair.v.fill(0)
   rig.render({...rest,...f,tilt:0,sway:0,nod:0,breath:0,hair:0},0,0,view)
   await save('sheets/'+name+'.png',rig.sheet.toDataURL('image/png'))
   await save('sheets/brows_'+name+'.png',rig.browSheet.toDataURL('image/png'))
  }
  const calm=moods.calm,out=[]
  for(const [name,spec] of Object.entries(EXPR)){
   let f
   if(spec[0]==='@calm')f={...features(calm),look:0}
   else{const br=spec[1]==='@gentle'?(brows.gentle?'gentle':'up'):spec[1];f=features([spec[0],br,spec[2],spec[3],0,spec[4]])}
   f.tilt=0
   await sheetShot(name,f);out.push(name)
   if(f.left>.05||f.right>.05){
    await sheetShot(name+'_blink1',{...f,left:f.left*.4,right:f.right*.4})
    await sheetShot(name+'_blink',{...f,left:0,right:0,arc:0})
   }
   const big=f.open>=.5,t1=big?f.open*.55:f.open+.25,t2=big?f.open:Math.min(1,f.open+.5),sm=f.smile*.7
   await sheetShot(name+'_talk1',{...f,open:t1,smile:sm})
   await sheetShot(name+'_talk2',{...f,open:t2,smile:sm})
  }
  // 4) 기준 프레임: 기본 표정 + 몸 파라미터 + 머리카락 관절 값 (hair.step은 dt=0이면 그대로 둔다)
  const refs={}
  const f0={...features(calm),look:0,tilt:0}
  for(const [name,{p,h}] of Object.entries(REFS)){
   rig.hair.x.fill(0);rig.hair.v.fill(0);h.forEach((v,k)=>rig.hair.x[k]=v)
   const params={...rest,...f0,sway:0,nod:0,breath:0,hair:0,...p}
   rig.render(params,0,0,view)
   await save('reference/'+name+'.png',cv.toDataURL('image/png'))
   refs[name]={tilt:params.tilt,nod:params.nod,sway:params.sway,breath:params.breath,open:params.open,h:Array.from(rig.hair.x)}
  }
  await saveText('reference.json',JSON.stringify(refs))
  return {body:[bw,bh],fringe:[fw,fh],sheets:out.length,browTint}
 },[EXPR,REFS,pose])
 fs.unlinkSync(harness)
 console.log(JSON.stringify(info))
 await b.close()
})()
