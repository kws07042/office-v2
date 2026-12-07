# home_pose01 왼손 다시: 원본에서 손가락 옆 검은 윤곽+떠 있는 살색 조각만(덩어리 단위) 지움. 오른손은 3d 결과 유지.
import sys, numpy as np, cv2
from PIL import Image
D=sys.argv[1]; B=D+"/base_2048/"; O=D+"/hands5/"
src=np.asarray(Image.open(B+"yujin_home_pose01.png").convert("RGBA")).copy(); cur=np.asarray(Image.open(O+"h1.png").convert("RGBA")).copy()
cur[1500:1660,440:620]=src[1500:1660,440:620]  # 왼손 구역 원본으로
a=cur; x0,y0,x1,y1=518,1550,552,1596
sub=a[y0:y1,x0:x1]; dark=(sub[...,:3].max(-1)<150)&(sub[...,3]>0)
# 손 본체와 이어진 덩어리 판단: 어두운 픽셀을 뺀 알파로 연결 성분
al=(a[...,3]>30).astype(np.uint8); al[y0:y1,x0:x1][dark]=0
n,lab,st,_=cv2.connectedComponentsWithStats(al,8); k=0
for i in range(1,n):
    x,y,w,h,ar=st[i]
    if ar<900 and x>=x0-2 and y>=y0-2 and x+w<=x1+2 and y+h<=y1+2: a[...,3][lab==i]=0; k+=ar
# 떠 있게 된 어두운 윤곽 조각도 지움
al2=(a[...,3]>30).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(al2,8); k2=0
for i in range(1,n):
    x,y,w,h,ar=st[i]
    if ar<300 and x>=x0-2 and y>=y0-2 and x+w<=x1+2 and y+h<=y1+2: a[...,3][lab==i]=0; k2+=ar
print("blob",k,"outline bits",k2); Image.fromarray(a).save(O+"h1.png")
# 남은 검은 고리(조각 윤곽) 지우기: 손가락 오른쪽 윤곽 바깥만
a=np.asarray(Image.open(O+"h1.png").convert("RGBA")).copy(); s=a[1559:1592,524:548]; m=(s[...,3]>0)&(s[...,:3].max(-1)<170); s[...,3]=np.where(m,0,s[...,3])
al=(a[...,3]>30).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(al,8); k=0
for i in range(1,n):
    x,y,w,h,ar=st[i]
    if ar<200 and 515<=x and x+w<=552 and 1548<=y and y+h<=1600: a[...,3][lab==i]=0; k+=ar
print("ring",int(m.sum()),"bits",k); Image.fromarray(a).save(O+"h1.png")
# 5) 상자 안 살색 아닌 픽셀(흰 잔여) 제거: 위 python 인라인과 같은 규칙 x522-550,y1556-1594
