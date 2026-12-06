"""업무복 표정 대조용 정적 분석기: 대본(.rpy)을 텍스트로만 읽어(게임 코드 실행 없음) 히로인 대사마다
heroine_sprites.rpy와 같은 규칙으로 의상·포즈·표정을 계산하고, 업무복으로 보이는 대사를 표로 뽑는다.
규칙의 낱말 목록은 heroine_sprites.rpy에서 ast.literal_eval로만 읽는다(실행하지 않음).
한계: 분기(menu/if)는 위에서 아래로 이어 읽는다(실제 플레이는 한 갈래만 지남). 이벤트 컷 화면(event_sequence)·대화 CG 모드는 반영하지 않는다.
사용: python office_face_audit.py <Source/game> <out.tsv>
"""
import ast, re, sys, zlib, os, glob, textwrap

GAME, OUT = sys.argv[1], sys.argv[2]
src = open(os.path.join(GAME, "heroine_sprites.rpy"), encoding="utf-8").read()
blk = src[src.index("init -4 python:"):].split("\n", 1)[1]
lines_ = []
for ln in blk.split("\n"):
    if ln.strip() and not ln.startswith("    "):
        break
    lines_.append(ln)
tree = ast.parse(textwrap.dedent("\n".join(lines_)))
C = {}
for node in ast.walk(tree):
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
        try:
            C[node.targets[0].id] = ast.literal_eval(node.value)
        except Exception:
            pass
for k in ("HEROINES", "HEROINE_HOME", "HEROINE_HOME_MORNING", "SPRITE_FALLBACK", "WEEKEND_WORDS", "WINTER_WORDS",
          "WORKPLACE_WORDS", "INDOOR_WORK_WORDS", "HIDDEN_PLACE_WORDS", "STRONG_SAD_WORDS", "FACE_RULES",
          "TENSE_CHAPTER_MARKERS", "TENSE_IGNORED_MARKS", "FACE_FALSE_HITS",
          "SMILE_OVER_SERIOUS_WORDS", "PRIVATE_PLACE_WORDS", "PRIVATE_OFFICE_POSES", "CALM_CHAPTER_POSES"):
    assert k in C, k
TIME_MARKERS = re.compile(r"(다음 |요일|아침|오전|오후|점심|저녁|밤|새벽|다음 날|다음날|주말|당일|전날|평일|휴일|[0-9]+월|[0-9]+일)")

SPRITE_SET = {}
for p in glob.glob(os.path.join(GAME, "images/characters/*/*.png")):
    m = re.match(r"(ria|jihyun|yujin|seoyun)_(office|casual|home|winter|special)_(pose\d\d)_([a-z]+)\.png$", os.path.basename(p))
    if m:
        SPRITE_SET.setdefault(m.groups()[:3], set()).add(m.group(4))
CGS = {os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(GAME, "images/cg/*.jpg"))}

st = dict(location="", chapter="", date_outfit=set(), memory={}, lock={}, lockloc={}, auto={}, scene_cg=None, cg_loc=None)

def continues(place):
    place = (place or "").strip()
    return place.startswith("같은") or not TIME_MARKERS.search(place)
def has_outfit(who, o): return any(w == who and oo == o for (w, oo, p) in SPRITE_SET)
def outfit_rule(who, place):
    if any(w in place and (w + " 앞") not in place for w in C["HEROINE_HOME"].get(who, ())): return "home"
    own = any(w in place for w in C["HEROINE_HOME_MORNING"].get(who, ()))
    if own and "아침" in place: return "home"
    at_work = any(w in place for w in C["WORKPLACE_WORDS"])
    indoor = any(w in place for w in C["INDOOR_WORK_WORDS"]) or "회사 회의실" in place
    if any(w in place for w in C["WINTER_WORDS"]):
        if indoor: return "office"
        return "casual" if own else "winter"
    if any(w in place for w in C["WEEKEND_WORDS"]):
        return "office" if indoor or any(w in place for w in ("맡은 행사장", "현장")) else "casual"
    if own: return "casual"
    if at_work or "평일" in place or any(d in place for d in ("월요일", "화요일", "수요일", "목요일", "금요일")): return "office"
    return "casual"
