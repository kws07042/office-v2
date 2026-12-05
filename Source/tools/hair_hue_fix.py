"""어두운 머리카락의 자홍빛(분홍 안쪽 머리 흔적)만 남색 계열로 돌린다. 밝기는 유지, 얼굴 상자는 제외. 로컬 픽셀 처리만.
사용: python hair_hue_fix.py <in.png> <out.png> [--face=x0,y0,x1,y1(머리끝 기준 상대)] [--ymax=760]
"""
import sys
import numpy as np, cv2
from PIL import Image
pos=[a for a in sys.argv[1:] if not a.startswith("--")]
src,out=pos[0],pos[1]
face=[int(v) for v in next((a[7:] for a in sys.argv if a.startswith("--face=")),"420,30,610,260").split(",")]
ymax=int(next((a[7:] for a in sys.argv if a.startswith("--ymax=")),760))
a=np.asarray(Image.open(src).convert("RGBA")).copy()
top=int(np.nonzero((a[...,3]>16).any(1))[0][0])
hsv=cv2.cvtColor(np.ascontiguousarray(a[...,:3]),cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
H=hsv[...,0]*360/256; Sv=hsv[...,1]/255; V=hsv[...,2]/255
m=(a[...,3]>40)&(H>290)&(H<352)&(Sv>0.15)&(V<0.42)
m[ymax:]=False
m[top+face[1]:top+face[3],face[0]:face[2]]=False
w=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)
hsv2=hsv.copy(); hsv2[...,0]=np.where(w>0,230*256/360,hsv[...,0]); hsv2[...,1]=hsv[...,1]*0.55
rgb2=cv2.cvtColor(np.clip(hsv2,0,255).astype(np.uint8),cv2.COLOR_HSV2RGB_FULL).astype(np.float32)
a[...,:3]=(a[...,:3]*(1-w[...,None])+rgb2*w[...,None]).astype(np.uint8)
Image.fromarray(a).save(out,optimize=True); print(out.split("/")[-1],int(m.sum()))
