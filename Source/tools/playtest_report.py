#!/usr/bin/env python3
"""가상 게이머 플레이테스트 리포트.

엔진 안 봇(Source/game/playtest_bot_tests.rpy)이 남긴 플레이 기록(JSONL)을 읽고,
성향이 다른 가상 게이머 네 명이 실제로 플레이하며 느꼈을 흥미를 장면 단위로 계산한다.
결과는 게이머 본인이 쓴 플레이 일지처럼 한국어 마크다운으로 낸다.

    python3 Source/tools/playtest_report.py --logs Source/playtest-output --out Docs/playtest/report.md

계산 방식(요약)
  - 흥미 게이지 0~100. 대사를 읽는 시간만큼 줄고, 선택·이벤트 그림·배경/표정 변화·폰 답장·미니게임 같은
    "손맛"과 볼거리에서 오른다. 성향마다 줄어드는 속도와 반응하는 대상이 다르다.
  - 35 아래로 떨어지면 "지루함", 18 아래면 "스킵 버튼을 누름"으로 보고, 그 뒤 다음 상호작용까지 놓친 대사를 센다.
  - 선택지는 실제 플레이에서 저장 값이 바뀌었는지와, 대본 전체를 정적으로 읽은 결과를 함께 본다.
이 수치는 실제 사람의 반응이 아니라 같은 기준으로 장면끼리 비교하기 위한 모형이다.
"""
import argparse
import glob
import json
import os
import random
import re
import subprocess
from collections import Counter, defaultdict

HEROINES = {"ria": "리아", "jihyun": "지현", "yujin": "유진", "seoyun": "서윤"}
HEROINE_FULL = {"강리아": "ria", "백지현": "jihyun", "차유진": "yujin", "한서윤": "seoyun"}
JOSA_I = {"ria": "리아가", "jihyun": "지현이", "yujin": "유진이", "seoyun": "서윤이"}

# 재미를 느끼는 기준. 엔진 쪽 성향(무엇을 고르는지)은 playtest_bot_tests.rpy의 PT_PERSONAS에 있다.
PERSONAS = {
    "minji": dict(
        title="민지", kind="스토리 몰입형", cps=8.0, drain=0.80, romance=1.5, interact=0.7, choice=0.8,
        visual=1.1, gameplay=0.6, repeat=0.8,
        intro="연애물은 대사 한 줄 한 줄 다 읽는 편. 설렘만 있으면 느려도 참는다. 대신 설렘이 없으면 바로 티 남.",
    ),
    "taeho": dict(
        title="태호", kind="조급한 게이머", cps=12.0, drain=1.45, romance=0.8, interact=1.5, choice=1.2,
        visual=1.0, gameplay=1.5, repeat=1.0,
        intro="평소엔 액션·로그라이크 하는 사람. 친구 추천으로 켰다. 내가 뭘 할 수 있는지가 제일 중요하다.",
    ),
    "sua": dict(
        title="수아", kind="공략·수집형", cps=9.0, drain=1.0, romance=1.0, interact=1.1, choice=1.6,
        visual=1.4, gameplay=1.0, repeat=1.0,
        intro="CG 다 모으고 엔딩 다 봐야 끄는 사람. 내 선택이 결과를 바꾸는지가 제일 궁금하다.",
    ),
    "jun": dict(
        title="준", kind="미연시 고인물", cps=11.0, drain=1.10, romance=1.1, interact=1.0, choice=1.3,
        visual=1.0, gameplay=0.4, repeat=1.7,
        intro="미연시만 수십 편 했다. 미니게임은 보통 끄고, 뻔한 전개나 같은 말 반복에 예민하다.",
    ),
}

ROMANCE_RE = re.compile(r"키스|입술|안았|껴안|안겨|손을 잡|손깍지|고백|사랑해|좋아해|설레|두근|숨결|체온|볼에|귓가")
HUMOR_RE = re.compile(r"ㅋㅋ|웃음이 터|풉|피식|낄낄|장난스럽")
ADULT_LABEL_RE = re.compile(r"^(adult_|early_passion|office_secret|special_scene|ria_sp|jihyun_sp|yujin_sp|seoyun_sp|.*_o04)")
STATE_OP_RE = re.compile(r"remember\(|award_once\(|affinity|trust_|bond_|dating\s*=|active_route\s*=|prepared\s*=|_prepared\s*=|\$\s*[a-z_][a-z0-9_]*\s*(\+|-)?=(?!=)")
SAY_RE = re.compile(r'^\s*(?:[a-z_]+\s+)?"')

BORED, SKIP = 35.0, 18.0
DRAIN_RATE = 0.34
BASELINE, REVERT = 60.0, 0.03