def off_hours(who, place):
    if any(w in place and (w + " 앞") not in place for w in C["HEROINE_HOME"].get(who, ())): return True
    if any(w in place for w in C["HEROINE_HOME_MORNING"].get(who, ())): return True
    return any(w in place for w in C["WEEKEND_WORDS"])
def mem_applies(who, place, mem):
    if not mem or not (mem[1] == place or continues(place)): return False
    if mem[1] != place:
        rule = outfit_rule(who, place)
        if rule != mem[0]:
            if rule == "home": return False
            if mem[0] == "office" and off_hours(who, place): return False
            if rule == "office" and (any(w in place for w in C["INDOOR_WORK_WORDS"]) or "회사 회의실" in place): return False
    return True
def outfit(who, place):
    if who in st["date_outfit"] and "아침" not in place and "다음 날" not in place and has_outfit(who, "special"): return "special"
    mem = st["memory"].get(who)
    if mem_applies(who, place, mem): return mem[0]
    return outfit_rule(who, place)
def anchor(who, place):
    mem = st["memory"].get(who)
    if mem_applies(who, place, mem): return mem[2]
    return place
def poses(who, o): return sorted(p for (w, oo, p) in SPRITE_SET if w == who and oo == o) or ["pose01"]
def pose(who, o, place, face=None, here=None):
    ps = poses(who, o)
    if face:
        wf = [p for p in ps if face in SPRITE_SET.get((who, o, p), ())]
        if wf: return wf[0]
    roll = zlib.crc32((who + "|" + place).encode("utf-8"))
    calm = C["CALM_CHAPTER_POSES"].get(who)
    if o == "office" and calm and calm[1] in ps and any(m in (st["chapter"] or "") for m in calm[0]): return calm[1]
    if o == "office" and who in C["PRIVATE_OFFICE_POSES"] and any(w in (here if here is not None else place) for w in C["PRIVATE_PLACE_WORDS"]):
        pv = [p for p in ps if p in C["PRIVATE_OFFICE_POSES"][who]]
        if pv: return pv[roll % len(pv)]
    if o == "office" and len(ps) >= 3: return ("pose01", "pose01", ps[1], ps[2])[roll % 4]
    return ps[roll % len(ps)]
def tense(): return any(m in (st["chapter"] or "") for m in C["TENSE_CHAPTER_MARKERS"])
def text_face(what):
    t = re.sub(r"\{[^}]*\}", "", what or ""); tn = tense()
    if any(w in t for w in C["STRONG_SAD_WORDS"]) and not t.rstrip().endswith("~"): return "sad", "강한슬픔"
    for face, words in C["FACE_RULES"]:
        if tn and face == "smile": words = tuple(w for w in words if w not in C["TENSE_IGNORED_MARKS"])
        tc = t
        for pat in C["FACE_FALSE_HITS"].get(face, ()): tc = re.sub(pat, " ", tc)
        hit = [w for w in words if w in tc]
        if hit:
            if tn and face in ("laugh", "pout"): return "neutral", "긴장장면:" + hit[0]
            if face == "serious" and not tn and ("~" in t or "!" in t):
                b = t
                for pat in C["FACE_FALSE_HITS"].get("smile", ()): b = re.sub(pat, " ", b)
                if any(w in b for w in C["SMILE_OVER_SERIOUS_WORDS"]): return "smile", "밝은말끝:" + hit[0]
            return face, hit[0]
    return "neutral", ""
def resolve(face, o, p, who):
    allowed = SPRITE_SET.get((who, o, p), {"neutral"}); seen = set()
    while face not in allowed and face not in seen:
        seen.add(face); face = next((a for a in C["SPRITE_FALLBACK"].get(face, ()) if a in allowed), C["SPRITE_FALLBACK"].get(face, ("neutral",))[0])
    return face if face in allowed else "neutral"

