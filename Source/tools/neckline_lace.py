"""원래 업무복(B안)의 단추 푼 V자 아래 검은 레이스를, 새 그림의 V자 피부 안에만 넣는다. 로컬 픽셀 처리만.
V 끝 위치는 사람이 확대해서 잰 값을 준다(자동 판정은 머리카락·손이 피부로 이어져 틀림).
- 레이스 = 안내 그림 --box 안의 진한 저채도 픽셀(30px 미만 조각 버림). 안내 V 끝(--gv)→새 V 끝(--nv) 차이만큼 옮김.
- 새 그림의 --clip 상자 안 피부(테두리 2px 넓힘)에만 그림. --exclude 사각형은 그리지 않음(손 등).
사용: python neckline_lace.py <guide.png> <new.png> <out.png> --gv=x,y --nv=x,y --box=x0,y0,x1,y1 --clip=x0,y0,x1,y1 [--exclude=...]
"""
import sys
import numpy as np, cv2
from PIL import Image
A={}
for a in sys.argv:
    if a.startswith("--") and "=" in a: A.setdefault(a.split("=")[0],[]).append(a.split("=",1)[1])
pos=[a for a in sys.argv[1:] if not a.startswith("--")]
P=lambda s:[int(v) for v in s.split(",")]
g=np.asarray(Image.open(pos[0]).convert("RGBA")).astype(np.int16); n0=np.asarray(Image.open(pos[1]).convert("RGBA")); n=n0.astype(np.int16)
gx,gy=P(A["--gv"][0]); nx,ny=P(A["--nv"][0]); b=P(A["--box"][0]); c=P(A["--clip"][0])
mx=g[...,:3].max(-1); mn=g[...,:3].min(-1)
lace=np.zeros(mx.shape,np.uint8); sub=((mx<110)&(mx-mn<40))[b[1]:b[3],b[0]:b[2]]; lace[b[1]:b[3],b[0]:b[2]]=sub
lace=cv2.morphologyEx(lace,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
nl,lab,st,_=cv2.connectedComponentsWithStats(lace); keep=np.zeros(lace.shape,np.float32)
for i in range(1,nl):
    if st[i,cv2.CC_STAT_AREA]>=30: keep[lab==i]=1
dx,dy=nx-gx,ny-gy; M=np.float32([[1,0,dx],[0,1,dy]]); H,W=lace.shape
ls=cv2.warpAffine(keep,M,(W,H)); gs=cv2.warpAffine(g[...,:3].astype(np.float32),M,(W,H))
r,gg,bb=n[...,0],n[...,1],n[...,2]
sk=((r>150)&(r-bb>20)&(r>=gg)&(gg-bb<50)&(n[...,3]>200)).astype(np.uint8)
clip=np.zeros_like(sk); clip[c[1]:c[3],c[0]:c[2]]=sk[c[1]:c[3],c[0]:c[2]]
clip=cv2.morphologyEx(clip,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
clip=cv2.dilate(clip,np.ones((5,5),np.uint8)).astype(np.float32)
for e in A.get("--exclude",[]):
    x0,y0,x1,y1=P(e); clip[y0:y1,x0:x1]=0
w=np.clip(cv2.GaussianBlur(ls,(0,0),0.8)*cv2.GaussianBlur(clip,(0,0),0.8)*1.3,0,1)[...,None]
o=n0.copy(); o[...,:3]=(n[...,:3]*(1-w)+gs*w).astype(np.uint8)
Image.fromarray(o).save(pos[2]); print(pos[2].split("/")[-1],"off",dx,dy,"lace px",int((w[...,0]>0.5).sum()))