def load_log(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def short_ch(ch):
    parts = (ch or "").split(" · ")
    if len(parts) > 1 and parts[1].startswith("이야기 완료"):
        return parts[0] + " 완료"
    return parts[0] or "시작"


def has_batchim(word):
    ch = (word or " ")[-1]
    code = ord(ch) - 0xAC00
    if 0 <= code < 11172:
        return code % 28 != 0
    return ch in "013678LMNR"


def josa(word, with_b, without_b):
    return word + (with_b if has_batchim(word) else without_b)


def cause_text(c, route):
    her = HEROINES.get(route, "히로인")
    return CAUSE_TEXT[c].format(her=her, her_i=josa(her, "이", "가"))


def clip(text, n=38):
    text = (text or "").replace("\n", " ").strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def bigrams(text):
    t = re.sub(r"\s+", "", text or "")
    return {t[i: i + 2] for i in range(len(t) - 1)}


def speaker_kind(row):
    who = row.get("who")
    if row.get("mono"):
        return "mono"
    if not who:
        return "narration"
    if who in HEROINE_FULL:
        return "heroine"
    if who.startswith("도현"):
        return "message" if "메시지" in who else "dohyun"
    if "답장" in who or "메시지" in who:
        return "message"
    return "other"


# ---------------------------------------------------------------- 시뮬레이션
class Sim:
    def __init__(self, key, rows):
        self.key = key
        self.p = PERSONAS[key]
        # 프롤로그 앞(개발 빌드에서만 나오는 안내 문구)은 빼고 읽는다.
        start = next((i for i, r in enumerate(rows) if r["t"] == "label" and r.get("name") == "prologue"), 0)
        rows = [r for r in rows[:start] if r["t"] != "say"] + rows[start:]
        self.rows = rows
        self.rnd = random.Random(key)
        begin = next((r for r in rows if r["t"] == "begin"), {})
        self.route = (begin.get("persona") or {}).get("route")
        self.events = []          # 일지에 쓸 순간들
        self.ch = defaultdict(lambda: dict(lines=0, sec=0.0, inter=0, esum=0.0, emin=100.0, skips=0, skipped=0,
                                           mono=0, narr=0, her=0, gap=0, gapmax=0, gapmax_sec=0.0, gap_sec=0.0,
                                           first=None, peaks=0))
        self.order = []
        self.curve = []
        self.skip_segments = []
        self.bored_segments = []
        self.choices = []
        self.minis = []
        self.works = []
        self.cuts = []
        self.repeats = []
        self.total_sec = 0.0
        self.skipped_sec = 0.0
        self.finish = next((r for r in rows if r["t"] == "finish"), None)
        self.end = next((r for r in rows if r["t"] == "end"), None)
        self.stuck = any(r["t"] == "stuck" for r in rows)
        self.unknown = [r for r in rows if r["t"] == "unknown_screen"]

    def run(self):
        p = self.p
        E = 75.0
        recent = []               # (bigrams, text, n)
        last_bg, last_shown, last_music, last_cg = None, None, None, None
        static_run = 0
        bored_start = None
        skipping = None           # 스킵 중이면 시작 정보
        romance_cool = 0
        rows = self.rows
        pending_choice = None
        for idx, r in enumerate(rows):
            t = r["t"]
            ch = short_ch(r.get("chapter"))
            if ch not in self.ch or ch not in self.order:
                if ch not in self.order:
                    self.order.append(ch)
            c = self.ch[ch]
            boost = 0.0
            why_boost = None
            if t == "say":
                text = r.get("text") or ""
                kind = speaker_kind(r)
                sec = 0.6 + len(text) / p["cps"]
                mult = {"narration": 1.15, "mono": 1.3, "dohyun": 1.0, "heroine": 0.75, "message": 0.8, "other": 1.0}[kind]
                if len(text) > 90:
                    mult *= 1.15
                drain = sec * DRAIN_RATE * p["drain"] * mult
                # 같은 말 반복
                bg = bigrams(text)
                if len(text) >= 15:
                    for obg, otext, on in recent[-400:]:
                        if obg and len(bg & obg) / float(len(bg | obg)) >= 0.55:
                            drain += 1.6 * p["repeat"]
                            if len(self.repeats) < 40:
                                self.repeats.append(dict(ch=ch, text=text, prev=otext, prev_ch=short_ch(rows[on].get("chapter")),
                                                         file=r.get("file"), line=r.get("line")))
                            break
                recent.append((bg, text, idx))
                # 화면 변화(대화창 화면이 실제로 그리는 배경·CG·입상)
                bgnow, cgnow, spr = r.get("bg"), r.get("cg"), r.get("sprite")
                who_now = spr.split("_")[0] if spr else None
                if cgnow and cgnow != last_cg:
                    boost += 5 * p["visual"]
                    why_boost = "cg"
                    static_run = 0
                if bgnow != last_bg and last_bg is not None:
                    boost += 1.5 * p["visual"]
                    static_run = 0
                if who_now and who_now != (last_shown.split("_")[0] if last_shown else None):
                    boost += 2.0 * p["visual"]
                    static_run = 0
                elif spr and spr != last_shown:
                    boost += 0.6 * p["visual"]
                    static_run = 0
                if r.get("music") != last_music and last_music is not None:
                    boost += 1.2
                last_bg, last_shown, last_music, last_cg = bgnow, spr, r.get("music"), cgnow
                static_run += 1
                if static_run > 12:
                    drain += 0.35 * p["visual"]
                if romance_cool > 0:
                    romance_cool -= 1
                elif ROMANCE_RE.search(text):
                    boost += 1.6 * p["romance"]
                    romance_cool = 6
                if HUMOR_RE.search(text):
                    boost += 0.8
                # 집계
                c["lines"] += 1
                c["sec"] += sec
                c["first"] = c["first"] or r
                if kind == "mono":
                    c["mono"] += 1
                elif kind == "narration":
                    c["narr"] += 1
                elif kind == "heroine":
                    c["her"] += 1
                c["gap"] += 1
                c["gap_sec"] += sec
                if c["gap"] > c["gapmax"]:
                    c["gapmax"], c["gapmax_sec"] = c["gap"], c["gap_sec"]
                self.total_sec += sec
                if skipping is not None:
                    skipping["lines"].append(r)
                    skipping["sec"] += sec
                    self.skipped_sec += sec
                    c["skipped"] += 1
                    E = min(100.0, E + boost)
                    continue
                # 오래 끌고 가지 않도록 기준점 쪽으로 조금씩 돌아온다(한 장면의 흥이 몇 장 뒤까지 이어지지 않게).
                E += (BASELINE - E) * REVERT
                E = max(0.0, min(100.0, E - drain + boost))
                if bored_start is None and E < BORED:
                    bored_start = idx
                if E < SKIP:
                    seg_rows = [x for x in rows[bored_start if bored_start is not None else idx: idx + 1] if x["t"] == "say"]
                    # 장 이름은 지루해지기 시작한 줄 기준(끝난 줄 기준이면 다음 장으로 잘못 붙는다).
                    skipping = dict(ch=short_ch(seg_rows[0].get("chapter")) if seg_rows else ch,
                                    start=r, lines=[], sec=0.0, before=seg_rows, idx=idx)
                    c["skips"] += 1
                    E = 50.0
                    bored_start = None
            elif t in ("menu", "phone_reply"):
                opts = r.get("options") or []
                boost += (6.0 if t == "menu" else 4.5) * p["interact"] + (1.0 if len(opts) >= 3 else 0.0)
                why_boost = "choice"
                c["inter"] += 1
                self._close_gap(c)
                if pending_choice is not None:
                    self.choices.append(pending_choice)
                if not any("이야기를 마쳤습니다" in o for o in opts):
                    pending_choice = dict(ch=ch, t=t, options=opts, chosen=r.get("chosen"), sh=r.get("sh"), file=r.get("file"),
                                          line=r.get("line"), after=[], changed=False, context=r.get("context"))
                else:
                    pending_choice = None
            elif t == "phone":
                if r.get("sender") not in ("dohyun", "ria_shared"):
                    boost += 1.5 * p["romance"]
                else:
                    boost += 0.3
            elif t == "cut":
                self.cuts.append(r)
                if r.get("page") == "main":
                    boost += 9.0 * p["visual"] * (0.6 + 0.4 * p["romance"])
                    why_boost = "event"
                elif r.get("art") is False:
                    boost -= 2.0
                else:
                    boost += 2.0 * p["visual"]
                sec = sum(0.6 + len(l[1] or "") / p["cps"] for l in r.get("lines") or [])
                c["sec"] += sec
                self.total_sec += sec
                self._close_gap(c)
            elif t == "label":
                if ADULT_LABEL_RE.match(r.get("name", "")):
                    boost += 4.0 * p["romance"]
                    why_boost = "adult"
            elif t == "mini":
                self.minis.append(r)
                if r.get("step") == "offer":
                    if r.get("played"):
                        boost += 6.0 * p["gameplay"]
                        why_boost = "mini"
                        c["inter"] += 1
                        self._close_gap(c)
                elif r.get("step") == "result":
                    top = r.get("top") or 3
                    sc = r.get("score") or 0
                    boost += 2.0 if top and sc >= 0.8 * top else -1.0
            elif t == "work":
                self.works.append(r)
                if r.get("step") == "offer" and r.get("played"):
                    boost += 8.0 * p["gameplay"]
                    why_boost = "work"
                    c["inter"] += 1
                    self._close_gap(c)
            if t != "say":
                if skipping is not None and (t in ("menu", "phone_reply") or (t == "cut" and r.get("page") == "main")
                                             or (t in ("mini", "work") and r.get("step") == "offer")):
                    self.skip_segments.append(skipping)
                    skipping = None
                if boost:
                    before = E
                    E = max(0.0, min(100.0, E + boost))
                    if why_boost and E - before >= 7:
                        c["peaks"] += 1
                        self.events.append(dict(kind="peak", why=why_boost, ch=ch, row=r, gain=E - before))
                    if E >= BORED:
                        if bored_start is not None:
                            seg = [x for x in rows[bored_start:idx] if x["t"] == "say"]
                            if len(seg) >= 8:
                                self.bored_segments.append(dict(ch=short_ch(seg[0].get("chapter")), rows=seg))
                        bored_start = None
            elif pending_choice is not None:
                pending_choice["after"].append(r)
                if r.get("sh") != pending_choice["sh"]:
                    pending_choice["changed"] = True
            c["esum"] += E
            c["emin"] = min(c["emin"], E)
            self.curve.append((ch, E))
        if pending_choice is not None:
            self.choices.append(pending_choice)
        if skipping is not None:
            self.skip_segments.append(skipping)
        return self

    def _close_gap(self, c):
        c["gap"] = 0
        c["gap_sec"] = 0.0

    # ------------------------------------------------ 요약
    def chapter_rows(self):
        out = []
        for ch in self.order:
            c = self.ch[ch]
            if c["lines"] < 5 and not c["inter"]:
                continue
            n = max(1, sum(1 for cc, _ in self.curve if cc == ch))
            avg = sum(e for cc, e in self.curve if cc == ch) / n
            out.append(dict(ch=ch, avg=avg, emin=c["emin"], lines=c["lines"], minutes=c["sec"] / 60.0, inter=c["inter"],
                            skips=c["skips"], skipped=c["skipped"], gapmax=c["gapmax"], gapmax_min=c["gapmax_sec"] / 60.0,
                            mono=c["mono"], narr=c["narr"], her=c["her"], peaks=c["peaks"]))
        return out

    def avg_engagement(self):
        return sum(e for _, e in self.curve) / max(1, len(self.curve))

    def stars(self):
        a = self.avg_engagement()
        skips = len(self.skip_segments)
        hours = self.total_sec / 3600.0
        s = 1.0 + (a - 25.0) / 12.5 - min(1.5, skips / max(1.0, hours) * 0.15)
        return max(1.0, min(5.0, round(s * 2) / 2.0))


def segment_cause(rows, route):
    n = len(rows) or 1
    if not any(r.get("route") for r in rows):
        route = None          # 공통 구간에서는 "공략 중인 히로인이 없다"를 원인으로 보지 않는다
    kinds = Counter(speaker_kind(r) for r in rows)
    looks = Counter((r.get("bg"), r.get("sprite"), r.get("cg")) for r in rows)
    visible = sum(1 for r in rows if r.get("sprite") or r.get("cg"))
    target_lines = sum(1 for r in rows if HEROINE_FULL.get(r.get("who")) == route)
    causes = []
    if kinds["mono"] / n >= 0.3:
        causes.append("mono")
    if kinds["narration"] / n >= 0.45:
        causes.append("narration")
    if looks and looks.most_common(1)[0][1] / n >= 0.85 and n >= 12:
        causes.append("static")
    if route and target_lines == 0 and n >= 10:
        causes.append("absent")
    if visible / n < 0.25 and n >= 8:
        causes.append("empty")
    long_lines = sum(1 for r in rows if len(r.get("text") or "") > 90)
    if long_lines / n >= 0.3:
        causes.append("long")
    return causes or ["flat"]


CAUSE_TEXT = {
    "mono": "내 속마음 독백만 계속 이어졌다",
    "narration": "지문 설명이 길게 이어졌다",
    "static": "표정 하나 안 바뀌고 같은 화면이 계속됐다",
    "absent": "{her_i} 한 마디도 안 했다",
    "empty": "입상도 그림도 없이 배경만 떠 있었다",
    "long": "한 줄 한 줄이 길어서 읽는 맛이 떨어졌다",
    "flat": "새로운 자극 없이 비슷한 호흡이 길게 이어졌다",
}

CAUSE_FIX = {
    "mono": "독백을 절반으로 줄이고 히로인의 반응·표정 변화로 대신 보여 주기",
    "narration": "지문을 2~3줄로 압축하고 배경 전환이나 효과음으로 대체",
    "static": "중간에 표정·자세 변화나 배경 컷(클로즈업) 하나 넣기",
    "absent": "공략 중인 히로인의 짧은 반응이나 메시지를 끼워 넣기",
    "empty": "말하는 사람 입상을 세우거나, 장면 CG·클로즈업으로 화면을 채우기",
    "long": "긴 문장을 쪼개고 군더더기 수식 줄이기",
    "flat": "중간에 작은 선택(반응 고르기)이나 전환점을 하나 넣어 리듬 만들기",
}

BOOST_TEXT = {
    "cg": "그림이 바뀌는 순간 확 몰입됐다",
    "event": "이벤트 그림이 뜨자 정신이 번쩍 들었다",
    "choice": "고를 게 나오니까 다시 집중됐다",
    "adult": "분위기가 확 달아올라서 눈을 못 뗐다",
    "mini": "직접 손을 쓰는 게 나와서 반가웠다",
    "work": "업무 시간이 오니까 손이 바빠져서 좋았다",
}


def sprite_owner(sprite):
    return (sprite or "").split("_", 1)[0] or None


def stale_sprites(rows):
    """배경이 같은 한 구간에서 한 번도 말하지 않는 히로인의 입상이 떠 있는 곳.

    앞 장면 사람의 입상이 다음 장면에 남는 문제를 잡는다. (배경 경로, 히로인) 단위로 첫 줄을 돌려준다.
    """
    found = []
    seg, bg = [], object()
    def flush():
        speakers = set(HEROINE_FULL.get(x.get("who")) for x in seg)
        seen = {}
        for x in seg:
            owner = sprite_owner(x.get("sprite"))
            if owner in JOSA_I and owner not in speakers:
                seen.setdefault(owner, []).append(x)
        for owner, xs in seen.items():
            found.append(dict(owner=owner, row=xs[0], count=len(xs)))
    for r in rows:
        if r.get("t") != "say":
            continue
        if r.get("bg") != bg:
            flush()
            seg, bg = [], r.get("bg")
        seg.append(r)
    flush()
    return found


def where(r):
    if r and r.get("file"):
        return "`%s:%s`" % (r["file"], r.get("line"))
    return ""


# ---------------------------------------------------------------- 정적 선택지 분석
def parse_menus(game_dir):
    menus = []
    files = sorted(f for f in glob.glob(os.path.join(game_dir, "*.rpy"))
                   if not f.endswith("_tests.rpy") and not f.endswith("testcases.rpy"))
    for f in files:
        lines = open(f, encoding="utf-8").read().split("\n")
        for i, line in enumerate(lines):
            m = re.match(r"^(\s*)menu\b[^:]*:\s*$", line)
            if not m:
                continue
            base = len(m.group(1))
            opts = []
            j = i + 1
            opt_indent = None
            while j < len(lines):
                l = lines[j]
                if l.strip() == "" or l.strip().startswith("#"):
                    j += 1
                    continue
                ind = len(l) - len(l.lstrip())
                if ind <= base:
                    break
                if opt_indent is None:
                    opt_indent = ind
                if ind == opt_indent:
                    om = re.match(r'^\s*"(.*)"\s*(?:if\s+.+)?:\s*$', l)
                    if om:
                        opts.append(dict(caption=om.group(1), line=j + 1, body=[]))
                    elif opts is not None and not om:
                        opts.append(dict(caption=None, line=j + 1, body=[l]))
                elif opts:
                    opts[-1]["body"].append(l)
                j += 1
            opts = [o for o in opts if o["caption"]]
            if len(opts) < 2:
                continue
            for o in opts:
                body = o["body"]
                o["says"] = sum(1 for b in body if SAY_RE.match(b))
                o["state"] = any(STATE_OP_RE.search(b) for b in body)
                o["flow"] = any(re.match(r"^\s*(jump|call)\b", b) for b in body)
                o["keys"] = re.findall(r'remember\(\s*"([^"]+)"', "\n".join(body))
            menus.append(dict(file=os.path.basename(f), line=i + 1, opts=opts))
    return menus


def remembered_keys_unused(game_dir):
    files = [f for f in glob.glob(os.path.join(game_dir, "*.rpy")) if not f.endswith("_tests.rpy") and not f.endswith("testcases.rpy")]
    files += glob.glob(os.path.join(game_dir, "*.json"))
    text = "\n".join(open(f, encoding="utf-8").read() for f in files)
    writes = Counter(re.findall(r'remember\(\s*"([^"]+)"', text))
    unused = []
    for key in writes:
        literal = len(re.findall(r'"%s"' % re.escape(key), text))
        rest = key.split("_", 1)[1] if "_" in key else key
        dynamic = len(re.findall(r'"%%s_%s"|_%s"' % (re.escape(rest), re.escape(rest)), text))
        if literal <= writes[key] and dynamic == 0:
            unused.append(key)
    return sorted(unused)


# ---------------------------------------------------------------- 일지 문장
def diary(sim, max_items=16, menu_index=None):
    p = sim.p
    her = HEROINES.get(sim.route, "히로인")
    items = []
    for seg in sim.skip_segments:
        before = seg["before"]
        causes = segment_cause(before, sim.route)
        why = " · ".join(cause_text(c, sim.route) for c in causes[:2])
        first = before[0] if before else seg["start"]
        missed = len(seg["lines"])
        if missed >= 5:
            tail = "스킵 눌렀다가 대사 %d줄(약 %d분)을 통째로 건너뜀." % (missed, max(1, round(seg["sec"] / 60.0)))
        else:
            tail = "스킵 누르려는 순간 다음 장면으로 넘어가서 놓친 건 거의 없다."
        items.append((first["n"], "skip", "**%s** — '%s'부터 %d줄 내내 %s. %s %s"
                      % (seg["ch"], clip(first.get("text")), len(before), why, tail, where(first))))
    for seg in sim.bored_segments:
        rows = seg["rows"]
        causes = segment_cause(rows, sim.route)
        why = " · ".join(cause_text(c, sim.route) for c in causes[:2])
        items.append((rows[0]["n"], "bored", "**%s** — '%s' 근처에서 %d줄 동안 %s. 하품 나왔는데 겨우 버텼다. %s"
                      % (seg["ch"], clip(rows[0].get("text")), len(rows), why, where(rows[0]))))
    seen_why = Counter()
    for ev in sorted(sim.events, key=lambda e: -e["gain"]):
        if seen_why[ev["why"]] >= 2:
            continue
        seen_why[ev["why"]] += 1
        r = ev["row"]
        what = ""
        if ev["why"] == "event":
            what = " (%s)" % r.get("event")
        elif ev["why"] == "choice":
            opts = r.get("options") or []
            ch_i = r.get("chosen") or 0
            if opts:
                what = " — 나는 '%s' 골랐다" % clip(opts[ch_i], 30)
        items.append((r["n"], "peak", "**%s** — %s%s." % (ev["ch"], BOOST_TEXT[ev["why"]], what)))
    for cinfo in sim.choices:
        if cinfo["changed"] or p["choice"] < 1.1 or not menu_index:
            continue
        m = menu_index.get((cinfo.get("file"), cinfo.get("line")))
        if not m or not cinfo["options"]:
            continue
        pick = cinfo["options"][cinfo["chosen"] or 0]
        opt = next((o for o in m["opts"] if o["caption"] and pick.startswith(o["caption"][:12])), None)
        if opt and not opt["state"] and not opt["flow"] and opt["says"] <= 3:
            says = [x for x in cinfo["after"] if x["t"] == "say"]
            items.append((says[0]["n"] if says else 0, "choice",
                          "**%s** — '%s' 골랐는데 반응 %d줄 뒤 다른 선택지와 같은 이야기로 합류했다. 고른 티가 안 난다. %s"
                          % (cinfo["ch"], clip(pick, 30), opt["says"], where(cinfo))))
    for m in sim.minis:
        if m.get("step") == "offer":
            if m.get("played"):
                items.append((m["n"], "mini", "**%s** — 미니게임(%s) 나와서 해 봤다." % (short_ch(m["chapter"]), m.get("game"))))
            else:
                items.append((m["n"], "mini", "**%s** — 미니게임(%s) 제안은 그냥 넘겼다. 이야기 보러 온 거라." % (short_ch(m["chapter"]), m.get("game"))))
        elif m.get("step") == "play" and m.get("game") == "photo":
            sc = m.get("score")
            items.append((m["n"], "mini", "사진은 대충 찍었는데 %s점. 어디가 정답 자리인지 힌트가 없어서 운으로 찍는 느낌." % sc))
        elif m.get("step") == "play" and m.get("game") == "cards":
            items.append((m["n"], "mini", "카드는 %d 대 %d. 가운데 카드 중 짝 맞는 거 집는 게 전부라 실력 차이가 안 느껴진다." % (m.get("me", 0), m.get("rival", 0))))
    work_seen = 0
    for w in sim.works:
        if w.get("step") == "offer" and not w.get("played"):
            items.append((w["n"], "work", "**업무 시간 %s차** — 바로 '빠르게 넘기기' 눌렀다. 연애 보러 왔지 일하러 온 게 아니라서." % w.get("stage")))
        elif w.get("step") == "result":
            left = [HEROINES[k] for k, v in (w.get("done") or {}).items() if v == "left"]
            over = "야근 확정" if w.get("overtime") else "칼퇴 성공"
            msg = "**업무 시간 %s차** — %s." % (w.get("stage"), over)
            work_seen += 1
            if left and work_seen == 1:
                msg += " %s 일은 시간이 없어서 못 해 줬다. 누구 걸 먼저 할지 고르는 건 은근 재밌었음." % ", ".join(left)
            elif left:
                msg += " 이번에도 %s 일은 못 했다. 1차랑 구성이 같아서 두 번째는 덜 새롭다." % ", ".join(left)
            items.append((w["n"], "work", msg))
    items.sort(key=lambda x: x[0])
    # 너무 길면 지루함·스킵·선택 문제를 우선 남긴다.
    if len(items) > max_items:
        pri = {"skip": 0, "choice": 1, "bored": 2, "work": 3, "mini": 3, "peak": 4}
        keep = sorted(items, key=lambda x: (pri[x[1]], x[0]))[:max_items]
        items = sorted(keep, key=lambda x: x[0])
    return [text for _, _, text in items]


def spark(v):
    blocks = "▁▂▃▄▅▆▇█"
    return blocks[max(0, min(7, int(v / 100.0 * 8)))]


def one_line_review(sim):
    p = sim.p
    a = sim.avg_engagement()
    skips = len(sim.skip_segments)
    her = HEROINES.get(sim.route, "히로인")
    worst = sorted(sim.chapter_rows(), key=lambda c: c["avg"])[:1]
    worst_ch = worst[0]["ch"] if worst else "-"
    best = sorted(sim.chapter_rows(), key=lambda c: -c["avg"])[:1]
    best_ch = best[0]["ch"] if best else "-"
    if a >= 58:
        head = "%s 루트 생각보다 괜찮다." % her
    elif a >= 46:
        head = "%s 설레는 장면은 확실히 있는데, 템포가 들쭉날쭉하다." % josa(her, "은", "는")
    else:
        head = "%s 매력 있는데 중간중간 너무 늘어진다." % josa(her, "은", "는")
    tail = " %s 좋았고, %s 솔직히 넘기고 싶었다." % (josa(best_ch, "은", "는"), josa(worst_ch, "은", "는"))
    if skips:
        tail += " 스킵 %d번 눌렀음." % skips
    return head + tail


# ---------------------------------------------------------------- 리포트
def build_report(sims, menus, unused_keys, commit):
    menu_index = dict(((m["file"], m["line"]), m) for m in menus)
    out = []
    w = out.append
    w("# 가상 게이머 플레이테스트 리포트")
    w("")
    w("빌드: `%s` · 엔진 안에서 봇이 실제로 끝까지 플레이한 기록을, 성향이 다른 가상 게이머 네 명의 눈으로 읽었다." % commit)
    w("아래 일지의 말투는 게이머 본인이 쓴 것처럼 꾸몄지만, 내용은 모두 기록에서 계산한 결과다. 실제 사람의 감상을 대신하지 않는다.")
    w("")
    w("## 한눈에 보기")
    w("")
    w("| 게이머 | 루트 | 끝까지 감? | 읽은 시간 | 평균 흥미 | 스킵 | 놓친 대사 | 별점 |")
    w("|---|---|---|---|---|---|---|---|")
    for sim in sims:
        p = sim.p
        done = "엔딩 봄" if sim.finish and not sim.stuck else ("막힘" if sim.stuck else "중단")
        missed = sum(len(s["lines"]) for s in sim.skip_segments)
        w("| %s (%s) | %s | %s | %d분 | %.0f | %d번 | %d줄 | %s |" % (
            p["title"], p["kind"], HEROINES.get(sim.route, "-"), done, sim.total_sec / 60.0, sim.avg_engagement(),
            len(sim.skip_segments), missed, "★" * int(sim.stars()) + ("½" if sim.stars() % 1 else "")))
    w("")
    for sim in sims:
        w("- **%s**: \"%s\"" % (sim.p["title"], one_line_review(sim)))
    w("")

    # 공통 지루 구간
    w("## 지루해한 곳 (고칠 우선순위)")
    w("")
    w("여러 명이 같이 걸린 곳(주로 공통 구간)을 위에, 스킵까지 간 곳을 그다음에 두었다. 위치는 지루함이 시작된 줄이다.")
    w("")
    hits = defaultdict(lambda: dict(who=set(), skip=0, bored=0, rows=None, causes=Counter(), route=None))
    for sim in sims:
        for seg in sim.skip_segments:
            rows = seg["before"] or [seg["start"]]
            key = (seg["ch"], rows[0].get("file"), (rows[0].get("line") or 0) // 40)
            h = hits[key]
            h["who"].add(sim.p["title"])
            h["skip"] += 1
            h["rows"] = h["rows"] or rows
            h["route"] = sim.route
            h["causes"].update(segment_cause(rows, sim.route))
        for seg in sim.bored_segments:
            rows = seg["rows"]
            key = (seg["ch"], rows[0].get("file"), (rows[0].get("line") or 0) // 40)
            h = hits[key]
            h["who"].add(sim.p["title"])
            h["bored"] += 1
            h["rows"] = h["rows"] or rows
            h["route"] = sim.route
            h["causes"].update(segment_cause(rows, sim.route))
    ranked = sorted(hits.items(), key=lambda kv: (-(len(kv[1]["who"]) * 2 + kv[1]["skip"] * 2 + kv[1]["bored"]), kv[0]))
    if not ranked:
        w("둘 이상이 지루해한 구간은 없었다.")
    else:
        w("| 순위 | 장 | 위치 | 누가 | 왜 지루했나 | 고치는 방향 |")
        w("|---|---|---|---|---|---|")
        for i, ((ch, fn, _), h) in enumerate(ranked[:15], 1):
            rows = h["rows"]
            causes = [c for c, _ in h["causes"].most_common(2)]
            her = HEROINES.get(h["route"], "히로인")
            w("| %d | %s | %s · '%s' | %s (스킵 %d, 지루 %d) | %s | %s |" % (
                i, ch, where(rows[0]), clip(rows[0].get("text"), 24), ", ".join(sorted(h["who"])), h["skip"], h["bored"],
                " · ".join(cause_text(c, h["route"]) for c in causes), " / ".join(CAUSE_FIX[c] for c in causes)))
    w("")

    reps = {}
    for sim in sims:
        for rp in sim.repeats:
            key = (rp["file"], rp["line"])
            if key not in reps:
                reps[key] = dict(rp, who=set())
            reps[key]["who"].add(sim.p["title"])
    if reps:
        w("## 같은 대사가 다시 나온 곳")
        w("")
        w("앞에서 본 대사와 거의 같은 문장이 또 나왔다. 반복에 예민한 사람은 여기서 바로 흥이 깨진다.")
        w("")
        for rp in list(reps.values())[:10]:
            w("- %s %s: '%s' ← %s에서 이미 본 문장" % (rp["ch"], where(rp), clip(rp["text"], 40), rp["prev_ch"]))
        w("")

    # 페르소나별
    w("## 게이머별 플레이 일지")
    for sim in sims:
        p = sim.p
        her = HEROINES.get(sim.route, "히로인")
        w("")
        w("### %s · %s (%s 루트)" % (p["title"], p["kind"], her))
        w("")
        w("> %s" % p["intro"])
        w("")
        w("**흥미 곡선** (장별 평균, ▁ 지루함 → █ 몰입)")
        w("")
        w("```")
        rows = sim.chapter_rows()
        for c in rows:
            bar = spark(c["avg"]) * max(1, int(round(c["avg"] / 10)))
            flag = "  ← 스킵 %d" % c["skips"] if c["skips"] else ("  ← 지루" if c["emin"] < BORED else "")
            w("%-10s %-10s %3.0f%s" % (c["ch"], bar, c["avg"], flag))
        w("```")
        w("")
        w("**플레이 일지**")
        w("")
        for line in diary(sim, menu_index=menu_index):
            w("- " + line)
        if sim.stuck:
            w("- (기록이 중간에 멈췄다. 봇이 넘기지 못한 화면이 있다.)")
        for u in sim.unknown[:3]:
            w("- (봇이 처리법을 모르는 화면 `%s`를 만나 그냥 넘겼다.)" % u.get("name"))
        w("")
        w("**숫자로 본 이번 판**")
        w("")
        inter = sum(c["inter"] for c in rows)
        gap = max(rows, key=lambda c: c["gapmax"]) if rows else None
        mono = sum(c["mono"] for c in rows)
        lines = sum(c["lines"] for c in rows) or 1
        nochange = sum(1 for c in sim.choices if not c["changed"])
        w("- 읽은 대사 %d줄, 약 %d분. 직접 손댄 순간(선택·답장·게임) %d번 → 평균 %.1f분에 한 번." % (
            lines, sim.total_sec / 60, inter, sim.total_sec / 60.0 / max(1, inter)))
        if gap:
            w("- 아무것도 안 하고 읽기만 한 가장 긴 구간: %s, %d줄(약 %.0f분)." % (gap["ch"], gap["gapmax"], gap["gapmax_min"]))
        w("- 내 속마음 독백 비율 %.0f%%." % (100.0 * mono / lines))
        w("- 선택 %d번 중 %d번은 고른 뒤 저장되는 값이 하나도 안 바뀌었다(결과가 남지 않는 선택)." % (len(sim.choices), nochange))
        cuts_main = sum(1 for c in sim.cuts if c.get("page") == "main")
        missing = sum(1 for c in sim.cuts if c.get("art") is False)
        w("- 이벤트 그림 본장면 %d장%s." % (cuts_main, (", 그림 없이 글만 나온 도입·이후 장면 %d개" % missing) if missing else ""))
        if sim.finish:
            aff = sim.finish.get("aff") or {}
            w("- 엔딩 시점 호감도: %s." % ", ".join("%s %s" % (HEROINES[k], v) for k, v in aff.items()))
        if p["repeat"] >= 1.5 and sim.repeats:
            w("")
            w("**같은 말이 또 나온 곳** (이 사람은 반복에 예민하다)")
            w("")
            for rp in sim.repeats[:6]:
                w("- %s %s: '%s' ← %s에서 본 '%s'" % (rp["ch"], where(rp), clip(rp["text"], 34), rp["prev_ch"], clip(rp["prev"], 34)))
        w("")
        w("**별점** %s  —  \"%s\"" % ("★" * int(sim.stars()) + ("½" if sim.stars() % 1 else ""), one_line_review(sim)))

    # 선택지 진단
    w("")
    w("## 선택지 진단 (대본 전체 정적 검사)")
    w("")
    fake = [m for m in menus if not any(o["state"] or o["flow"] for o in m["opts"]) and max(o["says"] for o in m["opts"]) <= 2]
    flavor = [m for m in menus if not any(o["state"] or o["flow"] for o in m["opts"]) and m not in fake]
    w("- 선택지 메뉴 %d개 중 **%d개는 무엇을 골라도 저장되는 값이 없고 반응도 1~2줄**이라 곧바로 합류한다(착시 선택)." % (len(menus), len(fake)))
    w("- %d개는 저장 값은 없지만 반응 대사가 3줄 이상 달라진다(분위기 선택)." % len(flavor))
    if fake:
        w("")
        w("| 위치 | 선택지 예시 |")
        w("|---|---|")
        for m in fake[:12]:
            w("| `%s:%d` | %s |" % (m["file"], m["line"], " / ".join(clip(o["caption"], 22) for o in m["opts"][:3])))
    if unused_keys:
        w("")
        w("- 플레이어 선택을 `remember`로 저장하지만 대본 어디서도 다시 읽지 않는 값 %d개: 고른 걸 게임이 기억한다는 느낌을 줄 기회를 놓치는 곳." % len(unused_keys))
        w("  " + ", ".join("`%s`" % k for k in unused_keys[:20]) + (" 외 %d개" % (len(unused_keys) - 20) if len(unused_keys) > 20 else ""))

    # 미니게임
    w("")
    w("## 미니게임·업무 진단")
    w("")
    for sim in sims:
        offers = [m for m in sim.minis if m.get("step") == "offer"]
        works = [x for x in sim.works if x.get("step") == "offer"]
        w("- %s(%s 루트): 본편에서 미니게임 제안 %d번, 업무 시간 %d번." % (sim.p["title"], HEROINES.get(sim.route, "-"), len(offers), len(works)))
    w("- 본편 미니게임은 루트마다 사진 1번(그나마 특정 선택지를 골랐을 때만)과 지현 루트 카드 1번뿐이다. 나머지 3종은 타이틀 메뉴에서만 할 수 있다.")
    w("")
    # 화면 점검
    w("## 화면 점검: 말하지 않는 사람의 입상")
    w("")
    stale_all = []
    for sim in sims:
        for f in stale_sprites(sim.rows):
            stale_all.append((sim, f))
    if not stale_all:
        w("- 없음. 배경이 바뀐 뒤 그 장면에서 말하지 않는 히로인의 입상이 떠 있는 곳을 찾지 못했다.")
    else:
        w("- %d곳. 그 장면에서 한 번도 말하지 않는 히로인의 입상이 떠 있다(앞 장면 입상이 남았을 수 있음)." % len(stale_all))
        for sim, f in stale_all[:15]:
            r = f["row"]
            w("  - %s %s: %s 입상 %d줄 · '%s'" % (short_ch(r.get("chapter")), where(r), HEROINES.get(f["owner"], f["owner"]), f["count"], clip(r.get("text"), 30)))
    w("")
    w("## 측정 방법과 한계")
    w("")
    w("- 봇: `Source/game/playtest_bot_tests.rpy`. 실제 엔진에서 대본을 처음부터 끝까지 진행하며 선택지·폰 답장·미니게임·업무 시간을 성향대로 처리하고 모든 대사·화면 변화를 기록한다.")
    w("- 분석: `Source/tools/playtest_report.py`. 흥미 게이지는 대사를 읽는 시간만큼 줄고 상호작용·그림·연출 변화에서 오른다. 35 아래는 지루함, 18 아래는 스킵으로 본다.")
    w("- 화면을 눈으로 보지는 않는다. 입상 표정 연기의 질, 음악의 좋고 나쁨, 문장의 맛은 숫자로 잡히지 않는다. 사람 테스터 감상과 함께 봐야 한다.")
    w("- 봇은 각 루트에서 한 가지 경로만 간다. 다른 선택을 하면 결과가 달라질 수 있다.")
    w("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.dirname(here)
    ap.add_argument("--logs", default=os.path.join(src, "playtest-output"))
    ap.add_argument("--game", default=os.path.join(src, "game"))
    ap.add_argument("--out", default=os.path.join(src, "playtest-output", "report.md"))
    ap.add_argument("--commit", default=None)
    args = ap.parse_args()
    sims = []
    for key in PERSONAS:
        path = os.path.join(args.logs, key + ".jsonl")
        if os.path.exists(path):
            sims.append(Sim(key, load_log(path)).run())
    if not sims:
        raise SystemExit("플레이 기록이 없습니다: %s" % args.logs)
    commit = args.commit
    if not commit:
        try:
            commit = subprocess.check_output(["git", "-C", src, "rev-parse", "--short", "HEAD"], text=True).strip()
        except Exception:
            commit = "unknown"
    report = build_report(sims, parse_menus(args.game), remembered_keys_unused(args.game), commit)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(report)
    print(args.out)


if __name__ == "__main__":
    main()
