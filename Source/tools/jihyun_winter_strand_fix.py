"""지현 겨울 pose01 팔 뒤로 내려온 연어색 머리 가닥을 머리색으로(로컬 픽셀 처리만, 1회용).
hair_rim_fix.py는 두꺼운 밝은 덩어리를 피부로 보고 보호해서 이 가닥을 못 잡았다. 상자 안에서 색으로 직접 고른다.
 - 씨앗: R>170, R-G>65, G>95(연어색). 5px 안의 R-G>45·밝기>110 픽셀까지 넓히고, 7px 안의 옅은 살구 테두리(R>150, R-G>28, 밝기>125)도 포함.
 - 손 보호: 피부 덩어리(밝기>165, R-G<62, 300px 이상)의 볼록껍질 + 손 다각형(1024 좌표) 5px 팽창 영역은 제외.
 - 색: 주변 머리 픽셀 가우시안(σ5) 평균색에 원래 밝기 비례 계수(0.85~1.35)를 곱해 명암 유지, 경계는 σ0.8로 섞음. 알파는 그대로.
사용: python jihyun_winter_strand_fix.py <in.png> <out.png> x0,y0,x1,y1   (사용한 상자: 290,240,440,720)
"""
import sys, numpy as np, cv2
from PIL import Image
src,out,box=sys.argv[1],sys.argv[2],tuple(map(int,sys.argv[3].split(',')))
a=np.asarray(Image.open(src).convert('RGBA')).copy(); rgb=a[...,:3].astype(np.float32); al=a[...,3]
R,G,B=rgb[...,0],rgb[...,1],rgb[...,2]; lum=rgb.mean(-1)
inb=np.zeros(al.shape,bool); x0,y0,x1,y1=box; inb[y0:y1,x0:x1]=True
seed=(R>170)&(R-G>65)&(G>95)&(al>0)&inb
grow=(cv2.dilate(seed.astype(np.uint8),np.ones((5,5),np.uint8))>0)&(R-G>45)&(lum>110)&(al>0)&inb
m=seed|grow
sk=(lum>165)&(R-G<62)&(al>200); sk[:525]=False; sk[690:]=False; sk[:,:355]=False; sk[:,445:]=False
n,cc,st,_=cv2.connectedComponentsWithStats(sk.astype(np.uint8),connectivity=8)
big=np.zeros(n,bool); big[1:]=st[1:,4]>300; skm=big[cc].astype(np.uint8)
ys,xs=np.nonzero(skm); hand=np.zeros(al.shape,np.uint8)
if len(xs): cv2.fillPoly(hand,[cv2.convexHull(np.stack([xs,ys],1).astype(np.int32))],1)
cv2.fillPoly(hand,[np.array([(372,535),(440,530),(448,620),(440,672),(385,672),(360,610),(365,570)],np.int32)],1)
hand=cv2.dilate(hand,np.ones((5,5),np.uint8))>0
print('hand px',int(hand.sum()))
m&=~hand
g2=(cv2.dilate(m.astype(np.uint8),np.ones((7,7),np.uint8))>0)&(R>150)&(R-G>28)&(lum>125)&(al>0)&inb&~hand
m|=g2
hair=(R>60)&(R-G>40)&(G<80)&(lum<120)&(al>200)
w=cv2.GaussianBlur(hair.astype(np.float32),(0,0),5); loc=cv2.GaussianBlur(rgb*hair[...,None],(0,0),5)/np.maximum(w,1e-4)[...,None]
loc[w<1e-3]=np.array([125,45,55.])
k=np.clip(0.9+0.5*(lum-150)/100,0.85,1.35)[...,None]
new=np.clip(loc*k,0,255)
# 경계 부드럽게
mw=cv2.GaussianBlur(m.astype(np.float32),(0,0),0.8)[...,None]; mw=np.maximum(mw,m[...,None])
a[...,:3]=np.clip(rgb*(1-mw)+new*mw,0,255).astype(np.uint8)
Image.fromarray(a).save(out); print('px',int(m.sum()))
