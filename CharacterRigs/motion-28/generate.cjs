const {fs,sharp,root,poses,decode,smooth}=require('./masks.cjs')
const assert=require('assert')
// Bounds measured on 1040 x 1560 sprites, origin at canvas top left.
// [gain, centre split, ellipses, protected rectangles]. Extra layers ride the body.
const profiles={
 jihyun:[
 [.49,553,[[518,398,58,85],[589,395,53,85]],[]],
 [.50,551,[[515,398,56,88],[585,395,56,89]],[]],
 [.53,553,[[516,393,57,78],[591,390,51,83]],[[475,260,546,367],[523,424,588,532]]],
 [.29,555,[[517,334,43,39],[590,329,57,40],[638,379,33,57]],[[440,340,622,520],[548,390,655,476]]],
 [.5,542,[[499,380,65,65],[584,378,67,67]],[[473,407,574,524],[360,408,477,514],[590,415,691,527]]]],
 ria:[
 [.76,519,[[472,443,69,77],[562,439,71,80]],[]],
 [.74,519,[[470,445,69,77],[564,443,65,78]],[]],
 [.67,501,[[457,441,64,78],[547,442,72,80]],[[480,509,528,560]]],
 [.65,515,[[469,434,64,77],[559,437,70,80]],[[481,510,538,560]]],
 [.66,510,[[467,438,64,76],[554,435,69,79]],[[470,510,538,560]]]],
 seoyun:[
 [.7,526,[[489,425,56,93],[558,423,43,70]],[[516,245,606,348],[575,332,650,484]]],
 [.66,526,[[489,425,54,88],[563,423,54,86]],[[390,485,645,552]]],
 [.64,523,[[478,405,64,86],[563,408,45,59]],[[491,265,610,351],[576,313,630,447],[488,441,548,530]]],
 [.65,517,[[469,405,62,84],[562,405,68,82]],[[479,441,544,548],[394,476,586,550]]],
 [.61,517,[[476,425,46,56],[566,406,70,78]],[[472,260,548,350],[387,329,471,469],[479,440,544,540]]]],
 yujin:[
 [.52,521,[[485,438,43,58],[556,426,53,70]],[[403,307,520,397]]],
 [.52,525,[[490,423,50,78],[567,424,58,78]],[]],
 [.63,530,[[487,435,58,78],[572,426,69,85]],[[390,307,517,381],[489,512,552,560]]],
 [.65,531,[[486,428,63,84],[571,428,67,86]],[[490,518,554,553]]],
 [.62,524,[[479,431,64,82],[568,429,66,82]],[[490,518,554,553]]]]
}
function mask(spec,x,y){
 const [gain,mid,hulls,blocked]=spec
 const envelope=Math.max(...hulls.map(([a,b,w,h])=>smooth(1,.33,Math.hypot((x-a)/w,(y-b)/h))))
 let amt=envelope
 for(const [a,b,c,d] of blocked)amt*=smooth(2,25,Math.max(a-x,x-c,b-y,y-d))
 const r=smooth(mid-33,mid+33,x)
 return [amt*(1-r),amt*r]
}
function put(buf,idx,x,y){
 const q=v=>2048+Math.round(2047*Math.min(1,Math.max(-1,v)))
 buf.writeUIntBE(q(x)*4096+q(y),idx,3)
}
async function build(w,k){
 const path=w+'/live/'+k+'/',dir=root+path,m=JSON.parse(fs.readFileSync(dir+'live.json')),l=m.layers[0],spec=profiles[w][m.pose]
 if(k.startsWith('underwear'))return
 const {point,data,offset}=await decode(dir,l)
 let K=l.features.length,N=K+4,per=Math.floor(2048/N),width=per*N,height=Math.ceil(l.verts/per),pixels=Buffer.alloc(width*height*3),stats=[0,0]
 for(let j=0;j<l.verts;j++){
  const pos=3*(Math.floor(j/per)*width+j%per*N),src=offset(j,0)
  data.copy(pixels,pos,src,src+3*K)
  const [x,y]=point(j),weights=mask(spec,x,y)
  for(let side=0;side<2;side++){
   let a=weights[side];stats[side]+=a>.01?1:0
   put(pixels,pos+3*(K+2*side),a,0);put(pixels,pos+3*(K+2*side+1),0,a)
  }
 }
 assert(Math.min(...stats)>10&&N<=48)
 let start=m.names.length,basis='basis_bust.png'
 const img=await sharp(pixels,{raw:{width,height,channels:3}}).png({compressionLevel:9}).toBuffer()
 assert((await sharp(img).raw().toBuffer()).equals(pixels))
 m.v006_bust={gain:spec[0],names:['left_x','left_y','right_x','right_y'],coefficients:{basis,per_row:per,tex_size:[width,height],scales:l.scales.concat([1,1,1,1]),features:l.features.concat([start,start+1,start+2,start+3])}}
 for(const base of [root]){
 fs.writeFileSync(base+path+basis,img);fs.writeFileSync(base+path+'live.json',JSON.stringify(m))}
 console.log(w,k,stats)
}
;(async()=>{for(let [w,k] of poses)await build(w,k)})()

