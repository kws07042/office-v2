# link_game.py — 유진 v002 의상 28장을 게임(Source/game/images/characters/yujin)에 연결. office-v2-1080p 루트에서 실행. 로컬 파일만.
# 파일 복사 + SPRITES.json(출처·해시·메모·승인) + SPRITE_METRICS.json(머리끝·발끝: 알파>16 줄 범위, 기존 값과 같은 기준).
import json, hashlib, shutil, glob, os
import numpy as np
from PIL import Image

C = "CharacterArt/candidates/yujin-outfits-redraw-v002/final_1024/"
G = "Source/game/images/characters/"
NOTE = ("유진 의상 v002: 생활복 올리브 케이블 가디건+갈색 바지(pose01 흰 머그, pose02 안경), 집옷 라벤더 후드+차콜 조거, "
        "겨울옷 업무복 위 차콜 롱코트; 옷·포즈·얼굴 유지한 채 전신 다시 그림(손 정리), 2026-12-07")
APPROVAL = "2026-12-07 (유진 생활복·집옷·겨울옷 v002 전신 다시 그린 판 28장 게임 연결 승인)"
SRC_TAG = "yujin-outfits-redraw-v002 (유진 생활복·집옷·겨울옷 새 디자인, 전신 다시 그림·손 정리)"

man = json.load(open(G + "SPRITES.json", encoding="utf-8"))
met = json.load(open(G + "SPRITE_METRICS.json", encoding="utf-8"))
files = sorted(glob.glob(C + "yujin_*.png"))
assert len(files) == 28, len(files)
for f in files:
    n = os.path.basename(f)
    key = "images/characters/yujin/" + n
    assert key in man["files"] and key in met, key  # 기존에 있는 이름만 바꾼다
    im = Image.open(f)
    assert im.size == (1024, 1536) and im.mode == "RGBA", (n, im.size, im.mode)
    a = np.asarray(im)[..., 3]
    ys = np.where((a > 16).any(1))[0]
    shutil.copyfile(f, G + "yujin/" + n)
    h = hashlib.sha256(open(f, "rb").read()).hexdigest()
    row = man["files"][key]
    row.update({"from": "yujin-outfits-redraw-v002/final_1024/" + n, "sha256": h, "source_sha256": h,
                "note": row.get("note", "") if NOTE in row.get("note", "") else row.get("note", "") + "; " + NOTE, "locked": True})
    met[key] = [int(ys[0]), int(ys[-1])]
    print(n, met[key])
if SRC_TAG not in man["source"]:
    man["source"] += " + " + SRC_TAG
if APPROVAL not in man["approved_by_user"]:
    man["approved_by_user"] = man["approved_by_user"].rstrip('"') + ", " + APPROVAL
json.dump(man, open(G + "SPRITES.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=2)
# 원래 파일처럼 끝 줄바꿈 없음
json.dump(met, open(G + "SPRITE_METRICS.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False)
print("linked", len(files))
