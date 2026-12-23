'use strict'
const $ = id => document.getElementById(id)
const {sin, cos, hypot, atan2, sqrt, PI} = Math
const rad = PI / 180
const clamp = (x, low, high) => Math.max(low, Math.min(high, x))
const ease = x => {const y = clamp(x, 0, 1); return y * y * (3 - 2 * y)}
const expressions = {neutral:'기본', smile:'미소', laugh:'웃음', blush:'부끄러움', sad:'슬픔', serious:'진지함', surprise:'놀람', pout:'삐침', teary:'울먹임'}
const presets = {
  smile:['soft','gentle','smile',.35,1], laugh:['happy','gentle','laugh',.6,1],
  blush:['down','sad','smile',1,-4], sad:['soft','sad','sad',.18,-3],
  serious:['normal','stern','plain',0,0], surprise:['wide','up','oh',.1,0],
  pout:['normal','stern','small',.45,-2], teary:['down','sad','sad',.5,-3],
}
const faceTools = [
  ['눈','eyes',{relaxed:'기본',normal:'또렷',soft:'나른',wide:'크게',happy:'웃는 눈',wink:'윙크',shut:'감은 눈',down:'아래로'}],
  ['눈썹','brows',{calm:'기본',up:'올림',sad:'처짐',stern:'모음',one:'한쪽만',gentle:'부드럽게'}],
  ['입','lips',{smile:'미소',plain:'다문 입',laugh:'웃음',oh:'놀람',sad:'시무룩',small:'살짝 벌림'}],
]
const faceRects={jihyun:[270,200,360,280],seoyun:[230,220,360,280],ria:[140,200,480,400],yujin:[140,200,480,400]}
const hairGroups = {
  'bang-controls': [['bangL','앞머리 왼쪽',-6,6],['bangC','앞머리 가운데',-5,5],['bangR','앞머리 오른쪽',-6,6]],
  'hair-physics': [['hair','전체 방향',-21,21],['wind','바람 세기',0,1.75,.05],['spring','반응 속도',.6,1.6,.05],['damping','감쇠',.52,1.2,.01]],
}
for(const side of ['L','R'])hairGroups['hair-'+side]=[
  ['temple'+side,'관자놀이',-13,13],['lock'+side,'어깨 옆머리',-12,12],
  ['length'+side,'중간 길이',-21,21],['tip'+side,'머리끝',-31,31],
]
const jointPositions = {
  1:[[197,651],[-14,793],[136,515],[264,386]],
  3:[[210,649],[-12,785],[146,508],[270,383]],
}
function elbow(x, y, upper, lower) {
  const length = hypot(x, y)
  const along = (upper * upper - lower * lower + length * length) / (2 * length)
  const across = sqrt(Math.max(0, upper * upper - along * along))
  return [(along*x + across*y)/length, (along*y - across*x)/length]
}
function yujinArm(p, pose, c, s) {
  const [[sx,sy],[ex,ey],[wx,wy],[hx,hy]] = jointPositions[pose]
  const dx=p.sway, dy=-7*p.breath, u=hx-395, v=hy-508
  const tx=hx+dx+p.neck+(c-1)*u-s*v, ty=hy+dy+p.nod+s*u+(c-1)*v
  const angle=(p.wrist-.15*p.tilt)*rad
  const x=tx+cos(angle)*(wx-hx)-sin(angle)*(wy-hy), y=ty+sin(angle)*(wx-hx)+cos(angle)*(wy-hy)
  const [mx,my]=elbow(x-sx-dx,y-sy-dy,hypot(ex-sx,ey-sy),hypot(wx-ex,wy-ey))
  const bx=sx+dx+mx, by=sy+dy+my
  function bone(x0,y0,x1,y1,a) {
    const c=cos(a), s=sin(a)
    return [c,s,x1-c*x0+s*y0,y1-s*x0-c*y0]
  }
  return [...bone(hx,hy,tx,ty,angle),
    ...bone(wx,wy,x,y,atan2(by-y,bx-x)-atan2(ey-wy,ex-wx)),
    ...bone(sx,sy,sx+dx,sy+dy,atan2(my,mx)-atan2(ey-sy,ex-sx))]
}
function seoyunArm(p) {
  const [sx,sy,ex,ey,wx,wy] = [613,646,831,929,636,1180]
  function anchor(x,y) {
    const u=1-ease((y-720)/1140)
    return [p.sway*u+p.breath*(x-395)*.009*Math.exp(-((y-735)**2)/162000), -7*p.breath*u]
  }
  const [hx,hy]=anchor(570,1180), [mx,my]=anchor(sx,sy)
  const dx=wx+hx-sx-mx, dy=wy+hy-sy-my
  const [ax,ay]=elbow(dx,dy,hypot(ex-sx,ey-sy),hypot(wx-ex,wy-ey))
  const a=atan2(ay,ax)-atan2(ey-sy,ex-sx)
  const b=atan2(dy-ay,dx-ax)-atan2(wy-ey,wx-ex)
  return [sx+mx+ax,sy+my+ay,cos(a),sin(a),cos(b),sin(b)]
}
function features(meta, p, hair) {
  const c=cos(p.tilt*rad), s=sin(p.tilt*rad)
  const values=[c-1,s,p.nod,p.sway,p.breath,p.open]
  if(meta.who==='yujin')values.push(p.neck,cos(p.wrist*rad)-1,sin(p.wrist*rad))
  values.push(...hair)
  if(meta.who==='jihyun')values.push(...Array.from(hair.slice(0,3),Math.abs))
  if(meta.bone_rest.length) {
    const arm=meta.who==='seoyun'?seoyunArm(p):yujinArm(p,meta.pose,c,s)
    values.push(...arm.map((value,k)=>value-meta.bone_rest[k]))
  }
  return values
}
function attachScript(path) {
  return new Promise((resolve,reject) => {
    const script=document.createElement('script')
    script.src=path
    script.onload=resolve
    script.onerror=()=>reject(new Error('의상 파일을 열 수 없어요.'))
    document.head.append(script)
  })
}
async function main() {
  const key=location.hash.slice(1)
  if(!/^(jihyun|seoyun|ria|yujin)\/(home|special)$/.test(key))throw new Error('의상 선택을 확인해 주세요.')
  await attachScript('data/'+key+'.js')
  const {meta,assets}=window.rigData
  delete window.rigData
  await attachScript('face-data/'+meta.who+'.js')
  const model=window.outfitFace
  delete window.outfitFace
  const atlas=new Image()
  atlas.src=model.atlases['atlas'+meta.pose]||model.atlases.atlas
  await atlas.decode()
  const face=model.art((width,height)=>Object.assign(document.createElement('canvas'),{width,height}),atlas)
  const isFace=layer=>['sheet','browSheet','veil','optics'].includes(layer.sheet)
  const canvas=$('actor')
  const gl=canvas.getContext('webgl',{alpha:true,antialias:true,preserveDrawingBuffer:true})
  if(!gl||gl.getParameter(gl.MAX_VERTEX_TEXTURE_IMAGE_UNITS)<1)throw new Error('WebGL을 지원하는 Chrome이나 Edge에서 열어 주세요.')
  gl.enable(gl.BLEND)
  gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA)
  const aa=gl.getExtension('OES_standard_derivatives')
  const programs=new Map()
  function program(n) {
    if(programs.has(n))return programs.get(n)
    const displace=Array.from({length:n},(_,k)=>
      'd += decode(texture2DLod(basis, coefficientUV + vec2('+k+'.0 * basisStep, 0.0),0.0).rgb) * weights['+k+'];').join('\n')
    const vertex='precision highp float; attribute vec4 geometry; attribute vec2 coefficientUV; varying vec2 uv; uniform vec4 view; uniform highp sampler2D basis; uniform float basisStep; uniform float weights['+Math.max(1,n)+'];\n'+
      'vec2 decode(vec3 color){vec3 b=floor(color*255.0+.5);float hi=floor(b.g/16.0);return vec2(b.r*16.0+hi,(b.g-hi*16.0)*256.0+b.b)-2048.0;}'+
      'void main(){vec2 d=vec2(0.0);'+displace+'uv=geometry.zw;gl_Position=vec4(((geometry.xy+d/2047.0-view.xy)/view.zw*2.0-1.0)*vec2(1.0,-1.0),0.0,1.0);}'
    const fragment=aa?rigCoverage('pixels','textureSizePx'):'precision highp float; varying vec2 uv; uniform sampler2D pixels; void main(){gl_FragColor=texture2D(pixels,uv);}'
    const handle=gl.createProgram()
    for(const [kind,source] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]]) {
      const shader=gl.createShader(kind)
      gl.shaderSource(shader,source);gl.compileShader(shader)
      if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(shader))
      gl.attachShader(handle,shader)
    }
    gl.linkProgram(handle)
    if(!gl.getProgramParameter(handle,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(handle))
    const attrib=name=>gl.getAttribLocation(handle,name)
    const uniform=name=>gl.getUniformLocation(handle,name)
    const locations={handle,geometry:attrib('geometry'),coeff:attrib('coefficientUV'),view:uniform('view'),
      size:uniform('textureSizePx'),pixels:uniform('pixels'),basis:uniform('basis'),step:uniform('basisStep'),weights:uniform('weights[0]')}
    programs.set(n,locations)
    return locations
  }
  const sizes=new Map(),images=new Map(), loading=new Map()
  function request(name,isBasis=false) {
    if(!name||images.has(name))return Promise.resolve()
    if(loading.has(name))return loading.get(name)
    const result=(async()=>{
      const image=new Image()
      image.src='data:image/png;base64,'+assets[name]
      await image.decode()
      const tex=gl.createTexture()
      gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tex)
      gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,isBasis?gl.NONE:gl.BROWSER_DEFAULT_WEBGL)
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!isBasis)
      const filter=isBasis?gl.NEAREST:gl.LINEAR
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,filter)
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,filter)
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE)
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image)
      sizes.set(name,[image.width,image.height])
      images.set(name,tex)
    })().finally(()=>loading.delete(name))
    loading.set(name,result)
    return result
  }
  const layers=meta.layers.map(layer=>{
    const {verts,cols,rows,features,tex_size,per_row}=layer
    const binary=Uint8Array.from(atob(assets[layer.mesh]),c=>c.charCodeAt(0))
    const source=new Float32Array(binary.buffer)
    if(source.length!==verts*4||verts>65535)throw new Error('지원하지 않는 메시 크기입니다.')
    const geometry=new Float32Array(verts*6)
    for(let i=0;i<verts;i++) {
      geometry.set(source.subarray(i*4,i*4+4),i*6)
      if(features.length) {
        geometry[i*6+4]=((i%per_row)*features.length+.5)/tex_size[0]
        geometry[i*6+5]=(Math.floor(i/per_row)+.5)/tex_size[1]
      }
    }
    const triangles=new Uint16Array((cols-1)*(rows-1)*6)
    let at=0
    for(let r=0;r<rows-1;r++) for(let c=0;c<cols-1;c++) {
      const i=r*cols+c
      triangles.set([i,i+1,i+cols,i+1,i+cols+1,i+cols],at);at+=6
    }
    const buffer=gl.createBuffer()
    gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,geometry,gl.STATIC_DRAW)
    const index=gl.createBuffer()
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,index);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,triangles,gl.STATIC_DRAW)
    let dynamic
    if(isFace(layer)) {
      const rect=layer.sheet==='veil'?[250,245,130,90]:faceRects[meta.who]
      const surface=Object.assign(document.createElement('canvas'),{width:rect[2]*2,height:rect[3]*2})
      dynamic={rect,surface,context:surface.getContext('2d'),texture:gl.createTexture()}
    }
    return {...layer,buffer,index,count:triangles.length,program:program(features.length),dynamic,
      values:new Float32Array(features.length)}
  })
  await Promise.all(layers.flatMap(layer=>[request(layer.basis,true),...(layer.dynamic?[]:[request(layer.image)])]))
  const hair=new model.Hair()
  if(hair.x.length!==meta.hair)throw new Error('머리카락 관절 수가 일치하지 않아요.')
  const baseStates=Object.keys(meta.states).filter(state=>Object.hasOwn(expressions,state))
  const names={jihyun:'백지현',seoyun:'한서윤',ria:'강리아',yujin:'차유진'}
  $('name').textContent=names[meta.who]
  $('outfit-name').textContent=key.endsWith('/home')?'실내복 1':'특별복 1'
  document.title=names[meta.who]+' · 표정 스튜디오'
  let expression='neutral'
  const edits=new Set()
  const editedKeys={eyes:['left','right','arc','dy','foldScale'],brows:['rise','slope','asym'],lips:['smile','open','width']}
  let painted=''
  const partSelects=[]
  const hairAdjustments={...model.rest}
  function recipe(name) {
    const spec=presets[name]
    if(spec)return [spec[0],model.brows[spec[1]]?spec[1]:'up',spec[2],spec[3],0,spec[4]]
    if(meta.who==='ria')return ['relaxed','gentle','smile',.25,0,0]
    return [...model.moods.calm]
  }
  function presetFace(name) {
    const faceParams={...model.rest,...model.features(recipe(name))}
    if(name==='neutral'&&meta.who==='ria')Object.assign(faceParams,{arc:.12,left:1.06,right:1.06,smile:1.15})
    return faceParams
  }
  function editParts(group) {
    edits.add(group)
    $('auto').checked=false
    for(const button of $('expressions').children)button.setAttribute('aria-pressed','false')
  }
  for(const [label,group,labels] of faceTools) {
    const row=document.createElement('label')
    const select=document.createElement('select')
    select.id='part-'+group
    select.append(...Object.keys(model[group]).map(key=>new Option(labels[key],key)))
    select.onchange=()=>{
      editParts(group)
      if(group==='lips') {
        $('mouth-open').value=model.lips[select.value][1]
        edits.delete('mouth-open')
        for(const [key,index] of [['smile',0],['width',2]]){
          edits.delete(key);ranges[key].set(model.lips[select.value][index])
        }
      }
    }
    partSelects.push(select)
    row.append(label,select);$('face-controls').append(row)
  }
  for(const id of ['mouth-open','gaze'])$(id).oninput=()=>editParts(id)
  function syncParts(name) {
    const spec=recipe(name),p=presetFace(name)
    partSelects.forEach((el,i)=>el.value=spec[i])
    $('mouth-open').value=p.open
    $('gaze').value=p.look
    for(const key of ['smile','width','blush'])ranges[key].set(p[key])
  }
  const detail={},ranges={}
  function addControls(container,items){
    for(const [id,label,min,max,step=.1,initial=model.rest[id]??0] of items){
      const row=document.createElement('label')
      row.className='range'
      const input=Object.assign(document.createElement('input'),{type:'range',id,min,max,step,value:initial})
      const output=document.createElement('output')
      const set=value=>{
        input.value=value
        output.value=input.value
        detail[id]=Number(input.value)
      }
      ranges[id]={set,initial}
      set(initial)
      input.oninput=()=>{
        set(input.value)
        if(container==='lip-controls')editParts(id)
      }
      row.append(label,input,output)
      $(container).append(row)
    }
  }
  addControls('pose-controls',[
    ['nod','고개 상하',-8,8],['sway','몸 좌우',-18,18],['breathing','호흡 깊이',0,1.4,.05,1],
    ['speed','재생 속도',.35,1.7,.05,1],
    ...(meta.who==='yujin'?[['neck','목 좌우',-5,5],['lenses','렌즈 반사',0,1,.01]]:[]),
    ...(meta.bone_rest.length&&meta.who==='yujin'?[['wrist','손목 회전',-4,4]]:[])
  ])
  addControls('lip-controls',[
    ['smile','입꼬리',-1,1.2,.01],['width','입 너비',.4,1.15,.01],['blush','홍조',0,1,.01]
  ])
  addControls('eye-both',[
    ['lookY','시선 상하',-5,5],['iris','홍채 크기',.82,1.14,.01],
    ['shine','빛점 밝기',0,1,.01],['foldOpacity','쌍꺼풀 진하기',0,1,.01],
    ['blinkSpeed','깜빡임 속도',.55,1.65,.05]
  ])
  for(const side of ['L','R'])addControls('eye-'+side,[
    ['lid','윗눈꺼풀',-8,5],['lower','아랫눈꺼풀',-3,7],['corner','눈꼬리 높이',-6,6],
    ['curve','감은 눈 곡률',-1,1,.01],['fold','쌍꺼풀 높이',-3,4],['brow','눈썹 높이',-7,7],
    ['arch','눈썹 각도',-8,8],['gazeX','시선 좌우 보정',-3,3],['gazeY','시선 상하 보정',-2,2]
  ].map(([key,...args])=>[key+side,...args]))
  const eyeKeys=Array.from($('eyes').querySelectorAll('input'),el=>el.id)
  $('eye-reset').onclick=()=>{for(const id of eyeKeys)ranges[id].set(ranges[id].initial)}
  for(const button of document.querySelectorAll('[data-eye]'))button.onclick=()=>{
    for(const option of document.querySelectorAll('[data-eye]'))option.setAttribute('aria-pressed',option===button)
    for(const side of ['both','L','R'])$('eye-'+side).hidden=button.dataset.eye!==side
  }
  const hairRows={}
  for(const [group,controls] of Object.entries(hairGroups))for(const [id,label,min,max,step=.1] of controls) {
    const row=document.createElement('label')
    row.className='range'
    const input=Object.assign(document.createElement('input'),{type:'range',id,min,max,step,value:hairAdjustments[id]})
    const output=document.createElement('output')
    function update(){output.value=input.value;hairAdjustments[id]=Number(input.value)}
    input.oninput=update;update()
    hairRows[id]={input,update}
    row.append(label,input,output);$(group).append(row)
  }
  function resetHair() {
    for(const [id,{input,update}] of Object.entries(hairRows)){input.value=model.rest[id];update()}
    hair.x.fill(0);hair.v.fill(0);hair.travel=null
  }
  $('hair-reset').onclick=resetHair
  function selectRig(id) {
    for(const panel of ['basic','eyes','hair'])$(panel).hidden=panel!==id
    for(const button of document.querySelectorAll('[data-rig]'))
      button.setAttribute('aria-pressed',button.dataset.rig===id)
  }
  for(const button of document.querySelectorAll('[data-rig]'))
    button.onclick=()=>selectRig(button.dataset.rig)
  for(const button of document.querySelectorAll('[data-side]'))button.onclick=()=>{
    const side=button.dataset.side
    for(const option of document.querySelectorAll('[data-side]'))option.setAttribute('aria-pressed',option===button)
    for(const suffix of ['L','R'])$('hair-'+suffix).hidden=side!==suffix
  }
  function report(error) {$('status').textContent=error.message}
  function selectExpression(candidate) {
    edits.clear()
    syncParts(candidate)
    for(const button of $('expressions').children)
      button.setAttribute('aria-pressed',button.dataset.state===candidate)
    expression=candidate
  }
  for(const state of baseStates) {
    const button=document.createElement('button')
    const thumb=document.createElement('img')
    thumb.alt=''
    thumb.src='thumbs/'+key+'/'+state+'.webp'
    thumb.onerror=()=>thumb.remove()
    const caption=document.createElement('span')
    caption.textContent=expressions[state]
    button.append(thumb,caption)
    button.dataset.state=state
    button.onclick=()=>{$('auto').checked=false;selectExpression(state)}
    $('expressions').append(button)
  }
  selectExpression('neutral')
  $('status').textContent=''
  let last=performance.now(),clock=0,playing=true,viewMode='torso',manualBlink=-1
  let saveFrame=false,drag=null
  const motion=['gesture','breath','flow','blink','gazing']
  function setPlay(active) {
    playing=active
    $('play').textContent=active?'Ⅱ':'▶'
    $('play').setAttribute('aria-pressed',active)
  }
  function selectPanel(id) {
    for(const panel of ['express','parts','rig'])$(panel).hidden=panel!==id
    for(const button of document.querySelectorAll('.tabs button'))
      button.setAttribute('aria-pressed',button.dataset.panel===id)
  }
  const wide=meta.who==='yujin'||meta.who==='ria'
  const chest=wide?1080:954
  let camera=chest
  $('hair-view').textContent=({yujin:'단발',ria:'포니테일'})[meta.who]||'긴 머리'
  function framing(w,h,dt){
    const close=meta.who==='yujin'?655:wide?741:632
    const tail=meta.who==='yujin'?800:wide?1320:1580
    const target={head:close,torso:chest,body:3120*h/Math.max(190,h-(wide?142:91)),hair:tail*h/Math.max(220,h-70)}[viewMode]
    camera+=(target-camera)*(1-Math.exp(-13*dt))
    if(Math.abs(camera-target)<.4)camera=target
    const minW=wide?(viewMode==='body'?1410:viewMode==='hair'?1080:590):(['body','hair'].includes(viewMode)?1040:525)
    const height=Math.max(camera,minW*h/w),width=height*w/h
    const y=wide?(viewMode==='body'?(3120-height)/2:camera<1080?(1080-camera)*.099:-22)
      :(camera<954?(954-camera)*.149:viewMode==='body'?-20:0)
    canvas.dataset.framed=camera===target?viewMode:'moving'
    return [(meta.who==='jihyun'?444:395)-width/2,y,width,height]
  }
  function zoom(mode) {
    viewMode=mode
    for(const button of $('zoom').children)
      button.setAttribute('aria-pressed',button.dataset.view===mode)
  }
  for(const button of $('zoom').children)button.onclick=()=>zoom(button.dataset.view)
  for(const button of document.querySelectorAll('.tabs button'))
    button.onclick=()=>selectPanel(button.dataset.panel)
  $('rig-tab').onclick=()=>selectPanel('rig')
  $('background').onclick=()=>$('stage').classList.toggle('clear')
  $('full').onclick=()=>{
    const action=document.fullscreenElement?document.exitFullscreen():$('stage').requestFullscreen()
    action.catch(report)
  }
  $('play').onclick=()=>setPlay(!playing)
  $('time').oninput=()=>{clock=Number($('time').value);setPlay(false)}
  $('blink-now').onclick=()=>{manualBlink=performance.now()}
  $('save-png').onclick=()=>{saveFrame=true}
  $('hold').onclick=()=>{
    setPlay(false)
    clock=0
    $('talk').checked=false
    $('tilt').value='0'
    for(const id of ['nod','sway','neck','wrist'])ranges[id]?.set(0)
    for(const id of motion)$(id).checked=false
    $('auto').checked=false
    manualBlink=-1
  }
  $('reset').onclick=()=>{
    clock=0
    $('talk').checked=false
    $('auto').checked=false
    $('tilt').value='0'
    $('power').value='1'
    for(const id of motion)$(id).checked=true
    for(const {set,initial} of Object.values(ranges))set(initial)
    manualBlink=-1
    resetHair();selectRig('basic');zoom('torso');selectPanel('express');selectExpression('neutral');setPlay(true)
  }
  canvas.onpointerdown=event=>{
    drag={x:event.clientX,tilt:Number($('tilt').value)}
    canvas.setPointerCapture(event.pointerId)
    selectPanel('rig')
  }
  canvas.onpointermove=event=>{
    if(drag)$('tilt').value=clamp(drag.tilt+(event.clientX-drag.x)/12,-9,10)
  }
  canvas.onlostpointercapture=()=>{drag=null}
  const performanceStates=['neutral','smile','serious','surprise','blush','laugh','pout','sad','neutral']
  const previous={}
  function drawFace(state,dt,t,f,power,forced,motion) {
    const name=state.split('_')[0]
    const fs=presetFace(name)
    if(edits.size) {
      const picked=model.features(partSelects.map(input=>input.value))
      for(const [group,fields] of Object.entries(editedKeys))if(edits.has(group))
        for(const field of fields)if(picked[field]!==undefined)fs[field]=picked[field]
      if(edits.has('mouth-open'))fs.open=Number($('mouth-open').value)
      if(edits.has('gaze'))fs.look=Number($('gaze').value)
    }
    for(const key of ['width','smile','blush'])if(edits.has(key))fs[key]=detail[key]
    for(const key of eyeKeys)fs[key]=detail[key]
    // Smooth the expression itself. Blink, speech and gaze act on the result independently.
    let settled=true
    for(const key of ['left','right','arc','dy','foldScale','rise','slope','asym','width','smile','open','blush','look']){
      if(fs[key]===undefined)continue
      const rate=key==='blush'?7:key==='open'?26:19
      const delta=(previous[key]??fs[key])-fs[key]
      if(Math.abs(delta)>.001){
        fs[key]+=delta*Math.exp(-rate*dt)
        if(Math.abs(delta)>.01)settled=false
      }
      previous[key]=fs[key]
    }
    canvas.dataset.settled=String(settled)
    if($('gazing').checked&&!edits.has('gaze')){
      const hold=(a,b)=>ease((t-a)/.13)-ease((t-b)/.17)
      fs.look+=power*(2.35*hold(1,2)-2.85*hold(6.1,8)+1.55*hold(12,14)+.22*sin(8*f))
      fs.lookY+=power*(.4*sin(3*f)+.75*hold(6.1,8)-.68*hold(12,14))
    }
    const blink=u=>ease(u/.085)*(1-ease((u-.105)/.16))
    for(const side of ['L','R']){
      const shift=side==='L'?0:.009
      let close=blink((forced-shift)*fs.blinkSpeed)
      if($('blink').checked)for(const at of [1.65,5.47,7.8,11.42,11.77,14.26,17.48])
        close=Math.max(close,blink((t-at-shift)*fs.blinkSpeed))
      fs[side==='L'?'left':'right']*=1-close
      const y=fs.lookY+fs['gazeY'+side]
      fs['lid'+side]-=.36*y
      fs['lower'+side]+=.19*y
    }
    if($('talk').checked){
      const pulse=.6*clamp(.42+.52*(sin(t*23)+.34*sin(t*41)),0,1)
      fs.open=Math.max(.36*fs.open,pulse)
      fs.width*=.91+.09*sin(t*14)
      fs.smile*=.83
    }
    const stamp=Object.values(fs).map(n=>Math.round(n*500)).join('|')+'|'+Math.round((motion.tilt*.58+motion.nod*.22)*8)+'|'+detail.lenses
    if(stamp===painted)return fs
    for(const layer of layers) {
      if(!layer.dynamic)continue
      const {rect:[x,y,w,h],context,surface,texture}=layer.dynamic
      context.setTransform(2,0,0,2,-x*2,-y*2)
      context.clearRect(x,y,w,h)
      context.globalAlpha=layer.sheet==='browSheet'?model.browTint:1
      const part={browSheet:'brows',veil:'browVeil'}[layer.sheet]||'all'
      if(layer.sheet==='optics'){
        const [dx,dy]=model.offsets[meta.pose]
        context.save()
        context.translate(140+dx,200+dy)
        for(const section of ['shadow','lenses','frame']){
          context.globalAlpha=section==='lenses'?detail.lenses:1
          model.spectacles(context,section,motion.tilt*.58+motion.nod*.22,1)
        }
        context.restore()
      }else face(context,fs,meta.pose,part)
      gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,texture)
      gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.BROWSER_DEFAULT_WEBGL)
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true)
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR)
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR)
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE)
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)
      if(layer.dynamic.initialized)gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,surface)
      else{
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,surface)
        layer.dynamic.initialized=true
      }
    }
    painted=stamp
    return fs
  }
  function frame(now) {
    const dt=clamp((now-last)/1000,0,.05)
    if(playing)clock=(clock+dt*detail.speed)%18
    const t=clock, f=t*PI/9
    last=now
    const power=Number($('power').value), gesture=$('gesture').checked?power:0, breath=$('breath').checked?power:0
    const forced=manualBlink<0?-1:(now-manualBlink)/1000
    if($('auto').checked) {
      const next=performanceStates[Math.min(8,Math.floor(t/2))]
      if(expression!==next)selectExpression(next)
    }
    const p={tilt:clamp(Number($('tilt').value)+gesture*(1.72*sin(2*f)+.66*sin(5*f)),-9.5,10),
      nod:detail.nod+gesture*(2.2*sin(4*f)+1.3*cos(7*f)), sway:detail.sway+gesture*8*sin(2*f-.6),
      breath:detail.breathing*breath*(.78*sin(4*f-.6)+.19*sin(8*f)+.13*sin(5*f)),
      neck:(detail.neck||0)+gesture*1.6*sin(2*f-.38), wrist:(detail.wrist||0)+gesture*.38*sin(4*f-.84)}
    const faceState=drawFace(expression,dt,t,f,power,forced,p)
    p.open=faceState.open
    if($('talk').checked)p.nod+=p.open*1.8
    const wind=$('flow').checked?power*(4.6*sin(t*PI/3)+2.3*sin(t*5*PI/9)):0
    driveHair(hair,dt,{...hairAdjustments,...p,gripping:meta.who==='yujin'&&meta.pose===3},wind,meta.who)
    const phi=features(meta,p,hair.x)
    const dpr=Math.min(2,devicePixelRatio)
    const w=saveFrame?2080:Math.max(1,Math.round(canvas.clientWidth*dpr))
    const h=saveFrame?3120:Math.max(1,Math.round(canvas.clientHeight*dpr))
    if(w!==canvas.width||h!==canvas.height){canvas.width=w;canvas.height=h}
    const view=saveFrame?meta.view:framing(canvas.clientWidth,canvas.clientHeight,dt)
    gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT)
    for(const layer of layers) {
      const q=layer.program
      gl.useProgram(q.handle)
      gl.bindBuffer(gl.ARRAY_BUFFER,layer.buffer)
      gl.enableVertexAttribArray(q.geometry)
      gl.vertexAttribPointer(q.geometry,4,gl.FLOAT,false,24,0)
      gl.uniform4fv(q.view,view)
      if(layer.features.length) {
        gl.enableVertexAttribArray(q.coeff)
        gl.vertexAttribPointer(q.coeff,2,gl.FLOAT,false,24,16)
        gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,images.get(layer.basis))
        gl.uniform1i(q.basis,1);gl.uniform1f(q.step,1/layer.tex_size[0])
        for(let k=0;k<layer.features.length;k++)layer.values[k]=phi[layer.features[k]]*layer.scales[k]
        gl.uniform1fv(q.weights,layer.values)
      }
      gl.activeTexture(gl.TEXTURE0)
      const size=layer.dynamic?.surface
      if(q.size)gl.uniform2fv(q.size,size?[size.width,size.height]:sizes.get(layer.image))
      gl.bindTexture(gl.TEXTURE_2D,layer.dynamic?.texture||images.get(layer.image))
      gl.uniform1i(q.pixels,0)
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,layer.index)
      gl.drawElements(gl.TRIANGLES,layer.count,gl.UNSIGNED_SHORT,0)
    }
    canvas.dataset.state=expression
    $('time').value=t
    $('stamp').textContent='0:'+String(Math.floor(t)).padStart(2,'0')+' / 0:18'
    $('degrees').value=$('tilt').value+'°'
    $('intensity').value=Math.round(power*100)+'%'
    if(saveFrame) {
      saveFrame=false
      canvas.toBlob(blob=>{
        if(!blob)return
        const url=URL.createObjectURL(blob)
        const link=Object.assign(document.createElement('a'),{href:url,download:meta.who+'_'+meta.key+'.png'})
        link.click()
        setTimeout(()=>URL.revokeObjectURL(url),1000)
      })
    }
    requestAnimationFrame(frame)
  }
  requestAnimationFrame(frame)
}
main().catch(error=>{$('status').textContent=error.message;console.error(error)})
