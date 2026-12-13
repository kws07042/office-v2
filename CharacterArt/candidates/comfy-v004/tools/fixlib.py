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


def _end_info(A, rgb, x, y, r=2):
    """끝점 주변 r px 안 불투명 픽셀의 평균색과 가닥 폭(거리변환 최대×2)."""
    H, W = A.shape
    y0, y1, x0, x1 = max(0, y - r), min(H, y + r + 1), max(0, x - r), min(W, x + r + 1)
    sub = A[y0:y1, x0:x1] > 200
    c = rgb[y0:y1, x0:x1][sub].mean(0) if sub.any() else rgb[y, x].astype(np.float32)
    dt = cv2.distanceTransform((A > 128).astype(np.uint8), cv2.DIST_L2, 3)
    w = float(dt[max(0, y - 3):y + 4, max(0, x - 3):x + 4].max()) * 2
    return c.astype(np.float32), max(1.4, min(w, 4.0))


def bridge_strands(a, pairs, scale=4):
    """끊긴 머리 가닥 잇기: (x1,y1,x2,y2) 끝점 사이를 양 끝 가닥 폭·색으로 이은 선을 그린다(원본 불투명 픽셀은 그대로)."""
    out = a.copy(); A = a[..., 3]; rgb = a[..., :3].astype(np.float32)
    H, W = A.shape
    for x1, y1, x2, y2 in pairs:
        c1, w1 = _end_info(A, rgb, x1, y1); c2, w2 = _end_info(A, rgb, x2, y2)
        pad = 8; bx0, by0 = max(0, min(x1, x2) - pad), max(0, min(y1, y2) - pad)
        bx1, by1 = min(W, max(x1, x2) + pad + 1), min(H, max(y1, y2) + pad + 1)
        hw, hh = (bx1 - bx0) * scale, (by1 - by0) * scale
        cov = np.zeros((hh, hw), np.float32)
        p1 = ((x1 - bx0 + 0.5) * scale, (y1 - by0 + 0.5) * scale); p2 = ((x2 - bx0 + 0.5) * scale, (y2 - by0 + 0.5) * scale)
        n = 24
        for i in range(n + 1):  # 폭을 w1→w2로 바꾸며 원을 이어 찍기
            t = i / n; cx = p1[0] + (p2[0] - p1[0]) * t; cy = p1[1] + (p2[1] - p1[1]) * t
            r = (w1 + (w2 - w1) * t) * scale / 2
            cv2.circle(cov, (int(round(cx)), int(round(cy))), max(1, int(round(r))), 1.0, -1, lineType=cv2.LINE_AA)
        cov = cv2.GaussianBlur(cov, (0, 0), scale * 0.35)
        cov = cv2.resize(cov, (bx1 - bx0, by1 - by0), interpolation=cv2.INTER_AREA).clip(0, 1)
        # 색: 끝점 사이 투영 위치에 따라 c1→c2
        yy, xx = np.mgrid[by0:by1, bx0:bx1].astype(np.float32)
        d = np.array([x2 - x1, y2 - y1], np.float32); L2 = float((d ** 2).sum()) or 1.0
        t = (((xx - x1) * d[0] + (yy - y1) * d[1]) / L2).clip(0, 1)[..., None]
        col = c1 * (1 - t) + c2 * t
        sA = A[by0:by1, bx0:bx1].astype(np.float32) / 255
        newA = np.maximum(sA, cov)
        add = cov > sA + 0.02  # 새로 덮는 자리만 색을 바꾼다(가닥 쪽으로 기존 색과 섞음)
        o = out[by0:by1, bx0:bx1]
        mix = (rgb[by0:by1, bx0:bx1] * sA[..., None] + col * (newA - sA)[..., None]) / np.maximum(newA, 1e-3)[..., None]
        o[..., :3][add] = mix[add].round().clip(0, 255).astype(np.uint8)
        o[..., 3] = (newA * 255 + 0.5).clip(0, 255).astype(np.uint8)
    return out


