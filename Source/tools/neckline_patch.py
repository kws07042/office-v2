"""다른 그림(같은 인물·같은 옷)의 목선 부분을 통째로 옮겨 붙인다(타원, 경계 흐림). 새 그림의 목걸이 줄(파랑·남색) 픽셀은 덮지 않는다.
붙인 뒤 region_fix.py로 낮은 강도로 다시 그려 경계를 녹이는 용도. 로컬 픽셀 처리만.
사용: python neckline_patch.py <donor.png> <new.png> <out.png> x0,y0,x1,y1(타원, 새 그림 기준) --off=dx,dy [--feather=6] [--exclude=x0,y0,x1,y1 ...] [--keepstraps(양쪽 그림의 파랑·남색 줄 픽셀을 옮기지 않음)]
"""
import sys
import numpy as np, cv2
from PIL import Image
A={}
for a in sys.argv:
    if a.startswith("--") and "=" in a: A.setdefault(a.split("=")[0],[]).append(a.split("=",1)[1])
pos=[a for a in sys.argv[1:] if not a.startswith("--")]
P=lambda s:[int(v) for v in s.split(",")]
d=np.asarray(Image.open(pos[0]).convert("RGBA")).astype(np.float32); n=np.asarray(Image.open(pos[1]).convert("RGBA")).astype(np.float32)
dx,dy=P(A["--off"][0]); H,W=n.shape[:2]
d=cv2.warpAffine(d,np.float32([[1,0,dx],[0,1,dy]]),(W,H))
e=P(pos[3]); m=np.zeros((H,W),np.float32)
cv2.ellipse(m,((e[0]+e[2])//2,(e[1]+e[3])//2),((e[2]-e[0])//2,(e[3]-e[1])//2),0,0,360,1,-1)
for x in A.get("--exclude",[]):
    x0,y0,x1,y1=P(x); m[y0:y1,x0:x1]=0
r,g,b=n[...,0],n[...,1],n[...,2]
lan=((b>r+15)&(n[...,:3].max(-1)<170))|((b>r+40))
dr,dg,db=d[...,0],d[...,1],d[...,2]
dlan=((db>dr+15)&(d[...,:3].max(-1)<170))|((db>dr+40))
if "--keepstraps" in sys.argv:
    m[lan|dlan]=0
else:  # 기증 그림의 줄도 함께 옮김(줄 위치가 비슷할 때). 새 그림의 진한 남색 줄만 보호
    m[(n[...,:3].max(-1)<100)&(b>r+15)]=0
f=float(A.get("--feather",["6"])[0]); w=cv2.GaussianBlur(m,(0,0),f/2)[...,None]
o=n.copy(); o[...,:3]=n[...,:3]*(1-w)+d[...,:3]*w
Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save(pos[2]); print(pos[2].replace("\\","/").split("/")[-1],"붙인 px",int((w[...,0]>0.5).sum()))
