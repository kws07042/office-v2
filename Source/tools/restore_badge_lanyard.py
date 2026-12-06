"""다시 그린 부분(블라우스 등)에서 사원증(새 카드·그림자)과 파란 목줄을 되돌린다.
사용: python restore_badge_lanyard.py <fixed.png> <badge_redrawn.png> <orig.png> <out.png> x0,y0,x1,y1(사원증 상자)
"""
# restore.py fixed.png badge_r.png orig.png out.png x0,y0,x1,y1  : 사원증(새 카드+그림자)과 파란 목줄을 badge_r에서 되돌림
import sys, numpy as np, cv2
from PIL import Image
f,b,o,out=[np.asarray(Image.open(p).convert('RGBA')).astype(np.int16) for p in sys.argv[1:4]]+[sys.argv[4]]
x0,y0,x1,y1=map(int,sys.argv[5].split(','))
H,W=f.shape[:2]; box=np.zeros((H,W),bool); box[y0-15:y1+15,x0-15:x1+15]=True
chg=(np.abs(b[...,:3]-o[...,:3]).max(-1)>3)&box
chg=cv2.dilate(chg.astype(np.uint8),np.ones((3,3),np.uint8))>0
blue=(b[...,2]>b[...,0]+40)&(b[...,2]>90); blue=cv2.dilate(blue.astype(np.uint8),np.ones((3,3),np.uint8))>0
m=(chg|blue)&(np.abs(f[...,:3]-b[...,:3]).max(-1)>0)
w=cv2.GaussianBlur(m.astype(np.float32),(0,0),0.7)[...,None]
r=f.copy(); r[...,:3]=np.clip(f[...,:3]*(1-w)+b[...,:3]*w,0,255)
Image.fromarray(r.astype(np.uint8)).save(out); print('restored',int(m.sum()))
