# lama_run.py <in.png> <mask.png(흰색=메울 곳)> <out.png>  — big-lama(safetensors)로 마스크 영역만 메운다. 로컬 GPU만.
# 알파는 바꾸지 않는다(색만 메움). 마스크 밖 픽셀은 원본 그대로 되돌린다.
import sys, os
import numpy as np, torch
from PIL import Image
from safetensors.torch import load_file
from spandrel import ModelLoader

W = os.environ.get("LAMA", "C:/Users/rhgks/Documents/Codex/2026-11-06/files-pasted-by-the-user-ai/work/comfy-pilot/models/inpaint/big-lama.safetensors")
_model = None


def model():
    global _model
    if _model is None:
        sd = load_file(W)
        _model = ModelLoader().load_from_state_dict(sd).cuda().eval()
    return _model


def inpaint(rgb, mask, pad=8):
    """rgb: HxWx3 uint8, mask: HxW bool → HxWx3 uint8 (마스크 영역만 교체)"""
    h, w = mask.shape
    H, W_ = (h + pad - 1) // pad * pad, (w + pad - 1) // pad * pad
    img = np.zeros((H, W_, 3), np.float32); img[:h, :w] = rgb / 255.0
    m = np.zeros((H, W_), np.float32); m[:h, :w] = mask
    with torch.no_grad():
        ti = torch.from_numpy(img).permute(2, 0, 1)[None].cuda()
        tm = torch.from_numpy(m)[None, None].cuda()
        out = model()(ti, tm)[0].permute(1, 2, 0).clamp(0, 1).cpu().numpy()[:h, :w]
    res = rgb.copy()
    res[mask] = (out[mask] * 255 + 0.5).astype(np.uint8)
    return res


if __name__ == "__main__":
    im = Image.open(sys.argv[1]).convert("RGBA"); a = np.asarray(im).copy()
    mk = np.asarray(Image.open(sys.argv[2]).convert("L")) > 127
    a[..., :3] = inpaint(a[..., :3], mk)
    Image.fromarray(a).save(sys.argv[3]); print(sys.argv[3], int(mk.sum()), "px")
