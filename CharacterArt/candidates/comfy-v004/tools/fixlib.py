# fixlib.py — comfy-v004 정리용 공통 함수. 로컬 파일·로컬 GPU만 쓴다.
import os
import numpy as np, cv2, torch
from PIL import Image

MODELS = "C:/Users/rhgks/Documents/Codex/2026-11-06/files-pasted-by-the-user-ai/work/comfy-pilot/models"
_esr = None


def load(p):
    return np.asarray(Image.open(p).convert("RGBA")).copy()


def save(a, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    Image.fromarray(a.astype(np.uint8), "RGBA").save(p, optimize=True)


def esrgan():
    """Real-ESRGAN x4plus anime 6B. pickle 파일이라 weights_only=True(텐서만 허용)로 읽는다."""
    global _esr
    if _esr is None:
        from spandrel import ModelLoader
        sd = torch.load(f"{MODELS}/upscale_models/RealESRGAN_x4plus_anime_6B.pth", map_location="cpu", weights_only=True)
        if "params_ema" in sd: sd = sd["params_ema"]
        elif "params" in sd: sd = sd["params"]
        _esr = ModelLoader().load_from_state_dict(sd).cuda().eval()
    return _esr


def sharpen_rgb(rgb, pad=16):
    """같은 설정(4배 확대 → INTER_AREA 1/4 축소)으로 선명하게. rgb: HxWx3 uint8 → 같은 크기."""
    h, w = rgb.shape[:2]
    x = cv2.copyMakeBorder(rgb, pad, pad, pad, pad, cv2.BORDER_REFLECT)
    with torch.no_grad():
        t = torch.from_numpy(x).float().div(255).permute(2, 0, 1)[None].cuda()
        y = esrgan()(t)[0].clamp(0, 1).permute(1, 2, 0).cpu().numpy()
    y = (y * 255 + 0.5).astype(np.uint8)
    y = cv2.resize(y, (x.shape[1], x.shape[0]), interpolation=cv2.INTER_AREA)
    return y[pad:pad + h, pad:pad + w]


def sharpen_rgba_region(a, box, pad=24):
    """RGBA의 box 영역 색만 선명화(알파는 그대로). 반투명 경계는 원래 색을 유지."""
    x0, y0, x1, y1 = box
    x0, y0 = max(x0 - pad, 0), max(y0 - pad, 0); x1, y1 = min(x1 + pad, a.shape[1]), min(y1 + pad, a.shape[0])
    crop = a[y0:y1, x0:x1]
    al = crop[..., 3:4] / 255.0
    bg = fill_color_outward(crop)  # 투명부를 안쪽 색으로 채워 경계 오염 방지
    s = sharpen_rgb(bg)
    out = a.copy()
    m = (crop[..., 3] >= 250)[..., None]
    out[y0:y1, x0:x1, :3] = np.where(m, s, crop[..., :3])
    return out


def fill_color_outward(rgba, it=12):
    """투명·반투명 픽셀 색을 주변 불투명 색으로 채운 RGB(확대 모델 입력용)."""
    rgb = rgba[..., :3].astype(np.float32); w = (rgba[..., 3] >= 250).astype(np.float32)
    acc = rgb * w[..., None]; ww = w.copy()
    res = rgb.copy(); known = w > 0
    for i in range(it):
        k = 2 ** min(i, 6) + 1
        a2 = cv2.blur(acc, (k, k)); w2 = cv2.blur(ww, (k, k))
        fill = (~known) & (w2 > 1e-4)
        res[fill] = a2[fill] / w2[fill][..., None]
        known = known | fill
        acc = res * known[..., None]; ww = known.astype(np.float32)
    return res.clip(0, 255).astype(np.uint8)


def smooth_alpha(a, scale=4, sigma=2.0, lo=0.2, hi=0.8, band=3, close=7):
    """외곽 계단을 둥글게: 알파를 scale배 확대→가우시안→좁은 문턱 램프→면적 평균 축소. 외곽 band px 안만 바꾼다."""
    A = a[..., 3].astype(np.float32) / 255.0
    H, W = A.shape
    up = cv2.resize(A, (W * scale, H * scale), interpolation=cv2.INTER_CUBIC)
    if close:  # 점선처럼 끊긴 가는 머리카락 잇기(원본 기준 약 1.5px 틈까지)
        up = cv2.morphologyEx(up, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close, close)))
    up = cv2.GaussianBlur(up, (0, 0), sigma)
    up = np.clip((up - lo) / (hi - lo), 0, 1)
    up = up * up * (3 - 2 * up)
    dn = cv2.resize(up, (W, H), interpolation=cv2.INTER_AREA)
    body = (A > 0.06).astype(np.uint8)
    K = np.ones((3, 3), np.uint8)
    edge = (cv2.dilate(body, K, iterations=band) > 0) & ~(cv2.erode(body, K, iterations=band) > 0)
    newA = np.where(edge, dn, A)
    # 정리로 본체에서 떨어져 나간 조각(원본에선 옅은 알파로 이어져 있던 머리끝 등) → 그 주변은 원본 알파를 되살려 다시 잇는다
    nb = (newA > 16 / 255).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(nb, 8)
    if n > 2:
        big = 1 + int(np.argmax(st[1:, 4]))
        frag = ((lab > 0) & (lab != big)).astype(np.uint8)
        zone = cv2.dilate(frag, np.ones((3, 3), np.uint8), iterations=4) > 0
        newA = np.where(zone, np.maximum(newA, A), newA)
    out = a.copy()
    out[..., 3] = (newA * 255 + 0.5).clip(0, 255).astype(np.uint8)
    # 새로 생기거나 반투명이 된 외곽 픽셀 색은 안쪽 불투명 색으로(검은 점·배경색 번짐 제거)
    ext = fill_color_outward(a)
    # 틈·구멍이 메워져 새로 불투명해진 자리(원본 알파<128)도 안쪽 색으로(메운 자리에 검은 점이 남지 않게)
    semi = edge & ((out[..., 3] < 250) | (a[..., 3] < 128))
    out[..., :3][semi] = ext[semi]
    return out


