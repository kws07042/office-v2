# diag_table.py <diag.json> <out.md> — 자동 검사 결과 + 육안 검수 메모를 파일당 한 줄 표로 만든다.
import sys, json, collections

D = json.load(open(sys.argv[1], encoding="utf-8"))
SEV = {"높음": 3, "중간": 2, "낮음": 1, "정상": 0}
# 고치는 방법 기호
FIX = {
    "A": "외곽 알파 정리(계단·점선 외곽을 2배에서 다시 매끄럽게, 번진 색 제거)",
    "B": "얼굴 선명도 복원(같은 설정 업스케일 후 축소, neutral 선명도에 맞춤)",
    "C": "공통 몸 합성(얼굴 상자 밖을 포즈 공통 몸으로 통일)",
    "D": "마스크 안 부분 인페인트(Anima lllite) 또는 다른 표정에서 해당 부분 이식",
    "E": "LaMa로 작은 자국 메우기",
}
# 포즈 전체(모든 표정 공통) 육안 메모: (문제, 심각도, 방법)
POSE = {
    "jihyun_casual_pose01": [("왼쪽 머리 외곽 계단 약간", "낮음", "A")],
    "jihyun_casual_pose02": [("실루엣 전체에 두꺼운 검은 외곽·계단", "높음", "A")],
    "jihyun_home_pose01": [("왼쪽 머리 외곽에 검은 점 찍힘", "중간", "A")],
    "jihyun_home_pose02": [("포즈 전체가 약간 흐림", "낮음", "B")],
    "jihyun_office_pose01": [("[알려진] 왼쪽 머리 외곽 계단", "중간", "A")],
    "jihyun_office_pose02": [("머리 외곽 전체 계단·점선(가장 심함), 전체 흐림", "높음", "A,B")],
    "jihyun_office_pose03": [("[알려진] 왼쪽 어깨 쪽 머리가 하얗게 탈색, 외곽 계단", "높음", "D,A")],
    "jihyun_special_pose01": [],
    "jihyun_winter_pose01": [("[알려진] 왼쪽 소매 윗선에 모난 자국", "중간", "D"),
                             ("오른쪽 머리끝 진한 빨강 띠(확인 필요)", "낮음", "D"), ("포즈 전체 약간 흐림", "낮음", "B")],
    "yujin_office_pose01": [],
    "yujin_office_pose02": [("[알려진] 머리끝 계단(오른쪽 아래 조각진 끝)", "높음", "A")],
    "yujin_office_pose03": [("[알려진] 머리끝 계단, 카디건 외곽 붉은 점선", "높음", "A")],
    "yujin_special_pose01": [("[알려진] 머리끝 계단, 외곽 붉은 점선", "높음", "A")],
    "yujin_home_pose01": [("[알려진] 머리 외곽 점선·계단, 후드 외곽 점선", "높음", "A")],
    "yujin_home_pose02": [],
    "yujin_casual_pose01": [],
    "yujin_casual_pose02": [],
    "yujin_winter_pose01": [("[알려진] 머리 오른쪽 점선 외곽, 목도리 아래 계단", "중간", "A")],
    "ria_office_pose01": [("머리 외곽 갈색 점선", "중간", "A")],
    "ria_office_pose02": [("머리 외곽 갈색 점선", "중간", "A")],
    "ria_office_pose03": [("머리 외곽 갈색 점선", "중간", "A")],
    "ria_special_pose01": [("머리 외곽 점선", "중간", "A"), ("흔드는 손 모양이 표정마다 다름", "높음", "C")],
    "ria_winter_pose01": [("포니테일 오른쪽 점선 외곽", "중간", "A")],
    "ria_casual_pose01": [("머리 외곽 점선", "낮음", "A")],
    "ria_casual_pose02": [("머리 외곽 점선", "낮음", "A")],
    "ria_home_pose01": [("오른쪽 머리 외곽 두꺼운 검은 계단", "높음", "A")],
    "ria_home_pose02": [("포즈 전체 흐림(저해상 확대 느낌)", "중간", "B"), ("머리 외곽 점선", "낮음", "A")],
    "seoyun_office_pose01": [("머리 외곽 점선", "낮음", "A")],
    "seoyun_office_pose02": [("머리 외곽 점선", "낮음", "A")],
    "seoyun_office_pose03": [("오른쪽 어깨에 흰 계단 외곽", "중간", "A,E")],
    "seoyun_special_pose01": [("[알려진] 오른쪽 머리에 라벤더 띠·점선 외곽", "높음", "D,A")],
    "seoyun_winter_pose01": [("머리 오른쪽 점선 외곽", "낮음", "A")],
    "seoyun_casual_pose01": [("머리 외곽 점선", "낮음", "A")],
    "seoyun_casual_pose02": [("머리 외곽 점선(얼굴 육안 미확인 → 확인 필요)", "낮음", "A")],
    "seoyun_home_pose01": [("머리 외곽 점선", "낮음", "A")],
    "seoyun_home_pose02": [("머리 외곽 점선", "낮음", "A")],
}
# 파일별 육안 메모
FILE = {
    "jihyun_casual_pose02_smile": [("[알려진] 감은 눈 끝 회색·흰 속눈썹 번짐", "중간", "D")],
    "jihyun_home_pose02_sad": [("슬픔인데 입이 웃는 입(확인 필요)", "중간", "D")],
    "jihyun_home_pose02_serious": [("진지인데 입이 웃는 입(확인 필요)", "중간", "D")],
    "jihyun_office_pose01_blush": [("볼 아래 사각 합성 경계", "중간", "B,C")],
    "jihyun_office_pose01_pout": [("입 모양 어색(작은 꼬불선)", "중간", "D")],
    "jihyun_office_pose02_pout": [("입 모양 어색(작은 꼬불선)", "중간", "D")],
    "jihyun_office_pose03_pout": [("입 모양 어색(작은 꼬불선)", "중간", "D")],
    "jihyun_special_pose01_pout": [("[알려진] 입 모양 어색(작은 꼬불선)", "중간", "D")],
    "jihyun_winter_pose01_smile": [("감은 왼눈 속눈썹 거침", "낮음", "D")],
    "yujin_office_pose01_laugh": [("[알려진] 렌즈 안 빗금 홍조, 감은 눈 속눈썹 흰 번짐", "중간", "D")],
    "yujin_office_pose02_laugh": [("[알려진] 렌즈 안 빗금 홍조, 감은 눈 속눈썹 흰 번짐", "중간", "D")],
    "yujin_office_pose03_laugh": [("[알려진] 렌즈 안 빗금 홍조", "중간", "D")],
    "yujin_special_pose01_laugh": [("[알려진] 렌즈 안 빗금 홍조", "중간", "D")],
    "yujin_casual_pose02_neutral": [("[알려진] 눈 색이 옅은 회갈색(다른 표정은 주황 갈색)", "중간", "D")],
    "yujin_home_pose02_neutral": [("얼굴이 다른 표정과 그림이 다르고 흐림(안경테·눈)(확인 필요)", "중간", "B,D")],
    "seoyun_special_pose01_neutral": [("왼눈 밑 점이 안 보임(확인 필요)", "높음", "D")],
    "seoyun_special_pose01_pout": [("입 주변 분홍 얼룩", "중간", "D")],
    "seoyun_home_pose02_neutral": [("흐리고 왼눈 밑 점이 안 보임(확인 필요)", "높음", "B,D")],
    "seoyun_home_pose01_neutral": [("다른 표정보다 흐림", "중간", "B")],
    "seoyun_casual_pose01_teary": [("눈물이 흰 덩어리로 번짐", "중간", "D")],
    "seoyun_casual_pose01_blush": [("홍조가 세로 줄무늬 사각형(합성 자국)", "중간", "D")],
}
for g in ["ria_office_pose01", "ria_office_pose02", "ria_office_pose03", "ria_special_pose01", "ria_winter_pose01",
          "ria_casual_pose01", "ria_casual_pose02", "ria_home_pose01", "ria_home_pose02"]:
    FILE.setdefault(g + "_neutral", []).append(("neutral 눈만 밝은 하늘색, 다른 표정은 진한 남색(확인 필요)", "낮음", "D"))

