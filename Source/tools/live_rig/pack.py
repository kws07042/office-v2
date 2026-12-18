# export.cjs 결과를 게임용 실시간 리그 자산으로 묶는다.
# 실행: python3 -I pack.py <export 포즈 폴더> <Source/game> <인물> <의상_포즈>
#
# - 꼭짓점마다 "쉬는 자세 대비 이동량 = Σ 계수_k × 특징_k"를 최소제곱으로 맞춘다(특징은 export.cjs의 names).
#   맞출 때 쓰지 않은 표본(hold)으로 오차를 재서 fit.json에 남긴다.
# - 층마다 쓸모 있는 특징만 남기고(최대 기여 0.05px 미만은 버림), 계수를 특징별 배율로 나눠 12비트로 양자화한다.
#   꼭짓점 하나의 특징 k개가 basis 텍스처의 가로 k칸(RGB 한 칸에 x 12비트 + y 12비트)을 차지한다.
# - 정적 텍스처와 시트는 그대로 복사하고, 같은 그림의 시트는 한 장만 둔다.
import hashlib, json, math, shutil, sys
from pathlib import Path

import numpy as np
from PIL import Image

src, game, who, key = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
meta = json.loads((src / "layers.json").read_text())
assert meta["key"] == key and meta["who"] == who, (meta["key"], meta["who"])
out = game / "images" / "characters" / who / "live" / key
if out.exists():
    shutil.rmtree(out)
(out / "sheets").mkdir(parents=True)

K = meta["samples"]["K"]
Vt = meta["samples"]["verts"]
n_train, n_hold = meta["samples"]["train"], meta["samples"]["hold"]
data = np.fromfile(src / "samples.bin", dtype=np.float32).reshape(n_train + n_hold, K + 2 * Vt).astype(np.float64)
phi, disp = data[:, :K], data[:, K:]
# 특징 열의 크기를 맞추고 아주 약한 릿지(정규화)를 더해 푼다. 서로 상쇄되는 큰 계수를 막아 양자화에 강하게 한다.
norm = np.maximum(np.abs(phi[:n_train]).max(axis=0), 1e-9)
A = phi[:n_train] / norm
coef = np.linalg.solve(A.T @ A + 1e-6 * np.eye(K), A.T @ disp[:n_train])
coef = coef / norm[:, None]                       # (K, 2*Vt): 특징 k가 1일 때의 이동량
pred = phi[n_train:] @ coef
err = np.hypot(*(pred - disp[n_train:]).reshape(n_hold, Vt, 2).transpose(2, 0, 1))  # (hold, Vt)
motion = np.hypot(*disp[n_train:].reshape(n_hold, Vt, 2).transpose(2, 0, 1))
fmax = np.abs(phi).max(axis=0)

QMAX = 2047
layers_out, report = [], {"features": meta["names"], "layers": []}
offset = 0
for L in meta["layers"]:
    n, V, cols, rows = L["n"], L["verts"], L["cols"], L["rows"]
    c = coef[:, 2 * offset:2 * (offset + V)].reshape(K, V, 2)
    e, m = err[:, offset:offset + V], motion[:, offset:offset + V]
    offset += V
    contrib = np.abs(c).max(axis=(1, 2)) * fmax
    keep = [k for k in range(K) if contrib[k] >= 0.05]
    scales = [float(np.abs(c[k]).max()) for k in keep]
    report["layers"].append({"n": n, "verts": V, "keep": len(keep),
                             "hold_err_max": round(float(e.max()), 3), "hold_err_p99": round(float(np.percentile(e, 99)), 3),
                             "hold_motion_max": round(float(m.max()), 2)})
    # 양자화한 계수로 다시 계산한 오차(게임이 실제로 쓰는 값)
    cq = np.zeros_like(c)
    for j, k in enumerate(keep):
        cq[k] = np.clip(np.rint(c[k] / scales[j] * QMAX), -QMAX, QMAX) / QMAX * scales[j]
    dq = np.einsum("sk,kvc->svc", phi[n_train:], cq) - disp[n_train:, 2 * (offset - V):2 * offset].reshape(n_hold, V, 2)
    report["layers"][-1]["quant_err_max"] = round(float(np.hypot(dq[..., 0], dq[..., 1]).max()), 3)
    rec = {"n": n, "verts": V, "cols": cols, "rows": rows, "features": keep, "scales": scales}
    # 꼭짓점: 쉬는 자세 위치와 텍스처 좌표(export의 mesh_<n>.bin 그대로)
    shutil.copyfile(src / ("mesh_%d.bin" % n), out / ("mesh_%d.bin" % n))
    rec["mesh"] = "mesh_%d.bin" % n
    if keep:
        Kl = len(keep)
        per_row = max(1, 2048 // Kl)
        trows = int(math.ceil(V / float(per_row)))
        tex = np.zeros((trows, per_row * Kl, 3), dtype=np.uint8)
        for j, k in enumerate(keep):
            q = np.clip(np.rint(c[k] / scales[j] * QMAX), -QMAX, QMAX).astype(np.int32) + 2048   # (V, 2)
            qx, qy = q[:, 0], q[:, 1]
            idx = np.arange(V)
            ty, tx = idx // per_row, (idx % per_row) * Kl + j
            tex[ty, tx, 0] = qx >> 4
            tex[ty, tx, 1] = ((qx & 15) << 4) | (qy >> 8)
            tex[ty, tx, 2] = qy & 255
        Image.fromarray(tex, "RGB").save(out / ("basis_%d.png" % n), optimize=True)
        rec.update(basis="basis_%d.png" % n, per_row=per_row, tex_size=[per_row * Kl, trows])
    if "image" in L:
        shutil.copyfile(src / L["image"], out / L["image"])
        rec["image"] = L["image"]
    else:
        rec["sheet"] = L["sheet"]
    layers_out.append(rec)

# 시트: 같은 그림은 한 장만
sheets, seen = {}, {}
for p in sorted((src / "sheets").glob("*.png")):
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    if digest not in seen:
        seen[digest] = p.stem
        shutil.copyfile(p, out / "sheets" / p.name)
    sheets[p.stem] = seen[digest]

live = {"who": who, "key": key, "pose": meta["pose"], "view": meta["view"], "hair": meta["hair"],
        "names": meta["names"], "bone_rest": meta["boneRest"], "layers": layers_out,
        "states": meta["states"], "sheets": sheets}
(out / "live.json").write_text(json.dumps(live, ensure_ascii=False, separators=(",", ":")))
report["size_bytes"] = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
(src / "fit.json").write_text(json.dumps(report, indent=1))
print(json.dumps({"key": key, "size_mb": round(report["size_bytes"] / 1e6, 2),
                  "layers": [(l["n"], l["keep"], l["hold_err_max"], l["quant_err_max"], l["hold_motion_max"]) for l in report["layers"]]}))