def attach_or_drop(a, box, reach=10):
    """box 안 떨어진 조각(알파>128 기준): 본체까지 reach px 안이면 가장 가까운 점끼리 이어 붙이고, 아니면 지운다."""
    A = a[..., 3]; m = (A > 128).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    big = 1 + int(np.argmax(st[1:, 4]))
    x0, y0, x1, y1 = box
    ids = set(np.unique(lab[y0:y1, x0:x1])) - {0, big}
    out = a
    for i in ids:
        if st[i, 4] > 400: continue
        comp = lab == i
        dist, (iy, ix) = cv2.distanceTransformWithLabels((lab != big).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)[0], (None, None)
        bys, bxs = np.where(lab == big)
        cys, cxs = np.where(comp)
        # 가까운 쌍(조각 점마다 본체까지 거리, 최소)
        dmap = cv2.distanceTransform((lab != big).astype(np.uint8), cv2.DIST_L2, 5)
        j = int(np.argmin(dmap[cys, cxs])); fy, fx = int(cys[j]), int(cxs[j])
        if dmap[fy, fx] <= reach:
            win = 14; yy0, xx0 = max(0, fy - win), max(0, fx - win)
            sub = (lab[yy0:fy + win + 1, xx0:fx + win + 1] == big)
            ys2, xs2 = np.where(sub)
            q = int(np.argmin((ys2 + yy0 - fy) ** 2 + (xs2 + xx0 - fx) ** 2))
            out = bridge_strands(out, [(fx, fy, int(xs2[q] + xx0), int(ys2[q] + yy0))])
        else:
            out = out.copy(); zone = cv2.dilate(comp.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2) > 0
            zone &= ~(lab == big)
            out[..., 3][zone] = 0
    return out


def fill_small_holes(a, exclude=(), max_area=14, max_side=5):
    """몸 안 작은 막힌 구멍(알파>128 기준 5x5 닫기로 메워지는 2~14px, 둘레 95% 이상이 몸, 가로·세로 5px 이하) → 불투명 + 주변색.
    exclude: 디자인상 뚫린 곳(신발끈 고리 등)을 담은 상자 목록."""
    A = a[..., 3]; m = (A > 128).astype(np.uint8)
    cl = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    new = ((cl > 0) & (m == 0)).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(new, 8)
    fill = np.zeros(A.shape, np.uint8)
    for i in range(1, k):
        x, y, w, h, ar = st[i]
        if not (2 <= ar <= max_area) or max(w, h) > max_side: continue
        if any(x0 <= x + w / 2 <= x1 and y0 <= y + h / 2 <= y1 for x0, y0, x1, y1 in exclude): continue
        comp = (lab == i).astype(np.uint8)
        ring = (cv2.dilate(comp, np.ones((3, 3), np.uint8)) > 0) & (comp == 0)
        if m[ring].mean() >= 0.95: fill |= comp
    if not fill.any(): return a, 0
    out = a.copy()
    f = cv2.dilate(fill, np.ones((3, 3), np.uint8)) & (A < 250).astype(np.uint8)  # 구멍과 그 반투명 테두리
    out[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), f, 2, cv2.INPAINT_TELEA)
    out[..., 3][f > 0] = 255
    return out, int(fill.sum())


def close_box(a, box, k=5):
    """box 안 외곽의 작은 파임·점선 틈을 닫기(타원 k)로 메우고 새 자리 색은 주변에서."""
    x0, y0, x1, y1 = box
    out = a.copy(); sub = a[y0:y1, x0:x1]
    m = (sub[..., 3] > 128).astype(np.uint8)
    cl = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    new = ((cl > 0) & (sub[..., 3] < 250)).astype(np.uint8)
    if new.any():
        o = out[y0:y1, x0:x1]
        o[..., :3] = cv2.inpaint(np.ascontiguousarray(sub[..., :3]), new, 2, cv2.INPAINT_TELEA)
        o[..., 3][new > 0] = 255
    return out


