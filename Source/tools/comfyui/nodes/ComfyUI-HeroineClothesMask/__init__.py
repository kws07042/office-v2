# -*- coding: utf-8 -*-
"""히로인 입상 옷 영역 자동 마스크.

1. See-through 부위 분할 모델(SAM-HQ ViT-H 미세조정, Apache-2.0,
   models/sams/l2d_sam_iter2/checkpoint-18000.pt)로 머리카락·얼굴·목·상의·하의·스타킹·신발 등 19부위를 나눈다.
   실행 코드는 ./l2d_parser (원본 shitagaki-lab/see-through 의 필요한 파일만 복사). torch.load(weights_only=True)로만 연다.
2. 이미 설치된 DWPose(models/pose_estimation/dw-ll_ucoco_384.onnx)로 손목·손가락·발목 위치를 찾고,
   메타 SAM 1 ViT-B(models/sams/sam_vit_b_01ec64.pth) 자동 조각으로 손 모양을 딴다.
3. 옷 = 몸 − (머리카락·얼굴·목·눈·귀·머리 장식) − 손.
   머리카락 경계 몇 px 는 주변 머리색/옷 색과 비교해 다듬는다. 손은 손목 근처의 피부색 덩어리로 지킨다.
   발목 아래(신발)는 모두 다시 그린다.
"""
import logging
import os
import sys

import cv2
import numpy as np
import torch

_pose_sessions = {}
_parsers = {}
_sam = {}

PARTS = ['hair', 'headwear', 'face', 'eyes', 'eyewear', 'ears', 'earwear', 'nose', 'mouth', 'neck', 'neckwear',
         'topwear', 'handwear', 'bottomwear', 'legwear', 'footwear', 'tail', 'wings', 'objects']
KEEP = ['hair', 'headwear', 'face', 'eyes', 'eyewear', 'ears', 'earwear', 'nose', 'mouth', 'neck', 'tail', 'wings']


# ---------------------------------------------------------------- 모델
def pose(rgb, model_path):
    """rgb: float32 0~1 (H,W,3). 반환: (133,2) 좌표, (133,) 신뢰도."""
    import onnxruntime as ort
    if model_path not in _pose_sessions:
        _pose_sessions[model_path] = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])
    h, w = rgb.shape[:2]
    center = np.array((w / 2, h / 2))
    scale = 1.25 * max(w, h * (288 / 384)) / 288
    origin = center - np.array((144, 192)) * scale
    m = np.float32([[scale, 0, origin[0]], [0, scale, origin[1]]])
    bgr = cv2.warpAffine(rgb[..., ::-1], m, (288, 384), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP,
                         borderValue=(0.5, 0.5, 0.5))
    x = (bgr * 255 - np.float32((123.675, 116.28, 103.53))) / np.float32((58.395, 57.12, 57.375))
    sx, sy = _pose_sessions[model_path].run(None, {"input": np.ascontiguousarray(x.transpose(2, 0, 1)[None])})
    pts = np.stack((sx[0].argmax(-1), sy[0].argmax(-1)), axis=-1) * (scale / 2) + origin
    conf = np.minimum(sx[0].max(-1), sy[0].max(-1))
    return pts, conf


def sam_segments(u8, sam_path, points_per_side=48):
    """메타 SAM 1 ViT-B 자동 조각 (손 찾기용)."""
    from segment_anything import SamAutomaticMaskGenerator, sam_model_registry
    if sam_path not in _sam:
        model = sam_model_registry["vit_b"]()
        model.load_state_dict(torch.load(sam_path, map_location="cpu", weights_only=True))
        model.to("cuda" if torch.cuda.is_available() else "cpu").eval()
        _sam[sam_path] = model
    gen = SamAutomaticMaskGenerator(_sam[sam_path], points_per_side=points_per_side, pred_iou_thresh=0.8,
                                    stability_score_thresh=0.85, min_mask_region_area=50)
    with torch.inference_mode():
        return [s["segmentation"] for s in gen.generate(u8)]


