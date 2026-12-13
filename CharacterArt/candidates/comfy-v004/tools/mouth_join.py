# mouth_join.py — 유진 neutral 9포즈 입선의 끊긴 가운데를 한 줄로 잇는다(2026-12-13 사용자 "이어 그리자").
# 원래 입선: 왼쪽 짧은 빨간 선 · 가운데 빈칸 · 오른쪽 옅은 곡선. 입선 픽셀로 곡선을 맞춰 같은 굵기·같은 장밋빛으로 한 번 더 긋고,
# 원래보다 밝아지는 픽셀은 없게(어두운 쪽 선택) 합친다. 알파·입 밖 픽셀은 바꾸지 않는다.
# 사용: python -I mouth_join.py <in_dir> <out_dir> [--sheet out.png]   (fix_pose.py로 neutral을 다시 만들면 이 단계도 다시 돌린다)
import sys, os
import numpy as np
from PIL import Image

# 포즈별 입 검색 상자 왼쪽 위(x0, y0). 상자는 가로 70, 세로 22, 입선은 상자 안 8~16행에 있다.
BOX = {
    "casual_pose01": (487, 206), "home_pose01": (496, 211), "office_pose01": (491, 211),
    "casual_pose02": (497, 210), "home_pose02": (496, 215),   # smile 얼굴에 neutral 입을 얹은 두 포즈
    "office_pose02": (494, 207), "office_pose03": (495, 210), "special_pose01": (496, 210),
    "winter_pose01": (494, 203),
}
COLOR = np.array([206, 92, 92], np.float32)   # 오른쪽 곡선의 진한 부분과 왼쪽 빨간 선 사이 색
SS = 8                                          # 안티에일리어싱 초표본 배율


def mouth_points(rgb, x0, y0):
    b = rgb[y0:y0 + 22, x0:x0 + 70].astype(np.float32)
    skin = np.median(b.reshape(-1, 3), 0)
    d = skin.mean() - b.mean(2)
    band = np.zeros_like(d, bool); band[6:18, 6:64] = True
    m = (d > 12) & band
    xs, ys, ws = [], [], []
    for c in range(70):
        col = np.nonzero(m[:, c])[0]
        if len(col):
            w = d[col, c]; xs.append(x0 + c); ys.append(y0 + (col * w).sum() / w.sum()); ws.append(w.sum())
    return np.array(xs, float), np.array(ys, float), np.array(ws, float)


def join(rgba, x0, y0):
    a = rgba.copy(); rgb = a[..., :3].astype(np.float32)
    xs, ys, ws = mouth_points(a[..., :3], x0, y0)
    co = np.polyfit(xs, ys, 3, w=np.sqrt(ws))
    xa, xb = xs.min(), xs.max()
    # 초표본 격자에 굵기가 끝으로 갈수록 가늘어지는 선을 그린다
    H, W = 22, 70
    yy, xx = np.mgrid[0:H * SS, 0:W * SS].astype(np.float32)
    px = x0 + (xx + 0.5) / SS; py = y0 + (yy + 0.5) / SS
    cy = np.polyval(co, px); slope = np.polyval(np.polyder(co), px)
    dist = np.abs(py - cy) / np.sqrt(1 + slope ** 2)
    t = np.clip((px - xa) / (xb - xa), 0, 1)
    half = 0.45 + 0.30 * np.sin(np.pi * t)          # 반폭: 끝 0.45px → 가운데 0.75px
    inside = (px >= xa) & (px <= xb + 0.5)
    cov = np.clip(half - dist + 0.5, 0, 1) * inside
    alpha = cov.reshape(H, SS, W, SS).mean((1, 3)) * 0.9
    reg = rgb[y0:y0 + H, x0:x0 + W]
    drawn = reg * (1 - alpha[..., None]) + COLOR * alpha[..., None]
    out = np.where(drawn.sum(2, keepdims=True) < reg.sum(2, keepdims=True), drawn, reg)
    a[y0:y0 + H, x0:x0 + W, :3] = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return a, (xa, xb, co)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    sheet = sys.argv[sys.argv.index("--sheet") + 1] if "--sheet" in sys.argv else None
    rows = []
    for p, (x0, y0) in BOX.items():
        f = f"yujin_{p}_neutral.png"
        im = np.asarray(Image.open(os.path.join(src, f)).convert("RGBA"))
        new, info = join(im, x0, y0)
        Image.fromarray(new).save(os.path.join(dst, f), optimize=True)
        ch = (np.abs(new.astype(int) - im.astype(int)).sum(2) > 0)
        print(f, "x", round(info[0]), "-", round(info[1]), "바뀐 픽셀", int(ch.sum()), "알파 변화", int((new[..., 3] != im[..., 3]).sum()))
        if sheet:
            pair = []
            for arr in (im, new):
                c = Image.fromarray(arr).crop((x0 - 10, y0 - 4, x0 + 80, y0 + 26))
                g = Image.new("RGBA", c.size, (255, 255, 255, 255)); g.alpha_composite(c)
                pair.append(g.convert("RGB").resize((c.width * 5, c.height * 5), Image.NEAREST))
            rows.append(pair)
    if sheet:
        w, h = rows[0][0].size
        s = Image.new("RGB", (w * 2 + 10, (h + 6) * len(rows)), (60, 60, 60))
        for i, (o, n) in enumerate(rows):
            s.paste(o, (0, i * (h + 6))); s.paste(n, (w + 10, i * (h + 6)))
        s.save(sheet)


if __name__ == "__main__":
    main()