def repair_body(a, cfg):
    """공통 몸 마무리: 끊긴 가닥 잇기 → 떨어진 조각 붙이기/지우기 → 외곽 파임 닫기 → 작은 구멍 메우기."""
    if cfg.get("bridges"): a = bridge_strands(a, cfg["bridges"])
    for b in cfg.get("floats", []): a = attach_or_drop(a, b[:4], reach=b[4] if len(b) > 4 else 10)  # 5번째 값 0 = 붙이지 않고 지움
    for b in cfg.get("close_boxes", []): a = close_box(a, b)
    a, n = fill_small_holes(a, cfg.get("hole_exclude", ()))
    return a



def find_gaps(A, box, maxd=12):
    """box 안 가는 가닥 골격 끝점 중 서로 마주 보는 쌍(사이가 투명)을 찾는다(strand_gaps.py와 같은 규칙)."""
    from skimage.morphology import skeletonize
    x0, y0, x1, y1 = box
    sub = A[y0:y1, x0:x1]
    m = (sub > 128).astype(np.uint8); K = np.ones((3, 3), np.uint8)
    thick = cv2.dilate(cv2.erode(m, np.ones((6, 6), np.uint8)), np.ones((6, 6), np.uint8))
    thin = (m > 0) & ~(cv2.dilate(thick, K) > 0)
    k, lab, st, _ = cv2.connectedComponentsWithStats(thin.astype(np.uint8), 8)
    sk = skeletonize(thin)
    nb = cv2.filter2D(sk.astype(np.uint8), -1, K, borderType=cv2.BORDER_CONSTANT) - sk.astype(np.uint8)
    eps = np.argwhere(sk & (nb == 1))

    def tangent(y, x, steps=6):
        pts = [(y, x)]; seen = {(y, x)}; cy, cx = y, x
        for _ in range(steps):
            nxt = None
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    q = (cy + dy, cx + dx)
                    if q in seen or not (0 <= q[0] < sk.shape[0] and 0 <= q[1] < sk.shape[1]): continue
                    if sk[q]: nxt = q
            if nxt is None: break
            seen.add(nxt); pts.append(nxt); cy, cx = nxt
        v = np.array(pts[0], float) - np.array(pts[-1], float); n = np.linalg.norm(v)
        return (v / n if n > 0 else v), len(pts)

    out = []
    for i in range(len(eps)):
        y1_, x1_ = eps[i]; l1 = lab[y1_, x1_]; t1, n1 = tangent(y1_, x1_)
        for j in range(i + 1, len(eps)):
            y2_, x2_ = eps[j]; l2 = lab[y2_, x2_]
            if l1 == l2: continue
            d = np.hypot(y2_ - y1_, x2_ - x1_)
            if d < 2 or d > maxd: continue
            u = np.array([y2_ - y1_, x2_ - x1_], float) / d
            t2, n2 = tangent(y2_, x2_)
            # 방향을 알 수 있는 끝(골격 3점 이상)은 서로를 향해야 한다. 점 같은 조각은 6px 안일 때만
            ok1 = np.dot(t1, u) >= 0.5 if n1 >= 3 else d <= 6
            ok2 = np.dot(t2, -u) >= 0.5 if n2 >= 3 else d <= 6
            if not (ok1 and ok2): continue
            ys = np.linspace(y1_, y2_, int(d) + 1).round().astype(int); xs = np.linspace(x1_, x2_, int(d) + 1).round().astype(int)
            if (sub[ys, xs] < 128).sum() < 1: continue
            out.append((d, (int(x1_) + x0, int(y1_) + y0, int(x2_) + x0, int(y2_) + y0)))
    return [p for _, p in sorted(out)]


def auto_bridge(a, box, rounds=6, maxd=12):
    """box 안 마주 보는 가닥 끝을 반복해서 잇는다(이을 때마다 다시 찾음)."""
    for _ in range(rounds):
        g = find_gaps(a[..., 3], box, maxd)
        if not g: break
        a = bridge_strands(a, [g[0]])
    return a


_repair_prev = repair_body


def repair_body(a, cfg):
    for b in cfg.get("auto_bridge", []): a = auto_bridge(a, b)
    return _repair_prev(a, cfg)




def _sat(rgb):
    mx = rgb.max(-1); return (mx - rgb.min(-1)) / np.maximum(mx, 1.0)


