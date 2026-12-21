# -*- coding: utf-8 -*-
"""게임 입상(1024x1536 투명 PNG)의 옷만 속옷으로 바꾸는 ComfyUI 화면용 워크플로를 만든다.

- 얼굴·머리·손·배경 바깥은 원본 픽셀을 그대로 쓰고, 「히로인 옷 영역 자동 마스크 (부위 분할)」 노드가 찾은 옷·신발 영역만
  Anima Turbo(LLLite 인페인트 + 원본 입상 IP-Adapter)로 다시 그린다. 옷 자리는 회색으로 지우고 그려서 옛 옷이 비치지 않는다.
- 자동 마스크 노드: Source/tools/comfyui/nodes/ComfyUI-HeroineClothesMask (See-through 부위 분할 + SAM ViT-B + DWPose).
- 속옷 디자인은 CharacterArt/character_art_09_INTIMATE_WEAR.md, 문구는 Docs/lingerie-sheet-prompts-v001.md를 따른다.
  노출 한도: 속옷이 다 가리고 비치지 않는다. 나체·노골적 자세 없음.
- 이 스크립트는 JSON 파일만 쓴다. ComfyUI를 실행하거나 모델을 받지 않는다.

사용: python -I build_underwear_workflow.py <object_info.json> <출력 폴더>
  object_info.json = 실행 중인 ComfyUI의 /object_info 응답(위젯 순서 확인용)
"""
import json
import os
import sys

STYLE = ("Japanese visual novel game sprite, same art style as the original image, thin clean uniform dark-brown outlines, "
         "anime cel shading with one soft shadow tone, small crisp highlights, smooth skin shading, warm clean finish, "
         "plain flat gray background")
LIMIT = ("underwear fully covers, opaque fabric with lining, not see-through, no nudity, "
         "adult woman, tasteful lingerie design sheet")

WHO = {
    "ria": {
        "ko": "강리아",
        "look": "adult woman aged 28, very long wavy blonde high ponytail, blue scrunchie, straight bangs, blue eyes, large breasts, slim waist",
        "sets": {
            "평소": "sky-blue cotton full-cup bra with thin white lace trim and a tiny bow at the center, matching sky-blue hipster briefs with a tiny bow",
            "특별한 날": "white lace balconette bra over a soft lining with small blue satin ribbons, matching white lace briefs with blue ribbons",
            "집": "navy sporty cotton bra, navy boy shorts with a white stripe band",
        },
    },
    "jihyun": {
        "ko": "백지현",
        "look": "adult woman aged 30, very long straight crimson hair down her back, side-parted bangs, reddish-brown eyes, sharp eyeliner, slim toned body",
        "sets": {
            "평소": "deep burgundy satin plunge bra with restrained lace only at the edges, perfectly matching burgundy high-cut briefs, no bows, no frills",
            "특별한 날": "black lace balconette bra over a soft lining, matching black lace briefs, elegant and minimal",
            "집": "ivory silk bra, matching ivory silk shorts-style briefs",
        },
    },
    "yujin": {
        "ko": "차유진",
        "look": "adult woman aged 27, silver-white bob, one gold hairpin, thin round metal glasses, amber eyes, curvy adult figure, very pale skin",
        "sets": {
            "평소": "soft peach cotton full-coverage bra with a tiny embroidered bow, matching peach cotton briefs",
            "특별한 날": "sage-green lace full-cup bra over a soft lining, matching sage-green briefs",
            "집": "heather-grey modal bra, matching heather-grey boy shorts",
        },
    },
    "seoyun": {
        "ko": "한서윤",
        "look": "adult woman aged 32, long wavy dark plum hair, half-lidded grey-lavender eyes, beauty mark under her left eye, wide hips, soft thighs",
        "sets": {
            "평소": "deep plum lace bra and briefs with lining, plum garter belt, black lace-band thigh-high stockings",
            "특별한 날": "black satin bra and briefs, black garter belt, black lace-band thigh-high stockings",
            "집": "lavender silk bra, matching lavender silk briefs",
        },
    },
}


def prompt(who, set_name):
    w = WHO[who]
    return ("1girl, solo, full body standing character sprite, facing viewer, " + w["look"] +
            ", wearing only underwear: " + w["sets"][set_name] +
            ", bare shoulders, bare arms, bare stomach, navel, " +
            ("stocking feet, no shoes, " if "thigh-high" in w["sets"][set_name] else "bare legs, barefoot, bare feet, no shoes, ") +
            "same pose as the original, " +
            LIMIT + ", " + STYLE)


