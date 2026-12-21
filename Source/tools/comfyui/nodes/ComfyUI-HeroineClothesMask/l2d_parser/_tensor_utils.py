# extend_sam.py 가 쓰는 함수만 최소로 다시 씀 (원본 utils/torch_utils.py 는 네트워크·기타 의존이 많아 가져오지 않음)
import numpy as np
import torch


def fix_params(model):
    for _, p in model.named_parameters():
        p.requires_grad = False


def img2tensor(img):
    """HWC uint8/float numpy 또는 PIL → 1x3xHxW float (0~255 그대로)."""
    a = np.asarray(img)
    if a.ndim == 2:
        a = a[..., None]
    return torch.from_numpy(np.ascontiguousarray(a.transpose(2, 0, 1)))[None].float()


def tensor2img(t):
    raise NotImplementedError
