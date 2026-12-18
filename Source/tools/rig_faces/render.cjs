// 리그(WebGL)를 헤드리스 Chromium에서 돌려 표정별 프레임 PNG를 뽑는다. 네트워크 요청은 모두 막는다.
const {chromium}=require('playwright'),path=require('path'),fs=require('fs')
const [ROOT,who,poseArg,OUT]=process.argv.slice(2)
const EXPR={ // 게임 표정 이름 -> [눈, 눈썹, 입, 홍조, 시선]. 고개 기울기는 몸이 그대로 있도록 0으로 둔다.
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
// 인물별 기본 표정(neutral) 덮어쓰기. 없으면 리그의 calm(원화 얼굴)을 쓴다.
// 리아: 2026-12-18 사용자 선택 시안 E_eye106 (눈 relaxed를 1.06으로, 아래 눈꺼풀 arc .12, 눈썹 gentle, 입 smile 1.15, 홍조 .25)
const NEUTRAL={ria:{spec:['relaxed','gentle','smile',.25,0,0],over:{arc:.12,left:1.06,right:1.06,smile:1.15}}}
;(async()=>{
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']})
 const pg=await b.newPage()
 await pg.route('**/*',r=>r.request().url().startsWith('file://')?r.continue():r.abort())
 pg.on('pageerror',e=>console.log('pageerror:',e.message))
 const dir=path.join(ROOT,who)
 const files=['textures.js','source.js','face.js','rig.js'].filter(f=>fs.existsSync(path.join(dir,f)))
 fs.writeFileSync(path.join(dir,'_harness.html'),'<!doctype html><body>'+files.map(f=>`<script src="${f}"></script>`).join('')+'<canvas id=c width=2080 height=3120></canvas></body>')
 await pg.goto('file://'+path.join(dir,'_harness.html'))
 await pg.exposeFunction('save',(name,url)=>fs.writeFileSync(path.join(OUT,name+'.png'),Buffer.from(url.split(',')[1],'base64')))
 fs.mkdirSync(OUT,{recursive:true})
 const poses=poseArg==='all'?[0,1,2,3,4]:poseArg.split(',').map(Number)
 const log=await pg.evaluate(async([EXPR,poses,nv])=>{
  const C=typeof JihyunRig!=='undefined'?JihyunRig:typeof SeoyunRig!=='undefined'?SeoyunRig:PortraitRig
  const cv=document.getElementById('c'),rig=new C(cv),out=[]
  const calm=moods.calm
  for(const i of poses){
   await rig.pose(i)
   const shot=async(name,p)=>{rig.render({...rest,...p,tilt:0,sway:0,nod:0,breath:0,hair:0},0,0,[-660,0,2080,3120]);await save(poses_name(i)+'_'+name,cv.toDataURL())}
   function poses_name(i){return ['casual_pose01','casual_pose02','office_pose01','office_pose02','office_pose03'][i]}
   for(const [name,spec] of Object.entries(EXPR)){
    let f
    if(spec[0]==='@calm')f=nv?{...features(nv.spec),...nv.over,look:0}:{...features(calm),look:0}
    else{
     const br=spec[1]==='@gentle'?(brows.gentle?'gentle':'up'):spec[1]
     f=features([spec[0],br,spec[2],spec[3],0,spec[4]])
    }
    f.tilt=0
    await shot(name,f)
    if(f.left>.05||f.right>.05){
     await shot(name+'_blink1',{...f,left:f.left*.4,right:f.right*.4})
     await shot(name+'_blink',{...f,left:0,right:0,arc:0})
    }
    const big=f.open>=.5
    const t1=big?f.open*.55:f.open+.25, t2=big?f.open:Math.min(1,f.open+.5)
    const sm=f.smile*.7
    await shot(name+'_talk1',{...f,open:t1,smile:sm})
    await shot(name+'_talk2',{...f,open:t2,smile:sm})
    out.push(i+':'+name)
   }
  }
  return out.length
 },[EXPR,poses,NEUTRAL[who]||null])
 console.log(who,'frames for',log,'expressions')
 await b.close()
})()