def parse_parts(u8_rgb, ckpt_path):
    """u8_rgb: (H,W,3) uint8, 흰 바탕에 얹은 입상. 반환: (19,H,W) float32 로짓."""
    if ckpt_path not in _parsers:
        here = os.path.dirname(os.path.abspath(__file__))
        if here not in sys.path:
            sys.path.insert(0, here)
        from l2d_parser.semanticsam import SemanticSam
        model = SemanticSam(class_num=len(PARTS))
        sd = torch.load(ckpt_path, map_location="cpu", weights_only=True)
        r = model.load_state_dict(sd, strict=False)
        if r.missing_keys or r.unexpected_keys:
            raise RuntimeError("부위 분할 모델 키가 맞지 않음: %d 없음, %d 남음" % (len(r.missing_keys), len(r.unexpected_keys)))
        dev = "cuda" if torch.cuda.is_available() else "cpu"
        model = model.to(dev, torch.bfloat16 if dev == "cuda" else torch.float32).eval()
        _parsers[ckpt_path] = model
    with torch.inference_mode():
        return _parsers[ckpt_path].inference(u8_rgb)[0].float().cpu().numpy()


# ---------------------------------------------------------------- 도우미
def _lab(rgb):
    lab = cv2.cvtColor(np.clip(rgb, 0, 1).astype(np.float32), cv2.COLOR_RGB2LAB)
    return lab * np.float32((0.4, 1.5, 1.5))     # 밝기보다 색상 차이를 크게 본다


