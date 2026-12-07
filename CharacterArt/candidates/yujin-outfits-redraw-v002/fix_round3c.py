# 4차 마무리: 머그 아래 흰 선을 윤곽색으로, 집옷 손가락 옆 검은 조각 지우기, 겨울 얼룩을 주변 어두운 코트색으로. hands5/ 위에서.
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
D=sys.argv[1]; B=D+"/base_2048/"; O=D+"/hands5/"
def ld(p): return np.asarray(Image.open(p).convert("RGBA")).copy()
def poly(shape, pts):
    m=Image.new("L",(shape[1],shape[0]),0); ImageDraw.Draw(m).polygon(pts,fill=255); return np.asarray(m)>0
a=ld(O+"c1.png"); s=a[1062:1108,1443:1458]; w=(s[...,:3].min(-1)>160)&(s[...,3]>0); s[...,:3]=np.where(w[...,None],np.array([30,26,22],np.uint8),s[...,:3]); print("c1 white",int(w.sum())); Image.fromarray(a).save(O+"c1.png")
a=ld(O+"h1.png"); p=poly(a.shape,[(524,1555),(548,1555),(548,1592),(524,1592)])|poly(a.shape,[(1484,1592),(1497,1592),(1497,1610),(1484,1610)])
dark=a[...,:3].max(-1)<150; k=p&dark&(a[...,3]>0); a[...,3]=np.where(k,0,a[...,3]); print("h1 dark",int(k.sum())); Image.fromarray(a).save(O+"h1.png")
a=ld(B+"yujin_winter_pose01.png"); m=Image.new("L",(a.shape[1],a.shape[0]),0); ImageDraw.Draw(m).ellipse((1104,1496,1158,1544),fill=255)
mk=np.asarray(m.filter(__import__("PIL.ImageFilter",fromlist=["x"]).GaussianBlur(4))).astype(float)/255
ring=a[1490:1550,1090:1104,:3].reshape(-1,3); col=np.median(ring,0); print("w col",col)
br=a[...,:3].max(-1).astype(float); hi=np.clip((br-col.max()-6)/20,0,1); wgt=(mk*hi)[...,None]
a[...,:3]=(a[...,:3]*(1-wgt)+col*wgt).astype(np.uint8); Image.fromarray(a).save(O+"w.png")