def grey_bleed(a, band=8, k=15, sat_ratio=0.7, min_sat=0.12, lum=(45, 215), max_comp=400, wmin=0.15):
    """누끼 때 배경 회색이 섞인 외곽 픽셀: 투명에서 band px 안, 주변(k x k) 색 있는 이웃 평균색 M보다 채도가 sat_ratio배 미만.
    돌려줌: (마스크, M). 흰 하이라이트·검은 외곽선은 lum 범위로 제외, 큰 무채색 덩어리(max_comp px 초과)는 제외."""
    A = a[..., 3]; rgb = a[..., :3].astype(np.float32)
    op = A > 200
    din = cv2.distanceTransform(op.astype(np.uint8), cv2.DIST_L2, 3)
    L = rgb.mean(-1); S = _sat(rgb)
    colored = op & (S >= min_sat) & (L > lum[0]) & (L < 235)
    w = cv2.blur(colored.astype(np.float32), (k, k))
    M = cv2.blur(rgb * colored[..., None], (k, k)) / np.maximum(w, 1e-3)[..., None]
    SM = _sat(M)
    cand = op & (din <= band) & (w > wmin) & (SM >= min_sat) & (S < sat_ratio * SM) & (L > lum[0]) & (L < lum[1])
    n, lab, st, _ = cv2.connectedComponentsWithStats(cand.astype(np.uint8), 8)
    keep = np.zeros_like(cand)
    for i in range(1, n):
        if 2 <= st[i, 4] <= max_comp: keep |= lab == i
    return keep, M


def fix_grey_bleed(a, exclude=(), edge=3, **kw):
    """grey_bleed 자리 고치기. 알파 쪽 안쪽 edge px 넘는 곳: 색만 '주변 머리색 × 이 픽셀 밝기 비율'(명암 유지).
    맨 바깥 edge px 안: 배경이 섞인 테두리로 보고 색 = 주변 머리색, 알파 × (채도 비율 = 머리가 덮은 비율 추정) → 회색 테가 걷힘."""
    m, M = grey_bleed(a, **kw)
    for x0, y0, x1, y1 in exclude: m[y0:y1, x0:x1] = False
    if not m.any(): return a, 0
    rgb = a[..., :3].astype(np.float32); A = a[..., 3].astype(np.float32)
    S = _sat(rgb); SM = _sat(M)
    din = cv2.distanceTransform((a[..., 3] > 200).astype(np.uint8), cv2.DIST_L2, 3)
    L = rgb.mean(-1); LM = M.mean(-1)
    outer = m & (din <= edge) & (L < 0.85 * LM); inner = m & ~outer  # 바깥 테두리 중 주변 머리보다 어두운 회색만 걷어냄
    r = np.clip(rgb.mean(-1) / np.maximum(M.mean(-1), 1.0), 0.3, 1.6)[..., None]
    out = a.copy()
    out[..., :3][inner] = (M * r).clip(0, 255)[inner].round().astype(np.uint8)
    out[..., :3][outer] = M.clip(0, 255)[outer].round().astype(np.uint8)
    t = np.clip(S / np.maximum(SM, 1e-3), 0, 1)
    out[..., 3][outer] = (A * t)[outer].round().astype(np.uint8)
    return out, int(m.sum())


