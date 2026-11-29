"""pose02 표정 얼굴(눈·눈썹·입, blush는 뺨까지)을 pose01·pose03 몸에 그대로 복사한다.
pose01 손가락·pose03 펜은 각 포즈 원본 픽셀로 되돌린다. 2048x3072에서 작업, out에만 쓴다(덮어쓰지 않음).
사용: python unify_faces.py <cand_dir> <out_dir>
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

C, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
P = C / "seoyun-master-pose-v001"
EYES = [(916, 288, 1032, 392), (1048, 290, 1162, 392)]
MOUTH = [(990, 421, 1088, 486)]
CHEEKS = [(922, 388, 1012, 446), (1078, 388, 1162, 446)]
SRC = {  # pose02 기준 얼굴
    "neutral": P / "seoyun_office_pose02_neutral_d0.40_s11.png",
    "smile": P / "pose02_expr/seoyun_office_pose02_smile_s404.png",
    "laugh": P / "pose02_expr/seoyun_office_pose02_laugh_s404.png",
    "surprise": C / "seoyun-office-master-v002/surprise_alt/seoyun_office_pose02_surprise_A_mild_s404.png",
    "serious": P / "pose02_expr/seoyun_office_pose02_serious_s404.png",
    "blush": P / "pose02_expr/seoyun_office_pose02_blush_s404.png",
    "pout": P / "pose02_expr/seoyun_office_pose02_pout_s505.png",
    "sad": P / "pose02_expr/seoyun_office_pose02_sad_s505.png",
}
BODY = {
    "pose01": (C / "heroine-masters-v001/final_2048x3072/seoyun_office_pose01_neutral_v001.png",
               [(1034, 500), (1037, 482), (1044, 476), (1052, 479), (1060, 500)]),          # 손가락 끝
    "pose03": (P / "seoyun_office_pose03_neutral_d0.40_s11.png",
               [(1008, 500), (1011, 484), (1019, 475), (1031, 475), (1037, 484), (1041, 500)]),  # 펜 끝
    "pose02": (P / "seoyun_office_pose02_neutral_d0.40_s11.png", None),
}
log = {}
for pose, (body_p, occ) in BODY.items():
    body = Image.open(body_p).convert("RGBA")
    for name, src_p in SRC.items():
        op = OUT / f"seoyun_office_{pose}_{name}.png"
        if op.exists():
            print("건너뜀:", op.name); continue
        src = Image.open(src_p).convert("RGBA")
        if pose == "pose02":
            res = src.copy()
        else:
            m = Image.new("L", body.size, 0); d = ImageDraw.Draw(m)
            for b in EYES + MOUTH + (CHEEKS if name == "blush" else []):
                d.ellipse(b, fill=255)
            m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(4))
            res = Image.composite(src, body, m)
            om = Image.new("L", body.size, 0); ImageDraw.Draw(om).polygon(occ, fill=255)
            res = Image.composite(body, res, om.filter(ImageFilter.GaussianBlur(1.2)))
            res.putalpha(body.getchannel("A"))
        res.save(op)
        log[op.name] = {"body": str(body_p).replace("\\", "/"), "face_from": str(src_p).replace("\\", "/")}
        print("저장:", op.name)
json.dump(log, open(OUT / "_unify_log.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
