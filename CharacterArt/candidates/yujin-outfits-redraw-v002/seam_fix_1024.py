# 손 이식 이음새 정리(최종 1024, 몸은 표정마다 같음). 상자 안 연회색 줄/검은 덩어리만 주변 색으로 메움. 로컬 파일만.
import sys, glob, os, numpy as np, cv2
from PIL import Image
D=sys.argv[1]
# 5차: 전신을 한 장으로 다시 그려 손 이식 이음새가 없으므로 건너뜀(4차 값은 아래에 기록으로 남김)
print('seam_fix: 5차 전신 재생성본이라 건너뜀'); sys.exit(0)
fix={"casual_pose01":[((318,756,378,770),"light")],"casual_pose02":[((684,744,722,758),"light")]}  # 겨울옷은 손을 한 번에 다시 그려 정리 불필요
for s,ops in fix.items():
    for p in sorted(glob.glob(f"{D}/final_1024/yujin_{s}_*.png")):
        a=np.asarray(Image.open(p).convert("RGBA")).copy(); m=np.zeros(a.shape[:2],np.uint8)
        for (x0,y0,x1,y1),kind in ops:
            r=a[y0:y1,x0:x1,:3].astype(int); mx=r.max(-1); mn=r.min(-1)
            sel=((mx>150)&(mx-mn<45)) if kind=="light" else (mx<40)
            sel&=a[y0:y1,x0:x1,3]>0; m[y0:y1,x0:x1]|=sel.astype(np.uint8)*255
        m=cv2.dilate(m,np.ones((2,2),np.uint8))
        a[...,:3]=cv2.inpaint(np.ascontiguousarray(a[...,:3]),m,4,cv2.INPAINT_TELEA)
        Image.fromarray(a).save(p); print(os.path.basename(p), int(m.sum()//255))
# 소매와 손 사이 반투명 틈: 위아래 6px 안에 불투명 픽셀이 있으면 불투명 윤곽색으로
for s,(x0,y0,x1,y1) in {"casual_pose01":(318,752,380,766),"casual_pose02":(680,742,726,760)}.items():
    for p in sorted(glob.glob(f"{D}/final_1024/yujin_{s}_*.png")):
        a=np.asarray(Image.open(p).convert("RGBA")).copy(); A=a[...,3].astype(int); n=0
        for y in range(y0,y1):
            for x in range(x0,x1):
                if A[y,x]<235 and A[y-6:y,x].max()>=240 and A[y+1:y+7,x].max()>=240:
                    a[y,x,:3]=(28,22,20); a[y,x,3]=255; n+=1
        Image.fromarray(a).save(p); print("gap", os.path.basename(p), n)