rows = []
for k in sorted(D):
    r = D[k]; n = k[:-4]; g = r["pose_group"]; e = n.rsplit("_", 1)[1]
    probs = []
    if tuple(r["size"]) != (1024, 1536) or r["mode"] != "RGBA":
        probs.append((f"크기·모드 {r['size']} {r['mode']}", "높음", "-"))
    if r["fragments"]:
        probs.append((f"떨어진 조각 {r['fragments']}개", "중간", "E"))
    s = r.get("sharp_face_ratio")
    if s is not None and e != r["base"]:
        if s < 0.6: probs.append((f"얼굴 흐림(neutral 대비 {s})", "높음", "B,C"))
        elif s < 0.8: probs.append((f"얼굴 흐림(neutral 대비 {s})", "중간", "B,C"))
        elif s < 0.9: probs.append((f"얼굴 약간 흐림(neutral 대비 {s})", "낮음", "B"))
        elif s > 1.3: probs.append((f"neutral이 이 표정보다 흐림(비율 {s})", "중간", "B"))
    od = r.get("outside_face_diff_px", 0)
    if od > 30:
        probs.append((f"얼굴 밖이 neutral과 {od}px 다름 {r.get('outside_face_diff_bbox')}", "높음" if od > 200 else "중간", "C"))
    probs += POSE.get(g, []) + FILE.get(n, [])
    sev = max((SEV[p[1]] for p in probs), default=0)
    sv = [k2 for k2, v in SEV.items() if v == sev][0]
    fx = sorted({f for p in probs for f in p[2].split(",") if f != "-"})
    rows.append((r["file"], "; ".join(p[0] for p in probs) or "이상 없음", sv, ",".join(fx) or "그대로 복사"))