def decontam_edge(a, depth=3, lmin=45, sat_frac=0.75, min_sat=0.12, exclude=(), lmax=200, sat_abs=0.2):
    """외곽 색 오염 제거(포토샵 '색상 정화'와 같은 생각): 투명에서 depth px 안 띠의 픽셀이 안쪽(depth px 넘는 곳에서 번져 온) 색보다
    채도가 sat_frac배 미만이고 더 밝지 않으면(흰 하이라이트 제외) 배경이 섞인 것으로 보고 안쪽 색으로 바꾼다(밝기 비율 0.85~1 유지).
    검은 외곽선(lum<lmin)·무채색 옷(안쪽도 무채색)은 건드리지 않는다. 알파 그대로. 돌려줌: (결과, 바뀐 픽셀 수, 마스크)."""
    A = a[..., 3]
    din = cv2.distanceTransform((A > 200).astype(np.uint8), cv2.DIST_L2, 3)
    core = din > depth
    tmp = a.copy(); tmp[..., 3] = np.where(core, 255, 0).astype(np.uint8)
    inner = fill_color_outward(tmp, it=8).astype(np.float32)
    rgb = a[..., :3].astype(np.float32)
    L = rgb.mean(-1); Li = inner.mean(-1); S = _sat(rgb); Si = _sat(inner)
    band = (A > 0) & ~core
    m = band & (L > lmin) & (Si >= min_sat) & (S < np.minimum(sat_frac * Si, sat_abs)) & (L <= lmax)  # sat_abs: 회색에 가까운 것만(살구색 하이라이트 가닥은 제외 — 지현 옆 가닥이 점선이 된 문제)  # 흰 하이라이트(lmax 초과)만 제외 — 안쪽보다 밝은 회색 가닥도 오염으로 봄(리아 옆머리)
    for x0, y0, x1, y1 in exclude: m[y0:y1, x0:x1] = False
    r = np.clip(L / np.maximum(Li, 1.0), 0.85, 1.0)[..., None]
    out = a.copy(); out[..., :3][m] = (inner * r).clip(0, 255)[m].round().astype(np.uint8)
    return out, int(m.sum()), m



def soften_dark_rim(a, band=3, lum_max=50, red_ratio=1.4, k=0.5):
    """지현 전용: 머리(안쪽 색이 붉은 쪽: r > g*red_ratio) 외곽 band px 안 검은 픽셀을 안쪽 색 × k(짙은 크림슨)로.
    울퉁불퉁·계단 모양 검은 테가 밝은 배경에서 도드라지는 것을 줄인다. 알파 그대로, 맨 바깥 반투명 픽셀도 포함."""
    A = a[..., 3]
    din = cv2.distanceTransform((A > 200).astype(np.uint8), cv2.DIST_L2, 3)
    core = din > band
    tmp = a.copy(); tmp[..., 3] = np.where(core, 255, 0).astype(np.uint8)
    inner = fill_color_outward(tmp, it=8).astype(np.float32)
    rgb = a[..., :3].astype(np.float32); L = rgb.mean(-1)
    hair = inner[..., 0] > inner[..., 1] * red_ratio
    m = (A > 0) & ~core & (L < lum_max) & hair
    out = a.copy(); out[..., :3][m] = (inner * k).clip(0, 255)[m].round().astype(np.uint8)
    return out, int(m.sum())



