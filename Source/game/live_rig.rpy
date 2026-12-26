# 히로인 실시간 리그: codex/character-rigs의 WebGL 리그(CharacterRigs/<인물>/rig.js)를 게임 안에서 움직인다.
#
# 리그는 층(몸·머리·얼굴 시트·앞머리·눈썹·안경·손)마다 격자 메쉬를 휘게 해서 그린다. 꼭짓점의 이동량은
# "특징(고개 cos-1·sin, 끄덕임, 상체 이동, 호흡, 입, 목·손목, 머리카락 관절, 팔 뼈)의 선형 결합"이다.
# Source/tools/live_rig/가 리그를 직접 돌려 꼭짓점마다 그 계수를 맞춰 basis 텍스처에 담아 두고,
# 여기서는 매 프레임 특징 값만 계산해 셰이더로 넘긴다. 얼굴·눈썹·안경은 리그가 그린 시트를
# 표정·깜빡임·입 모양별로 미리 뽑아 두고 바꿔 끼운다(같은 메쉬를 따라 움직인다).
#
# 자산: images/characters/<인물>/live/<의상>_<포즈>/live.json 과 mesh_*.bin, basis_*.png, tex_*.png, sheets/
# 실시간 리그가 없는 포즈는 heroine_face_parts.rpy의 정지 파츠 방식으로 그린다. LIVE_RIG_ON = False면 모두 끈다.
#
# 옷 바꿔 입히기: 몸 층의 격자는 캔버스(1040x1560) 전체를 덮으므로, 같은 포즈에서 옷만 다시 그린 몸 그림을
# 끼우면 움직임·얼굴 시트·앞머리를 그대로 쓸 수 있다. 이런 의상 폴더의 live.json에는 리그 대신
#     {"base": "office_pose01", "replace": ["tex_0.png"]}
# 처럼 빌려 쓸 포즈와 이 폴더에서 바꿔 끼울 그림 이름만 적는다. 나머지 파일은 base 폴더에서 읽는다.

default persistent.rig_motion = 100
default persistent.rig_breath = 100
default persistent.rig_hair = 100
default persistent.rig_bust = 100

