"""GUI 에셋 팩(game/gui/custom/*.png)의 누끼 가장자리를 정리한 사본을 만든다.

원본은 건드리지 않고 game/gui/custom/clean/에 같은 이름·같은 크기로 쓴다.
(크기가 같아서 custom_gui.rpy의 자르기 좌표를 그대로 쓸 수 있다.)

원본 상태(2026-12 점검): title_logo를 뺀 모든 파일이 알파 0/255 두 값뿐이고
가장자리에 흰 배경 찌꺼기가 남아 있다. 이 도구는
  1) 어두운·색 있는 면 둘레에 붙은 흰 찌꺼기를 최대 3px 벗겨 내고, 떨어진 작은 부스러기를 지우고
  2) 4배로 키운 마스크를 흐린 뒤 다시 줄여 외곽을 매끈한 반투명으로 만들고
  3) 가장자리 픽셀 색을 안쪽 색으로 바꿔 흰 테두리가 비치지 않게 한다.
이미 반투명 가장자리가 있는 파일(title_logo)은 그대로 복사한다.

사용: python3 -I Source/tools/gui_defringe.py  (저장소 루트에서. numpy, Pillow 필요)
입력은 이 저장소의 game/gui/custom/*.png만 읽고, 쓰기는 game/gui/custom/clean/에만 한다.
"""
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "game", "gui", "custom")
DST = os.path.join(SRC, "clean")
SKIP = {"hud_bar_sample.png"}  # 쓰지 않는 예시 이미지


def shift(a, dx, dy, fill):
    out = np.full_like(a, fill)
    h, w = a.shape[:2]
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = a[ys, xs]
    return out


N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def erode(m, n=1):
    for _ in range(n):
        r = m.copy()
        for dx, dy in N4:
            r &= shift(m, dx, dy, False)
        m = r
    return m


def blur(a, sigma):
    rad = max(1, int(3 * sigma))
    x = np.arange(-rad, rad + 1)
    k = np.exp(-(x * x) / (2.0 * sigma * sigma))
    k /= k.sum()
    p = np.pad(a, ((rad, rad), (rad, rad)), mode="edge")
    p = np.apply_along_axis(lambda r: np.convolve(r, k, mode="valid"), 1, p)
    p = np.apply_along_axis(lambda c: np.convolve(c, k, mode="valid"), 0, p)
    return p


def drop_specks(mask, keep_ratio=0.01, min_px=40):
    """서로 붙지 않은 작은 조각(배경 지우다 남은 점·부스러기)을 지운다. 8방향 연결 기준."""
    h, w = mask.shape
    label = np.zeros((h, w), np.int32)
    sizes = [0]
    ys, xs = np.nonzero(mask)
    cur = 0
    for y0, x0 in zip(ys, xs):
        if label[y0, x0]:
            continue
        cur += 1
        stack = [(y0, x0)]
        label[y0, x0] = cur
        n = 0
        while stack:
            y, x = stack.pop()
            n += 1
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not label[yy, xx]:
                        label[yy, xx] = cur
                        stack.append((yy, xx))
        sizes.append(n)
    sizes = np.array(sizes)
    limit = max(min_px, keep_ratio * sizes.max())
    keep = sizes >= limit
    keep[0] = False
    return keep[label]


def lum(rgb):
    return rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114


def clean(img):
    a = np.asarray(img.convert("RGBA")).astype(np.float64)
    rgb, alpha = a[..., :3].copy(), a[..., 3]
    mask = alpha > 127
    h, w = mask.shape

    # 1) 흰 찌꺼기 벗기기: 바깥에 닿은 거의 흰 픽셀인데, 안쪽 이웃이 확실히 더 어두우면 지운다.
    #    흰 판(대화창 등)은 안쪽도 희므로 벗겨지지 않는다.
    L = lum(rgb)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    whiteish = (rgb.min(axis=2) > 200) & (sat < 30)
    for _ in range(3):
        outside = ~mask
        touching = np.zeros_like(mask)
        for dx, dy in N4:
            touching |= shift(outside, dx, dy, True)
        edge = mask & touching
        inner = erode(mask, 2)
        # 안쪽 2px 깊이의 평균 밝기
        acc = np.zeros_like(L)
        cnt = np.zeros_like(L)
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                sm = shift(inner, dx, dy, False)
                acc += np.where(sm, shift(L, dx, dy, 0.0), 0.0)
                cnt += sm
        inner_l = np.where(cnt > 0, acc / np.maximum(cnt, 1), L)
        peel = edge & whiteish & (cnt > 0) & (inner_l < L - 35)
        if not peel.any():
            break
        mask &= ~peel

    # 1-2) 떨어져 있는 작은 부스러기 지우기
    mask = drop_specks(mask)

    # 2) 외곽 다듬기: 4배 확대 → 흐림 → 0.5 문턱 → 면적 평균으로 축소 = 매끈한 반투명 가장자리.
    s = 4
    big = np.kron(mask.astype(np.float64), np.ones((s, s)))
    big = blur(big, 0.9 * s) > 0.5
    soft = big.reshape(h, s, w, s).mean(axis=(1, 3))
    # 원래 불투명하던 안쪽은 그대로 둔다(작은 글자·선이 흐려지지 않게).
    soft = np.where(erode(mask, 1), 1.0, soft)

    # 3) 가장자리 색 정리: 안쪽(2px 깎은 면)의 색을 바깥으로 번져 가장자리 픽셀에 쓴다.
    core = erode(mask, 2)
    if not core.any():
        core = mask
    fill = np.where(core[..., None], rgb, 0.0)
    known = core.copy()
    for _ in range(6):
        acc = np.zeros_like(rgb)
        cnt = np.zeros(mask.shape)
        for dx, dy in N8:
            k = shift(known, dx, dy, False)
            acc += np.where(k[..., None], shift(fill, dx, dy, 0.0), 0.0)
            cnt += k
        new = (~known) & (cnt > 0)
        fill[new] = acc[new] / cnt[new][:, None]
        known |= new
    rim = (soft > 0) & ~erode(mask, 1)
    lighter = lum(rgb) > lum(fill) + 30
    use_fill = rim & known & (lighter | ~mask)
    out_rgb = np.where(use_fill[..., None], fill, rgb)

    out = np.dstack([out_rgb, soft * 255.0])
    return Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8), "RGBA")


def main():
    os.makedirs(DST, exist_ok=True)
    for name in sorted(os.listdir(SRC)):
        if not name.endswith(".png") or name in SKIP:
            continue
        src = Image.open(os.path.join(SRC, name)).convert("RGBA")
        al = np.asarray(src)[..., 3]
        semi = ((al > 0) & (al < 255)).mean()
        if semi > 0.002:
            out = src  # 이미 반투명 가장자리가 있다(title_logo)
        else:
            out = clean(src)
        assert out.size == src.size
        out.save(os.path.join(DST, name), optimize=True)
        print("%-26s %s" % (name, "copied" if out is src else "cleaned"))


if __name__ == "__main__":
    sys.exit(main())
