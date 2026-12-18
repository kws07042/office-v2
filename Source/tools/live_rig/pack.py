# export.cjs 결과를 게임용 실시간 리그 자산으로 묶는다. 실행: python3 -I pack.py <export 폴더> <Source/game> <인물> <의상_포즈>
# - fields.json의 꼭짓점 가중치를 메쉬별 RGB PNG 7장으로 담는다(알파는 255로 고정: Ren'Py의 premultiply가 값을 바꾸지 않게).
# - 몸·앞머리 텍스처는 리그 좌표 1단위당 0.5px/1px로 줄인다. 얼굴·눈썹 시트는 원본 크기 그대로, 같은 내용은 한 장만 둔다.
import hashlib, json, math, shutil, sys
from pathlib import Path
from PIL import Image

src, game, who, key = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
out = game / "images" / "characters" / who / "live" / key
if out.exists():
    shutil.rmtree(out)
(out / "fields").mkdir(parents=True)
(out / "sheets").mkdir()

def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def u8(v):
    return max(0, min(255, int(round(v * 255))))

LEVER_MIN, LEVER_SPAN = -1024.0, 4096.0
data = json.loads((src / "fields.json").read_text())
meta = {"pose": data["pose"], "offsets": data["offsets"], "chin": data["chin"], "meshes": {}}
for name, mesh in data["fields"].items():
    keys = mesh["keys"]
    n, m = mesh["grid"]
    W, H = n + 1, m + 1
    planes = [Image.new("RGB", (W, H)) for _ in range(7)]
    px = [p.load() for p in planes]
    for idx, row in enumerate(mesh["rows"]):
        f = dict(zip(keys, row))
        x, y = idx % W, idx // W
        lever = f["b"] - f["neckOffset"]
        q = max(0, min(65535, int(round((lever - LEVER_MIN) / LEVER_SPAN * 65535))))
        pin_follow = 1 - smooth(715, 1790, f["py"])
        pin_breath = (f["px"] - 416) * .006 * smooth(1190, 877, f["py"])
        vals = [
            (f["root"], f["follow"], f["upper"]),
            (f["ribs"], f["temple"], f["lock"]),
            (f["tails"], f["fall"], f["wisp"]),
            (f["end"], f["jaw"], (f["side"] + 1) / 2),
            ((q >> 8) / 255.0, (q & 255) / 255.0, f["bangL"]),
            (f["bangR"], f["pin"], f["fringe"]),
            (pin_follow, (pin_breath + 4) / 8, 0.0),
        ]
        for k, (r, g, b) in enumerate(vals):
            px[k][x, y] = (u8(r), u8(g), u8(b))
    for k, p in enumerate(planes):
        p.save(out / "fields" / ("%s_%d.png" % (name, k + 1)), optimize=True)
    meta["meshes"][name] = {"rect": mesh["rect"], "grid": [n, m]}

body = Image.open(src / "textures" / "body.png")
body.resize((body.width // 2, body.height // 2), Image.LANCZOS).save(out / "body.png", optimize=True)
fringe = Image.open(src / "textures" / "fringe.png")
fw, fh = meta["meshes"]["fringe"]["rect"][2:]
fringe.resize((int(fw), int(fh)), Image.LANCZOS).save(out / "fringe.png", optimize=True)

seen, sheets = {}, {}
for p in sorted((src / "sheets").glob("*.png")):
    digest = hashlib.sha256(Image.open(p).convert("RGBA").tobytes()).hexdigest()
    if digest not in seen:
        seen[digest] = p.name
        shutil.copyfile(p, out / "sheets" / p.name)
    sheets[p.stem] = seen[digest][:-4]
meta["sheets"] = sheets
(out / "live.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
print(out, "unique sheets", len(seen), "of", len(sheets))
