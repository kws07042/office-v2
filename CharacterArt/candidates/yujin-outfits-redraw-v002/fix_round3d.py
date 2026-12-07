# 4차 끝: 머그 아래 소매와 윤곽 사이 투명 틈 메우기, 집옷 손가락 옆 떠 있는 조각 지우기. hands5/ 위에서.
import sys, numpy as np
from PIL import Image, ImageDraw
D=sys.argv[1]; O=D+"/hands5/"
a=np.asarray(Image.open(O+"c1.png").convert("RGBA")).copy(); A=a[...,3].astype(int); n=0
for y in range(1062,1106):
    for x in range(1444,1458):
        if A[y,x]<200 and A[y,x-5:x].max()>=240 and A[y,x+1:x+6].max()>=240: a[y,x,:3]=(30,26,22); a[y,x,3]=255; n+=1
print("c1 gap",n); Image.fromarray(a).save(O+"c1.png")
h=Image.open(O+"h1.png").convert("RGBA"); m=Image.new("L",h.size,0); d=ImageDraw.Draw(m)
d.polygon([(523,1554),(546,1554),(546,1588),(523,1588)],fill=255); d.polygon([(1484,1572),(1499,1572),(1499,1606),(1484,1606)],fill=255)
a=np.asarray(h).copy(); mk=np.asarray(m)>0; print("h1 erase",int((mk&(a[...,3]>0)).sum())); a[...,3]=np.where(mk,0,a[...,3]); Image.fromarray(a).save(O+"h1.png")
