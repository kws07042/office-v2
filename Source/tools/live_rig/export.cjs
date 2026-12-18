// 실시간 리그 자산 뽑기: CharacterRigs/<인물>/의 WebGL 리그를 헤드리스 Chromium에서 돌려
// 게임(Source/game/live_rig.rpy)이 같은 움직임을 재현할 재료를 저장한다. 파일 밖으로 나가는 요청은 모두 막는다.
//
// 실행: node export.cjs <CharacterRigs 폴더> <인물> <all|0,1,..> <출력 폴더>
// 포즈마다 <출력>/<의상_포즈>/ 아래에:
//   layers.json             층 목록(정적 텍스처/매 프레임 다시 그리는 시트), 격자 크기, 특징 이름, 뼈 기준값
//   mesh_<n>.bin            층의 꼭짓점: 쉬는 자세 위치 x,y와 텍스처 좌표 u,v (float32)
//   tex_<n>.png             정적 텍스처(몸·앞머리·손 등)
//   sheets/<시트>_<상태>.png  표정·깜빡임·입 모양별 얼굴/눈썹/안경 시트
//   samples.bin             맞춤용 표본: [특징 K개, 모든 층 꼭짓점의 쉬는 자세 대비 dx,dy] × 표본 수 (float32)
//   reference/*.png         검증용 기준 프레임(2080x3120)과 reference.json
//
// 리그의 transform()은 꼭짓점마다 "특징(고개 cos-1·sin, 끄덕임, 상체 이동, 호흡, 입, 머리카락 관절, 팔 뼈)의
// 선형 결합"으로 쓸 수 있다. 표본마다 리그의 render()가 실제로 계산한 꼭짓점 위치를 저장해 두고,
// pack.py가 꼭짓점마다 계수를 최소제곱으로 맞춘다. 리그 코드를 옮겨 적지 않아도 되고, 오차를 직접 잴 수 있다.
const {chromium}=require('playwright'),path=require('path'),fs=require('fs')
const [ROOT,who,poseArg,OUT]=process.argv.slice(2)
const KEYS=['casual_pose01','casual_pose02','office_pose01','office_pose02','office_pose03']
const EXPR={ // Source/tools/rig_faces/render.cjs와 같은 대응: 게임 표정 -> [눈, 눈썹, 입, 홍조, 시선]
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
 const harness=path.join(dir,'_live_harness.html')
 fs.writeFileSync(harness,'<!doctype html><body>'+files.map(f=>`<script src="${f}"></script>`).join('')+'<canvas id=c width=2080 height=3120></canvas></body>')
 let base=OUT
 await pg.exposeFunction('setBase',k=>{base=path.join(OUT,k);for(const d of ['','sheets','reference'])fs.mkdirSync(path.join(base,d),{recursive:true})})
 await pg.exposeFunction('save',(name,url)=>fs.writeFileSync(path.join(base,name),Buffer.from(url.split(',')[1],'base64')))
 await pg.exposeFunction('saveText',(name,text)=>fs.writeFileSync(path.join(base,name),text))
 await pg.exposeFunction('saveBin',(name,b64,append)=>(append?fs.appendFileSync:fs.writeFileSync)(path.join(base,name),Buffer.from(b64,'base64')))
 await pg.goto('file://'+harness)
 const poses=poseArg==='all'?[0,1,2,3,4]:poseArg.split(',').map(Number)
 for(const i of poses){
  const info=await pg.evaluate(async([EXPR,KEYS,who,i,NEUTRAL])=>{
   // 텍스처를 올릴 때 원본(이미지·캔버스)을 텍스처에 붙여 둔다.
   if(!window.__patched){
    const orig=WebGLRenderingContext.prototype.texImage2D
    WebGLRenderingContext.prototype.texImage2D=function(...a){const t=this.getParameter(this.TEXTURE_BINDING_2D);if(t)t.__src=a[a.length-1];return orig.apply(this,a)}
    window.__patched=true
   }
   const C=typeof JihyunRig!=='undefined'?JihyunRig:typeof SeoyunRig!=='undefined'?SeoyunRig:PortraitRig
   const cv=document.getElementById('c'),rig=window.__rig??=new C(cv)
   await rig.pose(i)
   await setBase(KEYS[i])
   const view=[-660,0,2080,3120]
   const b64=f32=>{let s='';const u=new Uint8Array(f32.buffer);for(let k=0;k<u.length;k+=32768)s+=String.fromCharCode(...u.subarray(k,k+32768));return btoa(s)}
   const nv=NEUTRAL[who],neutral=nv?{...features(nv.spec),...nv.over,look:0,tilt:0}:{...features(moods.calm),look:0,tilt:0}
   const H=rig.hair.x.length
   const isYujin=who==='yujin',isJihyun=who==='jihyun',isSeoyun=who==='seoyun'
   const touch=isYujin&&typeof contact==='function'&&contact(i)
   // 특징 이름과 계산. 게임(live_rig.rpy)의 live_features()와 순서·식이 같아야 한다.
   const names=['cm1','sin','nod','sway','breath','open']
   if(isYujin)names.push('neck','wristc','wrists')
   for(let k=0;k<H;k++)names.push('h'+k)
   if(isJihyun)names.push('abs0','abs1','abs2')
   if(touch)for(const bone of ['p','f','u'])for(const q of ['C','S','x','y'])names.push(bone+q)
   if(isSeoyun&&i===4)names.push('ax','ay','uc','us','lc','ls')
   // 팔 뼈 값은 고개·호흡·상체 이동에서 계산되어 자연스러운 움직임만으로는 서로 거의 비례한다.
   // 그러면 최소제곱 계수가 서로 상쇄되는 큰 값이 되어 양자화에 약해진다. transform()은 뼈 값에 대해
   // 선형이므로, 무작위 표본에서는 solveArm/solveArm03이 서로 독립인 무작위 뼈 값을 돌려주게 바꿔 둔다.
   window.__origArm??=typeof solveArm==='function'?solveArm:null
   window.__origArm03??=typeof solveArm03==='function'?solveArm03:null
   let boneOverride=null
   if(window.__origArm)window.solveArm=(...a)=>boneOverride?boneOverride.arm:window.__origArm(...a)
   if(window.__origArm03)window.solveArm03=(...a)=>boneOverride?boneOverride.arm03:window.__origArm03(...a)
   function bones(p){
    const c=Math.cos(p.tilt*rad),s=Math.sin(p.tilt*rad),out=[]
    if(touch)for(const bn of solveArm(p,i,c,s))out.push(bn.C,bn.S,bn.x,bn.y)
    if(isSeoyun&&i===4){const a=solveArm03(p,anchorMotion(p,570,1180));out.push(a.x,a.y,a.uc,a.us,a.lc,a.ls)}
    return out
   }
   const restP={...rest,...neutral}
   const boneRest=bones(restP)
   function feats(p,h){
    const f=[Math.cos(p.tilt*rad)-1,Math.sin(p.tilt*rad),p.nod,p.sway,p.breath,p.open]
    if(isYujin)f.push(p.neck,Math.cos(p.wrist*rad)-1,Math.sin(p.wrist*rad))
    for(let k=0;k<H;k++)f.push(h[k])
    if(isJihyun)f.push(Math.abs(h[0]),Math.abs(h[1]),Math.abs(h[2]))
    bones(p).forEach((v,k)=>f.push(v-boneRest[k]))
    return f
   }
   const draw=(p,h)=>{rig.hair.x.fill(0);rig.hair.v.fill(0);if(h)h.forEach((v,k)=>rig.hair.x[k]=v);rig.render({...restP,...p},0,0,view)}
   // 1) 쉬는 자세의 꼭짓점과 층 정보
   draw({},null)
   const dyn=['sheet','browSheet','veil','optics'].filter(k=>rig[k])
   const layers=[]
   const toPng=(src,w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(src,0,0,w,h);return c.toDataURL('image/png')}
   const restXY=[]
   for(const [n,L] of rig.layers.entries()){
    const v=L.vertices,V=v.length/4
    let cols=0;while(cols<V&&v[cols*4+3]===v[3])cols++
    const rows=V/cols
    if(rows!==Math.round(rows)||L.count!==(cols-1)*(rows-1)*6)throw Error('layer '+n+' is not a grid')
    let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9
    const xy=new Float32Array(V*2)
    for(let k=0;k<V;k++){xy[2*k]=v[4*k];xy[2*k+1]=v[4*k+1];x0=Math.min(x0,v[4*k]);x1=Math.max(x1,v[4*k]);y0=Math.min(y0,v[4*k+1]);y1=Math.max(y1,v[4*k+1])}
    restXY.push(xy)
    const src=L.texture.__src,prop=dyn.find(k=>rig[k]===src)
    // 몸처럼 큰 층은 리그 1단위당 0.5px(지금 게임 입상과 같은 해상도), 나머지는 1px. 원본보다 키우지 않는다.
    const bw=x1-x0,bh=y1-y0,ppu=bw*bh>=1e6?.5:1
    const tw=Math.max(1,Math.min(src.width,Math.round(bw*ppu))),th=Math.max(1,Math.min(src.height,Math.round(bh*ppu)))
    await saveBin('mesh_'+n+'.bin',b64(new Float32Array(v)),false)
    const rec={n,verts:V,cols,rows,bbox:[x0,y0,x1,y1],size:[tw,th]}
    if(prop)rec.sheet=prop
    else{rec.image='tex_'+n+'.png';await save(rec.image,toPng(src,tw,th))}
    layers.push(rec)
   }
   // 2) 표정·깜빡임·입 모양 시트
   const states={}
   const shot=async(name,f)=>{
    draw(f,null)
    states[name]={open:f.open||0}
    for(const L of layers)if(L.sheet)await save('sheets/'+L.sheet+'_'+name+'.png',toPng(rig[L.sheet],L.size[0],L.size[1]))
   }
   for(const [name,spec] of Object.entries(EXPR)){
    let f
    if(spec[0]==='@calm')f={...neutral}
    else{const br=spec[1]==='@gentle'?(brows.gentle?'gentle':'up'):spec[1];f=features([spec[0],br,spec[2],spec[3],0,spec[4]]);f.tilt=0}
    await shot(name,f)
    if(f.left>.05||f.right>.05){
     await shot(name+'_blink1',{...f,left:f.left*.4,right:f.right*.4})
     await shot(name+'_blink',{...f,left:0,right:0,arc:0})
    }
    const big=f.open>=.5,t1=big?f.open*.55:f.open+.25,t2=big?f.open:Math.min(1,f.open+.5),sm=f.smile*.7
    await shot(name+'_talk1',{...f,open:t1,smile:sm})
    await shot(name+'_talk2',{...f,open:t2,smile:sm})
   }
   // 3) 맞춤용 표본: 게임과 같은 자동 연기로 머리카락을 시뮬레이션한 궤적 + 무작위 자세
   let seed=12345+i*7919
   const rnd=()=>((seed=(seed*1103515245+12345)%2147483648)/2147483648)
   const U=(a,b)=>a+(b-a)*rnd()
   const auto=(t,voice)=>{
    const a=.84,f=t*Math.PI/9,p={
     breath:a*(.78*Math.sin(4*f-.6)+.19*Math.sin(8*f)+.13*Math.sin(5*f)),
     tilt:a*(1.72*Math.sin(2*f)+.66*Math.sin(5*f)),
     nod:a*(2.2*Math.sin(4*f)+1.3*Math.cos(7*f))+voice*2,
     sway:a*8*Math.sin(2*f-.6),open:voice}
    if(isYujin){p.neck=a*1.6*Math.sin(2*f-.38);p.wrist=a*(touch?.38:.23)*Math.sin(4*f-.84)}
    return p
   }
   const wind=t=>.84*(4.6*Math.sin(t*Math.PI/3)+2.3*Math.sin(t*5*Math.PI/9))
   const voiceAt=t=>(t%6)<2.5?.6*Math.min(1,Math.max(0,.42+.52*(Math.sin(t*23)+.34*Math.sin(t*41)))):0
   function trajectory(warp,shift,seconds,every){
    const hair=new rig.hair.constructor(),out=[]
    for(let s=0;s<seconds*60;s++){
     const t=s/60*warp+shift,p=auto(t,voiceAt(t))
     hair.step(1/60*warp,{...restP,...p},wind(t))
     if(s%every===0&&s>120)out.push([p,Array.from(hair.x)])
    }
    return out
   }
   const train=trajectory(1,0,42,18)
   const range=new Array(H).fill(1)
   for(const [,h] of train)h.forEach((v,k)=>range[k]=Math.max(range[k],Math.abs(v)*1.25))
   const restBones=bones(restP)
   const randomBones=()=>{
    const v=restBones.map((r,k)=>r+((touch?k%4<2:k>=2)?U(-.3,.3):U(-30,30)))
    if(touch)return {arm:[0,1,2].map(j=>({C:v[4*j],S:v[4*j+1],x:v[4*j+2],y:v[4*j+3]}))}
    if(isSeoyun&&i===4)return {arm03:{ex:831,ey:929,x:v[0],y:v[1],uc:v[2],us:v[3],lc:v[4],ls:v[5]}}
    return null
   }
   for(let k=0;k<120;k++){
    // 고개는 넓게(±30도) 흔들어 cos-1과 sin이 잘 갈리게 한다. 지현 pose 2는 끄덕임 8 이상에서 비선형이라 그 안에서만.
    const p={tilt:U(-30,30),nod:U(-8,8),sway:U(-12,12),breath:U(-1.5,1.5),open:U(0,1)}
    if(isYujin){p.neck=U(-3,3);p.wrist=U(-3,3)}
    train.push([p,range.map(r=>U(-r,r)),randomBones()])
   }
   const hold=trajectory(1.37,3.1,26,20)
   const all=train.concat(hold)
   const K=names.length,Vt=restXY.reduce((s,a)=>s+a.length/2,0)
   for(const [k,[p,h,bo]] of all.entries()){
    boneOverride=bo||null
    draw(p,h)
    const row=new Float32Array(K+2*Vt),f=feats({...restP,...p},h)
    f.forEach((v,j)=>row[j]=v)
    let o=K
    for(const [n,L] of rig.layers.entries()){
     const v=L.vertices,xy=restXY[n]
     for(let q=0;q<xy.length/2;q++){row[o++]=v[4*q]-xy[2*q];row[o++]=v[4*q+1]-xy[2*q+1]}
    }
    await saveBin('samples.bin',b64(row),k>0)
   }
   boneOverride=null
   // 4) 검증용 기준 프레임(기본 표정, 머리카락 값 고정)
   const refs={}
   const refStates={rest:[{},null],a:hold[5],b:hold[17],c:train[train.length-3]}
   for(const [name,[p,h]] of Object.entries(refStates)){
    const q={...p,open:0}
    draw(q,h)
    await save('reference/'+name+'.png',cv.toDataURL('image/png'))
    refs[name]={p:Object.fromEntries(Object.entries({...restP,...q}).filter(([k])=>['tilt','nod','sway','breath','open','neck','wrist'].includes(k))),h:h?Array.from(h):new Array(H).fill(0)}
   }
   await saveText('reference.json',JSON.stringify(refs))
   const meta={who,pose:i,key:KEYS[i],view,hair:H,names,boneRest,layers,states,samples:{train:train.length,hold:hold.length,K,verts:Vt}}
   await saveText('layers.json',JSON.stringify(meta))
   return {key:KEYS[i],layers:layers.length,verts:Vt,K,states:Object.keys(states).length,samples:all.length}
  },[EXPR,KEYS,who,i,NEUTRAL])
  console.log(who,JSON.stringify(info))
 }
 fs.unlinkSync(harness)
 await b.close()
})()
