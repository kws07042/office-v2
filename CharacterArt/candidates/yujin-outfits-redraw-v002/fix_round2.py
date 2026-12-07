# 2차 정리 준비: 안경 손 위 머리 알파 구멍 메우기, 모은 손 둘레 흰 점 지우기, cloth_fix용 마스크 3장. 로컬 파일만.
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
D=sys.argv[1]; B=D+"/base_2048/"; O=D+"/hands4/"
def load(n): return np.asarray(Image.open(B+f"yujin_{n}.png").convert("RGBA")).copy()
def poly(shape, pts):
    m=Image.new("L",(shape[1],shape[0]),0); ImageDraw.Draw(m).polygon(pts,fill=255); return np.asarray(m)>0
def skin(a): R,G,Bc=[a[...,i].astype(int) for i in range(3)]; return (R>120)&(R-G>=24)&(a[...,3]>0)
def specks(a, box, thr=45, amax=14):
    x0,y0,x1,y1=box; sub=a[y0:y1,x0:x1,:3].astype(np.uint8); g=cv2.cvtColor(sub,cv2.COLOR_RGB2GRAY).astype(int)
    med=cv2.medianBlur(g.astype(np.uint8),7).astype(int); br=((g-med)>thr).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(br,8); m=np.zeros_like(br)
    for i in range(1,n):
        if st[i,4]<=amax: m[lab==i]=255
    m=cv2.dilate(m,np.ones((3,3),np.uint8)); full=np.zeros(a.shape[:2],np.uint8); full[y0:y1,x0:x1]=m
    a[...,:3]=cv2.inpaint(np.ascontiguousarray(a[...,:3]),full,3,cv2.INPAINT_TELEA); return int((m>0).sum())
# casual_pose02 머리
a=load("casual_pose02"); hair=poly(a.shape,[(846,236),(962,236),(962,382),(838,382),(838,300)])
hole=hair&(a[...,3]<250); hm=hole.astype(np.uint8)*255
a[...,3]=np.where(hair,255,a[...,3]); a[...,:3]=cv2.inpaint(np.ascontiguousarray(a[...,:3]),cv2.dilate(hm,np.ones((3,3),np.uint8)),4,cv2.INPAINT_TELEA)
Image.fromarray(a).save(O+"c2_holes.png")
hand=cv2.dilate(skin(a).astype(np.uint8),np.ones((7,7),np.uint8))>0
fx=poly(a.shape,[(840,246),(936,246),(936,350),(840,350)])&~hand
Image.fromarray(fx.astype(np.uint8)*255).save(O+"c2_mask.png"); print("c2 holes",int(hole.sum()),"mask",int(fx.sum()))
# home_pose02 조거
a=load("home_pose02"); n=specks(a,(820,1280,1250,1560)); Image.fromarray(a).save(O+"h2_specks.png")
fist=cv2.dilate(skin(a).astype(np.uint8),np.ones((9,9),np.uint8))>0
fx=poly(a.shape,[(945,1446),(1160,1446),(1160,1552),(945,1552)])&~fist&(a[...,3]>200)
Image.fromarray(fx.astype(np.uint8)*255).save(O+"h2_mask.png"); print("h2 specks",n,"mask",int(fx.sum()))
# winter 얼룩
a=load("winter_pose01"); n=specks(a,(820,1300,1260,1560)); Image.fromarray(a).save(O+"w_specks.png")
m=Image.new("L",(a.shape[1],a.shape[0]),0); ImageDraw.Draw(m).ellipse((1152,1444,1226,1514),fill=255); fx=(np.asarray(m)>0)&~(cv2.dilate(skin(a).astype(np.uint8),np.ones((7,7),np.uint8))>0)
Image.fromarray(fx.astype(np.uint8)*255).save(O+"w_mask.png"); print("w specks",n,"mask",int(fx.sum()))
