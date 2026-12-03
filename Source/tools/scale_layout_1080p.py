"""Ren'Py 화면·스타일·ATL 줄의 픽셀 값을 1280x720 -> 1920x1080(1.5배)로 바꾼다. 파이썬 블록은 건드리지 않는다.
- 픽셀 속성(xpos, xysize, size, padding, spacing, outlines ...) 바로 뒤의 정수, 정수 묶음, outlines 목록만 바꾼다.
  같은 이름의 키워드 인자(size=(20, 20), xysize=(...))도 바꾼다. 소수(0.5 같은 비율)는 그대로.
- 값이 계산식이면 바꾸지 않고 보고서에 남긴다(직접 고침). 속성 뒤가 아닌 정수가 남은 줄도 보고서에 남긴다.
- 반올림: floor(v*1.5+0.5), 0은 0, 1은 2.
사용: python scale_layout_1080p.py <game_dir> <report.txt> [--dry]
"""
import glob, io, math, os, re, sys

KW = ("xpos ypos pos xoffset yoffset offset xysize xsize ysize size spacing xspacing yspacing first_spacing "
      "padding xpadding ypadding left_padding right_padding top_padding bottom_padding "
      "margin xmargin ymargin left_margin right_margin top_margin bottom_margin "
      "xminimum yminimum minimum xmaximum ymaximum maximum area xcenter ycenter xycenter "
      "outlines line_spacing line_leading thumb_offset xanchor yanchor anchor around min_width height width").split()
KWRE = "(?:[a-z]+_)*(?:%s)" % "|".join(sorted(KW, key=len, reverse=True))   # text_size, hover_xpos, vscrollbar_xsize 등 접두사 허용
INT = r"-?\d+(?![\d.])"
NUM = r"-?\d+(?:\.\d+)?"
STR = r'"[^"]*"|\'[^\']*\''
TUP = r"\(\s*(?:(?:%s|%s|None|True|False)\s*,\s*)*(?:%s|%s|None)\s*,?\s*\)" % (NUM, STR, NUM, STR)
OUTL = r"\[\s*(?:%s\s*,?\s*)*\]" % TUP
COND = r"\(\s*(?:%s|%s)\s+if\s+[^()]+?\s+else\s+(?:%s|%s)\s*\)" % (TUP, INT, TUP, INT)   # (20 if full_art else 23)
VAL = r"(%s|%s|%s|%s)(?=[\s,):\]]|$)" % (COND, OUTL, TUP, INT)
PROP = re.compile(r"(?<![\w.])(%s)(\s+|\s*=\s*)%s" % (KWRE, VAL))


def scale_cond(val):
    # 조건식은 if 앞·else 뒤 값만 바꾼다(조건 안 숫자는 그대로)
    m = re.match(r"(\(\s*)(.+?)(\s+if\s+.+?\s+else\s+)(.+?)(\s*\))$", val)
    if not m:
        return scale_value(val)
    return m.group(1) + scale_value(m.group(2)) + m.group(3) + scale_value(m.group(4)) + m.group(5)


def sc(m):
    v = int(m.group(0))
    if v == 0:
        return "0"
    r = int(math.floor(abs(v) * 1.5 + 0.5))
    return ("-" if v < 0 else "") + str(r)


def scale_value(val):
    # 묶음 안의 정수만(문자열·소수 제외)
    out, i = [], 0
    for m in re.finditer(r"%s|%s" % (STR, NUM), val):
        out.append(val[i:m.start()])
        tok = m.group(0)
        out.append(sc(re.match(INT, tok)) if re.fullmatch(INT, tok) else tok)
        i = m.end()
    out.append(val[i:])
    return "".join(out)


def strip_str(s):
    return re.sub(STR, '""', s)


def main():
    gdir, rep = sys.argv[1], sys.argv[2]
    dry = "--dry" in sys.argv
    files = sorted(glob.glob(os.path.join(gdir, "*.rpy")))
    report, total = [], 0
    for f in files:
        src = io.open(f, encoding="utf-8").read()
        lines = src.split("\n")
        py_indent = None
        changed = 0
        for n, ln in enumerate(lines):
            s = ln.strip(); ind = len(ln) - len(ln.lstrip())
            if py_indent is not None and s and ind <= py_indent:
                py_indent = None
            if re.match(r"(init( -?\d+)? )?python( early)?( hide)?( in \w+)?:", s):
                py_indent = ind
                continue
            if py_indent is not None or not s or s.startswith("#"):
                continue
            if s.startswith(("$", "define ", "default ", "label ", "jump ", "call ", "return", "testcase", "testsuite")):
                if re.search(r"(?<![\w.#])\d+(?![\w.])", strip_str(s.split(" #")[0])):
                    report.append("%s:%d [py] %s" % (os.path.basename(f), n + 1, s))
                continue
            code, cm = (ln.split(" #", 1) + [None])[:2] if " #" in ln else (ln, None)
            new = PROP.sub(lambda m: m.group(1) + m.group(2) + (scale_cond(m.group(3)) if " if " in m.group(3) else scale_value(m.group(3))), code)
            if new != code:
                changed += 1
                lines[n] = new + ((" #" + cm) if cm is not None else "")
            rest = PROP.sub("", strip_str(code))
            rest = re.sub(r"#[0-9A-Fa-f]{3,8}\b", "", rest)
            left = [x for x in re.findall(r"(?<![\w.])-?\d+(?![\w.])", rest) if abs(int(x)) >= 2]
            if left:
                report.append("%s:%d [screen] %s   <- %s" % (os.path.basename(f), n + 1, s, ",".join(left)))
        total += changed
        if changed and not dry:
            io.open(f, "w", encoding="utf-8", newline="").write("\n".join(lines))
        if changed:
            print("%-28s %d줄" % (os.path.basename(f), changed))
    io.open(rep, "w", encoding="utf-8").write("\n".join(report) + "\n")
    print("바꾼 줄 %d, 검토할 줄 %d" % (total, len(report)))


if __name__ == "__main__":
    main()
