# -*- coding: utf-8 -*-
"""입상 선명도 맞추기 (다시 그리지 않음).

작은 그림을 늘려 만든 투명 입상을 리깅 입상과 같은 선명도로 맞춘다. 확산 모델(KSampler)·VAE를 쓰지 않으므로
눈썹·눈매·안경테의 위치와 모양이 바뀌지 않는다.

  흰 바탕 노드 → RemoveBackground(ToonOut, 기본 노드) → 누끼 고치기 노드
  → 준비 노드 → UpscaleModelLoader + ImageUpscaleWithModel(기본 노드) → 마무리 노드

- 누끼 고치기: 머리카락 틈에 갇힌 흰 배경을 지우고, 지정한 자리의 잘못 뚫린 흰 광택을 메운다.
- 준비: 투명한 곳에 가장자리 색을 번져 채우고(검은 테 방지), 늘리기 전 크기로 되돌린다.
- 마무리: 넓은 범위의 색을 원본에 맞추고, 외곽선 계단을 편 뒤 최종 크기로 한 번만 줄인다.
"""
import cv2
import numpy as np
import torch
from PIL import Image


def _lanczos(x, w, h):
    """float32 (H,W,C) → 채널마다 Lanczos."""
    ch = [np.asarray(Image.fromarray(x[..., i].astype(np.float32)).resize((w, h), Image.LANCZOS)) for i in range(x.shape[2])]
    return np.clip(np.stack(ch, -1), 0, 1)


def bleed(rgb, alpha, solid=0.5):
    """alpha가 solid 이하인 곳을 가장 가까운 불투명 픽셀의 색으로 채운다."""
    body = alpha > solid
    if not body.any():
        return rgb
    _, lab = cv2.distanceTransformWithLabels((~body).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(body)
    idx = np.zeros(lab.max() + 1, np.int64)
    idx[lab[ys, xs]] = np.arange(len(ys))
    k = idx[lab]
    return rgb[ys[k], xs[k]]


def _alpha(mask, i):
    return 1.0 - mask[min(i, mask.shape[0] - 1)].cpu().numpy().astype(np.float32)


def _regions(text, shape):
    """"x0,y0,x1,y1;…" → 그 네모 안만 True."""
    box = np.zeros(shape, bool)
    for r in text.split(";"):
        if r.strip():
            x0, y0, x1, y1 = (int(v) for v in r.split(","))
            box[y0:y1, x0:x1] = True
    return box


def fix_matte(rgb, a, m, min_area, fill, clear, keep):
    """rgb=흰 바탕 합성, a=원래 알파, m=ToonOut 알파. 고친 (rgb, 알파)를 돌려준다."""
    a = a.copy()
    k3 = np.ones((3, 3), np.uint8)
    white = (rgb.min(-1) > 0.78) & (np.ptp(rgb, axis=-1) < 0.11)
    pocket = cv2.morphologyEx(((a > 0.6) & (m < 0.35) & white & ~keep).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(pocket, connectivity=8)
    for i in range(1, n):
        if st[i, 4] >= min_area:
            near = cv2.dilate((lab == i).astype(np.uint8), k3, iterations=2) > 0
            a[near] = np.minimum(a[near], m[near])
    gone = (white & clear).astype(np.float32)
    if gone.any():
        a = np.where(clear, np.minimum(a, 1.0 - np.maximum(gone, cv2.GaussianBlur(gone, (0, 0), 0.7))), a)
    hole = cv2.dilate(((a < 0.6) & (m > 0.6) & fill).astype(np.uint8), k3, iterations=2) > 0
    a[hole & fill] = 1.0
    return rgb, a


class HeroineOnWhite:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"image": ("IMAGE",), "mask": ("MASK", {"tooltip": "Load Image의 MASK (투명한 곳=1)"})}}

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "run"
    CATEGORY = "image/upscaling"

    def run(self, image, mask):
        a = 1.0 - mask.to(image.device)[..., None]
        if a.shape[1:3] != image.shape[1:3]:
            raise ValueError("투명 PNG가 아닙니다. 알파가 있는 입상을 넣으세요.")
        return (image[..., :3] * a + (1.0 - a),)


class HeroineMatteFix:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "on_white": ("IMAGE", {"tooltip": "흰 바탕 노드의 그림"}),
            "mask": ("MASK", {"tooltip": "Load Image의 MASK (투명한 곳=1)"}),
            "matte": ("MASK", {"tooltip": "흰 바탕 그림을 RemoveBackground(ToonOut)에 넣은 마스크"}),
            "min_area": ("INT", {"default": 12, "min": 1, "max": 100000,
                                 "tooltip": "이보다 작은 흰 조각은 건드리지 않음(px)"}),
            "fill_regions": ("STRING", {"default": "", "tooltip":
                             "잘못 뚫린 구멍을 메울 네모. x0,y0,x1,y1 을 ; 로 이어 쓴다. 머리카락 틈까지 메우지 않게 자리를 직접 지정"}),
            "clear_regions": ("STRING", {"default": "", "tooltip": "자동으로 안 지워진 흰 배경 조각을 지울 네모 (흰색만 지움)"}),
            "keep_regions": ("STRING", {"default": "", "tooltip": "흰 테두리 장식처럼 지우면 안 되는 네모"}),
        }}

    RETURN_TYPES = ("IMAGE", "MASK")
    RETURN_NAMES = ("image", "mask")
    FUNCTION = "run"
    CATEGORY = "image/upscaling"

    def run(self, on_white, mask, matte, min_area, fill_regions, clear_regions, keep_regions):
        boxes = [_regions(t, on_white.shape[1:3]) for t in (fill_regions, clear_regions, keep_regions)]
        rgbs, masks = [], []
        for i in range(on_white.shape[0]):
            rgb = on_white[i].cpu().numpy().astype(np.float32)
            m = matte[min(i, matte.shape[0] - 1)].cpu().numpy().astype(np.float32)
            if m.shape != rgb.shape[:2]:
                m = cv2.resize(m, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_LINEAR)
            rgb, a = fix_matte(rgb, _alpha(mask, i), m, min_area, *boxes)
            rgbs.append(torch.from_numpy(rgb.copy()))
            masks.append(torch.from_numpy(1.0 - a))
        return (torch.stack(rgbs), torch.stack(masks))