def feather(mask, grow=6, soft=4):
    m = mask.astype(np.uint8)
    if grow: m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=grow)
    f = cv2.GaussianBlur(m.astype(np.float32), (0, 0), soft) if soft else m.astype(np.float32)
    return np.clip(f * (1 if not soft else 1.6), 0, 1)


def lap_var(rgb, mask):
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    v = cv2.Laplacian(g, cv2.CV_32F)
    return float(v[mask].var())


HULL_UNION = False  # True: 안경 등으로 피부가 여러 조각일 때 큰 조각들을 모두 포함(유진부터 사용)


def skin_hull(N, box, grow=4):
    """neutral 얼굴 상자 안 피부색 픽셀의 볼록 껍질(얼굴 안쪽). 머리카락 바깥쪽은 제외된다."""
    x0, y0, x1, y1 = box
    r, g, b = [N[..., i].astype(int) for i in range(3)]
    if HULL_UNION:
        skin = (r > 185) & (g > 135) & (b > 115) & (r - b > 10) & (r - b < 110) & (N[..., 3] >= 250)
    else:
        skin = (r > 200) & (g > 160) & (b > 140) & (r - b > 15) & (r - b < 90) & (N[..., 3] >= 250)
    m = np.zeros(skin.shape, np.uint8); m[y0:y1, x0:x1] = skin[y0:y1, x0:x1]
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n <= 1: return m.astype(bool)
    big = 1 + int(np.argmax(st[1:, 4]))
    if HULL_UNION:
        keep = [i for i in range(1, n) if st[i, 4] >= max(40, 0.03 * st[big, 4])]
        pts = np.column_stack(np.where(np.isin(lab, keep)))[:, ::-1].astype(np.int32)
    else:
        pts = np.column_stack(np.where(lab == big))[:, ::-1].astype(np.int32)
    hull = cv2.convexHull(pts)
    out = np.zeros_like(m); cv2.fillConvexPoly(out, hull, 1)
    if grow: out = cv2.dilate(out, np.ones((3, 3), np.uint8), iterations=grow)
    return out.astype(bool)


