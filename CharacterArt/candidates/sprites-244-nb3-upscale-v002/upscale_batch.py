import sys,glob,os,time,json,hashlib,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/756676976646/scratchpad/up')
from sr import upscale_rgba, run
from PIL import Image
from scipy import ndimage as nd
SRC='/home/user/office-v2/CharacterArt/candidates/sprites-244-nb3-fix-v001/'
OUT='/tmp/claude-0/s/756676976646/scratchpad/up/out/'
GROUPS=['yujin/yujin_casual_pose01','yujin/yujin_casual_pose02','yujin/yujin_home_pose02','yujin/yujin_office_pose01','jihyun/jihyun_casual_pose02','jihyun/jihyun_home_pose02']
PRE=0.75
def up_crop(p,box):
    x0,y0,x1,y1=box
    im=Image.open(p).convert('RGBA').crop(box); tmp=OUT+'_crop.png'; im.save(tmp)
    return np.asarray(upscale_rgba(tmp,PRE,(x1-x0,y1-y0))).astype(np.float32)
for g in GROUPS:
    t=time.time(); os.makedirs(OUT+g.split('/')[0],exist_ok=True)
    base=SRC+g+'_neutral.png'
    U=np.asarray(upscale_rgba(base,PRE)).astype(np.float32)
    Image.fromarray(U.astype(np.uint8),'RGBA').save(OUT+g+'_neutral.png')
    N=np.asarray(Image.open(base).convert('RGBA')).astype(int)
    for p in sorted(glob.glob(SRC+g+'_*.png')):
        if p.endswith('_neutral.png'): continue
        E=np.asarray(Image.open(p).convert('RGBA')).astype(int)
        d=np.abs(E-N).max(-1)>8
        ys,xs=np.where(d)
        if len(xs)==0:
            Image.fromarray(U.astype(np.uint8),'RGBA').save(OUT+g+os.path.basename(p)[len(g.split('/')[1]):]); continue
        bx0,by0,bx1,by1=xs.min()-16,ys.min()-16,xs.max()+17,ys.max()+17
        cx0=max(0,(bx0-48)//4*4); cy0=max(0,(by0-48)//4*4); cx1=min(1024,-(-(bx1+48)//4)*4); cy1=min(1536,-(-(by1+48)//4)*4)
        C=up_crop(p,(cx0,cy0,cx1,cy1))
        m=np.zeros((1536,1024),np.float32); m[by0:by1,bx0:bx1]=1
        m=np.clip(nd.distance_transform_edt(m==0),0,16); m=1-m/16
        m=m[cy0:cy1,cx0:cx1][...,None]
        R=U.copy(); R[cy0:cy1,cx0:cx1]=C*m+U[cy0:cy1,cx0:cx1]*(1-m)
        Image.fromarray(np.clip(R.round(),0,255).astype(np.uint8),'RGBA').save(OUT+g.split('/')[0]+'/'+os.path.basename(p))
    print(g,'done',round(time.time()-t),'s',flush=True)
print('ALL DONE',flush=True)