class HeroineUpscalePrep:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "image": ("IMAGE", {"tooltip": "투명 입상 (Load Image의 IMAGE)"}),
            "mask": ("MASK", {"tooltip": "Load Image의 MASK (투명한 곳=1)"}),
            "native_width": ("INT", {"default": 832, "min": 0, "max": 8192, "step": 8,
                                     "tooltip": "늘리기 전 원래 폭. 832×1248을 늘린 그림이면 832. 0=되돌리지 않음"}),
            "solid": ("FLOAT", {"default": 0.9, "min": 0.1, "max": 0.99, "step": 0.01,
                                "tooltip": "이보다 옅은 가장자리 픽셀은 안쪽 색으로 바꿔 흰 테를 막는다"}),
        }}

    RETURN_TYPES = ("IMAGE", "MASK")
    RETURN_NAMES = ("rgb", "alpha")
    FUNCTION = "run"
    CATEGORY = "image/upscaling"

    def run(self, image, mask, native_width, solid):
        rgbs, alphas = [], []
        for i in range(image.shape[0]):
            rgb = image[i, ..., :3].cpu().numpy().astype(np.float32)
            a = _alpha(mask, i)
            if a.shape != rgb.shape[:2]:
                raise ValueError("투명 PNG가 아닙니다. 알파가 있는 입상을 넣으세요.")
            rgb = bleed(rgb, a, solid)
            if 0 < native_width < rgb.shape[1]:
                rgb = _lanczos(rgb, native_width, round(rgb.shape[0] * native_width / rgb.shape[1]))
            rgbs.append(torch.from_numpy(rgb.copy()))
            alphas.append(torch.from_numpy(a.copy()))
        return (torch.stack(rgbs), torch.stack(alphas))


class HeroineUpscaleFinish:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "upscaled": ("IMAGE", {"tooltip": "업스케일 모델을 거친 그림"}),
            "rgb": ("IMAGE", {"tooltip": "준비 노드의 rgb (색 기준)"}),
            "alpha": ("MASK", {"tooltip": "준비 노드의 alpha"}),
            "width": ("INT", {"default": 1024, "min": 64, "max": 8192, "step": 8}),
            "height": ("INT", {"default": 1536, "min": 64, "max": 8192, "step": 8}),
            "edge_smooth": ("FLOAT", {"default": 0.75, "min": 0.0, "max": 3.0, "step": 0.05,
                                      "tooltip": "외곽선 계단 펴기(최종 크기 기준 px). 가는 머리카락이 끊기면 낮추기"}),
            "choke": ("FLOAT", {"default": 0.3, "min": 0.1, "max": 0.6, "step": 0.02,
                                "tooltip": "외곽을 안쪽으로 당기는 정도. 어두운 배경에서 테가 보이면 올리고, 가는 머리카락이 얇아지면 내리기"}),
            "sharpen": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 1.5, "step": 0.05,
                                  "tooltip": "줄인 뒤 선명하게 하는 세기. 선 옆에 흰 테가 보이면 낮추기"}),
        }}

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("rgba",)
    FUNCTION = "run"
    CATEGORY = "image/upscaling"

    def run(self, upscaled, rgb, alpha, width, height, edge_smooth, choke, sharpen):
        out = []
        for i in range(upscaled.shape[0]):
            u = upscaled[i, ..., :3].cpu().numpy().astype(np.float32)
            base = rgb[i].cpu().numpy().astype(np.float32)
            a = alpha[i].cpu().numpy().astype(np.float32)
            H, W = u.shape[:2]
            s = W / 139.0                       # 832×4=3328px 에서 24px
            base = cv2.resize(base, (W, H), interpolation=cv2.INTER_CUBIC)
            u = np.clip(u + cv2.GaussianBlur(base, (0, 0), s) - cv2.GaussianBlur(u, (0, 0), s), 0, 1)
            A = np.clip(cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1)
            if edge_smooth > 0:
                A = cv2.GaussianBlur(A, (0, 0), edge_smooth * W / width)
                A = np.clip((A - choke) / 0.4, 0, 1)
            small = _lanczos(u, width, height)
            if sharpen > 0:
                small = np.clip(small + sharpen * (small - cv2.GaussianBlur(small, (0, 0), 0.8)), 0, 1)
            A = _lanczos(A[..., None], width, height)
            A[A < 4 / 255] = 0                  # 눈에 안 보이는 옅은 얼룩 제거
            out.append(torch.from_numpy(np.concatenate([small, A], -1).astype(np.float32)))
        return (torch.stack(out),)


NODE_CLASS_MAPPINGS = {"HeroineOnWhite": HeroineOnWhite, "HeroineMatteFix": HeroineMatteFix,
                       "HeroineUpscalePrep": HeroineUpscalePrep, "HeroineUpscaleFinish": HeroineUpscaleFinish}
NODE_DISPLAY_NAME_MAPPINGS = {"HeroineOnWhite": "히로인 입상 · 흰 바탕에 올리기",
                              "HeroineMatteFix": "히로인 입상 · 누끼 고치기",
                              "HeroineUpscalePrep": "히로인 입상 선명하게 · 준비",
                              "HeroineUpscaleFinish": "히로인 입상 선명하게 · 마무리"}