def _outline_redo(a, box, S_fn, line_w=1.5, feather_px=8, scale=4, line_rgb=None):
    """공통: S_fn(A_crop, offset)가 준 확대 마스크(scale배)를 새 외곽으로 삼아 알파·선·안쪽 색을 다시 만든다."""
    x0, y0, x1, y1 = box; m = feather_px + 6
    X0, Y0, X1, Y1 = max(0, x0 - m), max(0, y0 - m), min(a.shape[1], x1 + m), min(a.shape[0], y1 + m)
    crop = a[Y0:Y1, X0:X1].astype(np.float32); h, w = crop.shape[:2]
    A = crop[..., 3] / 255.0
    S = S_fn(A, (X0, Y0), scale)
    wt = np.zeros((h, w), np.float32); wt[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = 1
    wt = cv2.GaussianBlur(cv2.erode(wt, np.ones((3, 3), np.uint8), iterations=feather_px // 2), (0, 0), feather_px / 3)
    newA = cv2.resize(S.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    newA = A * (1 - wt) + newA * wt
    din = cv2.distanceTransform(S.astype(np.uint8), cv2.DIST_L2, 5) / scale
    line = cv2.resize(((din > 0) & (din <= line_w)).astype(np.float32), (w, h), interpolation=cv2.INTER_AREA) * wt
    rgb = crop[..., :3]; lum = rgb.mean(-1)
    dold = cv2.distanceTransform((A > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
    if line_rgb is None:
        cand = rgb[(dold > 0) & (dold <= 2) & (lum < 45) & (A > 0.9)]
        line_rgb = np.median(cand, axis=0) if len(cand) > 10 else np.array([12, 10, 12.])
    core = (dold > line_w + 3).astype(np.uint8)
    fill = crop.copy(); fill[..., 3] = core * 255
    ext = fill_color_outward(fill.round().clip(0, 255).astype(np.uint8), it=20)[..., :3].astype(np.float32)
    dnew = cv2.resize(din, (w, h), interpolation=cv2.INTER_AREA)
    redo = ((dold <= line_w + 3) | (dnew <= line_w + 3)) & (newA > 0.01)
    rw = (redo * wt)[..., None]
    rgb[:] = rgb * (1 - rw) + ext * rw
    rgb[:] = rgb * (1 - line[..., None]) + np.asarray(line_rgb, np.float32) * line[..., None]
    crop[..., 3] = newA * 255
    out = a.copy(); out[Y0:Y1, X0:X1] = crop.round().clip(0, 255).astype(np.uint8)
    return out


def smooth_outline(a, box, sigma=3.0, **kw):
    """box 안 외곽을 크게 매끈화(계단·턱 제거)하고 일정한 굵기의 검은 선을 다시 그린다. 다리·팔처럼 긴 윤곽용."""
    def S_fn(A, off, scale):
        up = cv2.resize(A, (A.shape[1] * scale, A.shape[0] * scale), interpolation=cv2.INTER_CUBIC)
        return cv2.GaussianBlur(up, (0, 0), sigma * scale) > 0.5
    return _outline_redo(a, box, S_fn, **kw)


def refit_edge(a, box, side, deg=3, **kw):
    """box 안에서 한쪽(side='left'|'right') 세로 윤곽을 행마다 찾아 다항식 곡선에 맞추고, 그 곡선을 새 외곽으로 다시 그린다.
    작은 매끈화로 안 펴지는 큰 울퉁불퉁(5~8px)용."""
    x0, y0, x1, y1 = box
    def S_fn(A, off, scale):
        X0, Y0 = off; h, w = A.shape
        ys, xs = [], []
        for y in range(y0, y1):
            row = A[y - Y0, x0 - X0:x1 - X0] > 0.5
            idx = np.where(row)[0]
            if not len(idx): continue
            xs.append(x0 + (idx.max() + 1 if side == "right" else idx.min())); ys.append(y + 0.5)
        ys, xs = np.array(ys), np.array(xs, float)
        wts = np.ones_like(ys)
        for _ in range(4):  # 바깥으로 튀어나온 점·패인 점에 덜 끌리게
            cf = np.polyfit(ys, xs, deg, w=wts); r = xs - np.polyval(cf, ys)
            wts = 1 / (1 + (r / 1.5) ** 2)
        Hs, Ws = h * scale, w * scale
        up = cv2.resize(A, (Ws, Hs), interpolation=cv2.INTER_CUBIC) > 0.5
        yy = (np.arange(Hs) + 0.5) / scale + Y0
        fx = (np.polyval(cf, yy) - X0) * scale
        cols = np.arange(Ws)[None, :]
        inrow = ((yy >= y0) & (yy < y1))[:, None]
        if side == "right":
            inner = cols < fx[:, None]; band = (cols >= (x0 - X0) * scale)
        else:
            inner = cols >= fx[:, None]; band = (cols < (x1 - X0) * scale)
        # 상자 안 그 쪽 띠: 곡선 안쪽은 채우고 바깥은 비움
        near = band & inrow & (np.abs(cols - fx[:, None]) < 12 * scale)
        S = np.where(near, inner, up)
        return S
    return _outline_redo(a, box, S_fn, **kw)


def solidify_interior(a, d_min=2.5, a_lo=16):
    """몸 안쪽 반투명(투명에서 d_min px 넘게 떨어졌는데 알파<255) → 불투명. 외곽 안티에일리어스는 그대로.
    누끼 흔적으로 머리·옷 안쪽에 남은 반투명 점·가닥(게임 배경이 비쳐 보임) 제거용(2026-12-13)."""
    A = a[..., 3]
    d = cv2.distanceTransform((A > a_lo).astype(np.uint8), cv2.DIST_L2, 5)
    m = (d > d_min) & (A < 255)
    out = a.copy(); out[..., 3][m] = 255
    return out, int(m.sum())