def _palette(samples, k):
    samples = samples.astype(np.float32)
    k = max(1, min(k, len(samples) // 30))
    cv2.setRNGSeed(12345)   # 같은 그림이면 항상 같은 결과
    _, _, c = cv2.kmeans(samples, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.5), 3,
                         cv2.KMEANS_PP_CENTERS)
    return c


def _pal_min(lab, pal):
    return np.min(np.stack([np.linalg.norm(lab - c, axis=-1) for c in pal]), axis=0)


def _sub(m, n=20000):
    return max(1, int(m.sum() // n))


def _disk(r):
    r = max(int(r), 1)
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def _fill_small_holes(mask, max_area):
    inv = (~mask).astype(np.uint8)
    n, lb, st, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    out = mask.copy()
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] <= max_area:
            out[lb == i] = True
    return out


def _remove_small(mask, min_area):
    n, lb, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool)
    keep[1:] = st[1:, cv2.CC_STAT_AREA] >= min_area
    return keep[lb]


# ---------------------------------------------------------------- 옷 영역
def clothes_mask(rgb, alpha, pose_path, parser_path, skin_tol=10.0, hair_edge=4, debug=None, sam_path=None, hand_max=0.04):
    """rgb (H,W,3) 0~1, alpha (H,W) 0~1 → 다시 그릴 옷 영역 (H,W) bool."""
    h, w = alpha.shape
    body = alpha > 0.5
    yy, xx = np.mgrid[0:h, 0:w]
    white = rgb * alpha[..., None] + (1 - alpha[..., None])
    logits = parse_parts((np.clip(white, 0, 1) * 255).astype(np.uint8), parser_path)
    part = logits.argmax(0)                    # 확신이 낮은 픽셀도 가장 그럴듯한 부위로
    keep_ids = [PARTS.index(k) for k in KEEP]
    keep = np.isin(part, keep_ids) & body
    hair = (part == PARTS.index("hair")) & body
    face = (part == PARTS.index("face")) & body
    lab = _lab(rgb)

    flat = (rgb * alpha[..., None] + 0.5 * (1 - alpha[..., None])).astype(np.float32)
    pts, conf = pose(flat, pose_path)
    fpts = pts[23:91]
    eye_w = float(np.linalg.norm(fpts[36] - fpts[45])) if conf[[59, 68]].min() > 0.1 else 0.06 * h
    eye_w = float(np.clip(eye_w, 0.02 * h, 0.1 * h))

    # 1) 머리카락 경계 다듬기: 경계 ±hair_edge px 만 주변 머리색과 옷 색 중 가까운 쪽으로
    if hair.sum() > 200 and hair_edge > 0:
        hair_core = cv2.erode(hair.astype(np.uint8), _disk(3)).astype(bool)
        cl_core = cv2.erode((body & ~keep).astype(np.uint8), _disk(3)).astype(bool)
        near = cv2.dilate(hair.astype(np.uint8), _disk(hair_edge + 16)).astype(bool)
        hs, cs = hair_core & near, cl_core & near
        if hs.sum() > 100 and cs.sum() > 100:
            hp = _palette(lab[hs][:: _sub(hs)], 5)
            cp = _palette(lab[cs][:: _sub(cs)], 6)
            band = (cv2.dilate(hair.astype(np.uint8), _disk(hair_edge)).astype(bool)
                    & ~cv2.erode(hair.astype(np.uint8), _disk(hair_edge)).astype(bool) & body & ~face)
            dh, dc = _pal_min(lab, hp), _pal_min(lab, cp)
            hair = (hair & ~band) | (band & (dh < dc))
            hair = cv2.morphologyEx(hair.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
            hair |= hair_core
        keep = (keep & (part != PARTS.index("hair"))) | hair

    # 머리카락으로 잘못 본 옷 조각 버리기: 큰 머리 덩어리와 떨어진 작은 '머리카락' 섬은 옷
    n_h, lb_h, st_h, _ = cv2.connectedComponentsWithStats(hair.astype(np.uint8), connectivity=8)
    if n_h > 2:
        main = 1 + int(np.argmax(st_h[1:, cv2.CC_STAT_AREA]))
        near_main = cv2.dilate((lb_h == main).astype(np.uint8), _disk(eye_w * 2)).astype(bool)
        for i in range(1, n_h):
            if i == main:
                continue
            comp = lb_h == i
            if not (comp & near_main).any():
                hair &= ~comp
                keep &= ~comp

    # 2) 손: (가) 분할 모델이 본 손·팔 중 살색 덩어리 ∪ (나) SAM 조각 중 손 점에 닿는 살색 조각
    hands = np.zeros((h, w), bool)
    nb = int(body.sum())
    anchor = np.zeros((h, w), np.uint8)       # 손목·손가락 점 둘레
    hand_zone = np.zeros((h, w), np.uint8)    # 손마다 손가락 점의 볼록 껍질
    for wrist, base in ((9, 91), (10, 112)):
        ids = [i for i in range(base, base + 21) if conf[i] > 0.25]
        if len(ids) >= 6:
            hull = cv2.convexHull(np.round(pts[ids + ([wrist] if conf[wrist] > 0.2 else [])]).astype(np.int32))
            cv2.fillConvexPoly(hand_zone, hull, 1)
        elif conf[wrist] > 0.2:
            cv2.circle(hand_zone, (int(pts[wrist][0]), int(pts[wrist][1])), int(eye_w * 0.9), 1, -1)
    for i in [9, 10] + list(range(91, 133)):
        if conf[i] > 0.1:
            cv2.circle(anchor, (int(pts[i][0]), int(pts[i][1])), int(eye_w * 0.6), 1, -1)
    anchor = anchor.astype(bool)
    hand_zone = cv2.dilate(hand_zone, _disk(eye_w * 0.35)).astype(bool)
    fs = cv2.erode(face.astype(np.uint8), _disk(4)).astype(bool)
    if anchor.any() and fs.sum() > 100:
        fl = lab[fs]
        ref = np.median(fl, axis=0)
        fl = fl[np.linalg.norm(fl - ref, axis=1) < 12]
        # 그늘진 살색: 목(분할 모델) 중 살빛 색조인 픽셀
        nk = cv2.erode(((part == PARTS.index("neck")) & body).astype(np.uint8), _disk(2)).astype(bool)
        nl = lab[nk]
        if len(nl):
            ch = np.hypot(nl[:, 1], nl[:, 2]) / 1.5
            hue = np.degrees(np.arctan2(nl[:, 2], nl[:, 1]))
            nl = nl[(ch > 8) & (hue > 15) & (hue < 65)]
            if len(nl) > 60:
                fl = np.concatenate([fl, nl[:: max(1, len(nl) // max(len(fl), 1))]])
        skin_pal = _palette(fl, 4) if len(fl) > 120 else ref[None]
        dpx = _pal_min(lab, skin_pal)
        # 옷 색 기준: 손 둘레 밖의 옷 중 아주 살 같은 색(맨팔)은 뺀 것 + 손 둘레 안의 확실히 살이 아닌 색
        hw = (part == PARTS.index("handwear")) & body & ~keep     # 분할 모델이 본 손·팔(소매 포함)
        far = (body & ~keep & ~hw & ~cv2.dilate(hand_zone.astype(np.uint8), _disk(eye_w * 0.5)).astype(bool)
               & (dpx > skin_tol * 0.5))
        cz = far | (hand_zone & body & ~keep & (dpx > skin_tol * 1.5))
        dcl = _pal_min(lab, _palette(lab[cz][:: _sub(cz)], 8)) if cz.sum() > 200 else np.full((h, w), 1e9, np.float32)
        # (가) 분할 모델의 손·팔 영역 안 피부색 덩어리
        sk2 = hw & (dpx < skin_tol * 2.5) & (dpx + skin_tol * 0.4 < dcl)   # 그늘진 맨팔도 옷 색보다 확실히 살색에 가까우면 살
        sk2 = cv2.morphologyEx(sk2.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
        sk2 = _remove_small(sk2, int(eye_w * eye_w * 0.15))
        # 살색과 옷 색이 비슷한 덩어리(크림색 카디건 소매 등)는 버림: 덩어리 전체가 확실히 살 쪽이어야 함
        n2, lb2 = cv2.connectedComponents(sk2.astype(np.uint8), connectivity=8)
        gap = dcl - dpx
        for i in range(1, n2):
            comp = lb2 == i
            if float(np.median(gap[comp])) < skin_tol * 0.3 or float(np.median(dpx[comp])) > skin_tol:
                sk2[comp] = False
        if debug is not None:
            debug.update(h_px=np.zeros_like(sk2), h_hw=sk2, dpx=dpx, dcl=dcl, hw=hw)
        hands = sk2.copy()
        h_sam = np.zeros((h, w), bool)
        # (나) SAM 조각
        if sam_path:
            for sg in sam_segments((flat * 255).astype(np.uint8), sam_path):
                sg = sg & body & ~keep
                n_ = int(sg.sum())
                if n_ < 50 or n_ > hand_max * nb or not (sg & anchor).any():
                    continue
                md = float(np.median(dpx[sg]))
                if md < skin_tol and float(np.median(gap[sg])) > 0:
                    h_sam |= sg
        hands |= h_sam
        # 손 조각에 딸려 온 소매 끝(커프스)처럼 확실히 옷 색인 픽셀은 뺀다. 손 안쪽 선은 아래 구멍 메우기로 돌아온다
        hands &= ~(dcl + skin_tol * 0.3 < dpx)
        hands = cv2.morphologyEx(hands.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
        if debug is not None:
            debug["h_sam"] = h_sam
        hands = cv2.morphologyEx(hands.astype(np.uint8), cv2.MORPH_CLOSE, _disk(3)).astype(bool) & body
        hands = _fill_small_holes(hands, int(eye_w * eye_w * 0.3)) & ~keep
        hands = _remove_small(hands, int(eye_w * eye_w * 0.08))
        hands = cv2.dilate(hands.astype(np.uint8), _disk(2)).astype(bool) & body & ~keep

    # 3) 옷 = 나머지 전부. 발목 아래(신발)는 반드시 다시 그림
    clothes = body & ~keep & ~hands
    ank = [pts[i][1] for i in (15, 16) if conf[i] > 0.2]
    if ank:
        clothes |= body & (yy > min(ank) - eye_w * 0.2) & ~hands & ~hair
    # 옷 속에 떠 있는 작은 '남길 것' 조각(분할 잡음)은 옷으로, 옷 부스러기는 버림
    rest = body & ~clothes
    n_r, lb_r, st_r, _ = cv2.connectedComponentsWithStats(rest.astype(np.uint8), connectivity=8)
    cd = cv2.dilate(clothes.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    for i in range(1, n_r):
        if st_r[i, cv2.CC_STAT_AREA] < eye_w * eye_w * 0.1:
            comp = lb_r == i
            if (comp & hands).any():
                continue
            ring = cv2.dilate(comp.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~comp
            if (ring & cd).sum() >= 0.9 * ring.sum():
                clothes |= comp
    clothes = _remove_small(clothes, int(h * w * 0.0003))
    if debug is not None:
        debug.update(part=part, hand_zone=hand_zone, skin=hands, hair=body & ~clothes & ~hands, keep=body & ~clothes, pts=pts, conf=conf)
    return clothes


def blend_masks(clothes, keep, edge=16):
    """옷 마스크 → (다시 그릴 곳, 합성 세기).
    합성 세기는 옷 자리와 그 바깥(배경 쪽) edge-8px 까지 1이라 옛 옷 테두리가 섞여 남지 않는다.
    머리카락·얼굴·손(keep)은 두 마스크 모두에서 빠진다 → 머리카락이 잘리지 않는다."""
    c = clothes.astype(np.uint8)
    keep_core = cv2.erode(keep.astype(np.uint8), _disk(1)).astype(bool)
    soft = cv2.GaussianBlur(cv2.dilate(c, _disk(edge)).astype(np.float32), (0, 0), edge / 4)
    soft = np.maximum(soft, c.astype(np.float32))
    soft *= 1.0 - keep_core.astype(np.float32)
    inpaint = cv2.dilate(c, _disk(edge + 8)).astype(bool) & ~keep_core
    return inpaint, np.clip(soft, 0, 1)


# ---------------------------------------------------------------- 노드
class HeroineClothesMask:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "image": ("IMAGE", {"tooltip": "게임 입상 (Load Image의 IMAGE)"}),
            "mask": ("MASK", {"tooltip": "Load Image의 MASK (투명한 곳=1)"}),
            "skin_tol": ("FLOAT", {"default": 10.0, "min": 2.0, "max": 30.0, "step": 0.5,
                                   "tooltip": "손으로 지킬 피부색 범위. 손가락이 다시 그려지면 높이기, 소매 끝이 남으면 낮추기"}),
            "hair_edge": ("INT", {"default": 4, "min": 0, "max": 12, "step": 1,
                                  "tooltip": "머리카락 경계를 색으로 다듬는 폭(px). 0=분할 모델 그대로"}),
            "edge": ("INT", {"default": 16, "min": 4, "max": 48, "step": 1,
                             "tooltip": "옷 바깥(배경 쪽)으로 넓혀 새로 칠할 폭(px). 옛 옷 테두리가 남으면 높이기"}),
        }}

    RETURN_TYPES = ("MASK", "MASK", "MASK")
    RETURN_NAMES = ("inpaint", "blend", "clothes")
    FUNCTION = "run"
    CATEGORY = "mask"

    def run(self, image, mask, skin_tol, hair_edge, edge):
        import folder_paths
        from pathlib import Path
        md = Path(folder_paths.models_dir)
        pose_path = str(md / "pose_estimation" / "dw-ll_ucoco_384.onnx")
        parser_path = str(md / "sams" / "l2d_sam_iter2" / "checkpoint-18000.pt")
        sam_path = str(md / "sams" / "sam_vit_b_01ec64.pth")
        outs, ins, bls = [], [], []
        for i in range(image.shape[0]):
            rgb = image[i, ..., :3].cpu().numpy().astype(np.float32)
            alpha = 1.0 - mask[min(i, mask.shape[0] - 1)].cpu().numpy().astype(np.float32)
            if alpha.shape != rgb.shape[:2]:
                alpha = cv2.resize(alpha, (rgb.shape[1], rgb.shape[0]))
            dbg = {}
            try:
                c = clothes_mask(rgb, alpha, pose_path, parser_path, skin_tol, hair_edge, debug=dbg, sam_path=sam_path)
            except Exception as e:
                logging.exception("옷 영역 찾기 실패: %s", e)
                c = np.zeros(alpha.shape, bool)
            ip, bl = blend_masks(c, dbg.get("keep", np.zeros_like(c)), edge)
            outs.append(torch.from_numpy(c.astype(np.float32)))
            ins.append(torch.from_numpy(ip.astype(np.float32)))
            bls.append(torch.from_numpy(bl.astype(np.float32)))
        return (torch.stack(ins), torch.stack(bls), torch.stack(outs))


NODE_CLASS_MAPPINGS = {"HeroineClothesMask": HeroineClothesMask}
NODE_DISPLAY_NAME_MAPPINGS = {"HeroineClothesMask": "히로인 옷 영역 자동 마스크 (부위 분할)"}
