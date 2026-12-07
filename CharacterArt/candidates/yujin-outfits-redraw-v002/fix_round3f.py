# casual_pose01: 소매-손 사이 투명 틈을 윤곽색으로, 머그 바닥 왼쪽 들쭉날쭉한 부분 정리 후 바닥 윤곽. base_2048 직접 수정(이전판 _round2/).
import sys, numpy as np
from PIL import Image
D=sys.argv[1]; p=D+"/base_2048/yujin_casual_pose01.png"; a=np.asarray(Image.open(p).convert("RGBA")).copy(); A=a[...,3]; n=0
for x in range(630,762):
    col=A[1490:1545,x]; op=np.nonzero(col>=200)[0]
    if len(op)<2: continue
    # 위(소매) 마지막 불투명 → 아래(손) 첫 불투명 사이 틈
    for i in range(len(op)-1):
        g=op[i+1]-op[i]-1
        if 1<=g<=12:
            y0=1490+op[i]+1; y1=1490+op[i+1]; a[y0:y1,x,:3]=(28,22,20); a[y0:y1,x,3]=255; n+=y1-y0
print("wrist gap px",n)
a[1081:1097,1456:1499,3]=0
for x in range(1456,1499):
    ys=np.nonzero(a[1060:1081,x,3]>200)[0]
    if len(ys): y=1060+ys.max(); a[y-1:y+1,x,:3]=(40,34,34); a[y-1:y+1,x,3]=255
Image.fromarray(a).save(p); print("ok")
# 보완: 손목 선 안 연회색 점을 윤곽색으로, 머그 바닥 계단을 비스듬히
def round2(a):
    s=a[1506:1524,636:762]; r=s.astype(int); lt=(r[...,:3].min(-1)>110)&((r[...,:3].max(-1)-r[...,:3].min(-1))<50)&(r[...,3]>0)
    s[...,:3]=np.where(lt[...,None],np.array([28,22,20],np.uint8),s[...,:3]); s[...,3]=np.where(lt,255,s[...,3])
    for x in range(1456,1516):
        yb=int(1081+(x-1456)*0.19); a[yb:1100,x,3]=0
        ys=np.nonzero(a[1060:yb,x,3]>200)[0]
        if len(ys): y=1060+ys.max(); a[y-1:y+1,x,:3]=(40,34,34); a[y-1:y+1,x,3]=255
    return int(lt.sum())
# 끝: 손 왼쪽 바깥(x630-664,y1512-1526) 아래가 투명한 점은 지움(인라인 실행)
