"""초록 단색(#00FF00) 배경으로 받은 GUI 아이콘에서 배경을 빼 반투명 가장자리가 있는 PNG로 만든다.

사용: python3 -I Source/tools/gui_chroma_key.py <입력 폴더> <출력 폴더> [--size 256]
  입력: <이름>.png (RGB, 초록 배경, 정사각 아이콘 한 장씩)
  출력: <이름>.png (RGBA, size×size, 원이 가운데에 오도록 잘라 맞춤)
  icon_phone_read.png가 있으면 그 그림에 빨간 알림 점을 얹어 icon_phone_unread.png를 만든다
  (두 상태가 점 하나만 다르도록).

방법
  1) 초록 우세도 d = G − max(R, B)로 투명도를 잰다(d ≤ 20 불투명, d ≥ 235 투명, 사이는 비례).
  2) 관측색 = a·전경 + (1−a)·초록 이므로 전경색을 되돌려 계산하고, 초록 번짐은 G ≤ max(R, B)로 누른다.
  3) 불투명 영역의 테두리 상자를 정사각으로 넓혀(여백 3%) 자르고, 미리 곱한 알파로 줄인다.
읽기는 입력 폴더, 쓰기는 출력 폴더에만 한다. numpy, Pillow 필요.
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageDraw

ACCENT = (0xE4, 0x6A, 0x7B)
INK = (0x2B, 0x2F, 0x38)


def key(img):
    c = np.asarray(img.convert("RGB")).astype(np.float64)
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    d = g - np.maximum(r, b)
    a = np.clip(1.0 - (d - 20.0) / (235.0 - 20.0), 0.0, 1.0)
    safe = np.maximum(a, 1e-3)
    fr = np.clip(r / safe, 0, 255)
    fb = np.clip(b / safe, 0, 255)
    fg = np.clip((g - (1.0 - a) * 255.0) / safe, 0, 255)
    fg = np.minimum(fg, np.maximum(fr, fb))
    rgb = np.dstack([fr, fg, fb])
    rgb[a <= 0.0] = 0
    return Image.fromarray(np.dstack([rgb, a * 255.0]).round().astype(np.uint8), "RGBA")


def square_crop(img, margin=0.03):
    al = np.asarray(img)[..., 3]
    ys, xs = np.nonzero(al > 128)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    side = max(x1 - x0, y1 - y0)
    side = int(round(side * (1 + 2 * margin)))
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    box = (int(round(cx - side / 2.0)), int(round(cy - side / 2.0)))
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(img, (-box[0], -box[1]))
    return canvas


def shrink(img, size):
    # 미리 곱한 알파로 줄여야 가장자리에 검은·초록 띠가 생기지 않는다.
    return img.convert("RGBa").resize((size, size), Image.LANCZOS).convert("RGBA")


def add_dot(img):
    """읽음 아이콘 위에 알림 점(분홍 + 짙은 테)을 1시 방향 테두리에 얹는다."""
    w, h = img.size
    al = np.asarray(img)[..., 3]
    ys, xs = np.nonzero(al > 128)
    cx, cy = (xs.min() + xs.max()) / 2.0, (ys.min() + ys.max()) / 2.0
    rad = (xs.max() - xs.min()) / 2.0
    ang = np.radians(48)
    px, py = cx + rad * np.cos(ang) * 0.96, cy - rad * np.sin(ang) * 0.96
    dr = rad * 0.17
    s = 4
    big = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    line = max(1, int(round(rad * 0.035 * s)))
    d.ellipse([(px - dr) * s, (py - dr) * s, (px + dr) * s, (py + dr) * s], fill=ACCENT + (255,), outline=INK + (255,), width=line)
    dot = big.resize((w, h), Image.LANCZOS)
    out = img.copy()
    out.alpha_composite(dot)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--size", type=int, default=256)
    args = ap.parse_args()
    os.makedirs(args.dst, exist_ok=True)
    names = sorted(n for n in os.listdir(args.src) if n.endswith(".png") and ".raw" not in n)
    for n in names:
        if n == "icon_phone_unread.png" and "icon_phone_read.png" in names:
            continue  # 읽음 그림에서 만든다
        img = shrink(square_crop(key(Image.open(os.path.join(args.src, n)))), args.size)
        img.save(os.path.join(args.dst, n), optimize=True)
        print("keyed", n)
        if n == "icon_phone_read.png":
            add_dot(img).save(os.path.join(args.dst, "icon_phone_unread.png"), optimize=True)
            print("built icon_phone_unread.png from icon_phone_read.png")


if __name__ == "__main__":
    main()
