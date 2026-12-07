"""겨울옷 안내: 2차 s7(소매 없는 코트처럼 나옴)의 팔 부분(크림 가디건 소매)을 코트 차콜색으로 칠한다.
손은 아래쪽(y>1280)에만 있어 그 아래에서만 피부를 보호한다. 다시 그리기 안내 그림용. 로컬 처리만."""
import numpy as np, cv2
from PIL import Image
D='CharacterArt/candidates/yujin-outfits-redraw-v002/'
a=np.array(Image.open(D+'regen_2048/yujin_winter_pose01_b_s7.png').convert('RGBA'))
hsv=cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2HSV)
r,g,b=[a[...,i].astype(int) for i in range(3)]
skin=(r>190)&(r-b>35)&(r-g>18); skin[:1280]=False
box=np.zeros(a.shape[:2],bool); box[770:1420,700:925]=True; box[770:1420,1150:1360]=True; box[560:770,700:860]=True; box[560:770,1210:1360]=True   # 어깨(머플러 바깥)
m=box&(a[...,3]>128)&~skin&(hsv[...,2]>70)
coat=np.array([80,78,80],float)
L=a[...,:3].astype(float).mean(2)
shade=np.clip(0.7+0.5*(L-L[m].mean())/(L[m].std()+1e-6)*0.35,0.55,1.3)[...,None]
out=a.copy(); out[...,:3][m]=np.clip(coat*shade[m],0,255).astype(np.uint8)
Image.fromarray(out).save(D+'guide_2048/yujin_winter_sleeves.png')
bg=Image.new('RGBA',(2048,3072),(225,225,230,255)); bg.alpha_composite(Image.fromarray(out))
bg.convert('RGB').resize((512,768)).save('C:/Users/rhgks/AppData/Local/Temp/claude/ea17732799471dc1/4b930c19-ec19-41c4-b0c9-ad57769801a1/scratchpad/wg.png'); print(m.sum())
