'use strict'
// Sample the footprint of the projected pixel. Texture colors are premultiplied.
// A single bilinear read keeps the full-size face sharp; more taps are used
// only when thin strands or the silhouette would skip screen pixels.
function rigCoverage(sampler,dimensions){
 return `#extension GL_OES_standard_derivatives : enable
precision highp float;
varying vec2 uv;
uniform sampler2D ${sampler};
uniform vec2 ${dimensions};
void main(){
 vec2 a=dFdx(uv), b=dFdy(uv);
 float span=max(length(a*${dimensions}),length(b*${dimensions}));
 if(span>3.65){
  vec4 sum=vec4(0.);
  for(int j=0;j<4;j++) for(int i=0;i<4;i++){
   sum+=texture2D(${sampler},uv+((float(i)-1.5)*a+(float(j)-1.5)*b)*.25);
  }
  gl_FragColor=sum*.0625;
 }else if(span>2.22){
  vec4 sum=vec4(0.);
  for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){
   sum+=texture2D(${sampler},uv+(float(i)*a+float(j)*b)/3.);
  }
  gl_FragColor=sum/9.;
 }else{
  vec4 c=texture2D(${sampler},uv);
  if(span>1.08){
   a*=.25;b*=.25;
   vec4 area=.25*(texture2D(${sampler},uv+a+b)+texture2D(${sampler},uv+a-b)
                 +texture2D(${sampler},uv-a+b)+texture2D(${sampler},uv-a-b));
   c=mix(c,area,smoothstep(1.08,1.62,span));
  }
  gl_FragColor=c;
 }
}`
}
