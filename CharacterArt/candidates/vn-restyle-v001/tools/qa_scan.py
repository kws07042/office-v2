"""입상 정밀 검사(읽기 전용, 2026-12-14). 이미지를 바꾸지 않는다.
검사 항목
  1 갇힌 구멍: 실루엣 안에 갇힌 투명(알파<200) 덩어리. 30px 미만은 무시.
     작으면(<1500px) 결함 의심(머리·옷 사이 구멍), 크면 팔·다리 사이 정상 틈일 수 있어 눈으로 확인.
  2 안쪽 반투명: 투명 테두리에서 3px 넘게 안쪽인데 알파가 10~245인 픽셀(몸이 비쳐 보임).
  3 떠다니는 조각: 본체와 떨어진 불투명 덩어리.
  4 계단 테두리: 외곽선 중 중간 알파가 없는(0→255 급변) 비율. 높을수록 계단이 보인다.
  5 테두리 색 번짐: 외곽 1~2px 픽셀 중 초록·파랑·보라·분홍으로 튀는 비율.
  6 흰 테두리: 어두운 배경에서 보이는 밝은 외곽(누끼 흰 띠) 비율.
결과: <out_dir>/<이름>.json, 표시 그림 <out_dir>/<이름>_mark.png
사용: python -I qa_scan.py <out_dir> <png> [<png> ...]
"""
import sys, json, os
import numpy as np, cv2
from PIL import Image

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
K = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
for f in sys.argv[2:]:
    name = os.path.splitext(os.path.basename(f))[0]
    im = np.asarray(Image.open(f).convert("RGBA")); rgb = im[..., :3].astype(np.int16); a = im[..., 3]
    H, W = a.shape; r = {"file": f.replace("\\", "/").split("/images/")[-1], "size": [W, H]}
    # 1 갇힌 구멍
    low = (a < 200).astype(np.uint8)
    n, lb, st, cen = cv2.connectedComponentsWithStats(low, connectivity=4)
    brd = set(np.unique(np.concatenate([lb[0], lb[-1], lb[:, 0], lb[:, -1]]))) | {0}
    holes = []
    for i in range(1, n):
        if i in brd or st[i, 4] < 30: continue
        x, y, w, h, ar = (int(v) for v in st[i])
        ring = cv2.dilate((lb == i).astype(np.uint8), K(3)) & (a >= 200).astype(np.uint8)
        rc = rgb[ring > 0].mean(0).round().astype(int).tolist() if ring.any() else None
        holes.append({"x": x, "y": y, "w": w, "h": h, "area": ar, "kind": "결함의심" if ar < 1500 else "큰틈(확인)", "ring_rgb": rc})
    holes.sort(key=lambda d: -d["area"]); r["holes"] = holes
    # 2 안쪽 반투명
    dist = cv2.distanceTransform((a >= 10).astype(np.uint8), cv2.DIST_L2, 3)
    semi_in = (a >= 10) & (a <= 245) & (dist > 3)
    r["semi_inside_px"] = int(semi_in.sum())
    # 3 떠다니는 조각
    solid = (a >= 30).astype(np.uint8)
    n2, lb2, st2, _ = cv2.connectedComponentsWithStats(solid, connectivity=8)
    main = 1 + int(np.argmax(st2[1:, 4])) if n2 > 1 else 0
    frags = [{"x": int(st2[i, 0]), "y": int(st2[i, 1]), "w": int(st2[i, 2]), "h": int(st2[i, 3]), "area": int(st2[i, 4])} for i in range(1, n2) if i != main]
    r["fragments"] = sorted(frags, key=lambda d: -d["area"])
    # 4 계단 테두리: 불투명(>=250)과 투명(<=5)이 바로 맞닿은 외곽 비율
    op = (a >= 250).astype(np.uint8); tr = (a <= 5).astype(np.uint8)
    edge_op = op & cv2.dilate(1 - op, K(1))
    hard = edge_op & cv2.dilate(tr, np.ones((3, 3), np.uint8))
    r["edge_px"] = int(edge_op.sum()); r["hard_edge_ratio"] = round(float(hard.sum()) / max(1, edge_op.sum()), 3)
    # 5·6 테두리 색: 투명에 닿은 외곽 2px 띠
    band = (a >= 60) & (cv2.dilate((a < 10).astype(np.uint8), K(2)) > 0)
    bc = rgb[band]; R, G, B = bc[:, 0], bc[:, 1], bc[:, 2]
    mx = bc.max(1); mn = bc.min(1); sat = (mx - mn) / np.maximum(mx, 1)
    fr = {"green": (G > R + 25) & (G > B + 25), "blue": (B > R + 40) & (B > G + 15),
          "purple": (B > G + 30) & (R > G + 30), "pink": (R > G + 60) & (B > G + 30) & (R > 180)}
    r["fringe"] = {k: round(float(v.sum()) / max(1, len(bc)), 4) for k, v in fr.items()}
    r["white_rim"] = round(float(((mn > 225) & (sat < 0.08)).sum()) / max(1, len(bc)), 4)
    # 표시 그림: 어두운 배경 + 문제 위치 빨간 상자
    bg = np.full((H, W, 3), 45, np.float32); al = a[..., None].astype(np.float32) / 255
    vis = (rgb * al + bg * (1 - al)).clip(0, 255).astype(np.uint8).copy()
    vis[semi_in] = (255, 0, 255)
    for d in holes:
        c = (255, 40, 40) if d["kind"] == "결함의심" else (255, 200, 0)
        cv2.rectangle(vis, (d["x"] - 6, d["y"] - 6), (d["x"] + d["w"] + 6, d["y"] + d["h"] + 6), c, 2)
    for d in frags:
        cv2.rectangle(vis, (d["x"] - 6, d["y"] - 6), (d["x"] + d["w"] + 6, d["y"] + d["h"] + 6), (0, 255, 255), 2)
    Image.fromarray(vis).save(os.path.join(out, name + "_mark.png"))
    json.dump(r, open(os.path.join(out, name + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(name, "구멍", sum(d["kind"] == "결함의심" for d in holes), "/큰틈", sum(d["kind"] != "결함의심" for d in holes),
          "안쪽반투명", r["semi_inside_px"], "조각", len(frags), "계단", r["hard_edge_ratio"], "흰테", r["white_rim"], "색번짐", r["fringe"])
