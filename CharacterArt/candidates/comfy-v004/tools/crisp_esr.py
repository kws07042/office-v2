"""화질 시험(재묘사 없음): 외곽 밖으로 색을 번져 채운 뒤 Real-ESRGAN anime 6B로 4배 → 면적 평균으로 원래 크기,
그다음 주변 3x3 최소·최대 안으로 묶은 선명화(후광 없음). 알파는 입력 그대로. 로컬 GPU만 사용.
사용: python -I crisp_esr.py <in.png> <out.png> [amount=0.8]"""
import sys
from pathlib import Path
import numpy as np, cv2, torch
sys.path.insert(0, str(Path(__file__).parent))
from fixlib import load, save, esrgan, fill_color_outward


def crisp(a, amount=0.8):
    A = a[..., 3]; H, W = A.shape
    f = fill_color_outward(a, it=12)[..., :3]
    net = esrgan(); outs = []
    for y0 in range(0, H, 384):
        ya, yb = max(0, y0 - 24), min(H, y0 + 384 + 24)
        t = torch.from_numpy(np.ascontiguousarray(f[ya:yb])).permute(2, 0, 1)[None].float().cuda() / 255
        with torch.no_grad():
            y = net(t)[0].permute(1, 2, 0).clamp(0, 1).cpu().numpy() * 255
        y = cv2.resize(y, (W, yb - ya), interpolation=cv2.INTER_AREA)
        outs.append(y[y0 - ya:y0 - ya + min(384, H - y0)])
    r = np.vstack(outs).astype(np.float32)
    if amount:
        s = r + amount * (r - cv2.GaussianBlur(r, (0, 0), 1.0))
        k = np.ones((3, 3), np.uint8)
        r = np.minimum(np.maximum(s, cv2.erode(r, k)), cv2.dilate(r, k))
    return np.dstack([r.round().clip(0, 255).astype(np.uint8), A])


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    if Path(out).exists(): sys.exit("이미 있음: " + out)
    save(crisp(load(src), float(sys.argv[3]) if len(sys.argv) > 3 else 0.8), out); print("saved", out)
