"""겨울 외투 v3 후보 비교 시트: 히로인마다 [지금 게임 | 새 그림] 전신 + 새 그림 표정 3종 얼굴과 업무복 pose01 같은 표정 얼굴."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, G, out = sys.argv[1], sys.argv[2], sys.argv[3]
f = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 18)
hs = ['ria', 'jihyun', 'yujin', 'seoyun']; ex = ['neutral', 'smile', 'blush']
def fl(p):
    im = Image.open(p).convert('RGBA'); bg = Image.new('RGBA', im.size, (225, 225, 230, 255)); bg.alpha_composite(im); return im, bg.convert('RGB')
def face(p):
    im, b = fl(p); a = np.asarray(im)[..., 3]; ys = np.nonzero((a > 16).any(1))[0]; t = ys[0]
    xs = np.nonzero((a[t:t + 120] > 16).any(0))[0]; cx = (xs[0] + xs[-1]) // 2
    return b.crop((cx - 110, t + 40, cx + 110, t + 260)).resize((200, 200), Image.LANCZOS)
R = Image.new('RGB', (2 * 300 + 6 * 205 + 20, len(hs) * 460 + 10), (255, 255, 255)); d = ImageDraw.Draw(R)
for i, h in enumerate(hs):
    y = i * 460 + 5
    d.text((5, y), h + ': 지금 게임 | 새 그림', fill=0, font=f)
    R.paste(fl(f'{G}/{h}/{h}_winter_pose01_neutral.png')[1].resize((280, 420), Image.LANCZOS), (5, y + 28))
    R.paste(fl(f'{W}/final_1024/{h}_winter_pose01_neutral.png')[1].resize((280, 420), Image.LANCZOS), (300, y + 28))
    for k, e in enumerate(ex):
        x = 620 + k * 410
        d.text((x, y), f'업무복 {e} | 새 겨울 {e}', fill=0, font=f)
        R.paste(face(f'{G}/{h}/{h}_office_pose01_{e}.png'), (x, y + 28)); R.paste(face(f'{W}/final_1024/{h}_winter_pose01_{e}.png'), (x + 205, y + 28))
R.save(out)
