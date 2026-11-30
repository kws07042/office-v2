"""히로인별 설정. 환경변수 HEROINE_CFG에 JSON 파일 경로를 주면 그 값을 쓰고, 없으면 서윤 기본값.
좌표는 모두 그 히로인 마스터 2048x3072(heroine-masters-v001/final_2048x3072) 기준.
"""
import json
import os

DEFAULT = {
    "who": "seoyun",
    "char": "Han Seoyun, adult woman, long wavy dark plum hair with pink inner hair, half-lidded gentle blue eyes, mature calm face",
    "outfit": "lavender office blouse with rolled-up sleeves, teal lanyard with blank white ID card, black belt, navy pencil skirt",
    "ref": "seoyun_master_ref_gray.png",          # ComfyUI input 폴더의 마스터(#808080 배경) 그림
    "master": "CharacterArt/candidates/heroine-masters-v001/final_2048x3072/seoyun_office_pose01_neutral_v001.png",
    "eyes": [[916, 288, 1032, 392], [1048, 290, 1162, 392]],
    "mouth": [[990, 421, 1088, 486]],
    "cheeks": [[922, 388, 1012, 446], [1078, 388, 1162, 446]],
    "mole": [1130, 399],                            # 없으면 null
    "face_box": [916, 288, 1162, 486],              # 표정 크롭 기준(눈~입 전체)
}
CFG = dict(DEFAULT)
if os.environ.get("HEROINE_CFG"):
    with open(os.environ["HEROINE_CFG"], encoding="utf-8") as f:
        CFG.update(json.load(f))
WHO = CFG["who"]
EYES = [tuple(b) for b in CFG["eyes"]]
MOUTH = [tuple(b) for b in CFG["mouth"]]
CHEEKS = [tuple(b) for b in CFG["cheeks"]]
MOLE = tuple(CFG["mole"]) if CFG.get("mole") else None
FACE_BOX = tuple(CFG["face_box"])
KEEP_RINGS = [tuple(b) for b in CFG.get("keep_rings", [])]   # 안경테 등: [x0,y0,x1,y1,띠두께] 타원 띠 안의 어두운 선만 원본 유지
KEEP_RECTS = [tuple(b) for b in CFG.get("keep_rects", [])]   # [x0,y0,x1,y1] 사각형 안의 어두운 선만 원본 유지


def keep_mask(base_rgb):
    """원본에서 다시 그리면 안 되는 가는 선(안경테 등) 마스크. 설정이 없으면 None."""
    if not (KEEP_RINGS or KEEP_RECTS):
        return None
    from PIL import Image, ImageDraw, ImageFilter
    band = Image.new("L", base_rgb.size, 0); d = ImageDraw.Draw(band)
    for x0, y0, x1, y1, w in KEEP_RINGS:
        d.ellipse((x0, y0, x1, y1), outline=255, width=int(w))
    for x0, y0, x1, y1 in KEEP_RECTS:
        d.rectangle((x0, y0, x1, y1), fill=255)
    dark = base_rgb.convert("L").point(lambda v: 255 if v < 120 else 0)
    from PIL import ImageChops
    return ImageChops.multiply(band, dark).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
