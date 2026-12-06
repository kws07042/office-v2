"""지현 업무복 pose02: 서류철 위에 놓인 사원증을 서류철 뒤로 넘긴다(생성 모델 없음).
서류철 윗변(y = 697 - 0.077*(x-950), 2048 기준) 아래의 사원증·목줄 끝을 지우고, 좌(x1004~1008)·우(x1150~1154) 기준 열의
윗변 기준 세로 단면을 보간해 서류철 윗변 선과 면을 이어 그린다. 목줄은 윗변에서 끝나 서류철 뒤로 들어간 것처럼 보인다.
사용: python jihyun_pose02_badge_tuck.py <jihyun_office_pose02_2048.png> <out.png>
"""
import numpy as np, cv2, sys
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]).convert('RGBA')).copy()
o=a[...,:3].astype(np.float32).copy()
E=lambda x: 697-0.077*(x-950)
def prof(xs):
    D=np.arange(-6,112,0.25); ps=[]
    for x in xs:
        col=a[...,:3][:,x].astype(np.float32); ys=E(x)+D
        ps.append(np.stack([np.interp(ys,np.arange(len(col)),col[:,c]) for c in range(3)],-1))
    return D,np.mean(ps,0)
D,L=prof(range(1004,1009)); _,R=prof(range(1150,1155))
for x in range(1012,1149):
    t=(x-1006)/(1152-1006); p=L*(1-t)+R*t; e=E(x)
    for y in range(int(e)-3,801):
        o[y,x]=[np.interp(y-e,D,p[:,c]) for c in range(3)]
yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]
w=((xx>=1012)&(xx<=1148)&(yy>=E(xx)-2.5)&(yy<=800)).astype(np.float32)
w=cv2.GaussianBlur(w,(0,0),0.8)[...,None]
a[...,:3]=np.clip(a[...,:3]*(1-w)+o*w,0,255).astype(np.uint8)
Image.fromarray(a).save(sys.argv[2])
