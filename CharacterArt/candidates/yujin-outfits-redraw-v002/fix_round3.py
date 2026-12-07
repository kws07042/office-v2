# 4차(손 확대 검수 5곳): 어두운 손 밝히기, 번진 손가락 지우기, 작은 조각·얼룩 정리. base_2048 -> hands5/. 로컬 파일만.
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
D=sys.argv[1]; B=D+"/base_2048/"; O=D+"/hands5/"
def load(n): return np.asarray(Image.open(B+f"yujin_{n}.png").convert("RGBA")).copy()
def poly(shape, pts):
    m=Image.new("L",(shape[1],shape[0]),0); ImageDraw.Draw(m).polygon(pts,fill=255); return np.asarray(m)>0
def skinmean(a, box):
    x0,y0,x1,y1=box; r=a[y0:y1,x0:x1].astype(float); m=(r[...,0]>120)&(r[...,0]-r[...,1]>=24)&(r[...,3]>200); return r[m][:,:3].mean(0)
def drop_small(a, box, amax):  # 상자 안, 큰 몸에 안 붙은 작은 조각 지우기
    x0,y0,x1,y1=box; al=(a[...,3]>40).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(al,8); k=0
    for i in range(1,n):
        x,y,w,h,ar=st[i]
        if ar<=amax and x>=x0 and y>=y0 and x+w<=x1 and y+h<=y1: a[...,3][lab==i]=0; k+=ar
    return k
# 1·3) casual_pose01: 늘어뜨린 손 밝히기 + 머그 아래 붉은 조각
a=load("casual_pose01"); ref=skinmean(load("casual_pose02"),(1340,1500,1490,1700)); cur=skinmean(a,(600,1515,770,1720))
g=np.clip(ref/cur,1,1.6); hand=poly(a.shape,[(596,1514),(650,1510),(700,1518),(752,1518),(758,1540),(764,1640),(772,1730),(596,1730)])
R,G=a[...,0].astype(int),a[...,1].astype(int); sk=hand&(a[...,3]>0)&(R>G+8)
# 피부만 곱하고 윤곽(아주 어두운 선)은 덜 밝힘
f=np.where((a[...,:3].max(-1)>70)[...,None],g,1+(g-1)*0.35)
a[...,:3]=np.where(sk[...,None],np.clip(a[...,:3]*f,0,255),a[...,:3]).astype(np.uint8)
box=a[1072:1118,1448:1482]; r=box.astype(int); red=(r[...,0]-r[...,1]>35)&(r[...,3]>0); box[...,3]=np.where(red,0,box[...,3])
print("c1 gain",np.round(g,2),"red",int(red.sum())); Image.fromarray(a).save(O+"c1.png")
# 2) casual_pose02: 번진 검지 지우기(배경 위)
a=load("casual_pose02"); p=poly(a.shape,[(1336,1604),(1397,1604),(1399,1612),(1398,1636),(1336,1636)]); a[...,3]=np.where(p,0,a[...,3])
print("c2 finger px",int(p.sum())); Image.fromarray(a).save(O+"c2.png")
# 4) home_pose01: 손가락 사이 검은 조각
a=load("home_pose01"); k1=drop_small(a,(505,1550,560,1605),400); k2=drop_small(a,(1475,1565,1525,1615),400)
print("h1 frags",k1,k2); Image.fromarray(a).save(O+"h1.png")
# 5) winter: 오른손 아래 옅은 얼룩
a=load("winter_pose01"); m=Image.new("L",(a.shape[1],a.shape[0]),0); ImageDraw.Draw(m).ellipse((1112,1504,1160,1540),fill=255); mk=np.asarray(m).copy()
sub=a[...,:3].astype(int); light=(sub.max(-1)>70); mk[~light]=0; mk=cv2.dilate(mk,np.ones((3,3),np.uint8))
a[...,:3]=cv2.inpaint(np.ascontiguousarray(a[...,:3]),mk,5,cv2.INPAINT_TELEA); print("w smear",int((mk>0).sum())); Image.fromarray(a).save(O+"w.png")
