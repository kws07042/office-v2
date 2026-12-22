"""옷의 잘게 쪼개진 음영을 리깅 입상처럼 크고 매끈한 2~3단 음영으로 정리한다. (CPU만 사용)

긴 선(윤곽·재봉선·흰 테두리)과 단추·손·끈은 원래 픽셀을 그대로 두고, 그 사이 천만 다시 칠한다.
설정(config)은 repaint_parts.py 의 cloth 항목과 같다: ids, y, skip(다각형), keep(원), light(밝기 범위), tones, size.
"""
import argparse, json, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import finish_sprites as F, graft_rig_face as G

gauss = lambda a, s: cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), s)


def long_parts(m, extent):
    """이어진 길이가 extent 픽셀보다 긴 선만 남긴다 (짧은 조각·광택은 버린다)."""
    n, lb, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    ok = np.hypot(st[:, 2], st[:, 3]) >= extent
    ok[0] = False
    return ok[lb]


def cloth_mask(x, part, c, l):
    off = np.zeros(part.shape, np.uint8)
    for q in c.get("skip", ()):
        cv2.fillPoly(off, [np.int32(q)], 1)
    for q in c.get("keep", ()):
        cv2.circle(off, tuple(q[:2]), q[2], 1, -1)
    base = np.isin(part, c["ids"]) & (x[..., 3] > .98) & (off == 0)
    base[:c["y"][0]] = base[c["y"][1]:] = False
    if "light" in c:
        m = cv2.medianBlur(l, 5)
        base &= (m >= c["light"][0]) & (m <= c["light"][1])
        base = cv2.morphologyEx(base.astype(np.uint8), cv2.MORPH_OPEN, F.disk(4)) > 0
    # 바깥 윤곽선은 건드리지 않고, 손·단추 자리로 갈수록 서서히 원래 그림이 되게 한다
    inside = cv2.erode((x[..., 3] > .98).astype(np.uint8), F.disk(4)) > 0
    fade = np.clip(cv2.distanceTransform(1 - off, cv2.DIST_L2, 5) / 9, 0, 1)
    return base & inside, fade


