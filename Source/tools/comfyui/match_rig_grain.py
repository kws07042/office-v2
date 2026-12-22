"""입상의 평평한 면을 리깅 그림과 같은 고운 입자로 마무리한다. CPU만 쓰고 다시 그리지 않는다.

grain: 색이 계단처럼 나뉜 띠를 풀고, 리깅 그림에서 잰 세기의 고운 입자를 넣는다. 선 자리는 입자만 아주 약하게 들어간다.
deblock: 압축된 그림에서 온 자리(마스크)의 네모난 자국을 선을 지키면서 걷어낸다.
사용: python match_rig_grain.py grain <입력 폴더> <출력 폴더> [이름 앞부분]
      python match_rig_grain.py deblock <입력 png> <마스크 png> <출력 png>
"""
import sys, zlib
from pathlib import Path
import cv2, numpy as np
from PIL import Image

TARGET = {"ria": .32, "jihyun": .43, "yujin": .44, "seoyun": .43}      # 리깅 그림의 면 입자 세기 (0~255 기준)
load = lambda p: np.array(Image.open(p).convert("RGBA"))
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)


def flat(rgb, alpha, t):
    g = cv2.cvtColor(rgb / 255, cv2.COLOR_RGB2GRAY) * 255; core = cv2.erode((alpha > 250).astype(np.uint8), np.ones((9, 9))) > 0
    e = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)); return core & (cv2.dilate(e, np.ones((9, 9))) < t)


def strength(rgb, f):
    h = (rgb - G(rgb, 1.2)).mean(-1); return h[f].std()


def grain(im, target, seed):
    rgb = im[..., :3].astype(np.float32); a = im[..., 3]; f = flat(rgb, a, 14)
    base = rgb.copy()
    for s in (1.5, 3.):                                                 # 띠 풀기: 1.5단계 안쪽 차이만 매끈하게
        w = G(f.astype(np.float32), s)[..., None]; b = G(base * f[..., None], s) / np.maximum(w, 1e-3)
        base = np.where(f[..., None], base + np.clip(b - base, -1.5, 1.5), base)
    r = np.random.default_rng(seed); n = .55 * r.standard_normal(a.shape)[..., None] + .84 * r.standard_normal(a.shape + (3,)); w = G(f.astype(np.float32), 1.5)[..., None] * .8 + .2
    lo, hi = 0., 2.
    for _ in range(9):
        k = (lo + hi) / 2; o = (base + n * w * k).round().clip(0, 255).astype(np.float32)
        lo, hi = (k, hi) if strength(o, f) < target else (lo, k)
    o = np.where((a > 0)[..., None], o, 0).astype(np.uint8); return np.dstack([o, a]), strength(rgb, f), strength(o.astype(np.float32), f)


def deblock(im, m):
    lab = cv2.cvtColor(im[..., :3].astype(np.float32) / 255, cv2.COLOR_RGB2LAB); o = lab.copy()
    for _ in range(3): o = cv2.bilateralFilter(o, 0, 3.2, 3.0)           # 약한 차이(자국)만 고르고 선은 남긴다
    e = G(cv2.dilate(np.abs(lab[..., 0] - G(lab[..., 0], 2)), np.ones((3, 3))), .8); k = np.clip((2.6 - e) / 1.4, 0, 1)[..., None]     # 1: 면, 0: 선
    y = o * (1 - k) + G(o, 1.6) * k; y[..., 0] = lab[..., 0] * (1 - k[..., 0]) + y[..., 0] * k[..., 0]; o = y                     # 선 자리의 밝기는 원래대로
    r = cv2.cvtColor(o, cv2.COLOR_LAB2RGB).clip(0, 1) * 255; w = G((m > 127).astype(np.float32), 1.)[..., None]
    out = im.copy(); out[..., :3] = (im[..., :3] * (1 - w) + r * w).round().clip(0, 255); out[out[..., 3] == 0] = 0; return out


def main():
    if sys.argv[1] == "deblock":
        Image.fromarray(deblock(load(sys.argv[2]), np.array(Image.open(sys.argv[3]).convert("L")))).save(sys.argv[4], optimize=True); return
    src, out = Path(sys.argv[2]), Path(sys.argv[3]); pre = sys.argv[4] if len(sys.argv) > 4 else ""; out.mkdir(parents=True, exist_ok=True)
    for p in sorted(src.glob(pre + "*.png")):
        o, x, y = grain(load(p), TARGET[p.stem.split("_")[0]], zlib.crc32(p.stem.encode())); Image.fromarray(o).save(out / p.name, optimize=True); print(p.stem.ljust(34), src.name[:4], "입자 %.2f -> %.2f" % (x, y), flush=True)


if __name__ == "__main__":
    main()