SPK = {"r": "ria", "rn": "ria", "j": "jihyun", "jn": "jihyun", "y": "yujin", "yn": "yujin", "s": "seoyun", "sn": "seoyun"}
re_say = re.compile(r'^\s*(r|rn|j|jn|y|yn|s|sn)\s+"((?:[^"\\]|\\.)*)"')
re_loc = re.compile(r'^\s*\$\s*location\s*=\s*"([^"]*)"')
re_chap = re.compile(r'^\s*\$\s*chapter\s*=\s*"([^"]*)"')
re_face = re.compile(r'^\s*\$\s*face\(\s*"(\w+)"\s*(?:,\s*"(\w+)")?\s*\)')
re_don = re.compile(r'date_outfit_on\(\s*"(\w+)"\s*\)'); re_doff = re.compile(r'date_outfit_off\(\s*"(\w+)"\s*\)')
re_cg = re.compile(r'^\s*\$\s*cg\(\s*(?:"([^"]*)")?\s*\)')
re_label = re.compile(r'^label\s+([\w.]+)')
files = sorted(f for f in glob.glob(os.path.join(GAME, "*.rpy")) if "test" not in os.path.basename(f) and "smoke" not in os.path.basename(f))
rows = []
for f in files:
    label = ""
    for i, ln in enumerate(open(f, encoding="utf-8"), 1):
        m = re_label.match(ln)
        if m: label = m.group(1); continue
        m = re_loc.match(ln)
        if m:
            st["location"] = m.group(1)
            if st["scene_cg"] and st["cg_loc"] != st["location"]: st["scene_cg"] = None
            if "아침" in m.group(1) or "다음 날" in m.group(1): pass
            continue
        m = re_chap.match(ln)
        if m: st["chapter"] = m.group(1); continue
        m = re_face.match(ln)
        if m:
            if m.group(2): st["lock"][m.group(1)] = m.group(2); st["lockloc"][m.group(1)] = st["location"]
            else: st["lock"].pop(m.group(1), None)
            continue
        for m in re_don.finditer(ln): st["date_outfit"].add(m.group(1))
        for m in re_doff.finditer(ln): st["date_outfit"].discard(m.group(1))
        m = re_cg.match(ln)
        if m:
            nm = m.group(1)
            if nm and nm in CGS: st["scene_cg"], st["cg_loc"] = nm, st["location"]
            else: st["scene_cg"] = None
            continue
        m = re_say.match(ln)
        if not m: continue
        who = SPK[m.group(1)]; what = m.group(2); place = st["location"]
        af, why = text_face(what); st["auto"][who] = af
        o = outfit(who, place); anc = anchor(who, place)
        st["memory"][who] = (o, place, anc)
        lock = st["lock"].get(who) if st["lockloc"].get(who) == place else None
        wanted = lock or af
        p = pose(who, o, anc, wanted if lock else None, place)
        e = resolve(wanted, o, p, who)
        hidden = any(w in place for w in C["HIDDEN_PLACE_WORDS"]) or bool(st["scene_cg"])
        rows.append((os.path.basename(f), i, label, st["chapter"], place, who, o, p, wanted, e, why if not lock else "직접지정", "가림" if hidden else "", m.group(1), what))
with open(OUT, "w", encoding="utf-8") as fo:
    fo.write("file\tline\tlabel\tchapter\tlocation\twho\toutfit\tpose\twanted\tshown\treason\thidden\tchar\ttext\n")
    for r in rows: fo.write("\t".join(str(x).replace("\t", " ") for x in r) + "\n")
off = [r for r in rows if r[6] == "office" and not r[11]]
print("heroine lines", len(rows), "office visible", len(off))
from collections import Counter
print(Counter((r[5], r[7]) for r in off)); print(Counter((r[5], r[9]) for r in off))
