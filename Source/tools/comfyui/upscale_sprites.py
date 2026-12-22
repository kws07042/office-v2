# -*- coding: utf-8 -*-
"""폴더 안의 투명 입상 PNG를 한꺼번에 선명하게 맞춘다 (로컬 ComfyUI 사용, 다시 그리지 않음).

사용: python upscale_sprites.py <입력 폴더> <출력 폴더> [--native=832] [--edge=0.75] [--sharpen=0.45] [--solid=0.9] [--choke=0.3] [--fix=<json>] [--only=<이름 일부>,…]
--fix 는 {"파일이름": {"fill": "x0,y0,x1,y1;…", "clear": "…", "keep": "…"}}. 뚫린 구멍 메우기·흰 조각 지우기·건드리지 않기 자리.
결과: <출력 폴더>/game_1024x1536/<같은 이름>.png, <출력 폴더>/rig_1040x1560/<같은 이름>.png
원본은 바꾸지 않는다. 127.0.0.1:8188에서 실행 중인 ComfyUI에만 접속한다.
"""
import io
import json
import sys
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

from PIL import Image

URL = "http://127.0.0.1:8188"
SIZES = {"game_1024x1536": (1024, 1536), "rig_1040x1560": (1040, 1560)}


def http(path, data=None, ctype="application/json"):
    return urllib.request.urlopen(urllib.request.Request(URL + path, data=data, headers={"Content-Type": ctype} if data else {})).read()


def upload(p):
    b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{b}\r\nContent-Disposition: form-data; '
            f'name="image"; filename="up_{p.name}"\r\nContent-Type: image/png\r\n\r\n').encode() + p.read_bytes() + f"\r\n--{b}--\r\n".encode()
    return json.loads(http("/upload/image", body, "multipart/form-data; boundary=" + b))["name"]


def graph(name, native, edge, sharpen, solid, choke, fix):
    n = lambda t, **i: {"class_type": t, "inputs": i}
    wf = {"1": n("LoadImage", image=name),
          "2": n("HeroineUpscalePrep", image=["7", 0], mask=["7", 1], native_width=native, solid=solid),
          "5": n("HeroineOnWhite", image=["1", 0], mask=["1", 1]),
          "8": n("LoadBackgroundRemovalModel", bg_removal_name="toonout_anime.safetensors"),
          "6": n("RemoveBackground", bg_removal_model=["8", 0], image=["5", 0]),
          "7": n("HeroineMatteFix", on_white=["5", 0], mask=["1", 1], matte=["6", 0], min_area=12,
                 fill_regions=fix.get("fill", ""), clear_regions=fix.get("clear", ""), keep_regions=fix.get("keep", "")),
          "3": n("UpscaleModelLoader", model_name="RealESRGAN_x4plus_anime_6B.pth"),
          "4": n("ImageUpscaleWithModel", upscale_model=["3", 0], image=["2", 0])}
    for k, (d, (w, h)) in enumerate(SIZES.items()):
        wf[f"{10 + k}"] = n("HeroineUpscaleFinish", upscaled=["4", 0], rgb=["2", 0], alpha=["2", 1], width=w, height=h,
                            edge_smooth=edge, choke=choke, sharpen=sharpen)
        wf[f"{20 + k}"] = n("PreviewImage", images=[f"{10 + k}", 0])
    return wf


def main():
    opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--"))
    src, dst = [Path(a) for a in sys.argv[1:] if not a.startswith("--")]
    if src.resolve() == dst.resolve():
        sys.exit("입력과 출력 폴더가 같습니다.")
    fixes = json.loads(Path(opt["fix"]).read_text(encoding="utf-8")) if "fix" in opt else {}
    only = opt.get("only", "").split(",")
    jobs = []
    for p in sorted(src.glob("*.png")):
        if not any(o in p.name for o in only):
            continue
        wf = graph(upload(p), int(opt.get("native", 832)), float(opt.get("edge", 0.75)), float(opt.get("sharpen", 0.45)),
                   float(opt.get("solid", 0.9)), float(opt.get("choke", 0.3)), fixes.get(p.name, {}))
        jobs.append((p, json.loads(http("/prompt", json.dumps({"prompt": wf}).encode()))["prompt_id"]))
    for p, pid in jobs:
        while pid not in (h := json.loads(http("/history/" + pid))):
            time.sleep(0.5)
        if h[pid]["status"].get("status_str") == "error":
            sys.exit(p.name + ": " + json.dumps(h[pid]["status"], ensure_ascii=False)[:2000])
        for k, d in enumerate(SIZES):
            im = h[pid]["outputs"][f"{20 + k}"]["images"][0]
            png = http("/view?" + urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]}))
            (dst / d).mkdir(parents=True, exist_ok=True)
            x = Image.open(io.BytesIO(png)); x.load(); x.info.clear()   # 워크플로 메타데이터는 빼고 저장
            x.save(dst / d / p.name, optimize=True)
        print("ok", p.name, flush=True)


if __name__ == "__main__":
    main()