init -6 python:
    LIVE_RIG_MAX_FEATURES = 48

    def _live_register_shader(count):
        groups = (count + 3) // 4
        variables = ["uniform sampler2D tex1;", "uniform float u_live_step;",
                     "uniform vec4 u_live_gesture;", "uniform float u_live_pony;", "attribute vec2 a_live_index;", "attribute vec4 a_position;"]
        variables += ["uniform vec4 u_live_p%d;" % g for g in range(groups)]
        body = ["vec2 live_d = vec2(0.0);"]
        for k in range(count):
            body.append("live_d += live_decode(texture2DLod(tex1, a_live_index + vec2(%d.0 * u_live_step, 0.0), 0.0).rgb) * u_live_p%d.%s;"
                        % (k, k // 4, "xyzw"[k % 4]))
        body.append("gl_Position.xy += live_d / 2047.0;")
        # Move the glasses and nearby fingers together. Feather down the forearm.
        # The expression sheet has separate small offsets for brows and gaze.
        body.append("""
            vec2 live_xy = a_position.xy * 0.5;
            float live_grip = (1.0 - smoothstep(452.0, 505.0, live_xy.x)) * (1.0 - smoothstep(224.0, 315.0, live_xy.y));
            float live_brow = smoothstep(118.0, 148.0, live_xy.y) * (1.0 - smoothstep(150.0, 175.0, live_xy.y));
            float live_eye = smoothstep(152.0, 170.0, live_xy.y) * (1.0 - smoothstep(182.0, 202.0, live_xy.y));
            gl_Position.y += u_live_gesture.x + u_live_gesture.y * live_grip + u_live_gesture.z * live_brow;
            gl_Position.x += u_live_gesture.w * live_eye;
            float tail = smoothstep(607.0, 669.0, live_xy.x) * smoothstep(106.0, 245.0,live_xy.y);
            gl_Position.x += tail * (1.0 - smoothstep(276.0, 402.0, live_xy.y)) * u_live_pony;
        """)
        renpy.register_shader("afterwork.live_rig%d" % count, variables="\n".join(variables), vertex_functions="""
            vec2 live_decode(vec3 c) {
                // 한 칸(RGB 24비트)에 x 12비트와 y 12비트를 담았다. 2048이 0이다.
                vec3 b = floor(c * 255.0 + 0.5);
                float gh = floor(b.g / 16.0);
                return vec2(b.r * 16.0 + gh, (b.g - gh * 16.0) * 256.0 + b.b) - 2048.0;
            }
        """, vertex_50="\n".join(body))

    for _live_count in range(1, LIVE_RIG_MAX_FEATURES + 1):
        _live_register_shader(_live_count)

init -5 python:
    import array as _lr_array
    import json as _lr_json
    import math as _lr_math
    import random as _lr_random
    import time as _lr_time

    LIVE_RIG_ON = True
    LIVE_RIG_POWER = 0.84         # 리그 기본 연기 세기(studio.js config.power)
    LIVE_BLINK_GAP = (2.4, 5.6)   # 깜빡임 사이 시간(초)
    LIVE_RIG_FORCE = None         # 검사용: {"p": 자세 값, "h": 머리카락 관절 값}으로 고정한다(깜빡임·입 모양 없음)
    _LR_RAD = _lr_math.pi / 180

    def _lr_smooth(a, b, x):
        t = min(1.0, max(0.0, (x - a) / (b - a)))
        return t * t * (3 - 2 * t)

    def _lr_clamp(x, a, b):
        return max(a, min(x, b))

    def _lr_scan():
        found = {}
        for path in renpy.list_files():
            parts = path.split("/")
            if len(parts) == 6 and parts[:2] == ["images", "characters"] and parts[3] == "live" and parts[5] == "live.json":
                found[(parts[2], parts[4])] = path
        return found

    LIVE_RIG_FILES = _lr_scan()

    def _lr_base_scan():
        # 옷만 바꾼 의상 폴더가 어느 포즈의 리그를 빌려 쓰는지 모은다. 빌려 쓸 포즈가 없으면 그 폴더는 쓰지 않는다.
        bases = {}
        for (who, key), path in list(LIVE_RIG_FILES.items()):
            try:
                with renpy.file(path) as f:
                    meta = _lr_json.load(f)
            except Exception:
                meta = {}
            base = meta.get("base")
            if base is None:
                continue
            if base == key or (who, base) not in LIVE_RIG_FILES:
                LIVE_RIG_FILES.pop((who, key), None)
                continue
            bases[(who, key)] = base
        # 빌려 쓰는 포즈도 옷만 바꾼 폴더면 리그가 없으니 쓰지 않는다.
        for (who, key), base in list(bases.items()):
            if (who, base) in bases:
                bases.pop((who, key))
                LIVE_RIG_FILES.pop((who, key), None)
        return bases

    LIVE_RIG_BASE = _lr_base_scan()

    def live_rig_ready(who, outfit, pose):
        return LIVE_RIG_ON and (who, outfit + "_" + pose) in LIVE_RIG_FILES

    def live_rig_base(who, outfit, pose):
        """옷만 바꾼 의상이면 빌려 쓰는 (의상, 포즈)를, 아니면 그대로 돌려준다."""
        base = LIVE_RIG_BASE.get((who, outfit + "_" + pose))
        return tuple(base.split("_", 1)) if base else (outfit, pose)

    def live_rig_expressions(who, outfit, pose):
        outfit, pose = live_rig_base(who, outfit, pose)
        with renpy.file("images/characters/%s/live/%s_%s/live.json" % (who, outfit, pose)) as f:
            states = _lr_json.load(f)["states"]
        return {name for name in states if "_" not in name}

    # Tempo, tilt, sway, nod, hair stiffness and damping.
    _LR_STYLE = {
        "seoyun": (.82, .94, .87, .85, .83, .78),
        "jihyun": (.92, .64, .60, .73, 1.1, .90),
        "ria": (1.13, 1.17, 1.19, 1.09, 1.04, .67),
        "yujin": (.95, .80, .72, .84, 1.18, .84),
    }

    def _motion_level(name):
        value = getattr(persistent, "rig_" + name, None)
        return .01 * _lr_clamp(100 if value is None else value, 0, 200 if name == "bust" else 150)

    class _LiveHair(object):
        """rig.js의 Hair: 머리카락 관절을 스프링으로 따라가게 한다. 인물마다 관절 수와 계수가 조금씩 다르다."""
        W = (16, 14, 17, 12, 8.3, 6.4, 11, 7.9, 6, 10.2, 10.8, 10.6, 9.1, 11.8)

        def __init__(self, who, count):
            self.who = who
            self.n = count
            self.x = [0.0] * count
            self.v = [0.0] * count
            self.g = [0.0] * count
            self.last_tilt = None
            self.inertia = 0.0

        def step(self, dt, tilt, nod, wind, hair=0.0, spring=1.0, damping=0.78):
            n = int(_lr_math.ceil(dt * 120))
            if n < 1:
                return
            d = dt / n
            x, v, g, w, who, count = self.x, self.v, self.g, self.W, self.who, self.n
            stiff = _lr_clamp(spring, .6, 1.6)
            damp = _lr_clamp(damping, .52, 1.2)
            a, t, f, bias = tilt, hair, wind, nod * .08
            ria = who == "ria"
            # Filter turn velocity, with different phase delays from root to tip.
            old = self.last_tilt
            self.last_tilt = tilt
            velocity = 0. if old is None else _lr_clamp((tilt-old)/dt, -12., 12.)
            self.inertia += (velocity-self.inertia)*(1.-_lr_math.exp(-dt*10.))
            drag = self.inertia
            for _ in range(n):
                if ria:
                    front = a * .42 + t * .16
                    g[0] = _lr_clamp(front + f * .28, -9, 9)
                    g[1] = _lr_clamp(front * .68 + f * .16, -7.5, 7.5)
                else:
                    front = a * .32 + t * .125
                    g[0] = _lr_clamp(front + f * .28, -9, 9)
                    g[1] = _lr_clamp(front * .83 + f * .17, -7.5, 7.5)
                g[2] = _lr_clamp(front * .93 + f * .32, -8.5, 8.5)
                for s in (0, 1):
                    k = 6 if s else 3
                    direction = 1 if s else -1
                    g[k] = _lr_clamp(-a * .55 + t * .36 + f * (.54 if s else .67) + direction * bias, -18, 18)
                    if who == "yujin":
                        g[k + 1] = _lr_clamp(x[k] * .72 + t * .29 + f * (.75 if s else .67), -26, 26)
                        g[k + 2] = _lr_clamp(x[k + 1] * .86 - v[k + 1] * .025 + f * .65 + direction * bias * 1.45, -31, 31)
                    else:
                        g[k + 1] = _lr_clamp(x[k] * .84 + t * .32 + f * (.9 if s else .78), -29, 29)
                        g[k + 2] = _lr_clamp(x[k + 1] * .93 + f * .78 + direction * bias * 2, -37, 37)
                    if ria:
                        mid = 14 + 2 * s
                        g[9 + s] = _lr_clamp(x[k] * .42 + f * .18, -13, 13)
                        g[mid] = _lr_clamp(.58 * x[9 + s] + .16 * x[k + 1] + .15 * f, -7, 7)
                        g[mid + 1] = _lr_clamp(1.1 * x[mid] + .12 * x[k + 2] + .15 * f, -10, 10)
                    else:
                        g[9 + s] = _lr_clamp(x[k] * .69 + f * .33, -17, 17)
                if count >= 14:
                    for k in range(3):
                        follow = x[k] - v[k] * .028
                        g[11 + k] = _lr_clamp(follow * 1.18 + f * (.38 + .09 * k) - bias * .36, -11, 11)
                for k in range(3):
                    g[k] -= drag * (.17, .09, .21)[k]
                for k in (3, 6):
                    g[k] -= .31 * drag
                    g[k+1] -= (.62 if ria else .35) * drag + .018 * v[k]
                    g[k+2] -= (.76 if ria else .42) * drag + .026 * v[k+1]
                    if ria:
                        g[k+2] += .28 * (x[k+1]-x[k])
                for k in range(count):
                    speed = (w[k] if k < 14 else (7.4 if k % 2 else 9.2)) * stiff
                    v[k] += ((g[k] - x[k]) * speed * speed - 2 * damp * speed * v[k]) * d
                    x[k] += v[k] * d

    # 팔 뼈(유진 업무복 접촉 포즈, 서윤 업무복 pose03): rig.js의 solveArm / solveArm03을 그대로 옮겼다.
    _YUJIN_ARMS = {
        1: ((197, 651), (-14, 793), (136, 515), (264, 386)),
        3: ((210, 649), (-12, 785), (146, 508), (270, 383)),
    }

    def _yujin_arm(p, i, c, s):
        (sx, sy), (ex, ey), (wx, wy), (hx, hy) = _YUJIN_ARMS[i]
        dx, dy = p["sway"], -7 * p["breath"]
        u, v = hx - 395, hy - 537 + 29
        tx = hx + dx + p["neck"] + (c - 1) * u - s * v
        ty = hy + dy + p["nod"] + s * u + (c - 1) * v
        angle = (p["wrist"] - .15 * p["tilt"]) * _LR_RAD
        ca, sa = _lr_math.cos(angle), _lr_math.sin(angle)
        x = tx + ca * (wx - hx) - sa * (wy - hy)
        y = ty + sa * (wx - hx) + ca * (wy - hy)
        ax, ay = x - sx - dx, y - sy - dy
        d = _lr_math.hypot(ax, ay)
        a = _lr_math.hypot(ex - sx, ey - sy)
        b = _lr_math.hypot(wx - ex, wy - ey)
        k = (a * a - b * b + d * d) / (2 * d)
        h = _lr_math.sqrt(max(0.0, a * a - k * k))
        bx, by = sx + dx + (k * ax + h * ay) / d, sy + dy + (k * ay - h * ax) / d

        def bone(x0, y0, x1, y1, r):
            C, S = _lr_math.cos(r), _lr_math.sin(r)
            return (C, S, x1 - C * x0 + S * y0, y1 - S * x0 - C * y0)

        return (bone(hx, hy, tx, ty, angle)
                + bone(wx, wy, x, y, _lr_math.atan2(by - y, bx - x) - _lr_math.atan2(ey - wy, ex - wx))
                + bone(sx, sy, sx + dx, sy + dy, _lr_math.atan2(by - sy - dy, bx - sx - dx) - _lr_math.atan2(ey - sy, ex - sx)))

    def _seoyun_anchor(p, x, y):
        u = 1 - _lr_smooth(720, 1860, y)
        return (p["sway"] * u + p["breath"] * (x - 395) * .009 * _lr_math.exp(-((y - 735) ** 2) / 162000.0), -7 * p["breath"] * u)

    def _seoyun_arm(p):
        sx, sy, ex, ey, wx, wy = 613, 646, 831, 929, 636, 1180
        hip = _seoyun_anchor(p, 570, 1180)
        mx, my = _seoyun_anchor(p, sx, sy)
        dx, dy = wx + hip[0] - sx - mx, wy + hip[1] - sy - my
        length = _lr_math.hypot(dx, dy)
        upper2 = (ex - sx) ** 2 + (ey - sy) ** 2
        lower2 = (wx - ex) ** 2 + (wy - ey) ** 2
        along = (upper2 - lower2 + length * length) / (2 * length)
        across = _lr_math.sqrt(max(0.0, upper2 - along * along))
        ax, ay = (along * dx + across * dy) / length, (along * dy - across * dx) / length
        upper = _lr_math.atan2(ay, ax) - _lr_math.atan2(ey - sy, ex - sx)
        lower = _lr_math.atan2(dy - ay, dx - ax) - _lr_math.atan2(wy - ey, wx - ex)
        return (sx + mx + ax, sy + my + ay, _lr_math.cos(upper), _lr_math.sin(upper), _lr_math.cos(lower), _lr_math.sin(lower))

    def live_features(meta, p, h):
        """export.cjs의 feats()와 같은 순서·식으로 특징 값을 만든다."""
        who, pose = meta["who"], meta["pose"]
        tilt = p["tilt"] * _LR_RAD
        c, s = _lr_math.cos(tilt), _lr_math.sin(tilt)
        f = [c - 1, s, p["nod"], p["sway"], p["breath"], p["open"]]
        if who == "yujin":
            f += [p["neck"], _lr_math.cos(p["wrist"] * _LR_RAD) - 1, _lr_math.sin(p["wrist"] * _LR_RAD)]
        f += list(h)
        if who == "jihyun":
            f += [abs(h[0]), abs(h[1]), abs(h[2])]
        bones = ()
        if who == "yujin" and pose in _YUJIN_ARMS:
            bones = _yujin_arm(p, pose, c, s)
        elif who == "seoyun" and pose == 4:
            bones = _seoyun_arm(p)
        rest = meta["bone_rest"]
        f += [b - rest[k] for k, b in enumerate(bones)]
        return f

    # Strength is read from settings every frame. Clothing gains are per pose.
    LIVE_BUST_STRENGTH = 100
    LIVE_BUST_ELASTICITY = 100
    LIVE_BUST_DECAY = 72

    class _V006BustSpring:
        def __init__(self, gain):
            self.gain = gain
            self.reset()

        def reset(self):
            self.last_input = None
            self.x = [0.0] * 4
            self.v = [0.0] * 4

        def step(self, dt, p):
            gain = _lr_clamp(LIVE_BUST_STRENGTH * _motion_level("bust"), 0, 200) * .01 * self.gain
            if not gain:
                self.reset()
                return [0.0] * 4
            target = [p["sway"], p["breath"], p["nod"], p["tilt"]]
            if self.last_input is None or dt > .13:
                self.reset()
                self.last_input = target
            count = int(_lr_math.ceil(dt * 120))
            if count > 0:
                ds = dt / count
                delta = [(b - a) / count for a, b in zip(self.last_input, target)]
                rate = _lr_math.sqrt(_lr_clamp(LIVE_BUST_ELASTICITY, 55, 150) / 100.0)
                damp = _lr_clamp(LIVE_BUST_DECAY, 50, 110) * .01
                for j in range(1, count + 1):
                    breath = self.last_input[1] + j * delta[1]
                    tilt = self.last_input[3] + j * delta[3]
                    for k in range(4):
                        sign = -1 if k < 2 else 1
                        if k % 2:
                            freq = 13.6
                            aim = -4.45 * breath + sign * .153 * tilt
                            lag = 5.4 * delta[1] - .20 * delta[2]
                        else:
                            freq = 11.9
                            aim = .90 * sign * breath + .18 * tilt
                            lag = -.46 * delta[0] - .16 * delta[3]
                        w = freq * rate * (1 + sign * .023)
                        x = self.x[k] + lag
                        self.v[k] += (w * w * (aim - x) - 2 * w * damp * self.v[k]) * ds
                        self.x[k] = x + ds * self.v[k]
                self.last_input = target
            return [limit * _lr_math.tanh(gain * x / limit) for x, limit in zip(self.x, (8, 11, 8, 11))]



    class LiveRig(renpy.Displayable):
        """한 히로인·한 포즈의 실시간 리그. 상태(머리카락·깜빡임 일정)를 가지므로 포즈마다 한 개만 만들어 재사용한다."""

        def __init__(self, who, key, **kwargs):
            super(LiveRig, self).__init__(**kwargs)
            self.who = who
            self.key = key
            self.base = "images/characters/%s/live/%s/" % (who, key)
            with renpy.file(self.base + "live.json") as f:
                self.meta = _lr_json.load(f)
            # 옷만 바꾼 의상: 리그는 base 포즈에서 읽고, replace에 적힌 그림만 이 폴더 것으로 바꾼다.
            self.replace = {}
            if "base" in self.meta:
                own = self.base
                self.replace = {name: own + name for name in self.meta.get("replace", ())}
                self.base = "images/characters/%s/live/%s/" % (who, self.meta["base"])
                with renpy.file(self.base + "live.json") as f:
                    self.meta = _lr_json.load(f)
            self.view = self.meta["view"]
            self.states = self.meta["states"]
            self.sheets = self.meta["sheets"]
            self.expression = "neutral"
            self.hair = _LiveHair(who, self.meta["hair"])
            self.rng = _lr_random.Random(who + key)
            self.last = None
            self.next_blink = None
            self.blink_at = -10.0
            self.blinks = 0  # 검사용: 깜빡인 횟수
            self.images = {}
            # The normal layer stays available for engines without v006 support.
            layers = list(self.meta["layers"])
            motion = self.meta.get("v006_bust")
            self._v006_bust = None
            if motion:
                layers[0] = dict(layers[0], **motion["coefficients"])
                self._v006_bust = _V006BustSpring(motion["gain"])
            self.layers = [self._build(rec) for rec in layers]

        def _image(self, path):
            d = self.images.get(path)
            if d is None:
                d = self.images[path] = renpy.display.im.unoptimized_texture(Image(self.replace.get(path, self.base + path)))
            return d

        def _build(self, rec):
            with renpy.file(self.base + rec["mesh"]) as f:
                data = _lr_array.array("f")
                data.frombytes(f.read())
            V, cols, rows = rec["verts"], rec["cols"], rec["rows"]
            vx, vy = self.view[0], self.view[1]
            geometry = [0.0] * (2 * V)
            geometry[0::2] = [x - vx for x in data[0::4]]
            geometry[1::2] = [y - vy for y in data[1::4]]
            attributes = [0.0] * (4 * V)
            attributes[0::4] = data[2::4]
            attributes[1::4] = data[3::4]
            count = len(rec["features"])
            if count:
                per_row = rec["per_row"]
                tw, th = rec["tex_size"]
                attributes[2::4] = [((k % per_row) * count + 0.5) / tw for k in range(V)]
                attributes[3::4] = [(k // per_row + 0.5) / th for k in range(V)]
            triangles = []
            for r in range(rows - 1):
                for q in range(cols - 1):
                    i = r * cols + q
                    triangles += (i, i + 1, i + cols, i + 1, i + cols + 1, i + cols)
            layout = renpy.gl2.gl2mesh.AttributeLayout()
            layout.add_attribute("a_tex_coord", 2)
            layout.add_attribute("a_live_index", 2)
            mesh = renpy.gl2.gl2mesh2.Mesh2(layout, V, len(triangles) // 3)
            mesh.set_geometry_data(geometry)
            mesh.set_attribute_data(attributes)
            mesh.set_triangle_data(triangles)
            layer = {"mesh": mesh, "features": rec["features"], "scales": rec["scales"],
                     "sheet": rec.get("sheet"), "image": rec.get("image")}
            if count:
                layer["basis"] = renpy.display.im.unoptimized_texture(Image(self.base + rec["basis"]))
                layer["step"] = 1.0 / rec["tex_size"][0]
                layer["shader"] = "afterwork.live_rig%d" % count
            return layer

        def set_expression(self, expression):
            if expression not in self.states:
                expression = "neutral"
            self.expression = expression
            return self

        def _face_state(self, t):
            # 말하는 중이면 입 모양, 아니면 깜빡임 일정에 따라 반쯤·다 감은 눈.
            e = self.expression
            if heroine_talking(self.who):
                beat = _lr_math.sin(t * 23) + .34 * _lr_math.sin(t * 41)
                voice = .6 * _lr_clamp(.42 + .52 * beat, 0, 1)
                for state, level in ((e + "_talk2", .44), (e + "_talk1", .2)):
                    if voice > level and state in self.states:
                        return state, voice
                return e, voice
            if self.next_blink is None or t < self.blink_at - 1.0:
                self.next_blink = t + self.rng.uniform(1.0, LIVE_BLINK_GAP[1])
            if t >= self.next_blink:
                self.blinks += 1
                self.blink_at = self.next_blink
                self.next_blink = t + self.rng.uniform(*LIVE_BLINK_GAP)
            dt = t - self.blink_at
            closed = _lr_smooth(0, .085, dt) * (1 - _lr_smooth(.105, .265, dt))
            if closed > .66 and (e + "_blink") in self.states:
                return e + "_blink", 0.0
            if closed > .2 and (e + "_blink1") in self.states:
                return e + "_blink1", 0.0
            return e, 0.0

        def _params(self, t, voice, state):
            # studio.js의 performancePose(자동 연기)와 같은 식
            tempo, angle, sway, nod, _, _ = _LR_STYLE[self.who]
            a = LIVE_RIG_POWER * _motion_level("motion")
            f = t * tempo * _lr_math.pi / 9
            breath = LIVE_RIG_POWER * _motion_level("breath")
            gesture = .5 + .5 * _lr_math.cos(.37*f)
            if self.who == "ria":
                nod *= 1. + .25 * gesture
            if self.key in ("office_pose01", "casual_pose01") and self.who in ("jihyun", "seoyun"):
                angle *= .82
            p = {
                "breath": breath * (.78 * _lr_math.sin(4 * f - .6) + .19 * _lr_math.sin(8 * f) + .13 * _lr_math.sin(5 * f)),
                "tilt": a * angle * (1.72 * _lr_math.sin(2 * f) + .66 * _lr_math.sin(5 * f)),
                "nod": a * nod * (2.2 * _lr_math.sin(4 * f) + 1.3 * _lr_math.cos(7 * f)) + voice * 2 * _motion_level("motion"),
                "sway": a * sway * 8 * _lr_math.sin(2 * f - .6),
                "open": self.states[state]["open"],
                "neck": 0.0, "wrist": 0.0,
            }
            if self.who == "yujin":
                p["neck"] = a * 1.6 * _lr_math.sin(2 * f - .38)
                p["wrist"] = a * (.38 if self.meta["pose"] in _YUJIN_ARMS else .23) * _lr_math.sin(4 * f - .84)
            wind = LIVE_RIG_POWER * (4.6 * _lr_math.sin(t * _lr_math.pi / 3) + 2.3 * _lr_math.sin(t * 5 * _lr_math.pi / 9))
            return p, wind

        def _gesture(self, t, layer):
            zero = (0., 0., 0., 0.)
            if LIVE_RIG_FORCE is not None:
                return zero
            level = _motion_level("motion")
            if self.who == "jihyun" and layer["sheet"] == "sheet":
                return (0., 0., -.94 * level * _lr_math.sin(t*1.15), 1.12 * level * _lr_math.sin(t*.74))
            if self.who == "yujin" and self.key in ("casual_pose02", "office_pose02", "underwear_pose01"):
                u = (t + 10.) % 13.
                lift = -3.6 * level * _lr_smooth(0., .48, u) * (1. - _lr_smooth(.62, 1.21, u))
                if layer["sheet"] == "optics":
                    return (lift, 0., 0., 0.)
                if layer["image"] in ("tex_0.png", "tex_5.png", "tex_6.png"):
                    return (0., lift, 0., 0.)
            return zero

        def render(self, width, height, st, at):
            t = _lr_time.time() - LIVE_RIG_T0
            dt = 0.0 if self.last is None else _lr_clamp(t - self.last, 0.0, 0.1)
            if self.last is not None and not 0 <= t - self.last <= .13:
                self.hair = _LiveHair(self.who, self.meta["hair"])
                if self._v006_bust:
                    self._v006_bust.reset()
                dt = 0.
            self.last = t
            state, voice = self._face_state(t)
            p, wind = self._params(t, voice, state)
            spring, damping = _LR_STYLE[self.who][-2:]
            self.hair.step(dt, p["tilt"], p["nod"], wind, spring=spring, damping=damping)
            gain = _motion_level("hair")
            h = [gain * value for value in self.hair.x]
            if LIVE_RIG_FORCE is not None:
                # 검사용 고정 자세: 브라우저 리그의 기준 프레임과 같은 값으로 그린다.
                state = self.expression
                p = dict(p, open=0.0, neck=0.0, wrist=0.0)
                p.update(LIVE_RIG_FORCE.get("p", {}))
                h = LIVE_RIG_FORCE.get("h", h)
            phi = live_features(self.meta, p, h)
            if self._v006_bust:
                if LIVE_RIG_FORCE is not None:
                    self._v006_bust.reset()
                    phi.extend([0.0] * 4)
                else:
                    phi.extend(self._v006_bust.step(dt, p))
            rv = renpy.Render(self.view[2], self.view[3])
            for layer in self.layers:
                if layer["sheet"]:
                    image = self._image("sheets/%s.png" % self.sheets[layer["sheet"] + "_" + state])
                else:
                    image = self._image(layer["image"])
                cr = renpy.Render(self.view[2], self.view[3])
                cr.blit(renpy.display.im.render_for_texture(image, width, height, st, at), (0, 0))
                cr.mesh = layer["mesh"]
                cr.add_shader("renpy.texture")
                if "basis" in layer:
                    cr.blit(renpy.display.im.render_for_texture(layer["basis"], width, height, st, at), (0, 0))
                    cr.add_shader(layer["shader"])
                    cr.add_uniform("u_live_step", layer["step"])
                    cr.add_uniform("u_live_gesture", self._gesture(t, layer))
                    pony = 0.
                    if self.who == "ria" and layer["image"] == "tex_0.png":
                        pony = _lr_clamp(.38*h[8] + .24*h[17], -7., 7.)
                    cr.add_uniform("u_live_pony", pony)
                    values = [phi[k] * scale for k, scale in zip(layer["features"], layer["scales"])]
                    values += [0.0] * (-len(values) % 4)
                    for g in range(len(values) // 4):
                        cr.add_uniform("u_live_p%d" % g, tuple(values[4 * g:4 * g + 4]))
                rv.blit(cr, (0, 0))
            renpy.redraw(self, 0)
            return rv

        def visit(self):
            return [self._image(layer["image"]) for layer in self.layers if layer["image"]]

    LIVE_RIG_T0 = _lr_time.time()
    _live_rigs = {}

    def live_rig_for(who, outfit, pose, expression):
        key = outfit + "_" + pose
        rig = _live_rigs.get((who, key))
        if rig is None:
            rig = _live_rigs[(who, key)] = LiveRig(who, key)
        return rig.set_expression(expression)
