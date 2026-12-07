# 4차 보완: 손가락 지운 자리 곡선+윤곽, 손가락 사이 가는 조각 깎기, 머그 아래 부스러기, 겨울 얼룩 다시. hands5/ 위에서. 로컬 파일만.
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
D=sys.argv[1]; B=D+"/base_2048/"; O=D+"/hands5/"
def ld(p): return np.asarray(Image.open(p).convert("RGBA")).copy()
def small(a, box, amax):
    x0,y0,x1,y1=box; al=(a[...,3]>40).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(al,8); k=0
    for i in range(1,n):
        x,y,w,h,ar=st[i]
        if ar<=amax and x>=x0 and y>=y0 and x+w<=x1 and y+h<=y1: a[...,3][lab==i]=0; k+=ar
    return k
def thin_cut(a, box, ks=5):  # 상자 안 알파를 열림 연산: 가는 돌출(조각)만 없앰
    x0,y0,x1,y1=box; al=a[y0:y1,x0:x1,3]; op=cv2.morphologyEx(al,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(ks,ks)))
    k=int(((al>40)&(op<=40)).sum()); a[y0:y1,x0:x1,3]=np.minimum(al,op); return k
# casual_pose01 머그 아래 부스러기
a=ld(O+"c1.png"); print("c1 crumbs", small(a,(1440,1066,1495,1125),80)); Image.fromarray(a).save(O+"c1.png")
# casual_pose02: 원래 베이스에서 곡선으로 자르고 새 가장자리에 윤곽
a=ld(B+"yujin_casual_pose02.png"); m=Image.new("L",(a.shape[1],a.shape[0]),0); d=ImageDraw.Draw(m)
d.polygon([(1330,1600),(1403,1598),(1400,1606),(1397,1616),(1396,1626),(1398,1634),(1401,1640),(1330,1642)],fill=255); cut=np.asarray(m)>0
before=a[...,3]>40; a[...,3]=np.where(cut,0,a[...,3])
edge=cv2.dilate(cut.astype(np.uint8),np.ones((5,5),np.uint8))>0; edge&=(a[...,3]>40)&before
a[...,:3]=np.where(edge[...,None],(a[...,:3]*0.45+np.array([60,25,22])*0.55).astype(np.uint8),a[...,:3])
print("c2 strokes", small(a,(1340,1590,1410,1650),120)); Image.fromarray(a).save(O+"c2.png")
# home_pose01: 가는 조각
a=ld(B+"yujin_home_pose01.png"); print("h1 thin", thin_cut(a,(508,1558,552,1598),5), thin_cut(a,(1478,1580,1518,1615),5)); Image.fromarray(a).save(O+"h1.png")
# winter: 얼룩 타원 전체를 주변으로
a=ld(B+"yujin_winter_pose01.png"); m=Image.new("L",(a.shape[1],a.shape[0]),0); ImageDraw.Draw(m).ellipse((1106,1498,1156,1542),fill=255)
mk=np.asarray(m).copy(); a[...,:3]=cv2.inpaint(np.ascontiguousarray(a[...,:3]),mk,7,cv2.INPAINT_TELEA); Image.fromarray(a).save(O+"w.png"); print("w ok")
