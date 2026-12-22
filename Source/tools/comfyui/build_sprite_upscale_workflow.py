# -*- coding: utf-8 -*-
"""투명 입상을 리깅 입상과 같은 선명도·크기로 맞추는 ComfyUI 화면용 워크플로를 만든다.

다시 그리지 않는다(KSampler·VAE 없음). 노드: nodes/ComfyUI-HeroineUpscale + 기본 업스케일 노드.
이 스크립트는 JSON 파일만 쓴다. ComfyUI를 실행하거나 모델을 받지 않는다.

사용: python build_sprite_upscale_workflow.py <object_info.json> <출력 폴더>
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_underwear_workflow import Graph  # noqa: E402

MODEL = "RealESRGAN_x4plus_anime_6B.pth"
NOTE = """■ 입상 선명하게 맞추기 (다시 그리지 않음)

1) ① 칸에 투명 PNG 입상을 고른다.
2) 「Queue」(실행).
3) 결과: output/sprite_upscale/ 폴더
   · game_… = 1024×1536 (게임 입상 크기)
   · rig_… = 1040×1560 (리깅 캔버스 크기)

눈썹·눈매·안경테 위치는 바뀌지 않는다. 선 번짐과 알갱이만 없앤다.

■ 조절
· native_width: 늘리기 전 원래 폭. 832×1248을 늘린 그림이면 832. 처음부터 1024로 그린 그림이면 0.
· edge_smooth: 외곽선 계단 펴기. 가는 머리카락이 끊기면 낮추기(0.5).
· fill_regions: 옷의 흰 광택이 뚫려 있으면 그 자리를 x0,y0,x1,y1 로 적는다. 머리카락 틈은 넣지 않는다.
· clear_regions: 남은 흰 배경 조각을 지울 자리. keep_regions: 흰 장식처럼 지키고 싶은 자리.
· choke: 어두운 배경에서 외곽에 테가 보이면 올리기.
· sharpen: 선 옆에 흰 테가 보이면 낮추기.
· 여러 장을 한꺼번에 하려면 Source/tools/comfyui/upscale_sprites.py를 쓴다."""


def build(oi, image):
    g = Graph(oi)
    C = lambda n, s=0: (n, s)
    g.add(1, "LoadImage", (-680, 60), "① 투명 입상", size=(320, 480), image=image)
    g.add(2, "HeroineUpscalePrep", (20, 60), "② 원래 크기로 되돌리기", size=(320, 110), image=C(12), mask=C(12, 1), native_width=832, solid=0.9)
    g.add(10, "HeroineOnWhite", (-320, 60), "누끼 1 · 흰 바탕", size=(300, 60), image=C(1), mask=C(1, 1))
    g.add(13, "LoadBackgroundRemovalModel", (-320, 170), "누끼 모델", size=(300, 80), bg_removal_name="toonout_anime.safetensors")
    g.add(11, "RemoveBackground", (-320, 300), "누끼 2 · 배경 찾기", size=(300, 60), bg_removal_model=C(13), image=C(10))
    g.add(12, "HeroineMatteFix", (-320, 410), "누끼 3 · 갇힌 배경 지우기", size=(300, 190), on_white=C(10), mask=C(1, 1), matte=C(11), min_area=12, fill_regions="",
          clear_regions="", keep_regions="")
    g.add(3, "UpscaleModelLoader", (20, 260), "애니 전용 업스케일러", size=(320, 80), model_name=MODEL)
    g.add(4, "ImageUpscaleWithModel", (20, 400), "③ 4배로 선 되살리기", size=(320, 80), upscale_model=C(3), image=C(2))
    for nid, x_y, title, w, h, pre in ((5, 60, "④ 게임 입상 1024×1536", 1024, 1536, "game"), (6, 330, "④ 리깅 캔버스 1040×1560", 1040, 1560, "rig")):
        g.add(nid, "HeroineUpscaleFinish", (380, x_y), title, size=(320, 230), upscaled=C(4), rgb=C(2), alpha=C(2, 1),
              width=w, height=h, edge_smooth=0.75, choke=0.3, sharpen=0.45)
        g.add(nid + 2, "SaveImage", (740 + (nid - 5) * 340, 60), "저장 · " + title[2:], size=(320, 480), images=C(nid),
              filename_prefix="sprite_upscale/" + pre)
    g.add(9, "Note", (-680, 640), "사용법", size=(680, 420), w=NOTE)
    d = g.dump()
    d["id"] = "office-v2-sprite-upscale"
    return d


if __name__ == "__main__":
    oi = json.load(open(sys.argv[1], encoding="utf-8"))
    os.makedirs(sys.argv[2], exist_ok=True)
    p = os.path.join(sys.argv[2], "입상 선명하게 맞추기.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(build(oi, sys.argv[3] if len(sys.argv) > 3 else "up_ria_office_pose01_everyday.png"), f, ensure_ascii=False, indent=1)
    print(p)
