"""목 뒤 어두운 머리카락에 남은 옅은 자줏빛(H 262~352)을 다른 머리와 같은 남색(H 245)으로 돌린다. 밝기 유지, 채도 0.8배.
상자 안만 바꾼다(셔츠 그늘·눈동자 제외용). 로컬 픽셀 처리만. 원본은 덮어쓰기 전에 따로 백업할 것.
사용: python neck_hair_hue_fix.py <in.png> <out.png> [--box=440,200,620,305]
"""
import sys
import numpy as np, cv2
from PIL import Image
pos=[a for a in sys.argv[1:] if not a.startswith("--")]
x0,y0,x1,y1=[int(v) for v in next((a[6:] for a in sys.argv if a.startswith("--box=")),"440,200,620,305").split(",")]
a=np.asarray(Image.open(pos[0]).convert("RGBA")).copy()
sub=np.ascontiguousarray(a[y0:y1,x0:x1,:3])
hsv=cv2.cvtColor(sub,cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
H=hsv[...,0]*360/256; Sv=hsv[...,1]/255; V=hsv[...,2]/255
m=(a[y0:y1,x0:x1,3]>40)&(H>262)&(H<352)&(Sv>0.08)&(V<0.5)
hsv2=hsv.copy(); hsv2[...,0]=np.where(m,245*256/360,hsv[...,0]); hsv2[...,1]=np.where(m,hsv[...,1]*0.8,hsv[...,1])
new=cv2.cvtColor(np.clip(hsv2,0,255).astype(np.uint8),cv2.COLOR_HSV2RGB_FULL)
w=cv2.GaussianBlur(m.astype(np.float32),(0,0),0.7)[...,None]
a[y0:y1,x0:x1,:3]=(sub*(1-w)+new*w).astype(np.uint8)
Image.fromarray(a).save(pos[1],optimize=True); print(pos[1].replace("\\","/").split("/")[-1],"바꾼 px",int(m.sum()))
