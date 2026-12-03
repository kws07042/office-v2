#!/usr/bin/env python3
"""676x1014로 줄여 넣었던 게임 입상을 후보 폴더의 승인 원본(1024x1536)으로 바꾼다(1080p 전환, 2026-12-03). 외부 접속 없음.
- 원본은 SPRITES.json의 source_sha256과 해시가 같은 파일만 쓴다(다르면 멈춤).
- 그림은 원본 그대로(크기 1024x1536, RGBA) 다시 저장하고 SPRITES.json의 sha256을 갱신한다.
- SPRITE_METRICS.json의 머리끝·발끝은 다시 재지 않고 1536/1014배로 환산한다(676 사본이 원본을 그대로 줄인 것이라 위치가 대응하고,
  손으로 맞춘 키·발 위치를 유지한다).
사용: 저장소 루트에서 python Source/tools/sprites_hd_from_source.py [--dry]
"""
import glob, hashlib, json, os, sys
from PIL import Image

C = "CharacterArt/candidates/"
G = "Source/game/"
dry = "--dry" in sys.argv
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
man_p, met_p = G + "images/characters/SPRITES.json", G + "images/characters/SPRITE_METRICS.json"
man = json.load(open(man_p, encoding="utf-8")); files = man["files"]
met = json.load(open(met_p, encoding="utf-8"))
index = {}
for f in glob.glob(C + "**/*.png", recursive=True):
    index.setdefault(os.path.basename(f), []).append(f.replace("\\", "/"))
done = 0
for g in sorted(glob.glob(G + "images/characters/*/*.png")):
    g = g.replace("\\", "/"); rel = g[len(G):]
    if Image.open(g).size != (676, 1014):
        continue
    info = files.get(rel)
    if not info:
        sys.exit("SPRITES.json에 없음: " + rel)
    cands = [p for p in [C + info.get("from", "")] + index.get(os.path.basename(info.get("from", "")), []) if os.path.exists(p)]
    src = next((p for p in dict.fromkeys(cands) if sha(p) == info.get("source_sha256")), None)
    if not src:
        sys.exit("해시가 맞는 원본 없음: " + rel)
    im = Image.open(src).convert("RGBA")
    if im.size != (1024, 1536):
        sys.exit("원본 크기가 1024x1536이 아님: %s %s" % (src, im.size))
    if rel in met:
        met[rel] = [int(round(v * 1536 / 1014.0)) for v in met[rel]]
    if not dry:
        im.save(g, optimize=True)
        info["sha256"] = sha(g)
        info["from"] = os.path.relpath(src, C).replace("\\", "/")
    done += 1
if not dry:
    man["files"] = dict(sorted(files.items()))
    json.dump(man, open(man_p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(met, open(met_p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("바꾼 입상 %d장%s" % (done, " (시험)" if dry else ""))
