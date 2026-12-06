"""다시 그린 손을 원본 셀 채색으로 맞춘다(로컬 픽셀 처리만). 지현 겨울 pose01용 1회 도구.
다시 그린 손은 더 하얗고 입체적으로 칠해져 원본 그림체와 어긋났다. 손 피부 픽셀을 원본 손에서 뽑은 3색 팔레트
(밝은 면 249,214,204 / 중간 220,161,154 / 그림자 193,137,132)로 다시 칠한다. 밝기를 σ만큼 흐린 뒤 문턱 t1·t2로 3단 나누고
5px 중앙값으로 면을 정리해 큰 셀 면을 만든다. 선과 섞인 가장자리 1px는 밝기 비율로 섞는다. 알파는 그대로.
사용: python hand_cel_retone.py <in.png> <out.png> <t1> <t2> [σ]   (사용 값: 175 200 2.5, 상자 y520-690, x330-465 고정)
"""
import sys, numpy as np, cv2
from PIL import Image
fix=np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(np.float32); out=sys.argv[2]
light=np.array([249,214,204.]); mid=np.array([220,161,154.]); shad=np.array([193,137,132.])
t1,t2=float(sys.argv[3]),float(sys.argv[4])  # 밝기 문턱(그림자/중간, 중간/밝음)
R,G,B=fix[...,0],fix[...,1],fix[...,2]; l=fix[...,:3].mean(-1)
box=np.zeros(l.shape,bool); box[520:690,330:465]=True
sk=(l>120)&(R>G+12)&(R-G<80)&(fix[...,3]>200)&box
# 손 덩어리만(가장 큰 연결 덩어리)
n,cc,st,_=cv2.connectedComponentsWithStats(sk.astype(np.uint8),8); keep=np.zeros(n,bool); keep[1:]=st[1:,4]>200; sk=keep[cc]
SIG=float(sys.argv[5]) if len(sys.argv)>5 else 2.0
lw=np.where(sk,l,0).astype(np.float32); ww=cv2.GaussianBlur(sk.astype(np.float32),(0,0),SIG); ls=cv2.GaussianBlur(lw,(0,0),SIG)/np.maximum(ww,1e-3)
labm=np.where(ls>=t2,2,np.where(ls>=t1,1,0)).astype(np.uint8)
labm=cv2.medianBlur(labm,5)
col=np.where((labm==2)[...,None],light,np.where((labm==1)[...,None],mid,shad))
o=fix.copy()
# 피부 안쪽은 팔레트, 선과 섞인 가장자리(1px)는 원래 밝기 비율로 팔레트색과 섞음
inner=cv2.erode(sk.astype(np.uint8),np.ones((3,3),np.uint8))>0
o[...,:3][inner]=col[inner]
edge=sk&~inner
w=np.clip((l-60)/(ls.max()-60),0,1)[...,None]
o[...,:3][edge]=(col*w+fix[...,:3]*(1-w))[edge]
Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save(out); print('skin',sk.sum(),'light',(inner&(labm==2)).sum(),'mid',(inner&(labm==1)).sum(),'shad',(inner&(labm==0)).sum())
