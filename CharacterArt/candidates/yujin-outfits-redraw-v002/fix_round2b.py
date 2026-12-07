# 2차 정리(수정판): 몸 안 작은 투명 구멍(핀홀)만 메움 + cloth_fix 마스크. 로컬 파일만.
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
D=sys.argv[1]; B=D+"/base_2048/"; O=D+"/hands4/"
def poly(shape, pts):
    m=Image.new("L",(shape[1],shape[0]),0); ImageDraw.Draw(m).polygon(pts,fill=255); return np.asarray(m)>0
def skin(a): R,G,Bc=[a[...,i].astype(int) for i in range(3)]; return (R>120)&(R-G>=24)&(a[...,3]>0)
def pinholes(a, amax=60, region=None, amax_region=4000):
    tr=(a[...,3]<230).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(tr,4); fill=np.zeros(tr.shape,bool)
    H,W=tr.shape
    for i in range(1,n):
        x,y,w,h,ar=st[i]
        if x==0 or y==0 or x+w>=W or y+h>=H: continue   # 바깥 배경
        lim=amax
        if region is not None and region[y:y+h,x:x+w].any(): lim=amax_region
        if ar<=lim: fill|=lab==i
    if fill.any():
        a[...,3]=np.where(fill,255,a[...,3]); a[...,:3]=cv2.inpaint(np.ascontiguousarray(a[...,:3]),cv2.dilate(fill.astype(np.uint8)*255,np.ones((3,3),np.uint8)),4,cv2.INPAINT_TELEA)
    return int(fill.sum())
# casual_pose02: 머리 안 구멍(둘러싸인 것만) 메우고 머리만 다시 그릴 마스크
a=np.asarray(Image.open(B+"yujin_casual_pose02.png").convert("RGBA")).copy()
hair=poly(a.shape,[(846,236),(962,236),(962,382),(838,382),(838,300)])
print("c2 filled", pinholes(a, region=hair)); Image.fromarray(a).save(O+"c2_holes.png")
hand=cv2.dilate(skin(a).astype(np.uint8),np.ones((7,7),np.uint8))>0
Image.fromarray(((hair&(a[...,3]>200)&~hand)).astype(np.uint8)*255).save(O+"c2_mask.png")
# home_pose02: 핀홀 + 조거 마스크(주먹 보호는 주먹 아래끝 위쪽만)
a=np.asarray(Image.open(B+"yujin_home_pose02.png").convert("RGBA")).copy(); print("h2 filled", pinholes(a)); Image.fromarray(a).save(O+"h2_specks.png")
f=skin(a); f[1434:]=False; fist=cv2.dilate(f.astype(np.uint8),np.ones((9,9),np.uint8))>0
Image.fromarray((poly(a.shape,[(945,1440),(1160,1440),(1160,1552),(945,1552)])&~fist&(a[...,3]>200)).astype(np.uint8)*255).save(O+"h2_mask.png")
# winter: 얼룩 고친 s5에 핀홀만
a=np.asarray(Image.open(O+"w_s5.png").convert("RGBA")).copy(); print("w filled", pinholes(a)); Image.fromarray(a).save(O+"w_final.png")
# 나머지 세 세트도 핀홀만(얼굴 영역 밖은 같은 몸)
for n in ["casual_pose01","home_pose01"]:
    a=np.asarray(Image.open(B+f"yujin_{n}.png").convert("RGBA")).copy(); print(n,"filled",pinholes(a)); Image.fromarray(a).save(O+f"{n}_pin.png")