def feature_mask(N, Es, box, thr=16, close=13, minpx=60):
    """표정이 neutral과 실제로 다른 곳(눈·눈썹·입·홍조)을 덩어리째로. 머리카락 바깥은 제외."""
    sg = 1.0; thr = min(thr, 12)  # 가는 입선도 잡도록(2px 흐림·16 문턱은 지현 캐주얼2 sad 입을 놓쳤다)
    bn = cv2.GaussianBlur(N[..., :3].astype(np.float32), (0, 0), sg)
    be = cv2.GaussianBlur(Es[..., :3].astype(np.float32), (0, 0), sg)
    d = np.abs(be - bn).max(-1) > thr
    hull = skin_hull(N, box, grow=8)  # 앞머리에 걸친 눈썹 끝까지
    m = (d & hull).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close, close))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k)
    # 구멍 메우기
    ff = m.copy(); h, w = m.shape; mk = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(ff, mk, (0, 0), 1); m = m | (1 - ff)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] >= minpx: keep[lab == i] = 1
    return (keep > 0) & hull


def compose_face(N, Es, mask, grow=4, soft=2.5, extra=None):
    f = feather(mask, grow=grow, soft=soft)
    if extra is not None: f = np.maximum(f, extra)
    f = f[..., None]
    out = N.astype(np.float32).copy()
    out[..., :3] = N[..., :3] * (1 - f) + Es[..., :3] * f
    return out.round().astype(np.uint8), f[..., 0]


