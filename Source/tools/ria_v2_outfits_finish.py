"""리아 사복·집·특별·겨울 v2 통일 후보 마무리: face_graft가 얼굴을 맞추려고 옮긴 만큼(shift dx dy) 몸을 되돌려
원래 틀(머리끝·발끝)을 지키고, premultiplied Lanczos로 1024x1536 게임 규격을 만든다. 로컬 처리만.
사용: python ria_v2_outfits_finish.py <graft_2048_dir> <graft_log.txt> <out_1024_dir>
graft_log 줄 형식: "shift dx dy match s saved NAME.png  NAME"
"""
import os, re, sys
import numpy as np
from PIL import Image

src, log, dst = sys.argv[1:4]
shifts = {}
for ln in open(log, encoding="utf-8", errors="replace"):
    m = re.search(r"shift (-?\d+) (-?\d+).*?(\S+)\s*$", ln)
    if m:
        shifts[m.group(3)] = (int(m.group(1)), int(m.group(2)))
os.makedirs(dst, exist_ok=True)


def resize_premul(im, size):
    a = np.asarray(im.convert("RGBA")).astype(np.float32) / 255
    a[..., :3] *= a[..., 3:4]
    r = np.stack([np.asarray(Image.fromarray((a[..., i] * 255).astype(np.uint8)).resize(size, Image.LANCZOS)).astype(np.float32) / 255 for i in range(4)], -1)
    al = r[..., 3:4]; rgb = np.where(al > 1e-4, r[..., :3] / np.maximum(al, 1e-4), 0)
    return Image.fromarray((np.clip(np.concatenate([rgb, al], -1), 0, 1) * 255).astype(np.uint8))


n = 0
for f in sorted(os.listdir(src)):
    if not f.endswith(".png"):
        continue
    name = f[:-4]
    dx, dy = shifts.get(name, (0, 0))
    im = Image.open(os.path.join(src, f)).convert("RGBA")
    if dx or dy:  # face_graft는 몸을 (-dx,-dy)만큼 옮겼다(affine 오프셋 dx,dy). 반대로 되돌린다.
        im = im.transform(im.size, Image.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.BICUBIC)
    resize_premul(im, (1024, 1536)).save(os.path.join(dst, f), optimize=True)
    A = np.asarray(Image.open(os.path.join(dst, f)))[:, :, 3]
    rows = np.nonzero((A > 16).any(1))[0]
    print("%s shift(%d,%d) top %d bottom %d" % (f, dx, dy, rows[0], rows[-1]))
    n += 1
print("끝: %d장" % n)
