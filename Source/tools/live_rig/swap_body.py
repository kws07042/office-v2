"""기존 실시간 리그의 몸 그림을 새 입상으로 바꿔 새 의상 리그 폴더를 만든다(머리 위치와 앞머리가 같은 입상용).

얼굴 시트·앞머리·눈썹 층과 격자는 기존 리그 것을 그대로 쓴다. 새 입상에서 얼굴과 앞머리 자리를 비워 tex_0.png를 만들고,
머리카락을 쥔 손이 고개·머리카락을 따라 늘어나지 않게 basis_0.png에서 그 자리의 계수를 줄인다.

사용: python -I swap_body.py --rig <기존 리그 폴더> --sprite <1040x1560 입상> --shift 1 6 --pin 0 0 460 520 --parser <checkpoint-18000.pt> --out <새 폴더>
--shift: 새 입상을 왼쪽·위로 옮길 픽셀(기존 리그 머리에 맞춤). --pin: 고정할 손이 들어 있는 사각형(옮긴 뒤 좌표).
"""
import argparse, json, shutil, sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comfyui"))
import finish_sprites as F


def blank_face(new, part, base, bangs, box):
    x0, y0, x1, y1 = box
    T = np.zeros(new.shape[:2], np.float32)
    T[y0:y1, x0:x1] = cv2.resize(bangs[..., 3], (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    face = cv2.morphologyEx(np.isin(part, [2, 3, 7, 8]).astype(np.uint8), cv2.MORPH_CLOSE, F.disk(4))
    face[:, :x0 + 31] = 0
    m = np.maximum(cv2.erode(face, F.disk(2)).astype(np.float32), (T > .35).astype(np.float32))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, F.disk(3))
    _, lb, st, _ = cv2.connectedComponentsWithStats((m > .05).astype(np.uint8))
    m = F.gb(m * (lb == 1 + st[1:, 4].argmax()), 1.2)[..., None]              # 얼굴 한 덩어리만. 떨어진 조각은 점으로 남는다
    out = np.dstack([new[..., :3] * (1 - m) + base[..., :3] * m, np.maximum(new[..., 3:], m * base[..., 3:])])
    out[out[..., 3] < .004] = 0
    return out


def pin_hand(rig, rec, part, alpha, box):
    """basis: 한 칸(RGB)에 x 12비트 + y 12비트, 2048이 0. 배율은 그대로 두고 계수만 줄인다."""
    x0, y0, x1, y1 = box
    hand = ((part == 12) & (alpha > .25)).astype(np.uint8)
    n, lb, st, ce = cv2.connectedComponentsWithStats(hand)
    sel = np.zeros_like(hand)
    for i in range(1, n):
        if st[i, 4] > 200 and x0 <= ce[i][0] < x1 and y0 <= ce[i][1] < y1:
            sel[lb == i] = 1
    if not sel.any():
        raise RuntimeError("고정할 손을 찾지 못함")
    g = np.clip((cv2.distanceTransform(1 - sel, cv2.DIST_L2, 5) - 4) / 38, 0, 1)
    g = g * g * (3 - 2 * g)
    v = np.fromfile(rig / rec["mesh"], np.float32).reshape(-1, 4)
    px = lambda a: a.astype(np.float32).reshape(-1, 1)
    gv = cv2.remap(g.astype(np.float32), px((v[:, 0] + 660) / 2 - .5), px(v[:, 1] / 2 - .5), cv2.INTER_LINEAR,
                   borderMode=cv2.BORDER_REPLICATE).reshape(-1)
    img = np.asarray(Image.open(rig / rec["basis"]).convert("RGB")).copy()
    flat, K, V = img.reshape(-1, 3), len(rec["features"]), rec["verts"]
    idx = (np.arange(V) // rec["per_row"])[:, None] * rec["tex_size"][0] + (np.arange(V) % rec["per_row"])[:, None] * K + np.arange(K)
    c = flat[idx].astype(int)
    xy = np.stack([c[..., 0] * 16 + c[..., 1] // 16, (c[..., 1] % 16) * 256 + c[..., 2]], -1) - 2048
    move = np.array([f in (0, 1, 2) or f >= 6 for f in rec["features"]])      # 고개·끄덕임·머리카락. 상체·호흡은 남긴다
    xy = np.where(move[None, :, None], np.rint(xy * gv[:, None, None]), xy).astype(int) + 2048
    x, y = xy[..., 0], xy[..., 1]
    flat[idx] = np.stack([x >> 4, ((x & 15) << 4) | (y >> 8), y & 255], -1).astype(np.uint8)
    return img, int((gv < 1).sum())


def main():
    ap = argparse.ArgumentParser()
    for k in ("rig", "sprite", "parser", "out"):
        ap.add_argument("--" + k, type=Path, required=True)
    ap.add_argument("--shift", type=int, nargs=2, default=(0, 0))
    ap.add_argument("--pin", type=int, nargs=4)
    a = ap.parse_args()
    if a.out.exists():
        raise SystemExit("이미 있는 폴더: %s" % a.out)
    meta = json.loads((a.rig / "live.json").read_text(encoding="utf-8"))
    body, bangs = [r for r in meta["layers"] if r.get("image")][:2]
    v = np.fromfile(a.rig / bangs["mesh"], np.float32).reshape(-1, 4)
    box = [round(float(k)) for k in ((v[:, 0].min() + 660) / 2, v[:, 1].min() / 2, (v[:, 0].max() + 660) / 2, v[:, 1].max() / 2)]
    src, (dx, dy) = F.load(a.sprite), a.shift
    new = np.zeros_like(src)
    new[:src.shape[0] - dy, :src.shape[1] - dx] = src[dy:, dx:]
    part = F.make_parser(a.parser)(new)
    tex = blank_face(new, part, F.load(a.rig / body["image"]), F.load(a.rig / bangs["image"]), box)
    basis = pin_hand(a.rig, body, part, tex[..., 3], a.pin) if a.pin else None
    shutil.copytree(a.rig, a.out)
    Image.fromarray((tex * 255 + .5).astype(np.uint8)).save(a.out / body["image"], optimize=True)
    if basis:
        Image.fromarray(basis[0]).save(a.out / body["basis"], optimize=True)
        print("손 둘레 꼭짓점 %d개 고정" % basis[1])
    print("완료", a.out)


if __name__ == "__main__":
    main()
