'use strict'
const $=id=>document.getElementById(id)
const icons={
 play:'M6 4L20 12L6 20Z', pause:'M6 4H10V20H6Z M14 4H18V20H14Z',
 reset:'M4 10a8 8 0 1 1 1 7M4 4v6h6',
 save:'M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4',
 eye:'M2 12Q12 0 22 12Q12 24 2 12M9 12a3 3 0 1 0 6 0a3 3 0 1 0-6 0',
 rig:'M12 7v10M7 6l-3 9m13-9 3 9M5 10h14M12 2a2.5 2.5 0 1 1 0 5 2.5 2.5 0 1 1 0-5M12 17l-4 5m4-5 4 5',
 expand:'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6',
 bg:'M3 4h18v16H3z M3 16l6-6 5 5 3-3 4 4 M15 8h1',
 voice:'M3 10v4m4-8v12m5-16v20m5-16v12m4-8v4'
}
function icon(k){return '<svg viewBox="0 0 24 24"><path d="'+icons[k]+'"/></svg>'}
for(let e of document.querySelectorAll('[data-icon]'))e.insertAdjacentHTML('afterbegin',icon(e.dataset.icon))
const stage=$('stage'),guide=$('guide'),ctx=guide.getContext('2d'),actor=$('actor')
stage.style.setProperty('--sky','url('+textures.bg+')')
const rig=(()=>{try{return new PortraitRig(actor)}catch(e){$('error').hidden=false;$('error').textContent=e.message;throw e}})()
let neutralHold=false
let play=!matchMedia('(prefers-reduced-motion: reduce)').matches,auto=false,speak=false,pins=false,mesh=false
let clock=0,manualBlink=10,zoom=1,cam=1290,pose=0,selected='calm',parts=[...moods.calm]
const switches={breathing:true,blinking:true,gaze:true,gesture:true,flow:true}
const config={power:.84,speed:1,...bustDefaults}
rig.morphSettings=config
let hotKey='',target={...rest},current={...rest},view,drag=null,handles=[]
const sequence=[[0,'calm'],[2.1,'curious'],[4.65,'wow'],[5.85,'shy'],[8.6,'joy'],[10.4,'calm'],[12.4,'worry'],[14.65,'curious'],[16.05,'wink'],[17,'calm']]
const moodNames=['기본','활짝','수줍음','궁금','놀람','걱정','진지','윙크']
const poseNames=['속옷 1','속옷 2']
const buttons=(id,labels,click)=>labels.map((name,i)=>{
 let b=document.createElement('button');b.textContent=name;b.onclick=()=>click(i,b);$(id).append(b);return b
})
function select(id,index){[...$(id).children].forEach((b,i)=>{b.classList.toggle('sel',i===index);b.setAttribute('aria-pressed',i===index)})}
function toggle(id,on){$(id).classList.toggle('sel',on);$(id).setAttribute('aria-pressed',on)}
function canvas(w,h){return Object.assign(document.createElement('canvas'),{width:w,height:h})}
async function image(url){let a=new Image();a.src=url;await a.decode();return a}
let thumbSerial=0,miniRig
async function thumbs(){
 const token=++thumbSerial
 if(!miniRig)miniRig=new PortraitRig(canvas(192,165))
 const small=miniRig
 function draw(btn,p,mood){
  const c=small.canvas;c.height=mood?165:154
  const w=mood?458:1050,center=small.map.pivot[0]*2-660
  const state={...rest,...p}
  if(typeof optical!=='undefined')for(const k in optical)state[k]=target[k]
  small.render(state,0,0,[center-w/2,mood?small.map.pivot[1]*2-302:18,w,c.height*w/192])
  const pic=canvas(c.width,c.height);pic.getContext('2d').drawImage(c,0,0)
  btn.querySelector('canvas')?.remove();btn.prepend(pic)
 }
 for(const i of [0,1]){
  await small.pose(i);if(token!==thumbSerial)return
  draw($('poses').children[i],rest,false)
  if(i===pose)Object.values(moods).forEach((a,j)=>draw($('feelings').children[j],features(a),true))
 }
}
async function setPose(i){pose=i;select('poses',i);await rig.pose(i);if(rig.slot===i&&miniRig)thumbs()}
buttons('poses',poseNames,setPose)
function tab(i){
 select('tabs',i);['express','pieces','bones'].forEach((key,n)=>$(key).hidden=n!==i)
 if(i===2){
  setAuto(false);pins=true
  if(!rigMode)lastZoom=zoom
  modeTab(rigMode)
 }else{
  if(rigMode)$('zoom').children[lastZoom].click()
  pins=false;mesh=false
 }
 sync()
}
;[...$('tabs').children].forEach((b,j)=>b.onclick=()=>tab(j))
;[...$('zoom').children].forEach((b,j)=>b.onclick=()=>{zoom=j;select('zoom',j)})
function setAuto(on){auto=on;toggle('auto',on)}
function mood(key){
 selected=key;parts=[...moods[key]];Object.assign(target,features(parts));sync()
}
buttons('feelings',moodNames,i=>{setAuto(false);mood(Object.keys(moods)[i])})
const controls=[]
function slider(parent,key,name,min,max,step=1,state=null){
 const el=document.createElement('label');el.className='range';el.innerHTML='<span>'+name+'</span><input type="range" min="'+min+'" max="'+max+'" step="'+step+'"><output></output>'
 $(parent).append(el)
 el.dataset.key=key
 let input=el.children[1],out=el.lastChild
 input.setAttribute('aria-label',name)
 input.onpointerenter=()=>hotKey=key
 input.onpointerleave=()=>hotKey=''
 function update(){let value=(state||target)[key];input.value=value;out.value=Object.hasOwn(bustDefaults,key)?Math.round(value)+"%":step===1?Math.round(value):Number(value.toFixed(2))}
 input.oninput=()=>{if(!state){setAuto(false);selected='';if(['open','width','smile'].includes(key))speak=false}
  if(state)state[key]=+input.value;else setValue(key,+input.value)
  sync()}
 if(key in optical)input.onchange=()=>thumbs()
 controls.push(update);update()
}
const categories=[eyes,brows,lips]
const labels=[['기본','또렷','나른','크게','웃음','윙크','감기','아래로'],['기본','올림','처짐','모음','한쪽만'],['미소','무표정','웃음','오','시무룩','살짝']]
;['눈','눈썹','입'].forEach((name,k)=>{
 let id='part'+k;$('pieces').insertAdjacentHTML('beforeend','<h2>'+name+'</h2><div class="box" id="'+id+'"></div>')
 buttons(id,labels[k],i=>{
  setAuto(false);selected='';parts[k]=Object.keys(categories[k])[i]
  const data=features(parts)
  for(let key of [['left','right','arc','dy'],['rise','slope','asym'],['smile','open','width']][k])target[key]=data[key]
  if(k===2)speak=false
  sync()
 })
})
slider('pieces','blush','볼 붉기',0,1,.01)
slider('pieces','look','시선',-6,6,.1)
slider('pieces','smile','입꼬리',-1,1,.01)
slider('pieces','width','입 너비',.4,1.1,.01)
const baseSliders=[['tilt','고개 기울기',-8,11,.1],['nod','끄덕임',-9,9,.1],['sway','상체 이동',-36,36],['breath','호흡',-1,1,.01],['hair','머리카락 전체',-21,21],['left','왼쪽 눈',0,1.24,.01],['right','오른쪽 눈',0,1.24,.01],['open','입 벌림',0,1,.01],['rise','눈썹 높이',-11,8,.1],['slope','눈썹 각도',-10,10,.1]]
for(const a of baseSliders)slider('controls',...a)
slider('controls','neck','목 좌우',-12,12,.1)
slider('controls','wrist','손목 회전',-4,4,.1)
const detailedEyes=[
 ['lid','윗눈꺼풀',-8,5,.1],['lower','아랫눈꺼풀',-3,7,.1],['corner','눈꼬리 높이',-6,6,.1],['curve','감은 눈 곡률',-1,1,.01],
 ['fold','쌍꺼풀 높이',-3,4,.1],['brow','눈썹 높이',-7,7,.1],['arch','눈썹 각도',-8,8,.1],['gazeX','시선 좌우 보정',-3,3,.1],['gazeY','시선 상하 보정',-2,2,.1]
]
const detailedHair=[['temple','관자놀이',-13,13,.1],['lock','어깨 옆머리',-12,12,.1],['length','단발 중간',-21,21,.1],['tip','단발 끝',-31,31,.1]]
const bothEyes=[['look','시선 좌우',-7,7,.1],['lookY','시선 상하',-5,5,.1],['iris','홍채 크기',.82,1.14,.01],['shine','빛점 밝기',0,1,.01],['foldOpacity','쌍꺼풀 진하기',0,1,.01],['blinkSpeed','깜빡임 속도',.55,1.65,.05]]
for(const a of bothEyes)slider('gazeControls',...a)
for(let s of ['L','R']){
 slider('eyeControls'+s,s==='L'?'left':'right','눈 뜨기',0,1.24,.01)
 for(const [key,...args] of detailedEyes)slider('eyeControls'+s,key+s,...args)
 for(const [key,...args] of detailedHair)slider('hairControls'+s,key+s,...args)
}
for(let a of [['bangL','왼쪽',-6,6,.1],['bangC','가운데',-5,5,.1],['bangR','오른쪽',-6,6,.1]])slider('bangControls',...a)
for(let a of [['hair','전체 방향',-21,21,.1],['wind','바람 세기',0,1.75,.05],['spring','반응 속도',.6,1.6,.05],['damping','감쇠',.52,1.2,.01]])slider('physics',...a)
if(Y){
 for(const item of [['glassX','가로 위치',-8,8,.2],['glassY','세로 위치',-9,10,.2],['glassTilt','기울기',-5,5,.1],['glassScale','크기',.94,1.06,.005],['frame','안경테',0,1,.01],['lenses','렌즈 반사',0,1,.01],['shadow','그림자',0,1,.01]])slider('optical',...item)
 const wear=on=>{
  current.glasses=target.glasses=+on
  sync()
  thumbs()
 }
 $('wear').children[0].onclick=()=>wear(true)
 buttons('frames',['기존 라운드','골드 타원','차콜 사각','무테'],n=>{
  current.frameStyle=target.frameStyle=n;wear(true)
 })
 $('wear').children[1].onclick=()=>wear(false)
 $('resetSpecs').onclick=()=>{Object.assign(target,optical);Object.assign(current,optical);wear(true)}
 $('saveSpecs').onclick=()=>{
  const w=actor.width,h=actor.height
  actor.width=2080;actor.height=3120
  try{
   rig.render({...last,...Object.fromEntries(Object.keys(optical).map(k=>[k,target[k]])),glasses:1},0,0,[-660,0,2080,3120],true)
   save(actor.toDataURL(),'yujin_'+poses[rig.slot]+'_glasses.png')
  }finally{
   actor.width=w;actor.height=h;rig.render(last,0,0,view)
  }
 }
}
let rigMode=0,sideMode=[0,0,0],lastZoom=1
const paired={}
for(const [k] of [...detailedHair,...detailedEyes]){
 paired[k+'L']=k+'R';paired[k+'R']=k+'L'
}
paired.left='right';paired.right='left'
function setValue(key,value){
 target[key]=value
 if(rigMode&&sideMode[rigMode]===2&&paired[key]&&!$('bones').hidden)target[paired[key]]=value
}
function sideTab(mode,n){
 sideMode[mode]=n
 const id=mode===1?'eyeControls':'hairControls'
 $(id+'L').hidden=n===1;$(id+'R').hidden=n!==1
 select(mode===1?'whichEye':'whichHair',n)
}
function modeTab(n,focus=true){
 rigMode=n;select('rigTabs',n)
 ;['baseRig','eyeRig','hairRig'].forEach((id,i)=>$(id).hidden=i!==n)
 $('hint').textContent=['머리와 상체는 좌우로, 턱과 입은 위아래로 드래그하세요.','눈동자를 끌면 두 눈이 같이 움직입니다. 눈꺼풀과 눈썹은 위아래로 끌어 보세요. 좌우는 화면 기준입니다.','조절점을 좌우로 드래그하세요. 감쇠를 낮추면 움직임이 오래 남습니다. 좌우는 화면 기준입니다.'][n]
 if(focus){
  pins=true
  $('zoom').children[[lastZoom,0,3][n]].click()
  sync()
 }
}
buttons('rigTabs',['기본','눈','머리카락'],modeTab)
buttons('whichEye',['왼쪽 눈','오른쪽 눈','양쪽 같이'],n=>sideTab(1,n))
buttons('whichHair',['왼쪽','오른쪽','양쪽 같이'],n=>sideTab(2,n))
modeTab(0,false);sideTab(1,0);sideTab(2,0)
function clearGroup(values){
 setAuto(false);selected=''
 Object.assign(target,values);sync()
}
$('clearEyes').onclick=()=>{parts[0]='relaxed';parts[1]='calm';clearGroup({...eyeParams,left:rest.left,right:rest.right,look:0,dy:rest.dy,arc:0,rise:0,slope:0,asym:0})}
$('clearHair').onclick=()=>clearGroup({...hairParams,hair:0})
const morphLimits={bust:[0,200],elasticity:[55,150],decay:[50,110]}
for(const [key,name] of [['bust','바스트 강도'],['elasticity','탄성'],['decay','감쇠']]){
 slider(key==='bust'?'bustMain':'bustDetails',key,name,...morphLimits[key],1,config)
}
function setMorph(data={}){
 for(let key of Object.keys(morphLimits))config[key]=Number.isFinite(data[key])?clamp(Math.round(data[key]),...morphLimits[key]):bustDefaults[key]
 rig.bust?.reset()
}
$('bustReset').onclick=()=>{setMorph();sync()}
slider('intensity','power','움직임 강도',0,1.4,.01,config);slider('intensity','speed','재생 속도',.35,1.7,.05,config)
buttons('motion',['호흡','깜빡임','시선','고개','머리카락'],i=>{let key=Object.keys(switches)[i];switches[key]=!switches[key];sync()})
function sync(){
 select('frames',target.glasses>.5?target.frameStyle:-1)
 if(Y)select('wear',target.glasses>.5?0:1)
 $('play').innerHTML=icon(play?'pause':'play')
 for(let [k,v] of Object.entries({pins,mesh,auto,speak}))toggle(k,v)
 select('feelings',Object.keys(moods).indexOf(selected))
 categories.forEach((c,k)=>select('part'+k,Object.keys(c).indexOf(parts[k])))
 Object.values(switches).forEach((v,i)=>$('motion').children[i].classList.toggle('sel',v))
 controls.forEach(fn=>fn())
}
$('pins').onclick=()=>{pins=!pins;if(!pins)mesh=false;sync()}
$('mesh').onclick=()=>{mesh=!mesh;pins=true;sync()}
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():stage.requestFullscreen()
$('bg').onclick=()=>toggle('bg',stage.classList.toggle('clear'))
$('play').onclick=()=>{play=!play;if(play)neutralHold=false;sync()}
$('auto').onclick=()=>{setAuto(!auto);if(auto){play=true;clock=0;selected='';tab(0)}sync()}
$('speak').onclick=()=>{speak=!speak;if(speak)play=true;sync()}
$('blink').onclick=()=>manualBlink=0
$('zero').onclick=()=>{setAuto(false);play=false;neutralHold=true;rig.bust?.reset();speak=false;target={...rest,...Object.fromEntries(Object.keys(optical).map(k=>[k,target[k]]))};mood('calm');sync()}
$('reset').onclick=()=>{
 clock=0;neutralHold=false;play=true;auto=false;speak=false;target={...rest};config.power=.84;config.speed=1;setMorph()
 for(let k in switches)switches[k]=true
 mood('calm');if(Y)thumbs();tab(0);setPose(0);$('zoom').children[1].click();stage.classList.remove('clear');toggle('bg',false)
}
$('time').oninput=()=>{clock=+$('time').value;rig.bust?.reset();play=false;neutralHold=false;sync()}
function save(url,name){let a=document.createElement('a');a.href=url;a.download=name;a.click()}
$('png').onclick=()=>{
 const w=actor.width,h=actor.height;actor.width=2080;actor.height=3120
 rig.render(last,0,0,[-660,0,2080,3120])
 save(actor.toDataURL(),'yujin_'+poses[pose]+'.png');actor.width=w;actor.height=h
 rig.render(last,0,0,view)
}
$('save').onclick=()=>save('data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify({pose,parts,target,switches,config,speak},null,2)),'yujin-v006.json')
$('load').onclick=()=>$('file').click()
$('file').onchange=async e=>{
 try{
  const d=JSON.parse(await e.target.files[0].text())
  if(!Number.isInteger(d.pose)||!poses[d.pose]||!categories.every((c,i)=>Object.hasOwn(c,d.parts[i]))||!Object.keys(legacyRest).every(k=>Number.isFinite(d.target[k])&&Math.abs(d.target[k])<=50))throw Error()
  for(let k of ['left','right','open','width','blush'])if(d.target[k]<0||d.target[k]>1.25)throw Error()
  if(d.target.width<.4||!Number.isFinite(d.config.speed)||!Number.isFinite(d.config.power))throw Error()
  let next={...rest}
  for(let key in rest)if(key in d.target){
   const value=d.target[key],slider=document.querySelector('[data-key="'+key+'"] input')
   if(!Number.isFinite(value)||Math.abs(value)>50)throw Error()
   next[key]=slider?clamp(value,+slider.min,+slider.max):value
  }
  current.frameStyle=next.frameStyle=clamp(Math.round(next.frameStyle),0,3)
  setAuto(false);setPose(d.pose);selected='';parts=d.parts;target=next;if(Y)thumbs();speak=!!d.speak
  for(let key in switches)switches[key]=!!d.switches[key]
  config.speed=clamp(d.config.speed,.35,1.7);config.power=clamp(d.config.power,0,1.4);setMorph(d.config);sync()
 }catch{alert('저장한 차유진 리그 설정 파일을 선택해 주세요.')}finally{e.target.value=''}
}
function blink(t){return smooth(0,.085,t)*(1-smooth(.105,.265,t))}
function performancePose(t,dt){
 if(auto){
  let k=sequence.filter(([at])=>at<=t).length-1,[at,key]=sequence[k]
  if(key!==selected)mood(key)
  let before=features(moods[sequence[Math.max(0,k-1)][1]]),after=features(moods[key])
  for(let name in after){
   let lag=['tilt','blush'].includes(name)?.08:name==='open'?.035:0
   let length=name==='tilt'?.68:name==='blush'?.48:(key==='wow'||key==='wink')?.19:.32
   target[name]=before[name]+(after[name]-before[name])*smooth(at+lag,at+lag+length,t)
  }
 }
 for(let k in target)current[k]+=(target[k]-current[k])*(auto?1:1-Math.exp(-dt*(['tilt','sway','nod'].includes(k)?10:19)))
 let p={...current},a=neutralHold&&!play?0:config.power,f=t*Math.PI/9
 if(switches.breathing)p.breath+=a*(.78*Math.sin(4*f-.6)+.19*Math.sin(8*f)+.13*Math.sin(5*f))
 if(switches.gesture){
  p.neck+=a*1.6*Math.sin(2*f-.38)
  p.wrist+=a*(pose===0?.38:.23)*Math.sin(4*f-.84)
 }
 if(switches.gesture){p.tilt+=a*(1.72*Math.sin(2*f)+.66*Math.sin(5*f));p.nod+=a*(2.2*Math.sin(4*f)+1.3*Math.cos(7*f));p.sway+=a*8*Math.sin(2*f-.6)}
 if(switches.gaze)p.look+=a*(2.4*(smooth(1,1.12,t)-smooth(2,2.15,t))-3*(smooth(6.1,6.19,t)-smooth(8,8.2,t))+1.6*(smooth(12,12.1,t)-smooth(14,14.1,t)))
 if(switches.gaze){
  // Fast gaze changes settle before the head. The lids follow the vertical movement.
  p.lookY+=a*(.43*Math.sin(3*f)+.82*(smooth(6,6.18,t)-smooth(7.95,8.13,t))-.76*(smooth(12,12.14,t)-smooth(13,13.15,t)))
  p.look+=a*.27*(Math.sin(8*f)+.38*Math.cos(11*f))
 }
 for(let s of ['L','R']){
  let delay=s==='L'?0:.009
  let closed=blink((manualBlink-delay)*p.blinkSpeed)
  if(switches.blinking&&(!neutralHold||play))for(let at of [1.65,5.47,7.8,11.42,11.77,14.26,17.58])closed=Math.max(closed,blink((t-at-delay)*p.blinkSpeed))
  p[s==='L'?'left':'right']*=1-closed
  p['lid'+s]-=.36*(p.lookY+p['gazeY'+s])
  p['lower'+s]+=.19*(p.lookY+p['gazeY'+s])
 }
 if(speak||auto&&(t>.64&&t<1.96||t>2.95&&t<4.29||t>10.96&&t<12.19||t>15.12&&t<15.83)){
  let beat=Math.sin(t*23)+.34*Math.sin(t*41)
  let weight=speak?1:Math.max(...[[.64,1.96],[2.95,4.29],[10.96,12.19],[15.12,15.83]].map(([a,b])=>smooth(a,a+.1,t)*smooth(b,b-.1,t)))
  let voice=.6*clamp(.42+.52*beat)
  p.open+=weight*(Math.max(.36*p.open,voice)-p.open);p.width*=1+weight*(-.09+.09*Math.sin(14*t));p.nod+=weight*voice*2
 }
 return p
}
function skeleton(){
 ctx.clearRect(0,0,guide.width,guide.height);handles=[]
 if(!pins)return
 const scale=guide.width/view[2],d=guide.width/stage.clientWidth
 ctx.setTransform(scale,0,0,scale,-view[0]*scale,-view[1]*scale)
 function path(points,col,w){
  ctx.beginPath();for(let [x,y] of points)ctx.lineTo(x,y)
  ctx.strokeStyle=col;ctx.lineWidth=d*w/scale;ctx.stroke()
 }
 if(mesh){
  const {vertices:v,cols,rows,weights}=rig.layers[0],step=cols+1
  for(let a=2;a<Math.min(rows,131);a++)for(let b=28;b<133;b++){
   const id=a*step+b,k=id*4,{x,y}=weights[id]
   if(y<510&&Math.hypot((x-395)/248,(y-300)/290)>1||y>=510&&Math.abs(x-395)>545)continue
   path([0,4,4*step,0].map(o=>[v[k+o],v[k+o+1]]),'#ffdfbe6b',.65)
  }
 }
 function pin(k,x,y,f=0,label='',vertical=false){
  let pt=rig.point(x,y,f,k!=='wrist'&&k!=='neck'&&y<535)
  handles.push({k,p:pt,label,vertical})
  return pt
 }
 const detail=!$('bones').hidden?rigMode:0
 const lines=[]
 if(detail===1){
  const ox=offsets[rig.i][0]+140,oy=offsets[rig.i][1]+200
  for(let s of ['L','R']){
   const left=s==='L',x=irisCenters[left?0:1][0]+ox,y=irisCenters[left?0:1][1]+oy,prefix=left?'왼쪽 ':'오른쪽 '
   const [ix,iy]=irisCenters[left?0:1]
   pin('look',ix+ox+(left?1.3:-1.2)+last.look+last['gazeX'+s],iy+oy+last.dy+last.lookY+last['gazeY'+s],0,'시선 좌우 · 상하')
   let close=1-last[left?'left':'right']
   pin('lid'+s,x,y-24-last['lid'+s]+close*15,0,prefix+'윗눈꺼풀',true)
   pin('lower'+s,x,y+25-last['lower'+s],0,prefix+'아랫눈꺼풀',true)
   pin('corner'+s,x+(left?-45:42),y+(left?-5:4)-last['corner'+s],0,prefix+'눈꼬리',true)
   pin('brow'+s,x+(left?-4:-7),y-(Y?67:84)+last.rise+(left?1:-1)*last.asym-last['brow'+s],0,prefix+'눈썹',true)
  }
 }else if(detail===2){
  for(let [name,x,y,label] of [['bangL',Y?304:315,Y?318:392,'왼쪽 앞머리'],['bangC',Y?345:375,Y?302:365,'가운데 앞머리'],['bangR',Y?411:463,Y?313:377,'오른쪽 앞머리']]){
   lines.push([rig.point(x,221,0,true),pin(name,x,y,smooth(235,345,y),label)])
  }
  for(let s of ['L','R']){
   let l=s==='L',name=l?'왼쪽 ':'오른쪽 '
   let temple=pin('temple'+s,l?222:565,Y?408:472,0,name+'관자놀이')
   let lock=pin('lock'+s,l?(Y?228:263):(Y?540:514),Y?492:621,0,name+'어깨 옆머리')
   let mid=pin('length'+s,l?(Y?211:260):(Y?603:697),Y?438:(l?656:846),0,name+'단발 중간')
   const cut=cuts[rig.i]
   let tail=pin('tip'+s,cut[l?1:3],cut[l?2:4],0,name+'단발 끝')
   lines.push([rig.point(l?260:540,199,0,true),temple,mid,tail],[temple,lock])
  }
 }else{
  let neck=rig.point(395,pose<2?507:512,0,true),body=pin('sway',395,694,0,'상체 이동'),head=pin('tilt',395,148,0,'고개 기울기')
  lines.push([head,neck,body,rig.point(395,1050)],[rig.point(181,613),body,rig.point(610,610)])
  lines.push([neck,pin('neck',395,533,0,'목 좌우'),body])
  if(pose===0){
   const [shoulder,elbow,cuff,tip]=[[240,680],[-28,824],[151,489],[270,383]]
   lines.push([rig.point(...shoulder),rig.point(...elbow),pin('wrist',...cuff,0,'손목 회전'),rig.point(...tip)])
  }else{
   const [wx,wy]=[523,1010]
   lines.push([pin('wrist',wx,wy,0,'손목 회전'),rig.point(453,1045)])
  }
  for(let s of [-1,1]){
   const chain=[head,rig.point(395+s*173,254,0,true),pin('hair',395+s*190,447,0,'머리카락 전체')]
   if(!Y&&s===1)chain.push(rig.point(712,841),pin('hair',776,1100,0,'머리카락 전체'))
   lines.push(chain)
  }
  pin('open',400+offsets[rig.i][0],441+offsets[rig.i][1],0,'입 벌림',true);pin('look',395,355,0,'시선 좌우 · 상하');pin('nod',395,pose<2?507:512,0,'끄덕임',true)
 }
 for(let l of lines){path(l,'#2a0c28a8',3.3);path(l,'#ffe1bd',1.4)}
 const unit=d/scale
 for(let {k,p:[x,y]} of handles){
  const hit=drag?.k===k||hotKey===k,small=detail===1
  ctx.beginPath();ctx.arc(x,y,(hit?6:small?3.8:5)*unit,0,Math.PI*2)
  ctx.fillStyle=hit?'#ff9957':k==='look'?'#ffffff30':'#534986bc'
  ctx.fill();ctx.lineWidth=3*unit;ctx.strokeStyle='#3427519a';ctx.stroke()
  ctx.lineWidth=1.5*unit;ctx.strokeStyle=hit?'#fff':'#fff0d2';ctx.stroke()
 }
 ctx.resetTransform()
}
function hitTest(e){
 let b=guide.getBoundingClientRect(),s=view[2]/b.width,x=(e.clientX-b.left)*s+view[0],y=(e.clientY-b.top)*s+view[1]
 let best=15*s,hit
 for(let h of handles){let dist=Math.hypot(x-h.p[0],y-h.p[1]);if(dist<best){hit=h;best=dist}}
 return {s,hit,y,b}
}
function tooltip(e,hit){
 const tip=$('pinName'),b=guide.getBoundingClientRect()
 tip.hidden=!hit
 if(hit){tip.textContent=hit.label;tip.style.left=clamp(e.clientX-b.left,85,b.width-85)+'px';tip.style.top=Math.max(53,e.clientY-b.top)+'px'}
 guide.style.cursor=hit?(hit.vertical?'ns-resize':hit.k==='look'?'move':'ew-resize'):'grab'
}
guide.onpointerdown=e=>{
 let {s,hit,y}=hitTest(e),k=hit?.k||(y<chinY(rig.i)+18?'tilt':'sway')
 if(rigMode&&paired[k]&&sideMode[rigMode]!==2)sideTab(rigMode,k.endsWith('R')?1:0)
 drag={k,x:e.clientX,y:e.clientY,value:target[k],vertical:target.lookY,s,hit}
 guide.setPointerCapture(e.pointerId);setAuto(false);if(k==='open')speak=false
 document.querySelectorAll('[data-key="'+k+'"]').forEach(el=>el.classList.add('hot'))
 tooltip(e,hit)
}
guide.onpointermove=e=>{
 if(!drag){
  const {hit}=hitTest(e);hotKey=hit?.k||'';tooltip(e,hit);return
 }
 let {k,value,x,y,s,hit}=drag
 let input=document.querySelector('[data-key="'+k+'"] input')
 if(!input)return
 let factor=({tilt:.19,nod:.46,sway:.7,hair:.42,neck:.55,wrist:.09,open:.026,look:.42})[k]??(hit?.vertical?-.68:.9)
 setValue(k,clamp(value+(hit?.vertical?e.clientY-y:e.clientX-x)*factor*s,+input.min,+input.max))
 if(k==='look')target.lookY=clamp(drag.vertical+(e.clientY-y)*s*.42,-5,5)
 tooltip(e,hit);sync()
}
guide.onlostpointercapture=()=>{
 drag=null;hotKey='';$('pinName').hidden=true
 document.querySelectorAll('.range.hot').forEach(el=>el.classList.remove('hot'))
}
guide.onpointerleave=()=>{if(!drag){hotKey='';$('pinName').hidden=true}}
let last=rest,previous=0
function draw(dt){
 let w=stage.clientWidth,h=stage.clientHeight,d=Math.min(2,devicePixelRatio)
 if(actor.width!==Math.round(w*d)||actor.height!==Math.round(h*d)){
  actor.width=guide.width=Math.round(w*d);actor.height=guide.height=Math.round(h*d)
 }
 cam+=([Y?655:741,1140*h/Math.max(180,h-100),3120*h/Math.max(190,h-142),(Y?800:1320)*h/Math.max(220,h-70)][zoom]-cam)*(1-Math.exp(-dt*13))
 let height=Math.max(cam,(zoom===2?1410:zoom===3?1080:590)*h/w),width=height*w/h
 view=[395-width/2,zoom===2?(3120-height)/2:cam<1080?(1080-cam)*.099:-22,width,height]
 last=performancePose(clock,dt)
 let wind=switches.flow&&(!neutralHold||play)?config.power*(4.6*Math.sin(clock*Math.PI/3)+2.3*Math.sin(clock*5*Math.PI/9)):0
 rig.render(last,dt,wind,view);skeleton()
 $('time').value=clock;$('stamp').textContent='0:'+String(Math.floor(clock)).padStart(2,'0')+' / 0:18'
}
function frame(now){
 let dt=clamp((now-previous)/1000,0,.07);previous=now
 if(play)clock=(clock+dt*config.speed)%18
 manualBlink+=dt;draw(dt);requestAnimationFrame(frame)
}
async function start(){
 await setPose(location.hash==="#2"?1:0);sync();draw(.016);requestAnimationFrame(frame);await thumbs()
}
start().catch(err=>{$('error').hidden=false;$('error').textContent=err.message;console.error(err)})
