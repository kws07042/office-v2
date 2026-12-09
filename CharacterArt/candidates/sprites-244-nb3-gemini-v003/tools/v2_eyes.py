import sys,json; sys.path.insert(0,'.')
from v2_lib import *
FB=json.load(open('/tmp/claude-0/s/756676976646/scratchpad/qa2/faceboxes.json'))
JOBS={'01':('yujin/yujin_office_pose01_laugh.png','c2','both',True),
      '02':('yujin/yujin_office_pose02_laugh.png','c2','both',True),
      '03':('yujin/yujin_office_pose03_laugh.png','c2','both',True),
      '04':('yujin/yujin_special_pose01_laugh.png','c2','both',True),
      '05':('jihyun/jihyun_home_pose02_smile.png','c1','right',False)}
def comps(mask,minsz=15):
    lab,k=nd.label(mask); objs=nd.find_objects(lab); sz=nd.sum(mask,lab,range(1,k+1))
    return sorted([(int(s),o) for s,o in zip(sz,objs) if s>=minsz],key=lambda t:-t[0])
for n,(rel,c,which,glasses) in JOBS.items():
    B=rgba(rel); G=gen(n,c); pose=rel.rsplit('_',1)[0]; x0,y0,x1,y1=FB[pose]
    N=rgba(pose+'_neutral.png')
    band=np.zeros(B.shape[:2],bool); band[y0+5:y0+int((y1-y0)*0.75), x0-5:x1+5]=True
    lg=(lum(G)<85)&band; lo=(lum(B)<110)&band
    cg=comps(lg,40)[:4]
    eyes=[]
    for s,o in cg:
        bx=(o[1].start,o[0].start,o[1].stop,o[0].stop)
        if bx[2]-bx[0]<18 or (bx[3]-bx[1])>40: continue
        eyes.append(bx)
    eyes=sorted(eyes)[:2] if which=='both' else [max(eyes,key=lambda b:b[0])]
    mask=np.zeros(B.shape[:2],bool)
    for (a,b,cc,d) in eyes:
        # union with original eye remnants overlapping this box
        sub=lo.copy(); sub[:, :a-6]=0; sub[:, cc+6:]=0; sub[:b-8]=0; sub[d+14:]=0
        ys,xs=np.where(sub)
        if len(xs): a=min(a,xs.min()); cc=max(cc,xs.max()); b=min(b,ys.min()); d=min(max(d,ys.max()),d+5)
        d=min(d,b+22)
        mask|=ell(mask.shape,(a+cc)/2,(b+d)/2,(cc-a)/2+5,(d-b)/2+5)
    if glasses:
        Cn=N[...,:3]; r,g_,bb=Cn[...,0],Cn[...,1],Cn[...,2]; ln=lum(N)
        frame=(ln>70)&(ln<200)&((r-g_)<45)&((r-g_)>-5)&(np.abs(bb-g_)<35)&(np.abs(B[...,:3]-Cn).max(-1)<30)
        frame=nd.binary_dilation(frame,iterations=1)
        keep=frame&(lum(G)>=75)
        mask&=~keep
    ring=nd.binary_dilation(mask,iterations=8)&~nd.binary_dilation(mask,iterations=2)&(B[...,3]>250)
    Gm=colormatch(G,B[...,:3],mask|ring,mask|ring)
    out=blend(B,Gm,mask,1.0)
    save(out,rel.split('/')[1]); print(n,eyes,int(mask.sum()))