WIDGET_TYPES = {"INT", "FLOAT", "STRING", "BOOLEAN", "COMBO"}


class Graph:
    def __init__(self, oi):
        self.oi = oi
        self.nodes, self.links, self.groups = [], [], []
        self.next_link = 1
        self.byid = {}

    def _inputs(self, ctype):
        info = self.oi[ctype]["input"]
        order = self.oi[ctype].get("input_order") or {s: list(info.get(s, {}).keys()) for s in ("required", "optional")}
        out = []
        for sec in ("required", "optional"):
            for name in order.get(sec, []):
                spec = info[sec][name]
                t = spec[0]
                is_widget = isinstance(t, list) or t in WIDGET_TYPES
                out.append((name, "COMBO" if isinstance(t, list) else t, is_widget))
        return out

    def add(self, nid, ctype, pos, title=None, w=None, size=(320, 120), **kw):
        """kw: 입력 이름 → 값(위젯) 또는 (노드id, 출력번호)(연결)."""
        node = {"id": nid, "type": ctype, "pos": list(pos), "size": list(size), "flags": {}, "order": len(self.nodes),
                "mode": 0, "inputs": [], "outputs": [], "properties": {"Node name for S&R": ctype}, "widgets_values": []}
        if title:
            node["title"] = title
        if ctype == "Note":
            node["widgets_values"] = [w]
            node["properties"] = {}
            node["color"], node["bgcolor"] = "#432", "#653"
            self.nodes.append(node); self.byid[nid] = node
            return node
        spec = self.oi[ctype]
        for name, t, is_widget in self._inputs(ctype):
            v = kw.get(name)
            if isinstance(v, tuple):
                node["inputs"].append({"name": name, "type": t, "link": None, "_src": v})
                continue
            if is_widget:
                if v is None:
                    v = self.oi[ctype]["input"].get("required", {}).get(name, [None, {}])
                    v = v[1].get("default") if len(v) > 1 and isinstance(v[1], dict) else None
                    if v is None and isinstance(self.oi[ctype]["input"]["required"][name][0], list):
                        v = self.oi[ctype]["input"]["required"][name][0][0]
                node["widgets_values"].append(v)
                if name == "seed":
                    node["widgets_values"].append("randomize")
                if ctype == "LoadImage" and name == "image":
                    node["widgets_values"].append("image")
            else:
                node["inputs"].append({"name": name, "type": t, "link": None})
        for i, (t, n) in enumerate(zip(spec["output"], spec["output_name"])):
            node["outputs"].append({"name": n, "type": t, "links": [], "slot_index": i})
        self.nodes.append(node); self.byid[nid] = node
        return node

    def wire(self):
        for node in self.nodes:
            for slot, inp in enumerate(node["inputs"]):
                src = inp.pop("_src", None)
                if not src:
                    continue
                sid, sslot = src
                s = self.byid[sid]
                lid = self.next_link; self.next_link += 1
                t = s["outputs"][sslot]["type"]
                self.links.append([lid, sid, sslot, node["id"], slot, t])
                s["outputs"][sslot]["links"].append(lid)
                inp["link"] = lid

    def group(self, title, x, y, w, h, color):
        self.groups.append({"id": len(self.groups) + 1, "title": title, "bounding": [x, y, w, h], "color": color,
                            "font_size": 24, "flags": {}})

    def dump(self):
        self.wire()
        return {"id": "office-v2-underwear-sprite", "revision": 0, "last_node_id": max(self.byid),
                "last_link_id": self.next_link - 1, "nodes": self.nodes, "links": self.links, "groups": self.groups,
                "config": {}, "extra": {"ds": {"scale": 0.6, "offset": [40, 60]}}, "version": 0.4}


