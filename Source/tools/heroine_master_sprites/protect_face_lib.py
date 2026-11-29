"""DWPose(로컬 onnx) 기준점 — HeroineSprite._pose와 같은 방식."""
import os
import numpy as np
import cv2
import onnxruntime as ort

DWPOSE = os.environ.get("DWPOSE_ONNX", r"C:/Users/rhgks/Documents/Codex/2026-11-06/files-pasted-by-the-user-ai/work/comfy-pilot/models/pose_estimation/dw-ll_ucoco_384.onnx")  # 히로인 ComfyUI(comfy-pilot) models/pose_estimation
_sess = ort.InferenceSession(DWPOSE, providers=["CPUExecutionProvider"])


def keypoints(rgb):
    h, w = rgb.shape[:2]
    center = np.array((w / 2, h / 2)); scale = 1.25 * max(w, h * (288 / 384)) / 288
    origin = center - np.array((144, 192)) * scale
    m = np.float32([[scale, 0, origin[0]], [0, scale, origin[1]]])
    bgr = cv2.warpAffine(rgb[..., ::-1], m, (288, 384), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderValue=(0.5, 0.5, 0.5))
    x = (bgr * 255 - np.float32((123.675, 116.28, 103.53))) / np.float32((58.395, 57.12, 57.375))
    sx, sy = _sess.run(None, {"input": np.ascontiguousarray(x.transpose(2, 0, 1)[None])})
    pts = np.stack((sx[0].argmax(-1), sy[0].argmax(-1)), -1) * (scale / 2) + origin
    conf = np.minimum(sx[0].max(-1), sy[0].max(-1))
    return pts, conf