def merge_small(lev, m, area):
    """넓이가 area 보다 작은 음영 조각을 둘레에서 가장 많이 맞닿은 단에 합친다."""
    lev = np.where(m, lev, -1).astype(np.int32)
    for size in (area // 8, area // 3, area):
        for j in np.unique(lev[m]):
            n, lb, st, _ = cv2.connectedComponentsWithStats((lev == j).astype(np.uint8), connectivity=4)
            for i in range(1, n):
                if st[i, 4] >= size:
                    continue
                X, Y, W, H = st[i, :4]
                q = np.s_[max(0, Y - 2):Y + H + 2, max(0, X - 2):X + W + 2]
                me = lb[q] == i
                ring = (cv2.dilate(me.astype(np.uint8), F.disk(1)) > 0) & ~me & m[q]
                if ring.sum() > 6:
                    lev[q][me] = np.bincount(lev[q][ring]).argmax()
    return lev


def simplify(x, part, c):
    L = F.lab(x[..., :3]).astype(np.float32)
    l, s, tones = L[..., 0], c.get("size", 2.6), c.get("tones", 3)
    cloth, fade = cloth_mask(x, part, c, l)
    dark = cv2.morphologyEx(l, cv2.MORPH_CLOSE, F.disk(4)) - l
    pale = l - cv2.morphologyEx(l, cv2.MORPH_OPEN, F.disk(4))
    d0 = c.get("line", 9)
    ink = long_parts(dark > d0, c.get("long", 30))
    trim = long_parts(pale > c.get("trim", 14), c.get("trim_long", 70))
    for k in ("wipe", "wipe_pale"):             # 지울 광택·잔선 자리 (wipe_pale 은 밝은 선만)
        for q in c.get(k, ()):
            w = np.zeros(l.shape, np.uint8); cv2.fillPoly(w, [np.int32(q)], 1)
            trim &= w == 0
            if k == "wipe":
                ink &= w == 0
    lines = ink | trim
    keep = cv2.dilate(lines.astype(np.uint8), F.disk(1)) > 0
    paint = cloth & ~keep
    paint = cv2.morphologyEx(paint.astype(np.uint8), cv2.MORPH_OPEN, F.disk(1)) > 0
    # 선으로 나뉜 천 조각마다 따로 칠해 색이 선을 넘지 않게 한다
    n, lb, st, _ = cv2.connectedComponentsWithStats(paint.astype(np.uint8), connectivity=4)
    out = L.copy()
    for i in range(1, n):
        if st[i, 4] < c.get("min", 260):
            continue
        X, Y, W, H = st[i, :4]
        p = 12
        q = np.s_[max(0, Y - p):Y + H + p, max(0, X - p):X + W + p]
        m, Lq = lb[q] == i, L[q]
        v = Lq[..., 0][m]
        lo, hi = np.percentile(v, (4, 96))
        if hi - lo < 3:
            continue
        k = min(tones, 2 if hi - lo < 9 else tones)
        z = np.float32(v[:: max(1, len(v) // 20000)])[:, None]
        _, _, mu = cv2.kmeans(z, k, None, (3, 40, .1), 4, cv2.KMEANS_PP_CENTERS)
        mu = np.sort(mu.ravel())
        cut = (mu[1:] + mu[:-1]) / 2
        base = (gauss(Lq[..., 0] * m, 1.6) / (gauss(m, 1.6) + 1e-4)).astype(np.float32)
        lev = merge_small(np.digitize(base, cut), m, c.get("area", 700))
        g = gauss(m, s) + 1e-4
        P = np.stack([gauss((lev == j) & m, s) / g for j in range(k)], -1)     # 넓게 본 다수결
        P = np.maximum(P, 1e-3) ** 6
        P = P / P.sum(-1, keepdims=True)
        P = np.stack([gauss(P[..., j] * m, .8) / (gauss(m, .8) + 1e-4) for j in range(k)], -1)
        col = np.zeros_like(Lq)
        gm = np.median(Lq[m], 0)
        for j in range(k):
            on = (lev == j) & m
            w = gauss(on, 26)[..., None]
            mean = np.median(Lq[on], 0) if on.sum() > 20 else gm
            loc = (np.stack([gauss(Lq[..., a] * on, 26) for a in range(3)], -1) + mean * .02) / (w + .02)
            col += P[..., j:j + 1] * loc
        out[q] = np.where(m[..., None], col, out[q])
    done = np.any(out != L, -1)
    w = (np.minimum(gauss(done, .9), done) * fade)[..., None]
    y = cv2.cvtColor(out, cv2.COLOR_LAB2RGB).clip(0, 1)
    r = x.copy()
    r[..., :3] = x[..., :3] * (1 - w) + y * w
    return r


def main():
    ap = argparse.ArgumentParser()
    for k in ("src", "parse-src", "cache", "config", "out"):
        ap.add_argument("--" + k, type=Path, required=True)
    ap.add_argument("--only", nargs="*", default=[""])
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    parse, cfg = G.cached_parser(None, a.cache), json.loads(a.config.read_text(encoding="utf-8"))
    cv2.setRNGSeed(1)
    for p in sorted(a.src.glob("*.png")):
        todo = [v for k, v in sorted(cfg.get(p.name, {}).items()) if k.startswith("cloth")]
        if not todo or not p.name.startswith(tuple(a.only)):
            continue
        x, part = F.load(p), parse(F.load(a.parse_src / p.name))
        for c in todo:
            x = simplify(x, part, c)
        Image.fromarray((x * 255 + .5).astype(np.uint8)).save(a.out / p.name, optimize=True)
        print("완료", p.name, flush=True)


if __name__ == "__main__":
    main()
