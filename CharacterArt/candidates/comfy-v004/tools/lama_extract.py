# lama_extract.py <big-lama.pt(TorchScript zip)> <out.safetensors>
# big-lama TorchScript 파일에서 텐서만 꺼내 safetensors로 저장한다. 로컬 파일만.
# - torch.jit.load / torch.load를 쓰지 않는다(파일 안 코드 실행 없음).
# - data.pkl은 제한된 Unpickler로 읽는다: find_class는 아래 허용 목록 외에는 모두 "빈 상자" 클래스만 돌려주고,
#   텐서 재구성(_rebuild_tensor_v2)과 저장소(persistent_load)만 우리 코드로 처리한다. 임의 함수 호출 불가.
import sys, pickle, zipfile, io
import numpy as np
import torch
from safetensors.torch import save_file

src, dst = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(src)
root = z.namelist()[0].split("/")[0]
DT = {"FloatStorage": np.float32, "HalfStorage": np.float16, "LongStorage": np.int64, "IntStorage": np.int32,
      "BoolStorage": np.bool_, "DoubleStorage": np.float64, "ByteStorage": np.uint8}


class Box:  # 모듈 객체 대신 쓰는 빈 상자: 상태(dict)만 담는다
    def __init__(self, *a, **k): self.__dict__["_state"] = {}
    def __setstate__(self, st): self.__dict__["_state"] = st if isinstance(st, dict) else {"_raw": st}


class StorageType:
    def __init__(self, name): self.name = name


class Storage:
    def __init__(self, typ, key): self.typ, self.key = typ, key
    def array(self):
        raw = z.read(f"{root}/data/{self.key}")
        return np.frombuffer(raw, dtype=DT[self.typ.name])


def rebuild_tensor_v2(storage, offset, size, stride, requires_grad=False, hooks=None, metadata=None):
    arr = storage.array()
    t = torch.from_numpy(arr.copy())
    return t.as_strided(tuple(size), tuple(stride), offset).clone()


class Restricted(pickle.Unpickler):
    def find_class(self, module, name):
        if module == "torch._utils" and name == "_rebuild_tensor_v2":
            return rebuild_tensor_v2
        if module == "torch" and name.endswith("Storage"):
            return StorageType(name)
        if module == "collections" and name == "OrderedDict":
            return dict
        if module.startswith("__torch__") or module.startswith("torch"):
            return type(name, (Box,), {})  # 모듈 클래스는 빈 상자로만
        raise pickle.UnpicklingError(f"허용 안 됨: {module}.{name}")

    def persistent_load(self, pid):
        # TorchScript: ('storage', StorageType, key, location, numel)
        if isinstance(pid, tuple) and pid and pid[0] == "storage":
            return Storage(pid[1], pid[2])
        raise pickle.UnpicklingError(f"알 수 없는 persistent id: {pid!r}")


obj = Restricted(io.BytesIO(z.read(f"{root}/data.pkl"))).load()
sd = {}


def walk(o, prefix):
    st = o._state if isinstance(o, Box) else None
    if st is None:
        return
    for k, v in st.items():
        if k in ("training", "_raw") or k.startswith("_"):
            continue
        name = f"{prefix}{k}"
        if isinstance(v, torch.Tensor):
            sd[name] = v.contiguous()
        elif isinstance(v, Box):
            walk(v, name + ".")


walk(obj, "")
print("tensors", len(sd), "params", sum(t.numel() for t in sd.values()))
print("sample keys", list(sd)[:6])
save_file(sd, dst)
print("saved", dst)
