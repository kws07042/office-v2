"""V자 목선 밑그림을 직접 그린다: 다각형 안을 피부색(위 밝고 아래 어두운 그라데이션)으로 칠하고, 다른 그림의 레이스(진한 픽셀)를 V 아래쪽에 옮겨 넣고, V 양옆에 진한 선.
새 그림의 목걸이 줄 픽셀은 마지막에 다시 덮어 그대로 둔다. 결과는 region_fix.py로 낮은 강도로 다시 그려 녹이는 밑그림. 로컬 픽셀 처리만.
사용: python neckline_draw.py <new.png> <lace_donor.png> <out.png> --poly=x,y,x,y,x,y --lacebox=x0,y0,x1,y1(기증 그림) --laceoff=dx,dy --skin=r,g,b
"""
import sys
import numpy as np, cv2
from PIL import Image
A={a.split("=")[0]:a.split("=",1)[1] for a in sys.argv if a.startswith("--")}
pos=[a for a in sys.argv[1:] if not a.startswith("--")]
P=lambda s:[int(v) for v in s.split(",")]
n=np.asarray(Image.open(pos[0]).convert("RGBA")).astype(np.float32); d=np.asarray(Image.open(pos[1]).convert("RGBA")).astype(np.float32)
H,W=n.shape[:2]
pts=np.array(P(A["--poly"])).reshape(-1,2).astype(np.int32)
V=np.zeros((H,W),np.uint8); cv2.fillPoly(V,[pts],1)
y0,y1=pts[:,1].min(),pts[:,1].max()
sk=np.array(P(A["--skin"]),np.float32)
o=n.copy()
yy=np.arange(H)[:,None].repeat(W,1).astype(np.float32); t=np.clip((yy-y0)/max(1,y1-y0),0,1)[...,None]
skin=sk*(1-0.18*t)
o[...,:3]=np.where(V[...,None]>0,skin,o[...,:3])
b=P(A["--lacebox"]); dx,dy=P(A["--laceoff"])
mx=d[...,:3].max(-1); mn=d[...,:3].min(-1); lace=np.zeros((H,W),np.float32)
sub=((mx<110)&(mx-mn<45))[b[1]:b[3],b[0]:b[2]]; lace[b[1]:b[3],b[0]:b[2]]=sub
lace=cv2.warpAffine(lace,np.float32([[1,0,dx],[0,1,dy]]),(W,H)); dcol=cv2.warpAffine(d[...,:3],np.float32([[1,0,dx],[0,1,dy]]),(W,H))
lw=(cv2.GaussianBlur(lace,(0,0),0.7)*V)[...,None]
o[...,:3]=o[...,:3]*(1-lw)+dcol*lw
E=np.zeros((H,W),np.uint8); cv2.polylines(E,[pts],False,1,3)
o[...,:3]=np.where(E[...,None]>0,np.array([40,30,40],np.float32),o[...,:3])
r,g,bb=n[...,0],n[...,1],n[...,2]
lan=(bb>r+60)|((n[...,:3].max(-1)<100)&(bb>r+15))  # 라벤더 셔츠 그늘은 줄로 안 봄
lan=cv2.dilate(lan.astype(np.uint8),np.ones((3,3),np.uint8))>0
o[lan]=n[lan]
Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save(pos[2]); print(pos[2].replace("\\","/").split("/")[-1],"V px",int(V.sum()))
