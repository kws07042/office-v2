"""원본 손 픽셀만으로 손가락 하나를 복제해 넣는다(로컬 픽셀 처리만, 생성 모델 없음). 지현 겨울 pose01 손가락 수 맞추기용.
가운데 손가락(원본 F2)의 피부+윤곽선을 부드러운 마스크로 떼어 (dx,dy)만큼 옮겨 약지로 놓는다.
기존 손 피부(1px 넓힌 곳) 위에는 칠하지 않아 약지가 기존 손가락 뒤·코트 앞에 놓인다. 위쪽 뿌리는 --top~--top+8 줄에서 서서히 사라진다.
사용: python finger_clone.py <in.png> <out.png> <dx> <dy> [--top=1238] [--scale=1.0] [--slope=0.45] [--linecol=14,6,9]
"""
import sys, numpy as np, cv2
from PIL import Image
args=[a for a in sys.argv[1:] if not a.startswith('--')]; opt={a.split('=')[0][2:]:a.split('=')[1] for a in sys.argv[1:] if a.startswith('--')}
a=np.asarray(Image.open(args[0]).convert('RGBA')).copy(); out=args[1]; DX,DY=float(args[2]),float(args[3])
TOP=int(opt.get('top',1238)); SC=float(opt.get('scale',1.0))
H,W=a.shape[:2]; yy,xx=np.mgrid[0:H,0:W]
r=a[...,:3].astype(int); R,G=r[...,0],r[...,1]; l=r.mean(-1)
sk=((l>120)&(R>G+10)&(R-G<90)&(a[...,3]>200)).astype(np.uint8)
box=(xx>=800)&(xx<=836)&(yy>=1195)&(yy<=1322)
f2=(sk>0)&box&(xx>=808)
n,cc=cv2.connectedComponents(f2.astype(np.uint8)); f2=(cc==cc[1260,812]).astype(np.uint8)
m=cv2.dilate(f2,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))).astype(np.float32)
m=cv2.GaussianBlur(m,(0,0),1.0); m=np.clip((m-0.35)/0.3,0,1)
# 가운데 손가락 길이 방향 회전 중심(뿌리) 기준 축소·이동
M=cv2.getRotationMatrix2D((815,TOP),0,SC); M[0,2]+=DX; M[1,2]+=DY
rgba=cv2.warpAffine(a.astype(np.float32),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
mw=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR)
# 뿌리: 옮긴 뒤 위쪽을 기울어진 선(--slope, 오른쪽으로 내려감)에서 딱 자르고 그 경계에 윤곽선을 그려 접힌 손가락 밑으로 들어간 것처럼
SL=float(opt.get('slope',0.45)); cut=TOP+DY+(xx-(815+DX))*SL
mw=mw*np.clip(yy-cut+0.5,0,1)
keep=cv2.GaussianBlur(cv2.dilate(sk,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),0.6)
shape=mw.copy()
mw=mw*(1-keep)
# 약지 둘레 윤곽선(기존 손 피부 위 제외): 모양 경계에서 가장 진하게
e=cv2.GaussianBlur(shape,(0,0),0.9); line=np.clip(1-np.abs(2*e-1)*1.15,0,1)*(1-keep)
LC=np.array([float(v) for v in opt.get('linecol','14,6,9').split(',')],np.float32)
o=a.astype(np.float32); o[...,:3]=o[...,:3]*(1-mw[...,None])+np.clip(rgba[...,:3],0,255)*mw[...,None]
o[...,:3]=o[...,:3]*(1-line[...,None])+LC*line[...,None]
print('ring px',int((mw>0.5).sum()))
Image.fromarray(o.astype(np.uint8)).save(out)