def note_text(who):
    w = WHO[who]
    lines = [
        "■ 속옷 입상 만들기 — " + w["ko"],
        "",
        "1) ① 칸에 게임 입상을 고른다 (Source/game/images/characters/<인물>/*.png, 1024×1536 투명 PNG).",
        "2) 「Queue」(실행). 옷·구두·사원증은 자동으로 찾는다. 얼굴·머리카락·손은 원본 그대로 남는다.",
        "3) 「마스크 확인」 미리보기: 흰 곳이 새로 그린 곳.",
        "   · 머리카락 가장자리가 흰색이면 자동 마스크 칸 hair_edge 높이기(6), 옷이 머리 쪽에 남으면 낮추기(2).",
        "   · 손가락이 흰색이면 skin_tol 높이기(13), 살색 옷 조각이 검으면 낮추기(8).",
        "   · 옛 옷 테두리가 남으면 edge 높이기(24).",
        "4) 결과: output/underwear/" + who + "_*.png (투명 PNG). 「생성 원본」 미리보기는 합성 전 그림.",
        "",
        "■ 조절",
        "· 다시 그리는 세기(KSampler denoise): 1.0 기본. 몸 윤곽이 많이 달라지면 0.9.",
        "· 처음 실행할 때 부위 분할 모델(models/sams/l2d_sam_iter2, 1.3GB)과 SAM을 불러와 20초쯤 더 걸린다.",
        "· 화풍 잡기(IP-Adapter strength): 0.3 기본. 색이 원본에서 멀어지면 0.4.",
        "· 시드(seed)를 바꿔 여러 장 뽑고 고른다.",
        "",
        "■ 다른 세트로 바꾸려면 「속옷 문구」 칸의 'wearing only underwear:' 뒤를 아래로 바꾼다",
    ]
    for k, v in w["sets"].items():
        lines.append("· " + k + ": " + v)
    lines += [
        "",
        "■ 지킬 것 (character_art_09_INTIMATE_WEAR.md)",
        "· 속옷이 다 가리고 비치지 않는다. 나체·노골적 자세는 만들지 않는다.",
        "· 결과는 후보다. 검수·승인 전에는 게임에 넣지 않는다.",
    ]
    return "\n".join(lines)