cnt = collections.Counter(r[2] for r in rows)
with open(sys.argv[2], "w", encoding="utf-8") as f:
    f.write("# comfy-v004 1단계 전체 진단표 (238장)\n\n")
    f.write("- 대상: 브랜치 `claude/loving-pascal-6z59es`의 `Source/game/images/characters`, 238장.\n")
    f.write("- 자동 검사: `tools/diag_auto.py` → `diag_auto_before.json`.\n")
    f.write("- 육안 검수: 포즈 36개 전부에서 neutral 머리·어깨 외곽 2배와 전신 지도(어두운 배경), 표정 얼굴 약 3~4배(밝은 배경)를 봤다. 얼굴은 서윤 casual_pose02만 아직 못 봤다.\n")
    f.write("- 확인 필요 표시는 2단계에서 4~6배로 다시 보고 결정한다.\n\n")
    f.write("## 고치는 방법 기호\n\n")
    for k2, v in FIX.items():
        f.write(f"- **{k2}**: {v}\n")
    f.write("\n## 자동 검사 요약\n\n")
    f.write("- 크기·모드: 238장 모두 1024x1536 RGBA.\n")
    f.write("- 떨어진 조각(5px 이상): 0장.\n")
    f.write("- 작은 투명 구멍: 1장당 0~24개.\n")
    f.write("  - 확대해 보니 대부분 머리카락 가닥 사이 틈이라 정상이다.\n")
    f.write("  - 몸 안의 진짜 구멍은 못 찾았다.\n")
    f.write("  - 다만 구멍 테두리의 계단·점선은 외곽 문제(A)에 포함했다.\n")
    f.write("- 배경색 번짐(초록·파랑·보라·분홍): 경계 띠 비율이 안쪽과 큰 차이 없음.\n")
    f.write("  - 육안으로 서윤 special의 라벤더 띠, 유진의 붉은 점선 외곽을 따로 찾았다.\n")
    f.write("- 얼굴 선명도: 지현 6개 포즈의 표정 대부분이 neutral의 0.44~0.59배로 흐리다.\n")
    f.write("- 얼굴 밖 차이: 리아 special, 서윤 office03이 크다(최대 1249px).\n\n")
    f.write(f"## 심각도 집계\n\n높음 {cnt['높음']} / 중간 {cnt['중간']} / 낮음 {cnt['낮음']} / 정상 {cnt['정상']}\n\n")
    f.write("## 파일별 표\n\n| 파일 | 문제 | 심각도 | 고칠 방법 |\n|---|---|---|---|\n")
    for r in rows:
        f.write(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |\n")
print(cnt)
