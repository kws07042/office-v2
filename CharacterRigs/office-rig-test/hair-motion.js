'use strict'
// Follow the skull in stage coordinates. Separate time constants keep the ends trailing the roots.
function driveHair(chain,dt,p,wind,who){
  if(!(dt>0))return
  const short=who==='yujin',curl=who==='ria'
  const anchor=p.sway+2.7*p.tilt+(p.neck||0)
  const lag=chain.travel??(chain.travel=[anchor,anchor,anchor])
  const offset=(i,rate,limit)=>{
    lag[i]+=(anchor-lag[i])*(1-Math.exp(-rate*dt))
    return limit*Math.tanh((lag[i]-anchor)/limit)
  }
  const crown=offset(0,15,6),mid=offset(1,short?10:7,10),end=offset(2,short?6:4,14)
  const pose={...p}
  for(const side of ['L','R']){
    const sign=side==='L'?-1:1
    const held=side==='L'&&p.gripping
    const freedom=held?.28:1
    pose['temple'+side]+=freedom*.31*crown
    pose['lock'+side]+=freedom*(.27*mid+.14*sign*p.nod)
    pose['length'+side]+=freedom*(short?.22:.34)*mid
    pose['tip'+side]+=freedom*((short?.20:curl?.42:.36)*end+.11*sign*p.nod)
  }
  pose.bangL+=crown*.19
  pose.bangC+=crown*.095
  pose.bangR+=crown*.17
  chain.step(dt,pose,wind)
}
