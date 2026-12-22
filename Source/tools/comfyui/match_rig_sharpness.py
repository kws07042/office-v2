"""입상의 선과 외곽선을 리깅 그림(live/*/tex_0.png) 수준으로 또렷하게 맞춘다. CPU만 쓰고 다시 그리지 않는다.

선: 언샤프 후 둘레 3x3의 최소~최대 안으로 묶어서 흰 테(헤일로)와 색 변화가 생기지 않는다.
외곽선: 투명도 경계를 0.5를 중심으로 좁힌다. 가장자리 색은 안쪽 색을 이어 쓰되, 더 어두운 픽셀(검은 테두리)은 제 색을 지켜 선이 끊기지 않는다.
세기는 장마다 목표 수치에 닿을 때까지만 올린다.
사용: python match_rig_sharpness.py <입력 1040x1560 폴더> <출력 폴더>
"""
import sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image

LINE, EDGE = .92, 1.12            # 리깅 20장의 평균 (선 0.92, 외곽 1.10)
SIZES = {"rig_1040x1560": (1040, 1560), "game_1024x1536": (1024, 1536)}


def measure(im):
    im = im.astype(np.float32); a = im[..., 3]
    core = cv2.erode((a > 250).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    g = cv2.cvtColor(im[..., :3] / 255, cv2.COLOR_RGB2GRAY) * 255
    lap = np.abs(cv2.Laplacian(g, cv2.CV_32F)); gr = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
    s = core & (gr >= np.percentile(gr[core], 97))
    edge = ((a > 8) & (a < 247)).sum() / (cv2.Canny((a > 128).astype(np.uint8) * 255, 50, 100) > 0).sum()
    return lap[s].mean() / gr[s].mean() * 4, edge


def bleed(rgb, a):
    """반투명 가장자리와 바깥에 안쪽 색을 이어 붙인다."""
    c, w = rgb * (a > 200)[..., None], (a > 200).astype(np.float32)
    for s in (.7, 1.2, 2.5):
        q = cv2.GaussianBlur(w, (0, 0), s); f = cv2.GaussianBlur(c, (0, 0), s) / np.maximum(q, 1e-4)[..., None]
        n = (w == 0) & (q > .02); c[n] = f[n]; w[n] = 1
    keep = (a > 200) | (w == 0) | ((a > 16) & (rgb.mean(-1) <= c.mean(-1)))      # 더 어두운 가장자리는 검은 테두리이므로 제 색을 지킨다
    return np.where(keep[..., None], rgb, c)


def sharpen(rgb, k):
    k9 = np.ones((3, 3), np.uint8); lo, hi = cv2.erode(rgb, k9), cv2.dilate(rgb, k9)
    y = cv2.cvtColor(rgb / 255, cv2.COLOR_RGB2GRAY)[..., None] * 255
    d = y - cv2.GaussianBlur(y, (0, 0), 1.0)[..., None]
    d = np.sign(d) * np.maximum(np.abs(d) - 1.2, 0)          # 평평한 면의 잔결은 건드리지 않는다
    return np.clip(rgb + k * d, lo, hi)


def tighten(a, k):
    return np.clip((a / 255 - .5) * k + .5, 0, 1) * 255


def solve(im):
    a = im[..., 3].astype(np.float32); rgb = bleed(im[..., :3].astype(np.float32), a)
    ka, kl = 1., 0.
    pack = lambda: np.dstack([sharpen(rgb, kl) if kl else rgb, tighten(a, ka)]).round().clip(0, 255).astype(np.uint8)
    while measure(pack())[1] > EDGE and ka < 2.2: ka += .05
    while measure(pack())[0] < LINE and kl < 2.5: kl += .1
    o = pack(); o[o[..., 3] == 0] = 0
    return o, ka, kl


def resize(im, size):
    if (im.shape[1], im.shape[0]) == size: return im
    p = im.astype(np.float32) / 255; p[..., :3] *= p[..., 3:]
    q = cv2.resize(p, size, interpolation=cv2.INTER_LANCZOS4).clip(0, 1)
    q[..., :3] = np.where(q[..., 3:] > 1 / 255, q[..., :3] / np.maximum(q[..., 3:], 1 / 255), 0).clip(0, 1)
    return (q * 255 + .5).astype(np.uint8)


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    for p in sorted(src.glob("*.png")):
        im = np.array(Image.open(p).convert("RGBA")); t = p.stem.ljust(34) + "전 %.2f/%.2f" % measure(im)
        for d, size in SIZES.items():
            o, ka, kl = solve(resize(im, size)); (out / d).mkdir(parents=True, exist_ok=True)
            Image.fromarray(o).save(out / d / p.name, optimize=True); t += " | %s %.2f/%.2f (외곽 %.2f 선 %.1f)" % ((d[:4],) + measure(o) + (ka, kl))
        print(t, flush=True)


if __name__ == "__main__":
    main()
