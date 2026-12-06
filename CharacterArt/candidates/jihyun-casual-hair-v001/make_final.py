"""지현 생활복 pose01·pose02 전 표정 최종본 만들기 → final_1024/.
pose02: 원래 왼쪽 머리 가닥을 복사해 바깥 뒤에 한 겹 덧댐(volume_layer, v2). 원본 픽셀은 그대로.
둘 다: clean_edges(테두리 찌꺼기·얼룩 정리). 네트워크 없음. 게임 폴더는 읽기만 한다.
"""
import glob, os, sys, json, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hair_fix as H
G = os.path.join(HERE, '..', '..', '..', 'Source', 'game', 'images', 'characters', 'jihyun')
OUT = os.path.join(HERE, 'final_1024'); os.makedirs(OUT, exist_ok=True)
man = {}
for f in sorted(glob.glob(os.path.join(G, 'jihyun_casual_pose0[12]_*.png'))):
    name = os.path.basename(f)
    a = np.array(Image.open(f).convert('RGBA'))
    if '_pose02_' in name:   # v2: 원래 왼쪽 머리 띠를 복사해 14px 바깥 뒤에 덧댐(AI 재생성 안 씀)
        a = H.volume_layer(a, amp=14, y0=85, y1=150)
    if '_pose02_' in name:   # 왼쪽 머리끝(가방 고리 제외)·오른쪽 머리끝·다시 그린 머리 테두리
        a, z, ach, cch = H.clean_edges(a, skip_boxes=[(300, 560, 480, 800)], boxes=[(250, 20, 470, 900), (590, 20, 780, 950)], wide_close=[(595, 20, 700, 330)])
    else:                    # 왼쪽 아래 머리끝(회색 얼룩·배경 찌꺼기)
        a, z, ach, cch = H.clean_edges(a, boxes=[(230, 470, 380, 730), (590, 20, 700, 300)], pockets=[(230, 470, 380, 730)])
    op = os.path.join(OUT, name)
    Image.fromarray(a, 'RGBA').save(op)
    man[name] = {'sha256': hashlib.sha256(open(op, 'rb').read()).hexdigest(),
                 'source_sha256': hashlib.sha256(open(f, 'rb').read()).hexdigest(),
                 'alpha_changed': ach, 'color_fixed': cch}
    print(name, ach, cch)
json.dump(man, open(os.path.join(OUT, '_manifest.json'), 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
