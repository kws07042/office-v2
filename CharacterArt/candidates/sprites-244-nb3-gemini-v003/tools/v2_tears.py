import sys,json; sys.path.insert(0,'.')
from v2_lib import *
FB=json.load(open('/tmp/claude-0/s/756676976646/scratchpad/qa2/faceboxes.json'))
JOBS={'07':('jihyun/jihyun_casual_pose01','c1'),'09':('jihyun/jihyun_casual_pose02','c2'),'10':('ria/ria_casual_pose01','c1'),'11':('ria/ria_casual_pose02','c1'),
      '12':('seoyun/seoyun_casual_pose01','c1'),'13':('seoyun/seoyun_casual_pose02','c1'),'14':('yujin/yujin_casual_pose01','c1'),'15':('yujin/yujin_casual_pose02','c1')}
def hp(X,s=2.0): return X-nd.gaussian_filter(X,(s,s,0))
for n,(pose,c) in (JOBS.items() if len(sys.argv)<2 else [(k,JOBS[k]) for k in sys.argv[1:]]):
    O=rgba(pose+'_sad.png'); G=gen(n,c); x0,y0,x1,y1=FB[pose]
    zone=np.zeros(O.shape[:2],bool); zone[y0+15:y1+45, x0-8:x1+8]=True
    zone&=nd.binary_erosion(O[...,3]>250,iterations=4)
    Oc=O[...,:3]; lo=lum(O); lg=lum(G)
    skin=(lo>150)&(Oc[...,0]>Oc[...,1])&((Oc[...,0]-Oc[...,2])>18)
    skin=nd.binary_opening(skin,iterations=1)
    # eye regions in original: dark lash/iris blobs in upper part of the face
    dark=(lo<120)&zone; dark[int(y0+(y1-y0)*0.75):]=False
    eye=nd.binary_dilation(dark,iterations=3)
    # 1) lines/drops on skin: high-frequency difference
    D=np.abs(hp(G)-hp(Oc)).max(-1)
    # mouth: dark/red pixels in the lower face, excluded
    mouth=np.zeros_like(zone); my0=int(y0+(y1-y0)*0.72); mouth[my0:y1+40, x0+15:x1-15]=True
    mouth&=(lo<200)&(~skin)
    mouth=nd.binary_dilation(mouth&zone,iterations=5)
    flat=nd.binary_erosion(np.abs(hp(Oc,1.5)).max(-1)<22,iterations=1)
    on_skin=skin&zone&~eye&~mouth&flat&(D>13)
    # 2) welling tears: whitish pixels on/under the eye bottom
    eyeb=nd.binary_dilation(dark,iterations=6)&~nd.binary_erosion(dark,iterations=1)
    below=np.zeros_like(zone)
    for x in range(x0-8,x1+8):
        ys=np.where(dark[:,x])[0]
        if len(ys): below[ys.max()-1:ys.max()+9,x]=True
    white=(lg-lo>30)&(G.min(-1)>175)&zone&below&nd.binary_dilation(skin,iterations=2)
    m=on_skin|white
    lab,k=nd.label(nd.binary_dilation(m,iterations=1)); sz=nd.sum(m,lab,range(1,k+1))
    m=np.isin(lab,[i+1 for i,s in enumerate(sz) if s>=6])
    ring=nd.binary_dilation(m,iterations=6)&skin&~m
    Gm=colormatch(G,Oc,ring,ring) if ring.sum()>50 else G
    Gb=np.clip(Oc+(Gm-Oc)*1.8,0,255)
    out=blend(O,Gb,m,0.7)
    save(out,pose.split('/')[1]+'_teary.png'); print(n,int(m.sum()))
