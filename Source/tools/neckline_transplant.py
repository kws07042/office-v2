"""원래 업무복(B안)의 단추 푼 V자 입구(피부·검은 레이스·입구 테두리)를 새 그림으로 옮긴다. 셔츠 천은 옮기지 않는다. 로컬 픽셀 처리만.
입구 = 타원 안에서 안내 그림의 피부색 또는 진한(레이스·선) 픽셀 중 목 피부와 이어진 덩어리, 테두리 선을 위해 4px 넓힘.
사용: python neckline_transplant.py <guide_2048.png> <new_2048.png> <out.png> x0,y0,x1,y1(타원, 새 그림 기준) [--neck=x,y] [--exclude=x0,y0,x1,y1 ...] [--off=dx,dy]
--off: 안내 그림을 이만큼 옮겨서 가져온다(안내 V 끝→새 V 끝). 새 그림의 파란 목걸이 줄과 안내 그림의 청록 줄은 옮기지 않는다.
"""
import sys
import numpy as np, cv2
from PIL import Image
pos=[a for a in sys.argv[1:] if not a.startswith("--")]
gp,np_,out,ell=pos[0],pos[1],pos[2],[int(v) for v in pos[3].split(",")]
g=np.asarray(Image.open(gp).convert("RGBA")).astype(np.int16)
_off=next((a_[6:] for a_ in sys.argv if a_.startswith("--off=")),None)
if _off:
    _dx,_dy=[int(v) for v in _off.split(",")]; g=np.roll(np.roll(g,_dy,0),_dx,1)
n=np.asarray(Image.open(np_).convert("RGBA")).copy()
r,gg,b=g[...,0],g[...,1],g[...,2]; mx=g[...,:3].max(-1); mn=g[...,:3].min(-1)
skin=(r>170)&(r-b>25)&(r>=gg)&(gg-b<45)
dark=(mx<95)
cand=(skin|dark).astype(np.uint8)
E=np.zeros(cand.shape,np.uint8); cv2.ellipse(E,((ell[0]+ell[2])//2,(ell[1]+ell[3])//2),((ell[2]-ell[0])//2,(ell[3]-ell[1])//2),0,0,360,1,-1)
cand&=E
for a_ in sys.argv:
    if a_.startswith("--exclude="):
        x0,y0,x1,y1=[int(v) for v in a_[10:].split(",")]; cand[y0:y1,x0:x1]=0
nk=next((a_[7:] for a_ in sys.argv if a_.startswith("--neck=")),None)
cand=cv2.morphologyEx(cand,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
nl,lab,st,cen=cv2.connectedComponentsWithStats(cand)
if nk:
    x,y=[int(v) for v in nk.split(",")]; k=lab[y,x]
else:
    k=1+int(np.argmax(st[1:,cv2.CC_STAT_AREA])) if nl>1 else 0
m=(lab==k).astype(np.uint8) if k>0 else np.zeros_like(cand)
m=cv2.dilate(m,np.ones((9,9),np.uint8))&E
nn=n.astype(np.int16); blue_new=(nn[...,2]>nn[...,0]+40)
teal_g=((g[...,1]>g[...,0]+25)|(g[...,2]>g[...,0]+40))&~dark
m=m&~blue_new&~teal_g
w=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)[...,None]
n[...,:3]=(n[...,:3]*(1-w)+g[...,:3]*w).astype(np.uint8)
Image.fromarray(n).save(out); print(out.split("/")[-1],"옮긴 px",int(m.sum()))