def build(oi, who, image_name):
    g = Graph(oi)
    C = lambda n, i=0: (n, i)
    # 모델
    g.add(1, "UNETLoader", (40, 520), "Anima Turbo 1.1", unet_name="anima-turbo-v1.1.safetensors", weight_dtype="default")
    g.add(2, "CLIPLoader", (40, 660), "글 인코더", clip_name="qwen_3_06b_base.safetensors", type="stable_diffusion", device="default")
    g.add(3, "VAELoader", (40, 820), "VAE", vae_name="qwen_image_vae.safetensors")
    g.add(4, "AnimaIPAdapterLoader", (40, 940), "화풍 어댑터", ip_adapter_name="anima-ria-ip-adapter.safetensors", auto_download=False)
    g.add(16, "ModelPatchLoader", (40, 1080), "인페인트 보조", name="anima-lllite-inpainting-v2.safetensors")
    g.add(25, "LoadBackgroundRemovalModel", (40, 1200), "누끼 모델", bg_removal_name="toonout_anime.safetensors")
    # 입력
    g.add(5, "LoadImage", (40, 60), "① 게임 입상", size=(300, 400), image=image_name)
    # 마스크 (6: 0=다시 그릴 곳, 1=합성 세기, 2=옷만)
    g.add(6, "HeroineClothesMask", (360, 60), "② 옷 영역 자동 마스크 (부위 분할)", size=(320, 200), image=C(5), mask=C(5, 1),
          skin_tol=10.0, hair_edge=4, edge=16)
    g.add(7, "InvertMask", (700, 60), "원본 몸 영역", mask=C(5, 1))
    g.add(10, "MaskToImage", (700, 160), None, mask=C(6, 1))
    g.add(37, "PreviewImage", (1040, 60), "마스크 확인", size=(260, 380), images=C(10))
    # 회색 바탕 원본
    g.add(13, "EmptyImage", (700, 800), "회색 바탕 1024×1536", width=1024, height=1536, batch_size=1, color=8421504)
    g.add(14, "ImageCompositeMasked", (700, 980), "원본을 회색 바탕에", destination=C(13), source=C(5), x=0, y=0, resize_source=False, mask=C(7))
    g.add(38, "ImageCompositeMasked", (700, 1160), "옷 자리 회색으로 지우기", destination=C(14), source=C(13), x=0, y=0, resize_source=False, mask=C(6, 0))
    # 생성
    g.add(15, "AnimaIPAdapterApply", (1340, 520), "화풍 잡기 (원본 입상)", model=C(1), ip_adapter=C(4), ref_image=C(14), strength=0.3,
          ref_image_size=512, siglip_layer=-1, ip_cfg_scale=4.0, ip_cfg_separate=False, gray_null=False, use_lora=True)
    g.add(17, "AnimaLLLiteApply", (1340, 800), "인페인트 적용", model=C(15), model_patch=C(16), image=C(38), strength=1.0,
          start_percent=0.0, end_percent=1.0, mask=C(6, 0))
    g.add(18, "CLIPTextEncode", (1340, 60), "속옷 문구", size=(420, 300), text=prompt(who, "평소"), clip=C(2))
    g.add(19, "CLIPTextEncode", (1340, 390), "빈 반대 문구 (터보는 cfg 1)", size=(420, 80), text="", clip=C(2))
    g.add(20, "VAEEncode", (1340, 1000), None, pixels=C(38), vae=C(3))
    g.add(21, "SetLatentNoiseMask", (1340, 1080), None, samples=C(20), mask=C(6, 0))
    g.add(22, "KSampler", (1800, 60), "다시 그리기", size=(320, 300), model=C(17), seed=20261221, steps=10, cfg=1.0,
          sampler_name="euler", scheduler="simple", positive=C(18), negative=C(19), latent_image=C(21), denoise=1.0)
    g.add(23, "VAEDecode", (1800, 400), None, samples=C(22), vae=C(3))
    g.add(36, "PreviewImage", (2160, 60), "생성 원본", size=(260, 380), images=C(23))
    # 합성·누끼
    g.add(24, "ImageCompositeMasked", (1800, 500), "옷 자리만 바꿔 넣기", destination=C(14), source=C(23), x=0, y=0, resize_source=False, mask=C(6, 1))
    g.add(26, "RemoveBackground", (1800, 680), "새 실루엣", bg_removal_model=C(25), image=C(24))
    g.add(27, "HeroineCutoutClean", (1800, 780), "누끼 정리", image=C(24), mask=C(26), alpha_cutoff=0.06, alpha_solid=0.94,
          island_min=0.01, defringe=True, bg_key=0.04)
    g.add(28, "SplitImageWithAlpha", (1800, 1000), None, image=C(27))
    g.add(29, "InvertMask", (1800, 1100), None, mask=C(28, 1))
    g.add(30, "MaskComposite", (2160, 500), "옷 밖은 원본 알파", destination=C(7), source=C(6, 1), x=0, y=0, operation="subtract")
    g.add(31, "MaskComposite", (2160, 670), "옷 자리는 새 알파", destination=C(29), source=C(6, 1), x=0, y=0, operation="multiply")
    g.add(32, "MaskComposite", (2160, 840), "알파 합치기", destination=C(30), source=C(31), x=0, y=0, operation="add")
    g.add(34, "HeroineCutoutClean", (2160, 1010), "투명 PNG · 떠 있는 조각·옅은 얼룩 지우기", image=C(24), mask=C(32),
          alpha_cutoff=0.1, alpha_solid=0.97, island_min=0.002, defringe=False, bg_key=0.0)
    g.add(35, "SaveImage", (2480, 60), "저장", size=(320, 480), images=C(34), filename_prefix="underwear/" + who + "_everyday")
    g.add(40, "Note", (2480, 580), "사용법", size=(560, 640), w=note_text(who))
    g.group("1. 입상 넣기 · 옷 자동 찾기", 20, 0, 1300, 480, "#3f789e")
    g.group("2. 모델", 20, 480, 340, 860, "#444")
    g.group("회색 바탕 준비", 680, 780, 340, 560, "#444")
    g.group("3. 속옷 그리기", 1320, 0, 820, 1200, "#8A8")
    g.group("4. 원본에 합치고 저장", 1780, 470, 680, 760, "#a1309b")
    return g.dump()


def main():
    oi = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for who, w in WHO.items():
        wf = build(oi, who, "uw_%s_office_pose01_neutral.png" % who)
        p = os.path.join(out, "속옷 입상 - %s.json" % w["ko"])
        with open(p, "w", encoding="utf-8") as f:
            json.dump(wf, f, ensure_ascii=False, indent=1)
        print(p)


if __name__ == "__main__":
    main()
