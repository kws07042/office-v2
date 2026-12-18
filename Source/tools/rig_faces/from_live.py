# 실시간 리그 자산(images/characters/<인물>/live/<포즈>/)에서 정지 파츠용 리그 프레임(2080x3120)을 합성한다.
#
# 실행: python3 -I from_live.py <Source/game> <인물> <출력 폴더>
# 출력: <출력>/<의상_포즈>_<상태>.png  (render.cjs와 같은 이름. 그다음 process.py·verify.py를 그대로 쓴다)
#
# 쉬는 자세에서는 모든 특징값이 0이라 정점 셰이더의 변위도 0이다. 그래서 층마다 텍스처(정적 그림 또는
# 상태별 얼굴·눈썹 시트)를 메쉬의 쉬는 자세 사각형에 그대로 그리면 게임 화면의 쉬는 자세와 같다.
# 헤드리스 Chromium의 WebGL 캡처가 프레임마다 다시 그리는 얼굴 시트를 반영하지 않는 경우가 있어
# (2026-12-18 확인), 표정 파츠는 이 방법으로 만든다.
import json, os, sys
import numpy as np
from PIL import Image

GAME, who, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
root = os.path.join(GAME, "images/characters", who, "live")
os.makedirs(OUT, exist_ok=True)

for key in sorted(os.listdir(root)):
    base = os.path.join(root, key)
    meta = json.load(open(os.path.join(base, "live.json")))
    vx, vy, vw, vh = meta["view"]
    assert (vw, vh) == (2080, 3120), meta["view"]
    rects = []
    for L in meta["layers"]:
        m = np.fromfile(os.path.join(base, L["mesh"]), dtype=np.float32).reshape(-1, 4)
        # 메쉬 좌표는 리그 그림 좌표다. 화면(view) 좌표로 옮긴다.
        x0, y0 = m[:, 0].min() - vx, m[:, 1].min() - vy
        x1, y1 = m[:, 0].max() - vx, m[:, 1].max() - vy
        u0, v0, u1, v1 = m[:, 2].min(), m[:, 3].min(), m[:, 2].max(), m[:, 3].max()
        rects.append((L, (x0, y0, x1, y1), (u0, v0, u1, v1)))
    cache = {}

    def texture(path):
        if path not in cache:
            cache[path] = Image.open(path).convert("RGBA")
        return cache[path]

    for state in meta["states"]:
        frame = Image.new("RGBA", (vw, vh), (0, 0, 0, 0))
        for L, (x0, y0, x1, y1), (u0, v0, u1, v1) in rects:
            if "image" in L:
                tex = texture(os.path.join(base, L["image"]))
            else:
                stem = meta["sheets"].get("%s_%s" % (L["sheet"], state))
                if stem is None:
                    continue
                tex = texture(os.path.join(base, "sheets", stem + ".png"))
            tw, th = tex.size
            src = tex.crop((round(u0 * tw), round(v0 * th), round(u1 * tw), round(v1 * th)))
            w, h = round(x1 - x0), round(y1 - y0)
            frame.alpha_composite(src.resize((w, h), Image.LANCZOS), (round(x0), round(y0)))
        frame.save(os.path.join(OUT, "%s_%s.png" % (key, state)))
    print(who, key, len(meta["states"]), "frames")
