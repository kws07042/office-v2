"""기준 포즈의 표정 얼굴(눈·눈썹·입, blush는 뺨까지)을 다른 포즈 몸에 그대로 복사한다.
손가락·펜처럼 얼굴 앞을 가리는 것은 각 포즈 원본 픽셀로 되돌린다. 2048x3072에서 작업, out에만 쓴다(덮어쓰지 않음).
마스크 좌표는 heroine_cfg(HEROINE_CFG)에서 읽는다.
사용: python unify_faces.py <spec.json> <out_dir>
spec.json 예:
  {"src":    {"neutral": "경로", "smile": "경로", ...},            # 기준 포즈 표정 8종(2048 원본)
   "bodies": {"pose01": ["몸 경로", [[x,y],...] 또는 null], ...}}  # null이면 가리는 것 없음
   기준 포즈 자신은 bodies에 ["SOURCE", null]로 두면 src를 그대로 저장한다.
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
from heroine_cfg import WHO, EYES, MOUTH, CHEEKS, keep_mask

spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
log_p = OUT / "_unify_log.json"
log = json.loads(log_p.read_text(encoding="utf-8")) if log_p.exists() else {}
for pose, (body_p, occ) in spec["bodies"].items():
    body = None if body_p == "SOURCE" else Image.open(body_p).convert("RGBA")
    for name, src_p in spec["src"].items():
        op = OUT / f"{WHO}_office_{pose}_{name}.png"
        if op.exists():
            print("건너뜀:", op.name); continue
        src = Image.open(src_p).convert("RGBA")
        if body is None:
            res = src.copy()
        else:
            m = Image.new("L", body.size, 0); d = ImageDraw.Draw(m)
            for b in EYES + MOUTH + (CHEEKS if name == "blush" else []):
                d.ellipse(b, fill=255)
            m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(4))
            res = Image.composite(src, body, m)
            if occ:
                om = Image.new("L", body.size, 0); ImageDraw.Draw(om).polygon([tuple(p) for p in occ], fill=255)
                res = Image.composite(body, res, om.filter(ImageFilter.GaussianBlur(1.2)))
            km = keep_mask(body.convert("RGB"))
            if km is not None:
                res = Image.composite(body, res, km)
            res.putalpha(body.getchannel("A"))
        res.save(op)
        log[op.name] = {"body": str(body_p).replace("\\", "/"), "face_from": str(src_p).replace("\\", "/")}
        print("저장:", op.name)
log_p.write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
