"""20장 3324×4992 일괄(2026-12-14): 1662본 → upscale2(2배) → detail_redraw(약하게 세부 다시 그리기).
얼굴·명찰 보호 상자는 1662 좌표로 적고 2배 해서 넘긴다(격자 그림으로 눈으로 잡은 값).
사용: python -I -X utf8 run_detail20.py <1662_dir> <work_dir> <out_dir> --den=0.3
"""
import os, sys, glob, subprocess
src, work, out = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--"))
den = opt.get("den", "0.3")
PY = sys.executable; T = os.path.dirname(os.path.abspath(__file__))
TAGS = {
    "ria": "1girl, solo, long hair, wavy hair, light brown blonde hair, ponytail, blue scrunchie, blue eyes",
    "jihyun": "1girl, solo, very long hair, wavy hair, crimson hair, dark red hair, red eyes",
    "yujin": "1girl, solo, short hair, bob cut, grey hair, hairclip, brown eyes, round glasses",
    "seoyun": "1girl, solo, very long hair, wavy hair, black hair, blue eyes, mole under eye",
}
OUTFIT = {
    "ria_casual": "cream cable knit sweater, denim skirt, pantyhose, white sneakers",
    "ria_office": "white collared shirt, blue lanyard, id card, black pencil skirt, pantyhose, black heels",
    "jihyun_casual": "beige trench coat, red knit sweater, long dark red skirt, brown boots",
    "jihyun_office": "black blazer, dark red collared shirt, blue lanyard, id card, black pencil skirt, pantyhose",
    "yujin_casual": "olive cable knit cardigan, white collared shirt, brown pleated long skirt, white socks, loafers",
    "yujin_office": "beige knit cardigan, white collared shirt, lanyard, id card, black pencil skirt, pantyhose",
    "seoyun_casual": "beige knit cardigan, grey ribbed long dress, white sneakers",
    "seoyun_office": "lavender collared shirt, lanyard, id card, black belt, black pencil skirt, garter stockings",
}
FACE = {"ria": (730, 300, 1000, 540), "jihyun": (740, 210, 1010, 460), "yujin": (720, 200, 1010, 470), "seoyun": (730, 190, 1000, 460)}
BADGE = {
    "ria_office_pose01": (750, 855, 875, 1000), "ria_office_pose02": (750, 855, 880, 1005), "ria_office_pose03": (730, 845, 850, 990),
    "jihyun_office_pose01": (840, 680, 950, 820), "jihyun_office_pose03": (840, 645, 950, 785),
    "yujin_office_pose01": (790, 825, 905, 970), "yujin_office_pose02": (790, 825, 905, 970), "yujin_office_pose03": (790, 825, 905, 970),
    "seoyun_office_pose01": (775, 715, 895, 860), "seoyun_office_pose02": (765, 705, 885, 850), "seoyun_office_pose03": (775, 715, 895, 860),
}
up_dir = os.path.join(work, "x2")
subprocess.run([PY, "-I", "-X", "utf8", os.path.join(T, "upscale2.py"), src, up_dir, "--tw=3324", "--th=4992"], check=True)
for f in sorted(glob.glob(os.path.join(up_dir, "*", "*.png"))):
    rel = os.path.relpath(f, up_dir); dst = os.path.join(out, rel)
    if os.path.exists(dst): print("이미 있음", rel); continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    stem = os.path.basename(f).split("_", 2)[2].replace("_neutral.png", "")  # ria_casual_pose01
    who, kind = stem.split("_")[0], "_".join(stem.split("_")[:2])
    boxes = [FACE[who]] + ([BADGE[stem]] if stem in BADGE else [])
    args = [PY, "-I", "-X", "utf8", os.path.join(T, "detail_redraw.py"), f, dst, TAGS[who] + ", " + OUTFIT[kind], "--den=" + den, "--facew=0.25"]
    args += ["--face=" + ",".join(str(v * 2) for v in b) for b in boxes]
    subprocess.run(args, check=True)
    print("완료", rel, flush=True)
print("DONE")