def close_region(a, box, k=17, scale=4, sigma=2.0, lo=0.36, hi=0.56):
    """box 안의 끊긴 가는 선(점선 머리카락)을 이어 붙인다: 4배 알파에 큰 닫힘 → 평활 → 축소. 늘어난 곳 색은 주변 선 색."""
    x0, y0, x1, y1 = box
    A = a[y0:y1, x0:x1, 3].astype(np.float32) / 255.0
    h, w = A.shape
    up = cv2.resize(A, (w * scale, h * scale), interpolation=cv2.INTER_CUBIC)
    up = cv2.morphologyEx(up, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    up = cv2.GaussianBlur(up, (0, 0), sigma)
    up = np.clip((up - lo) / (hi - lo), 0, 1); up = up * up * (3 - 2 * up)
    dn = cv2.resize(up, (w, h), interpolation=cv2.INTER_AREA)
    out = a.copy()
    newA = np.maximum(dn, A * (A > 0.9))
    crop = a[y0:y1, x0:x1].copy()
    # 선 색: 부분 알파도 포함해 주변 색을 퍼뜨림
    rgb = crop[..., :3].astype(np.float32); wgt = (crop[..., 3] > 60).astype(np.float32)
    acc = cv2.GaussianBlur(rgb * wgt[..., None], (0, 0), 2.0); ww = cv2.GaussianBlur(wgt, (0, 0), 2.0)
    col = np.where(ww[..., None] > 1e-3, acc / np.maximum(ww, 1e-3)[..., None], rgb)
    grown = newA > A + 0.05
    crop[..., :3][grown] = col[grown].clip(0, 255).astype(np.uint8)
    crop[..., 3] = (newA * 255 + 0.5).clip(0, 255).astype(np.uint8)
    out[y0:y1, x0:x1] = crop
    return out


def redraw_strand(a, box, deg=3, width=1.6, scale=8, amin=25, main_thr=200):
    """box 안의 끊긴 가는 머리카락(본체와 떨어진 점들)에 곡선을 맞춰 매끈한 한 가닥으로 다시 그린다."""
    x0, y0, x1, y1 = box
    crop = a[y0:y1, x0:x1].copy(); A = crop[..., 3]
    big = (a[..., 3] > main_thr).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(big, 8)
    main = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    main = cv2.dilate(main, np.ones((3, 3), np.uint8), iterations=1)[y0:y1, x0:x1]
    pts = np.column_stack(np.where((A > amin) & (main == 0)))  # (y, x)
    if len(pts) < 8: return a
    ys, xs = pts[:, 0].astype(float), pts[:, 1].astype(float)
    wts = A[pts[:, 0], pts[:, 1]].astype(float)
    cf = np.polyfit(ys, xs, deg, w=wts)
    yy = np.linspace(ys.min(), ys.max(), 200); xx = np.polyval(cf, yy)
    cs = crop[pts[:, 0], pts[:, 1], :3].astype(float); lum = cs.sum(1)
    col = cs[lum >= np.percentile(lum, 60)].mean(0)  # 가닥의 밝은 쪽 색
    h, w = A.shape
    canvas = np.zeros((h * scale, w * scale), np.uint8)
    poly = np.column_stack([(xx + 0.5) * scale, (yy + 0.5) * scale]).astype(np.int32)
    cv2.polylines(canvas, [poly], False, 255, thickness=max(1, int(width * scale)), lineType=cv2.LINE_AA)
    line = cv2.resize(canvas.astype(np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    # 기존 떨어진 점은 지우고 새 선으로
    old = ((A > 0) & (main == 0))
    newA = np.where(old, 0, A / 255.0); newA = np.maximum(newA, line)
    rgbm = (line > 0.02) & (A < 250)
    crop[..., :3][rgbm] = col.astype(np.uint8)
    crop[..., 3] = (newA * 255 + 0.5).astype(np.uint8)
    out = a.copy(); out[y0:y1, x0:x1] = crop
    return out


def reshape_edge(a, box, chain, fill_rgb=None, hi_w=1.3, dk_w=1.2, dk_off=2.2, near=4, scale=8):
    """box 안 윤곽을 chain(꺾은선, 윤곽 바깥에서 본 순서) 오른쪽/아래를 몸으로 다시 정한다.
    옛 윤곽 근처의 밝은 테두리·검은 선은 몸 색으로 덮고, 새 윤곽을 따라 밝은 선(가장자리)·검은 선(안쪽)을 다시 그린다."""
    x0, y0, x1, y1 = box; h, w = y1 - y0, x1 - x0
    crop = a[y0:y1, x0:x1].astype(np.float32); A0 = crop[..., 3]
    pts = np.array([(x - x0, y - y0) for x, y in chain], np.float32)
    # 새 실루엣: chain + 상자 오른쪽 아래 모서리로 닫은 다각형(슈퍼샘플)
    poly = np.vstack([pts, [[w + 2, pts[-1][1]], [w + 2, h + 2], [w + 2, -2], [pts[0][0], -2]]]) if False else None
    big = np.zeros((h * scale, w * scale), np.uint8)
    closed = np.vstack([pts, [[w, h], [w, 0]]]) if pts[0][1] <= 0.5 else np.vstack([pts, [[w, h], [w, pts[0][1]]]])
    cv2.fillPoly(big, [((closed + 0.5) * scale).astype(np.int32)], 255)
    newA = cv2.resize(big.astype(np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    newA = np.maximum(newA, (A0 / 255) * (newA > 0.01))  # 원래 불투명은 실루엣 안에서 유지
    # 옛 윤곽 근처(알파 경계 near px 이내)의 밝은·검은 선 → 몸 색
    din = cv2.distanceTransform((A0 > 128).astype(np.uint8), cv2.DIST_L2, 3)
    nearold = (din <= near) & (newA > 0.01)
    rgb = crop[..., :3]; lum = rgb.mean(-1)
    if fill_rgb is None:
        body = (A0 > 250) & (lum > 25) & (lum < 110) & ~nearold
        fill_rgb = np.median(rgb[body], axis=0)
    rgb[nearold] = fill_rgb
    # 새 선 그리기
    def stroke(off, width):
        c = np.zeros((h * scale, w * scale), np.uint8)
        d = np.diff(pts, axis=0); nrm = np.stack([-d[:, 1], d[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-6
        nv = np.vstack([nrm[:1], (nrm[:-1] + nrm[1:]) / 2, nrm[-1:]])
        nv /= np.linalg.norm(nv, axis=1, keepdims=True) + 1e-6
        q = pts + nv * off  # chain 진행방향 기준 왼쪽 법선 = 몸 안쪽이 되게 chain 방향을 고른다
        cv2.polylines(c, [((q + 0.5) * scale).astype(np.int32)], False, 255, max(1, int(width * scale)), cv2.LINE_AA)
        return cv2.resize(c.astype(np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    hi = stroke(-hi_w / 2, hi_w); dk = stroke(-dk_off, dk_w)
    oldhi = a[y0:y1, x0:x1, :3].astype(np.float32)[(A0 > 200) & (lum > 140)]
    hi_rgb = np.median(oldhi, axis=0) if len(oldhi) else np.array([200, 180, 160.])
    rgb[:] = rgb * (1 - dk[..., None]) + np.array([0, 0, 0.]) * dk[..., None]
    rgb[:] = rgb * (1 - hi[..., None]) + hi_rgb * hi[..., None]
    crop[..., 3] = newA * 255
    out = a.copy(); out[y0:y1, x0:x1] = crop.round().clip(0, 255).astype(np.uint8)
    return out


def soft_diff(N, Es, box, lo=3, hi=14, sigma=3.0):
    """얼굴 피부 범위 안에서 차이 크기에 비례한 부드러운 섞음 비율(홍조처럼 옅게 퍼지는 차이용)."""
    bn = cv2.GaussianBlur(N[..., :3].astype(np.float32), (0, 0), 2.5)
    be = cv2.GaussianBlur(Es[..., :3].astype(np.float32), (0, 0), 2.5)
    d = np.abs(be - bn).max(-1)
    f = np.clip((d - lo) / (hi - lo), 0, 1)
    hull = skin_hull(N, box, grow=0).astype(np.float32)
    hull = cv2.GaussianBlur(cv2.erode(hull, np.ones((5, 5), np.uint8)), (0, 0), 2.0)
    return cv2.GaussianBlur(f, (0, 0), sigma) * hull


def smooth_edge_color(a, band=2, sigma=1.6):
    """실루엣 안쪽 band px 띠의 색을 띠 안에서만 가우시안 평균(점선처럼 번갈아 끊긴 외곽 색을 고르게)."""
    A = a[..., 3]
    body = (A > 128).astype(np.uint8)
    din = cv2.distanceTransform(body, cv2.DIST_L2, 3)
    bandm = ((din > 0) & (din <= band)) | ((A > 16) & (A <= 128))
    w = bandm.astype(np.float32)
    rgb = a[..., :3].astype(np.float32)
    acc = cv2.GaussianBlur(rgb * w[..., None], (0, 0), sigma); ww = cv2.GaussianBlur(w, (0, 0), sigma)
    sm = acc / np.maximum(ww, 1e-3)[..., None]
    out = a.copy(); out[..., :3][bandm] = sm[bandm].round().clip(0, 255).astype(np.uint8)
    return out


def remove_specks(a, maxarea=40, thr=16):
    """본체와 떨어진 작은 조각(알파>thr, 면적<=maxarea)을 투명하게."""
    A = a[..., 3]
    n, lab, st, _ = cv2.connectedComponentsWithStats((A > thr).astype(np.uint8), 8)
    if n <= 2: return a
    big = 1 + int(np.argmax(st[1:, 4]))
    out = a.copy()
    for i in range(1, n):
        if i != big and st[i, 4] <= maxarea:
            zone = cv2.dilate((lab == i).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
            out[..., 3][zone & (A <= 255)] = np.where(lab[zone & (A <= 255)] == big, A[zone & (A <= 255)], 0)
    return out


def darken_edge_bleed(a, box, band=3, lum_thr=105, dark_thr=80, sigma=4.0):
    """box 안, 투명에서 band px 이내의 밝은 픽셀(배경색 번짐) → 주변 어두운 머리 픽셀 평균색으로."""
    x0, y0, x1, y1 = box
    out = a.copy()
    sub = a[y0:y1, x0:x1].astype(np.float32)
    A = sub[..., 3]
    din = cv2.distanceTransform((A > 128).astype(np.uint8), cv2.DIST_L2, 3)
    lum = sub[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
    edge = (A > 8) & (din <= band) & (lum > lum_thr) & (lum < 200) & (sub[..., 2] >= sub[..., 0] + 4)  # 라벤더(파랑≥빨강)만: 베이지 후드 등 제외
    dark = ((A > 200) & (lum < dark_thr)).astype(np.float32)
    acc = cv2.GaussianBlur(sub[..., :3] * dark[..., None], (0, 0), sigma); w = cv2.GaussianBlur(dark, (0, 0), sigma)
    ok = edge & (w > 0.02)
    col = acc / np.maximum(w, 1e-3)[..., None]
    o = out[y0:y1, x0:x1, :3]; o[ok] = col[ok].round().clip(0, 255).astype(np.uint8)
    return out
