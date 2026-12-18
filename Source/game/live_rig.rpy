# 히로인 실시간 리그: codex/character-rigs의 WebGL 리그(CharacterRigs/<인물>/rig.js)를 Ren'Py 셰이더로 옮겼다.
# 몸·얼굴·앞머리·눈썹 네 층을 각각 격자 메쉬로 그리고, 꼭짓점마다 미리 뽑아 둔 가중치(fields)에
# 호흡·고개 기울기·끄덕임·상체 이동·머리카락 관절 값을 곱해 매 프레임 휘게 한다.
# 얼굴과 눈썹은 리그가 그린 시트를 표정·깜빡임·입 모양별로 미리 뽑아 두고 바꿔 끼운다(같은 메쉬를 따라 움직인다).
#
# 자산: images/characters/<인물>/live/<의상>_<포즈>/  (Source/tools/live_rig/export.cjs → pack.py)
#   body.png(리그 좌표의 절반 크기), fringe.png, fields/<층>_<1..7>.png, sheets/*.png, live.json
# 실시간 리그가 없는 포즈는 heroine_face_parts.rpy의 정지 파츠 방식으로 그린다. LIVE_RIG_ON = False면 모두 끈다.

init -6 python:
    renpy.register_shader("afterwork.live_rig", variables="""
        uniform sampler2D tex1;
        uniform sampler2D tex2;
        uniform sampler2D tex3;
        uniform sampler2D tex4;
        uniform sampler2D tex5;
        uniform sampler2D tex6;
        uniform sampler2D tex7;
        uniform vec4 u_live_body;
        uniform vec4 u_live_place;
        uniform vec4 u_live_grid;
        uniform vec4 u_live_h0;
        uniform vec4 u_live_h1;
        uniform vec4 u_live_h2;
        uniform vec4 u_live_h3;
        uniform vec4 u_live_h4;
        attribute vec2 a_tex_coord;
        attribute vec4 a_position;
    """, vertex_functions="""
        float live_sm(float a, float b, float x) {
            float t = clamp((x - a) / (b - a), 0.0, 1.0);
            return t * t * (3.0 - 2.0 * t);
        }
    """, vertex_50="""
        // u_live_body = (고개 기울기 rad, 끄덕임, 상체 이동, 호흡), u_live_place = (입 벌림, 층 x, 층 y, 얼굴 중심 x)
        // u_live_grid = (격자 점 가로, 세로, -, -), u_live_h0..h4 = 머리카락 관절 18개
        vec2 live_uv = (a_tex_coord * (u_live_grid.xy - 1.0) + 0.5) / u_live_grid.xy;
        vec3 f1 = texture2DLod(tex1, live_uv, 0.0).rgb;
        vec3 f2 = texture2DLod(tex2, live_uv, 0.0).rgb;
        vec3 f3 = texture2DLod(tex3, live_uv, 0.0).rgb;
        vec3 f4 = texture2DLod(tex4, live_uv, 0.0).rgb;
        vec3 f5 = texture2DLod(tex5, live_uv, 0.0).rgb;
        vec3 f6 = texture2DLod(tex6, live_uv, 0.0).rgb;
        vec3 f7 = texture2DLod(tex7, live_uv, 0.0).rgb;
        float l_root = f1.r, l_follow = f1.g, l_upper = f1.b;
        float l_ribs = f2.r, l_temple = f2.g, l_lock = f2.b;
        float l_tails = f3.r, l_fall = f3.g, l_wisp = f3.b;
        float l_end = f4.r, l_jaw = f4.g;
        float l_side = f4.b > 0.5 ? 1.0 : -1.0;
        float l_lever = floor(f5.r * 255.0 + 0.5) * 256.0 + floor(f5.g * 255.0 + 0.5);
        l_lever = l_lever / 65535.0 * 4096.0 - 1024.0;
        float l_bangL = f5.b, l_bangR = f6.r, l_pin = f6.g, l_fringe = f6.b;
        float l_pinFollow = f7.r, l_pinBreath = f7.g * 8.0 - 4.0;

        float l_x = u_live_place.y + a_position.x;
        float l_y = u_live_place.z + a_position.y;
        float l_a = l_x - u_live_place.w;
        float l_tilt = u_live_body.x, l_nod = u_live_body.y, l_sway = u_live_body.z, l_breath = u_live_body.w;
        float l_c = cos(l_tilt), l_s = sin(l_tilt);

        bool l_left = l_side < 0.0;
        float hk  = l_left ? u_live_h0.w : u_live_h1.z;
        float hk1 = l_left ? u_live_h1.x : u_live_h1.w;
        float hk2 = l_left ? u_live_h1.y : u_live_h2.x;
        float hs  = l_left ? u_live_h2.y : u_live_h2.z;
        float hm  = l_left ? u_live_h3.z : u_live_h4.x;
        float hm1 = l_left ? u_live_h3.w : u_live_h4.y;
        float l_tail = hk1 + l_fall * (hk2 - hk1);
        float l_strand = hs * (1.0 - l_wisp) + l_wisp * (hm * (1.0 - l_end) + hm1 * l_end);
        float l_hair = l_temple * hk * 0.56 * (1.0 - l_lock) + l_lock * l_strand + l_tails * l_tail * 0.86;
        float l_local = u_live_h0.y + l_bangL * (u_live_h0.x - u_live_h0.y) + l_bangR * (u_live_h0.z - u_live_h0.y);
        float l_tip = u_live_h3.x + l_bangL * (u_live_h2.w - u_live_h3.x) + l_bangR * (u_live_h3.y - u_live_h3.x);
        float l_bang = l_fringe * (l_local + (l_tip - l_local) * live_sm(325.0, 409.0, l_y));

        float l_lateral = live_sm(112.0, 178.0, abs(l_a));
        float l_reach = l_lever * (1.0 - l_lateral) + 0.5 * (l_lever - sqrt(l_lever * l_lever + 1024.0)) * l_lateral;
        float l_dx = l_sway * l_upper + l_follow * (l_a * (l_c - 1.0) - l_reach * l_s) + l_hair + l_bang + l_breath * l_ribs * l_a * 0.008;
        float l_dy = -7.0 * l_breath * l_upper + l_root * (l_a * l_s + l_lever * (l_c - 1.0) + l_nod)
            + l_side * l_hair * 0.078 * (1.0 - live_sm(478.0, 575.0, l_y) + live_sm(748.0, 875.0, l_y))
            - l_bang * l_bang / 236.0 + u_live_place.x * l_jaw * 3.2;
        l_dx += l_pin * (l_sway * l_pinFollow + l_breath * l_pinBreath - l_dx);
        l_dy += l_pin * (-7.0 * l_breath * l_pinFollow - l_dy);
        gl_Position.xy += vec2(l_dx, l_dy);
    """)

