"""리아 업무복 pose01: 기울어진 사원증(약 5.4도)을 카드 중심으로 돌려 세운 뒤 badge_redraw.py로 새 카드를 그리고 다시 돌려 바뀐 부분만 넣는다.
사용(작업 폴더 heroine-office-v3-v001에서): python ria_pose01_badge_tilted.py [여백px=12]
"""
import numpy as np, cv2, subprocess, sys
from PIL import Image
SRC='work/badge_try/badge_h50s5/ria_pose01.png'; T='../../../Source/tools/badge_redraw.py'
a=np.asarray(Image.open(SRC).convert('RGBA')); H,W=a.shape[:2]; C=(989.4,1141.9)
def face_rect(img):
    r=img[...,:3].astype(int); b=((r.min(-1)>222)&((r.max(-1)-r.min(-1))<40)).astype(np.uint8)
    s=np.zeros_like(b); s[1050:1235,890:1090]=b[1050:1235,890:1090]; s=cv2.morphologyEx(s,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(s); big=[i for i in range(1,n) if st[i,4]>150]
    return cv2.boundingRect(np.vstack([np.argwhere(l==i)[:,::-1] for i in big]).astype(np.int32))
best=None
for ang in (5.44,-5.44):
    M=cv2.getRotationMatrix2D(C,ang,1.0); r=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    x,y,w,h=face_rect(r); print(ang,(x,y,w,h))
    if best is None or w*h<best[1][2]*best[1][3]: best=(ang,(x,y,w,h),r)
ang,(x,y,w,h),r=best; print('use',ang)
Image.fromarray(r).save('work/r1_rot.png')
m=int(sys.argv[1]) if len(sys.argv)>1 else 12
box=f'{x-m},{y-m-2},{x+w+m},{y+h+m}'
print(subprocess.run([sys.executable,T,'work/r1_rot.png','work/r1_rot_red.png',box],capture_output=True,text=True).stdout)
rr=np.asarray(Image.open('work/r1_rot_red.png').convert('RGBA'))
chg=(np.abs(rr.astype(int)-r.astype(int))[...,:3].max(-1)>2).astype(np.uint8)
chg=cv2.dilate(chg,np.ones((5,5),np.uint8)).astype(np.float32)
Mi=cv2.getRotationMatrix2D(C,-ang,1.0)
back=cv2.warpAffine(rr,Mi,(W,H),flags=cv2.INTER_CUBIC).astype(np.float32)
mb=cv2.warpAffine(chg,Mi,(W,H),flags=cv2.INTER_LINEAR)
# 덮어쓸 범위: 바뀐 곳 중 테두리 안쪽(가장자리는 0.5px 녹임)
mb=cv2.GaussianBlur(np.clip(mb*1.2,0,1),(0,0),0.6)[...,None]
o=a.astype(np.float32); o[...,:3]=o[...,:3]*(1-mb)+back[...,:3]*mb
Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save('work/badge_final/ria_pose01.png'); print('saved')