init -5 python:
    import math as _lr_math
    import random as _lr_random
    import time as _lr_time

    LIVE_RIG_ON = True
    LIVE_RIG_FORCE = None         # 검사용: (기울기, 끄덕임, 이동, 호흡, 머리카락 18값)으로 고정한다
    LIVE_RIG_POWER = 0.84         # 리그 기본 연기 세기(studio.js config.power)
    LIVE_BLINK_GAP = (2.4, 5.6)   # 깜빡임 사이 시간(초)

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

    def live_rig_ready(who, outfit, pose):
        return LIVE_RIG_ON and (who, outfit + "_" + pose) in LIVE_RIG_FILES

    class _LiveHair(object):
        """rig.js의 Hair: 머리카락 관절 18개를 스프링으로 따라가게 한다."""
        W = (16, 14, 17, 12, 8.3, 6.4, 11, 7.9, 6, 10.2, 10.8, 10.6, 9.1, 11.8)

        def __init__(self):
            self.x = [0.0] * 18
            self.v = [0.0] * 18
            self.g = [0.0] * 18

        def step(self, dt, tilt, nod, wind, hair=0.0, spring=1.0, damping=0.78):
            n = int(_lr_math.ceil(dt * 120))
            if n < 1:
                return
            d = dt / n
            x, v, g, w = self.x, self.v, self.g, self.W
            stiff = _lr_clamp(spring, .6, 1.6)
            damp = _lr_clamp(damping, .52, 1.2)
            a, t, f, bias = tilt, hair, wind, nod * .08
            for _ in range(n):
                front = a * .42 + t * .16
                g[0] = _lr_clamp(front + f * .28, -9, 9)
                g[1] = _lr_clamp(front * .68 + f * .16, -7.5, 7.5)
                g[2] = _lr_clamp(front * .93 + f * .32, -8.5, 8.5)
                for s in (0, 1):
                    k = 6 if s else 3
                    direction = 1 if s else -1
                    g[k] = _lr_clamp(-a * .55 + t * .36 + f * (.54 if s else .67) + direction * bias, -18, 18)
                    g[k + 1] = _lr_clamp(x[k] * .84 + t * .32 + f * (.9 if s else .78), -29, 29)
                    g[k + 2] = _lr_clamp(x[k + 1] * .93 + f * .78 + direction * bias * 2, -37, 37)
                    mid = 14 + 2 * s
                    g[9 + s] = _lr_clamp(x[k] * .42 + f * .18, -13, 13)
                    g[mid] = _lr_clamp(.58 * x[9 + s] + .16 * x[k + 1] + .15 * f, -7, 7)
                    g[mid + 1] = _lr_clamp(1.1 * x[mid] + .12 * x[k + 2] + .15 * f, -10, 10)
                for k in range(3):
                    follow = x[k] - v[k] * .028
                    g[11 + k] = _lr_clamp(follow * 1.18 + f * (.38 + .09 * k) - bias * .36, -11, 11)
                for k in range(18):
                    speed = (w[k] if k < 14 else (7.4 if k % 2 else 9.2)) * stiff
                    v[k] += ((g[k] - x[k]) * speed * speed - 2 * damp * speed * v[k]) * d
                    x[k] += v[k] * d

    class LiveRig(renpy.Displayable):
        """한 히로인·한 포즈의 실시간 리그. 상태(머리카락·깜빡임 일정)를 가지므로 포즈마다 한 개만 만들어 재사용한다."""

        LAYERS = (("body", None), ("face", "sheet"), ("fringe", None), ("brow", "brows"))

        def __init__(self, who, key, **kwargs):
            super(LiveRig, self).__init__(**kwargs)
            import json as _json
            self.who = who
            self.key = key
            self.base = "images/characters/%s/live/%s/" % (who, key)
            with renpy.file(self.base + "live.json") as f:
                self.meta = _json.load(f)
            self.expression = "neutral"
            self.hair = _LiveHair()
            self.rng = _lr_random.Random(who + key)
            self.last = None
            self.next_blink = None
            self.blink_at = -10.0
            self.blinks = 0  # 검사용: 깜빡인 횟수
            self.meshes = {}
            self.fields = {}
            for name in ("body", "face", "fringe"):
                rec = self.meta["meshes"][name]
                n, m = rec["grid"]
                w, h = rec["rect"][2], rec["rect"][3]
                self.meshes[name] = renpy.gl2.gl2mesh2.Mesh2.texture_grid_mesh(n + 1, m + 1, 0.0, 0.0, float(w), float(h), 0.0, 0.0, 1.0, 1.0)
                self.fields[name] = [renpy.display.im.unoptimized_texture(Image(self.base + "fields/%s_%d.png" % (name, k))) for k in range(1, 8)]
            self.images = {}

        def _image(self, path):
            d = self.images.get(path)
            if d is None:
                d = self.images[path] = renpy.display.im.unoptimized_texture(Image(self.base + path))
            return d

        def _sheet(self, prefix, state):
            sheets = self.meta["sheets"]
            name = state if state in sheets else self.expression
            if name not in sheets:
                name = "neutral"
            stem = sheets[(prefix + "_" + name) if prefix else name]
            return self._image("sheets/%s.png" % stem)

        def set_expression(self, expression):
            if expression not in self.meta["sheets"]:
                expression = "neutral"
            self.expression = expression
            return self

        def _face_state(self, t):
            # 말하는 중이면 입 모양, 아니면 깜빡임 일정에 따라 반쯤·다 감은 눈.
            e = self.expression
            sheets = self.meta["sheets"]
            if heroine_talking(self.who):
                beat = _lr_math.sin(t * 23) + .34 * _lr_math.sin(t * 41)
                voice = .6 * _lr_clamp(.42 + .52 * beat, 0, 1)
                for state, level in ((e + "_talk2", .44), (e + "_talk1", .2)):
                    if voice > level and state in sheets:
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
            if closed > .66 and (e + "_blink") in sheets:
                return e + "_blink", 0.0
            if closed > .2 and (e + "_blink1") in sheets:
                return e + "_blink1", 0.0
            return e, 0.0

        def _params(self, t, voice):
            a = LIVE_RIG_POWER
            f = t * _lr_math.pi / 9
            breath = a * (.78 * _lr_math.sin(4 * f - .6) + .19 * _lr_math.sin(8 * f) + .13 * _lr_math.sin(5 * f))
            tilt = a * (1.72 * _lr_math.sin(2 * f) + .66 * _lr_math.sin(5 * f))
            nod = a * (2.2 * _lr_math.sin(4 * f) + 1.3 * _lr_math.cos(7 * f)) + voice * 2
            sway = a * 8 * _lr_math.sin(2 * f - .6)
            wind = a * (4.6 * _lr_math.sin(t * _lr_math.pi / 3) + 2.3 * _lr_math.sin(t * 5 * _lr_math.pi / 9))
            return tilt, nod, sway, breath, wind

        def render(self, width, height, st, at):
            t = _lr_time.time() - LIVE_RIG_T0
            dt = 0.0 if self.last is None else _lr_clamp(t - self.last, 0.0, 0.1)
            self.last = t
            state, voice = self._face_state(t)
            tilt, nod, sway, breath, wind = self._params(t, voice)
            self.hair.step(dt, tilt, nod, wind)
            h = self.hair.x
            if LIVE_RIG_FORCE is not None:
                # 검사용 고정 자세: 브라우저 리그의 기준 프레임과 같은 값으로 그린다(깜빡임·입 모양 없음).
                tilt, nod, sway, breath, h = LIVE_RIG_FORCE
                state = self.expression
            opened = .6 if state.endswith("_talk2") else .3 if state.endswith("_talk1") else 0.0
            ox, oy = self.meta["offsets"]
            uniforms = {
                "u_live_body": (tilt * _lr_math.pi / 180, nod, sway, breath),
                "u_live_h0": (h[0], h[1], h[2], h[3]),
                "u_live_h1": (h[4], h[5], h[6], h[7]),
                "u_live_h2": (h[8], h[9], h[10], h[11]),
                "u_live_h3": (h[12], h[13], h[14], h[15]),
                "u_live_h4": (h[16], h[17], 0.0, 0.0),
            }
            layers = (
                ("body", self._image("body.png")),
                ("face", self._sheet("", state)),
                ("fringe", self._image("fringe.png")),
                ("face", self._sheet("brows", state)),
            )
            rv = renpy.Render(2080, 3120)
            for mesh_name, image in layers:
                rec = self.meta["meshes"][mesh_name]
                x, y, w, h_ = rec["rect"]
                n, m = rec["grid"]
                cr = renpy.Render(w, h_)
                for tex in [image] + self.fields[mesh_name]:
                    cr.blit(renpy.display.im.render_for_texture(tex, w, h_, st, at), (0, 0))
                cr.mesh = self.meshes[mesh_name]
                cr.add_shader("renpy.texture")
                cr.add_shader("afterwork.live_rig")
                for k, v in uniforms.items():
                    cr.add_uniform(k, v)
                cr.add_uniform("u_live_place", (opened, float(x), float(y), 416.0 + ox))
                cr.add_uniform("u_live_grid", (float(n + 1), float(m + 1), 0.0, 0.0))
                rv.blit(cr, (int(x) + 660, int(y)))
            renpy.redraw(self, 0)
            return rv

        def visit(self):
            return [self._image("body.png"), self._image("fringe.png")]

    LIVE_RIG_T0 = _lr_time.time()
    _live_rigs = {}

    def live_rig_for(who, outfit, pose, expression):
        key = outfit + "_" + pose
        rig = _live_rigs.get((who, key))
        if rig is None:
            rig = _live_rigs[(who, key)] = LiveRig(who, key)
        return rig.set_expression(expression)
