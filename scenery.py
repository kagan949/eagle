# -*- coding: utf-8 -*-
"""
Живые карты: многослойный параллакс и анимация мира под самолётом.

Каждая карта собирается из бесшовных полос шириной P пикселей (дальние
слои едут медленно, ближние быстро — так появляется глубина) и из
«живых» объектов, которые рисуются каждый кадр: волны, блики солнца,
корабли, машины, прожекторы, сияние, айсберги, луноход и т. д.

Все движения — чистые функции от (camera_x, time_ms), поэтому сцене не
нужен отдельный update(): кадр всегда вычисляется из текущего времени.

  scn = get_scenery(theme, index)
  scn.draw(screen, camera_x, time_ms, y_offset, alpha)
"""

import math
import random

import pygame

W, H = 1200, 600
P = 2400                       # период бесшовной прокрутки
TAU = math.pi * 2


# ------------------------------------------------------------
#  утилиты
# ------------------------------------------------------------

def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def mix(a, b, t):
    t = clamp(t, 0.0, 1.0)
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def light(c, t):
    return mix(c, (255, 255, 255), t)


def dark(c, t):
    return mix(c, (0, 0, 0), t)


def hash01(*args):
    """Детерминированный «случай» 0..1 — для мерцаний без хранения состояния."""
    h = 2166136261
    for a in args:
        h = ((h ^ (int(a) & 0xffffffff)) * 16777619) & 0xffffffff
    h ^= h >> 13
    h = (h * 0x5bd1e995) & 0xffffffff
    h ^= h >> 15
    return (h & 0xffffff) / float(0xffffff)


class Periodic:
    """Сумма синусоид с целым числом периодов на P — бесшовна на стыке."""

    def __init__(self, rng, terms):
        self.c = [(n, a, rng.uniform(0, TAU)) for n, a in terms]

    def __call__(self, x):
        return sum(a * math.sin(TAU * n * x / P + ph) for n, a, ph in self.c)


def clip_to(layer, mask_src):
    mask = mask_src.copy()
    mask.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
    layer.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return layer


def vgrad(surf, x0, x1, y0, y1, c1, c2, alpha=255):
    span = max(1, y1 - y0)
    for y in range(int(y0), int(y1)):
        c = mix(c1, c2, (y - y0) / span)
        pygame.draw.line(surf, (*c, alpha), (x0, y), (x1, y))


def wrap_draw(fn, x, w):
    """Рисует объект в полосе P и его копию у шва."""
    fn(x)
    if x + w > P:
        fn(x - P)
    if x < 0:
        fn(x + P)


def sx(wx, cam, par):
    """Мировая X объекта слоя -> экранная X (с повтором через P)."""
    return (wx - cam * par + 250) % P - 250


_puffs = {}


def puff(r, color):
    key = (int(r), color)
    s = _puffs.get(key)
    if s is None:
        r = max(2, int(r))
        s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        for i in range(r, 0, -1):
            a = int(255 * (1 - i / r) ** 1.4)
            pygame.draw.circle(s, (*color, a), (r, r), i)
        _puffs[key] = s
    return s


def draw_puff(target, x, y, r, color, alpha):
    if alpha <= 2 or r < 1:
        return
    s = puff(r, color)
    s.set_alpha(int(clamp(alpha, 0, 255)))
    target.blit(s, (int(x - s.get_width() / 2), int(y - s.get_height() / 2)))


class Strip:
    """Бесшовная полоса-слой с параллаксом."""

    def __init__(self, full, par, y0=None):
        # обрезаем прозрачный верх, чтобы блит был дешевле
        if y0 is None:
            rect = full.get_bounding_rect()
            y0 = rect.top
        self.y0 = y0
        self.surf = full.subsurface((0, y0, P, H - y0)).copy()
        self.par = par

    def draw(self, target, cam, t, yoff):
        x = -(int(cam * self.par) % P)
        y = self.y0 + yoff
        if y >= H:
            return
        target.blit(self.surf, (x, y))
        if x + P < W:
            target.blit(self.surf, (x + P, y))


def ridge_strip(f, base_y, amp, c_top, c_bot, par, step=4, sharp=False):
    s = pygame.Surface((P, H), pygame.SRCALPHA)
    pts = []
    for x in range(0, P + step, step):
        v = f(x)
        if sharp:
            v = 1.0 - abs(v) * 2.0
        pts.append((x, base_y - amp * v))
    pygame.draw.polygon(s, c_top, pts + [(P, H), (0, H)])
    top = int(min(p[1] for p in pts))
    g = pygame.Surface((P, H), pygame.SRCALPHA)
    vgrad(g, 0, P, top, H, c_top, c_bot)
    s.blit(clip_to(g, s), (0, 0))
    return s, pts


# ------------------------------------------------------------
#  общие живые объекты
# ------------------------------------------------------------

def snowfall(count, seed, speed=1.0, color=(240, 248, 255)):
    rng = random.Random(seed)
    flakes = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.6, 1.6),
               rng.uniform(0, TAU), rng.choice((1, 1, 2))) for _ in range(count)]

    def draw(target, cam, t, yoff):
        for x0, y0, s, ph, r in flakes:
            y = (y0 + t * 0.045 * s * speed) % (H + 10) - 5
            x = (x0 - cam * 0.9 * s + math.sin(t * 0.0012 + ph) * 14) % W
            pygame.draw.circle(target, color, (int(x), int(y)), r)
    return draw


def dust_devil(wx0, ground_y, par, color, height=130, seed=0):
    def draw(target, cam, t, yoff):
        wx = wx0 + t * 0.018
        x = sx(wx, cam, par)
        if not -80 < x < W + 80:
            return
        for k in range(22):
            hgt = k / 22.0
            ang = t * 0.011 + k * 0.75 + seed
            r = 4 + hgt * 30
            px = x + math.cos(ang) * r + math.sin(t * 0.002 + k) * hgt * 10
            py = ground_y + yoff - hgt * height
            draw_puff(target, px, py, 4 + hgt * 9, color, 70 * (1 - hgt * 0.6))
    return draw


def draw_rover(target, x, y, t, body=(214, 214, 206)):
    pygame.draw.rect(target, dark(body, 0.2), (x - 22, y - 16, 44, 9))
    pygame.draw.rect(target, body, (x - 20, y - 18, 40, 6))
    pygame.draw.line(target, (60, 60, 60), (x + 8, y - 18), (x + 12, y - 32), 2)
    pygame.draw.circle(target, (230, 230, 230), (x + 12, y - 33), 4, 1)
    pygame.draw.rect(target, (40, 60, 120), (x - 18, y - 26, 20, 5))   # панели
    for wx in (-16, -2, 12):
        pygame.draw.circle(target, (40, 40, 42), (x + wx, y - 4), 5)
        a = t * 0.01
        pygame.draw.line(target, (120, 120, 120), (x + wx, y - 4),
                         (x + wx + math.cos(a) * 4, y - 4 + math.sin(a) * 4), 1)


# ------------------------------------------------------------
#  СЦЕНА
# ------------------------------------------------------------

class Scenery:
    def __init__(self, theme, index):
        self.theme = theme
        self.index = index
        self.rng = random.Random(5151 + index * 97)
        self.items = []
        self._tmp = None
        top = tuple(theme["top"])
        bottom = tuple(theme["bottom"])
        self.top, self.bottom = top, bottom
        self.haze = light(bottom, 0.08)
        self.sun = tuple(theme.get("sun", (255, 250, 230)))
        self.sun_pos = tuple(theme.get("sun_pos", (900, 150)))
        self.show_sun = bool(theme.get("show_sun", True))
        scene = theme.get("scene", "ocean")
        getattr(self, "_build_" + scene, self._build_ocean)()

    # ---------- отрисовка ----------

    def draw(self, screen, cam, t, yoff=0, alpha=255):
        if alpha <= 3:
            return
        if alpha >= 250:
            for item in self.items:
                item(screen, cam, t, yoff)
            return
        if self._tmp is None:
            self._tmp = pygame.Surface((W, H), pygame.SRCALPHA)
        self._tmp.fill((0, 0, 0, 0))
        for item in self.items:
            item(self._tmp, cam, t, yoff)
        self._tmp.set_alpha(alpha)
        screen.blit(self._tmp, (0, 0))

    def add_strip(self, full, par, y0=None):
        strip = Strip(full, par, y0)
        self.items.append(strip.draw)
        return strip

    # ==========================================================
    #  ОКЕАН: волны, блики, острова с пальмами, корабли, чайки
    # ==========================================================

    def _build_ocean(self):
        rng = self.rng
        hz = 440
        sea_far = mix(self.bottom, (40, 120, 160), 0.45)
        sea_near = mix(dark(self.top, 0.35), (6, 40, 76), 0.6)

        # море — неподвижный градиент (вода не «уезжает»)
        sea = pygame.Surface((W, H - hz))
        vgrad(sea, 0, W, 0, H - hz, sea_far, sea_near)
        sea = sea.convert()
        self.items.append(lambda s, c, t, y: s.blit(sea, (0, hz + y)))

        # дальний берег у горизонта
        f = Periodic(rng, [(3, 1.0), (7, 0.5), (13, 0.25)])
        coast = pygame.Surface((P, H), pygame.SRCALPHA)
        col = mix(self.bottom, (70, 110, 120), 0.35)
        pts = [(x, hz - max(0.0, f(x)) * 16) for x in range(0, P + 4, 4)]
        pygame.draw.polygon(coast, col, pts + [(P, hz + 1), (0, hz + 1)])
        self.add_strip(coast, 0.05)

        # волны: строки ближе к зрителю — крупнее и быстрее
        rows = []
        for i in range(18):
            p = (i + 1) / 18.0
            y = hz + 4 + (H - hz) * p ** 1.7
            strip = pygame.Surface((P, 5), pygame.SRCALPHA)
            x = 0
            while x < P:
                ln = int(6 + 34 * p * rng.uniform(0.5, 1.4))
                a = int(40 + 110 * p * rng.uniform(0.5, 1.0))
                c = light(mix(sea_far, sea_near, p), 0.35 + 0.25 * rng.random())
                pygame.draw.line(strip, (*c, a), (x, 2), (min(P, x + ln), 2),
                                 1 if p < 0.5 else 2)
                x += ln + int(rng.uniform(10, 60) * (0.4 + p))
            rows.append((p, y, strip, rng.uniform(0, TAU)))

        def waves(target, cam, t, yoff):
            for p, y, strip, ph in rows:
                x = -(int(cam * (0.12 + 0.95 * p) + t * 0.012 * (0.5 + p)) % P)
                yy = int(y + yoff + math.sin(t * 0.0022 + ph) * 2.0 * p)
                target.blit(strip, (x, yy))
                if x + P < W:
                    target.blit(strip, (x + P, yy))
        self.items.append(waves)

        # солнечная дорожка
        if self.show_sun:
            sx0 = self.sun_pos[0]
            glints = []
            for _ in range(150):
                p = rng.random() ** 1.3
                y = hz + 3 + (H - hz - 6) * p
                spread = 14 + 160 * p
                glints.append((sx0 + rng.gauss(0, spread * 0.45), y,
                               rng.uniform(0, TAU), 3 + 16 * p))
            gl = light(self.sun, 0.3)

            def glitter(target, cam, t, yoff):
                for x, y, ph, ln in glints:
                    v = math.sin(t * 0.007 + ph)
                    if v > 0.55:
                        pygame.draw.line(target, gl, (x - ln / 2, y + yoff),
                                         (x + ln / 2, y + yoff), 1)
            self.items.append(glitter)

        # острова с пальмами (средний план)
        isl = pygame.Surface((P, H), pygame.SRCALPHA)
        palms = []
        base = hz + 22
        for k in range(3):
            cx = int(P * (k + rng.uniform(0.1, 0.7)) / 3)
            w = rng.randint(220, 380)
            hgt = rng.randint(60, 110)

            def one(x, w=w, hgt=hgt):
                pts = []
                for i in range(0, 41):
                    u = i / 40.0
                    yy = base - hgt * (math.sin(u * math.pi) ** 1.4) * (
                        0.85 + 0.15 * math.sin(u * 17 + k))
                    pts.append((x - w / 2 + w * u, yy))
                pygame.draw.polygon(isl, (34, 92, 60), pts + [(x + w / 2, base)])
                top = base - hgt
                g = pygame.Surface((P, H), pygame.SRCALPHA)
                vgrad(g, int(x - w / 2), int(x + w / 2), top, base,
                      (66, 140, 82), (24, 70, 48))
                mask = pygame.Surface((P, H), pygame.SRCALPHA)
                pygame.draw.polygon(mask, (255, 255, 255), pts + [(x + w / 2, base)])
                isl.blit(clip_to(g, mask), (0, 0))
                pygame.draw.ellipse(isl, (226, 206, 150),
                                    (x - w / 2 - 14, base - 5, w + 28, 10))
                pygame.draw.ellipse(isl, (220, 240, 240),
                                    (x - w / 2 - 22, base - 1, w + 44, 5), 1)
            wrap_draw(one, cx, w)
            for _ in range(rng.randint(3, 5)):
                px = cx + rng.uniform(-0.3, 0.3) * w
                u = (px - (cx - w / 2)) / w
                py = base - hgt * (math.sin(u * math.pi) ** 1.4) * 0.9
                palms.append((px, py, rng.randint(26, 40), rng.uniform(0, TAU)))
        self.add_strip(isl, 0.3)

        def palm_draw(target, cam, t, yoff):
            for px, py, hgt, ph in palms:
                x = sx(px, cam, 0.3)
                if not -60 < x < W + 60:
                    continue
                sway = math.sin(t * 0.0016 + ph) * 0.16
                tx = x + math.sin(sway) * hgt + hgt * 0.15
                ty = py + yoff - hgt
                pygame.draw.line(target, (92, 70, 44), (x, py + yoff), (tx, ty), 3)
                for j in range(7):
                    a = -math.pi + j * math.pi / 6 + sway * 2
                    ex = tx + math.cos(a) * 18
                    ey = ty + math.sin(a) * 7 + 6
                    pygame.draw.line(target, (28, 96, 44), (tx, ty), (ex, ey), 3)
                    pygame.draw.line(target, (60, 140, 64), (tx, ty), (ex, ey - 1), 1)
        self.items.append(palm_draw)

        # корабли с кильватером и дымом
        ships = [(rng.uniform(0, P), hz + 46, 0.48, 0.55, 1.0),
                 (rng.uniform(0, P), hz + 96, 0.8, -0.9, 1.35)]

        def ship_draw(target, cam, t, yoff):
            for wx0, y, par, speed, sc in ships:
                wx = wx0 + t * 0.02 * speed
                x = sx(wx, cam, par)
                if not -200 < x < W + 200:
                    continue
                y = y + yoff + math.sin(t * 0.0014 + wx0) * 1.5
                d = 1 if speed > 0 else -1
                L = 120 * sc
                hull = [(x - L / 2, y - 8 * sc), (x + L / 2 + 10 * sc * d, y - 10 * sc),
                        (x + L / 2 - 4 * sc, y + 3 * sc), (x - L / 2 + 6 * sc, y + 3 * sc)]
                if d < 0:
                    hull = [(2 * x - px, py) for px, py in hull]
                # кильватер
                stern = x - L / 2 * d
                for k in range(5):
                    ln = (40 + k * 26) * sc
                    a = 140 - k * 25
                    fl = 0.6 + 0.4 * math.sin(t * 0.01 + k)
                    pygame.draw.line(target, (*light((120, 170, 200), 0.6),),
                                     (stern, y + 2 + k * 0.6),
                                     (stern - ln * d * fl, y + 3 + k * 1.4), 1 if k else 2)
                pygame.draw.polygon(target, (58, 64, 74), hull)
                pygame.draw.line(target, (30, 34, 40), (hull[0][0], hull[0][1] + 6 * sc),
                                 (hull[1][0], hull[1][1] + 7 * sc), 2)
                # надстройка, мачта, труба
                pygame.draw.rect(target, (84, 90, 100),
                                 (x - 26 * sc, y - 22 * sc, 40 * sc, 14 * sc))
                pygame.draw.rect(target, (100, 106, 116),
                                 (x - 14 * sc, y - 32 * sc, 20 * sc, 10 * sc))
                pygame.draw.line(target, (60, 64, 70), (x - 4 * sc, y - 32 * sc),
                                 (x - 4 * sc, y - 52 * sc), 2)
                pygame.draw.line(target, (60, 64, 70), (x - 12 * sc, y - 46 * sc),
                                 (x + 4 * sc, y - 46 * sc), 1)
                fx = x + 18 * sc * -d
                pygame.draw.rect(target, (50, 52, 58),
                                 (fx - 5 * sc, y - 30 * sc, 10 * sc, 10 * sc))
                if int(t / 500) % 2:
                    pygame.draw.circle(target, (255, 90, 80),
                                       (int(x - 4 * sc), int(y - 53 * sc)), 2)
                for k in range(7):
                    age = ((t * 0.00035 + k / 7.0) % 1.0)
                    draw_puff(target, fx - d * age * 70 * sc - age * 30,
                              y - 32 * sc - age * 46 * sc, (4 + age * 14) * sc,
                              (110, 112, 120), 150 * (1 - age))
        self.items.append(ship_draw)

        # чайки
        gulls = [(rng.uniform(0, W), rng.uniform(300, 400), rng.uniform(0, TAU))
                 for _ in range(6)]

        def gull_draw(target, cam, t, yoff):
            for x0, y0, ph in gulls:
                x = (x0 + t * 0.035 - cam * 0.55) % (W + 200) - 100
                y = y0 + yoff + math.sin(t * 0.0009 + ph) * 12
                fl = math.sin(t * 0.014 + ph) * 5
                pygame.draw.lines(target, (60, 64, 70), False,
                                  [(x - 8, y - fl), (x, y), (x + 8, y - fl)], 2)
        self.items.append(gull_draw)

    # ==========================================================
    #  ПУСТЫНЯ: столовые горы, дюны, качалки, конвой, марево, смерчи
    # ==========================================================

    def _build_desert(self):
        rng = self.rng
        hz = 410
        sand_l = mix((240, 206, 146), self.bottom, 0.22)
        sand_d = mix((170, 116, 66), self.bottom, 0.12)

        # столовые горы (меза) в дымке
        mesa = pygame.Surface((P, H), pygame.SRCALPHA)
        mcol = mix(sand_d, self.bottom, 0.55)
        x = 0
        while x < P:
            w = rng.randint(90, 260)
            h = rng.randint(30, 80)
            def one(xx, w=w, h=h):
                pts = [(xx, hz), (xx + w * 0.12, hz - h), (xx + w * 0.88, hz - h),
                       (xx + w, hz)]
                pygame.draw.polygon(mesa, mcol, pts)
                for k in range(1, 4):
                    yy = hz - h + h * k / 4
                    pygame.draw.line(mesa, dark(mcol, 0.06),
                                     (xx + w * 0.12 * (1 - k / 4), yy),
                                     (xx + w - w * 0.12 * (1 - k / 4), yy), 1)
                pygame.draw.polygon(mesa, light(mcol, 0.08),
                                    [(xx + w * 0.12, hz - h), (xx + w * 0.3, hz - h),
                                     (xx + w * 0.2, hz), (xx, hz)])
            wrap_draw(one, x, w)
            x += w + rng.randint(80, 320)
        pygame.draw.rect(mesa, mcol, (0, hz, P, 3))
        self.add_strip(mesa, 0.05)

        # марево у горизонта
        mirage = pygame.Surface((P, 16), pygame.SRCALPHA)
        for _ in range(140):
            mx = rng.randint(0, P)
            pygame.draw.line(mirage, (*light(self.bottom, 0.25), rng.randint(30, 90)),
                             (mx, rng.randint(2, 13)), (mx + rng.randint(20, 90), 0), 1)

        def mirage_draw(target, cam, t, yoff):
            for k in range(3):
                x = -(int(cam * 0.06 + math.sin(t * 0.003 + k) * 20 + k * 300) % P)
                mirage.set_alpha(int(120 + 100 * math.sin(t * 0.004 + k * 2)))
                target.blit(mirage, (x, hz - 6 + k * 4 + yoff))
                if x + P < W:
                    target.blit(mirage, (x + P, hz - 6 + k * 4 + yoff))
        self.items.append(mirage_draw)

        # средние дюны + качалки
        f = Periodic(rng, [(4, 1.0), (9, 0.45), (17, 0.2)])
        dunes, pts = ridge_strip(f, hz + 32, 26, mix(sand_l, self.bottom, 0.25),
                                 mix(sand_d, self.bottom, 0.2), 0.22)
        self.add_strip(dunes, 0.22)
        jacks = []
        for k in range(3):
            jx = rng.uniform(0, P)
            jy = hz + 32 - 26 * f(jx) + 2
            jacks.append((jx, jy, rng.uniform(0, TAU)))

        def jack_draw(target, cam, t, yoff):
            col = (52, 40, 32)
            for jx, jy, ph in jacks:
                x = sx(jx, cam, 0.22)
                if not -60 < x < W + 60:
                    continue
                y = jy + yoff
                a = math.sin(t * 0.0021 + ph) * 0.32
                px, py = x, y - 26
                pygame.draw.lines(target, col, False, [(x - 10, y), (px, py), (x + 10, y)], 2)
                hx, hy = px - math.cos(a) * 24, py - math.sin(a) * 24
                cx, cy = px + math.cos(a) * 20, py + math.sin(a) * 20
                pygame.draw.line(target, col, (hx, hy), (cx, cy), 3)
                pygame.draw.polygon(target, col, [(hx, hy - 4), (hx - 5, hy), (hx, hy + 6)])
                pygame.draw.circle(target, col, (int(cx), int(cy + 3)), 4)
                pygame.draw.line(target, (90, 80, 70), (hx - 4, hy + 2), (hx - 4, y), 1)
                pygame.draw.rect(target, col, (hx - 8, y - 3, 8, 3))
        self.items.append(jack_draw)
        self.items.append(dust_devil(rng.uniform(0, P), hz + 50, 0.3,
                                     mix(sand_l, (200, 180, 150), 0.4), 120, 1.0))

        # ближние дюны: освещённые и теневые склоны
        g = Periodic(rng, [(3, 1.0), (6, 0.5), (11, 0.3), (23, 0.1)])
        near = pygame.Surface((P, H), pygame.SRCALPHA)
        base = hz + 110
        prev = base - 55 * g(0)
        for x in range(0, P, 2):
            y = base - 55 * g(x)
            slope = y - prev
            prev = y
            c_top = light(sand_l, 0.08) if slope > 0 else mix(sand_l, sand_d, 0.55)
            pygame.draw.line(near, c_top, (x, y), (x, y + 26))
            pygame.draw.line(near, mix(sand_l, sand_d, 0.35), (x, y + 26), (x, H))
            pygame.draw.line(near, mix(sand_l, sand_d, 0.35), (x + 1, y), (x + 1, H))
        for _ in range(260):          # песчаная рябь
            rx = rng.randint(0, P)
            ry = rng.randint(base + 30, H - 4)
            pygame.draw.arc(near, (*dark(sand_l, 0.12), 120),
                            (rx, ry, rng.randint(14, 40), 6), 0.3, 2.8, 1)
        # дорога
        road_y = H - 56
        pygame.draw.rect(near, (78, 72, 66), (0, road_y, P, 18))
        pygame.draw.line(near, (110, 102, 92), (0, road_y), (P, road_y), 1)
        for x in range(0, P, 60):
            pygame.draw.line(near, (226, 210, 160), (x, road_y + 9), (x + 26, road_y + 9), 2)
        self.add_strip(near, 0.75)

        convoy = [(rng.uniform(0, P), k) for k in range(1)]

        def convoy_draw(target, cam, t, yoff):
            for wx0, _ in convoy:
                for n in range(4):
                    wx = wx0 + t * 0.045 - n * 70
                    x = sx(wx, cam, 0.75)
                    if not -100 < x < W + 100:
                        continue
                    y = road_y + yoff + 6
                    for k in range(4):
                        age = (t * 0.0012 + k / 4 + n * 0.3) % 1.0
                        draw_puff(target, x - 30 - age * 50, y - 4 - age * 18,
                                  5 + age * 14, (200, 178, 140), 110 * (1 - age))
                    pygame.draw.rect(target, (96, 104, 74), (x - 26, y - 16, 34, 13))
                    pygame.draw.rect(target, (80, 88, 62), (x + 8, y - 14, 14, 11))
                    pygame.draw.rect(target, (140, 190, 210), (x + 14, y - 12, 6, 4))
                    for wx_ in (-18, -6, 14):
                        pygame.draw.circle(target, (30, 30, 30), (int(x + wx_), int(y)), 4)
        self.items.append(convoy_draw)

    # ==========================================================
    #  ГОРЫ: снежные пики, лес, канатная дорога, туман, водопад
    # ==========================================================

    def _build_mountains(self):
        rng = self.rng
        far_c = mix(self.bottom, (120, 140, 170), 0.45)
        f = Periodic(rng, [(3, 0.6), (7, 0.35), (15, 0.2), (31, 0.08)])
        far, pts = ridge_strip(f, 300, 120, far_c, mix(far_c, self.bottom, 0.4),
                               0.04, sharp=True)
        # снежные шапки: полигон по гребню с рваной нижней кромкой
        snow = light(self.bottom, 0.55)
        snow_sh = mix(snow, far_c, 0.35)
        lower = []
        for x, y in pts:
            line_y = 268 + 14 * math.sin(x * 0.031) + 8 * math.sin(x * 0.11)
            depth = 10 + 18 * (0.5 + 0.5 * math.sin(x * 0.07))
            lower.append((x, max(y, min(y + depth + (line_y - y) * 0.5, line_y))))
        pygame.draw.polygon(far, snow, pts + lower[::-1])
        pygame.draw.lines(far, snow_sh, False, lower, 2)
        self.add_strip(far, 0.04)

        # туманные полосы между хребтами
        fogs = [(rng.uniform(0, W * 1.5), rng.uniform(330, 400), rng.uniform(140, 260),
                 rng.uniform(0, TAU)) for _ in range(5)]
        fog_col = light(self.bottom, 0.4)
        fog_spr = {}

        def fog_draw(target, cam, t, yoff):
            for x0, y0, r, ph in fogs:
                spr = fog_spr.get(int(r))
                if spr is None:
                    spr = pygame.transform.smoothscale(puff(64, fog_col), (int(r * 2), int(r * 0.5)))
                    fog_spr[int(r)] = spr
                x = (x0 + t * 0.008 - cam * 0.1) % (W + 600) - 300
                spr.set_alpha(int(110 + 50 * math.sin(t * 0.0007 + ph)))
                target.blit(spr, (x - r, y0 + yoff - r * 0.25))

        # средний хребет с лесом
        mid_c = mix(self.bottom, (52, 88, 92), 0.55)
        g = Periodic(rng, [(4, 0.7), (9, 0.3), (19, 0.15)])
        mid, mpts = ridge_strip(g, 400, 70, mid_c, dark(mid_c, 0.25), 0.15)
        tree_c = dark(mid_c, 0.25)
        for x, y in mpts[::2]:
            for k in range(2):
                tx = x + rng.uniform(-4, 4)
                ty = y + rng.uniform(4, 40)
                hh = rng.randint(8, 14)
                pygame.draw.polygon(mid, tree_c, [(tx, ty - hh), (tx - 4, ty), (tx + 4, ty)])
        # водопад
        wf_x = rng.randint(200, P - 200)
        wf_y = 400 - 70 * g(wf_x) + 6
        pygame.draw.rect(mid, dark(mid_c, 0.35), (wf_x - 5, wf_y, 10, 70))
        self.items.append(fog_draw)
        self.add_strip(mid, 0.15)

        def waterfall(target, cam, t, yoff):
            x = sx(wf_x, cam, 0.15)
            if not -20 < x < W + 20:
                return
            y0 = wf_y + yoff
            pygame.draw.rect(target, (196, 220, 236), (x - 4, y0, 8, 70))
            for k in range(6):
                yy = y0 + ((t * 0.12 + k * 12) % 70)
                pygame.draw.line(target, (255, 255, 255), (x - 3, yy), (x + 3, yy + 4), 1)
            draw_puff(target, x, y0 + 70, 14 + 2 * math.sin(t * 0.01), (240, 248, 255), 150)
        self.items.append(waterfall)

        # канатная дорога между двумя вершинами среднего хребта
        ca = rng.randint(300, 900)
        cb = ca + rng.randint(500, 700)
        ya = 400 - 70 * g(ca) - 30
        yb = 400 - 70 * g(cb) - 30

        def cable(target, cam, t, yoff):
            xa, xb = sx(ca, cam, 0.15), sx(cb, cam, 0.15)
            if xb < xa or xb < -50 or xa > W + 50:
                return
            for x, y in ((xa, ya), (xb, yb)):
                pygame.draw.line(target, (50, 54, 60), (x, y + yoff), (x, y + 30 + yoff), 2)
                pygame.draw.line(target, (50, 54, 60), (x - 5, y + yoff), (x + 5, y + yoff), 2)
            sag = 18
            pts = []
            for i in range(21):
                u = i / 20
                pts.append((xa + (xb - xa) * u,
                            ya + (yb - ya) * u + sag * math.sin(u * math.pi) + yoff))
            pygame.draw.lines(target, (60, 60, 66), False, pts, 1)
            u = 0.5 + 0.5 * math.sin(t * 0.00025)
            cx = xa + (xb - xa) * u
            cy = ya + (yb - ya) * u + sag * math.sin(u * math.pi) + yoff
            pygame.draw.line(target, (60, 60, 66), (cx, cy), (cx, cy + 8), 1)
            pygame.draw.rect(target, (210, 50, 46), (cx - 7, cy + 8, 14, 10))
            pygame.draw.rect(target, (190, 220, 240), (cx - 5, cy + 10, 10, 4))
        self.items.append(cable)

        # ближние луга с елями и шале
        near_c = mix((96, 150, 88), self.bottom, 0.15)
        h = Periodic(rng, [(3, 0.8), (8, 0.3), (17, 0.1)])
        near, npts = ridge_strip(h, 500, 40, near_c, dark(near_c, 0.3), 0.55)
        chimneys = []
        for k in range(70):
            x = rng.uniform(0, P)
            y = 500 - 40 * h(x) + rng.uniform(4, 60)
            hh = rng.randint(22, 44)
            c = dark(near_c, rng.uniform(0.45, 0.6))
            for j in range(4):
                w = hh * (0.42 - j * 0.08)
                yy = y - hh * j / 4
                pygame.draw.polygon(near, c, [(x, yy - hh * 0.45), (x - w, yy), (x + w, yy)])
            pygame.draw.line(near, (60, 40, 30), (x, y), (x, y + 5), 2)
        for k in range(4):
            x = rng.uniform(0, P)
            y = 500 - 40 * h(x) + 18
            pygame.draw.rect(near, (130, 90, 60), (x - 16, y - 14, 32, 16))
            pygame.draw.polygon(near, (90, 50, 40), [(x - 20, y - 14), (x, y - 28), (x + 20, y - 14)])
            pygame.draw.rect(near, (250, 220, 140), (x - 6, y - 9, 6, 5))
            pygame.draw.rect(near, (80, 60, 50), (x + 8, y - 30, 5, 10))
            chimneys.append((x + 10, y - 30))
        self.add_strip(near, 0.55)

        def smoke(target, cam, t, yoff):
            for cx, cy in chimneys:
                x = sx(cx, cam, 0.55)
                if not -60 < x < W + 60:
                    continue
                for k in range(6):
                    age = (t * 0.0004 + k / 6) % 1.0
                    draw_puff(target, x + age * 30 + math.sin(t * 0.002 + k) * 3,
                              cy + yoff - age * 50, 3 + age * 10, (230, 232, 236),
                              130 * (1 - age))
        self.items.append(smoke)

        def eagle(target, cam, t, yoff):
            a = t * 0.0005
            x = W * 0.35 + math.cos(a) * 220
            y = 280 + math.sin(a * 2) * 30 + yoff
            fl = math.sin(t * 0.004) * 3
            pygame.draw.lines(target, (40, 34, 30), False,
                              [(x - 14, y - fl), (x - 4, y + 1), (x, y), (x + 4, y + 1), (x + 14, y - fl)], 2)
        self.items.append(eagle)

    # ==========================================================
    #  МЕГАПОЛИС: окна, огни, прожекторы, отражения, трасса
    # ==========================================================

    def _build_city(self):
        rng = self.rng
        hz = 470
        far_c = mix(self.bottom, (34, 30, 64), 0.6)

        def skyline(par, base, hmin, hmax, col, win_p, lit_cols, spires=False):
            s = pygame.Surface((P, H), pygame.SRCALPHA)
            wins, beacons = [], []
            x = 0
            while x < P:
                w = rng.randint(36, 96)
                hgt = rng.randint(hmin, hmax)
                gcol = mix(col, light(col, 0.12), rng.random())

                def one(xx, w=w, hgt=hgt, gcol=gcol):
                    top = base - hgt
                    g = pygame.Surface((w, hgt), pygame.SRCALPHA)
                    vgrad(g, 0, w, 0, hgt, light(gcol, 0.08), dark(gcol, 0.2))
                    s.blit(g, (xx, top))
                    if spires and hgt > hmax * 0.75:
                        pygame.draw.polygon(s, gcol, [(xx + w * 0.3, top), (xx + w * 0.5, top - 40),
                                                      (xx + w * 0.7, top)])
                        pygame.draw.line(s, gcol, (xx + w * 0.5, top - 40), (xx + w * 0.5, top - 64), 2)
                    for wy in range(top + 6, base - 4, 9):
                        for wx in range(xx + 4, xx + w - 5, 7):
                            if rng.random() < win_p:
                                c = rng.choice(lit_cols)
                                pygame.draw.rect(s, c, (wx, wy, 3, 4))
                    return top
                wrap_draw(one, x, w)
                if spires and rng.random() < 0.4:
                    beacons.append((x + w * 0.5, base - hgt - (64 if hgt > hmax * 0.75 else 2)))
                for _ in range(3):
                    wins.append((x + 4 + 7 * rng.randint(0, max(0, (w - 10) // 7)),
                                 base - hgt + 6 + 9 * rng.randint(0, max(0, (hgt - 12) // 9))))
                x += w + rng.randint(2, 14)
            pygame.draw.rect(s, col, (0, base, P, H - base))
            return s, wins, beacons

        far, _, _ = skyline(0.06, hz, 60, 140, far_c, 0.08,
                            [(160, 140, 120), (120, 130, 160)])
        self.add_strip(far, 0.06)

        warm = [(255, 214, 140), (255, 236, 190), (180, 220, 255)]
        mid_c = mix(self.bottom, (22, 24, 44), 0.72)
        mid, wins, beacons = skyline(0.2, hz + 10, 140, 330, mid_c, 0.33, warm, spires=True)

        # прожекторы (до среднего плана)
        beams = [(rng.uniform(0, P), rng.uniform(0, TAU)) for _ in range(3)]
        beam_spr = pygame.Surface((90, 520), pygame.SRCALPHA)
        for y in range(520):
            w = 3 + 42 * (1 - y / 520)
            a = int(46 * (y / 520) ** 0.8)
            pygame.draw.line(beam_spr, (220, 230, 255, a), (45 - w, y), (45 + w, y))
        beam_cache = {}

        def beam_draw(target, cam, t, yoff):
            for bx, ph in beams:
                x = sx(bx, cam, 0.2)
                if not -300 < x < W + 300:
                    continue
                deg = int(math.degrees(math.sin(t * 0.0005 + ph) * 0.55))
                spr = beam_cache.get(deg)
                if spr is None:
                    spr = pygame.transform.rotate(beam_spr, deg)
                    beam_cache[deg] = spr
                ang = math.radians(deg)
                cx = x - math.sin(ang) * 260
                cy = hz + 10 + yoff - math.cos(ang) * 260
                target.blit(spr, spr.get_rect(center=(int(cx), int(cy))))
        self.items.append(beam_draw)
        self.add_strip(mid, 0.2)

        def city_life(target, cam, t, yoff):
            # окна гаснут и загораются
            slot = int(t // 1600)
            for i, (wx, wy) in enumerate(wins):
                x = sx(wx, cam, 0.2)
                if not 0 < x < W:
                    continue
                on = hash01(i, slot + i % 7) > 0.45
                c = warm[i % 3] if on else dark(mid_c, 0.1)
                pygame.draw.rect(target, c, (x, wy + yoff, 3, 4))
            # авиационные огни на крышах
            blink = (t % 1400) < 700
            for i, (bx, by) in enumerate(beacons):
                x = sx(bx, cam, 0.2)
                if -10 < x < W + 10 and (blink if i % 2 else not blink):
                    pygame.draw.circle(target, (255, 60, 50), (int(x), int(by + yoff)), 2)
                    draw_puff(target, x, by + yoff, 9, (255, 60, 50), 120)
        self.items.append(city_life)

        # набережная: отражения в воде
        water_y = hz + 10
        refl_src = mid.subsurface((0, water_y - 140, P, 140)).copy()
        refl = pygame.transform.flip(refl_src, False, True)
        dim = pygame.Surface(refl.get_size(), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 150))
        refl.blit(dim, (0, 0))
        water = pygame.Surface((W, H - water_y))
        vgrad(water, 0, W, 0, H - water_y, dark(mid_c, 0.1), dark(mid_c, 0.5))

        def water_draw(target, cam, t, yoff):
            y0 = water_y + yoff
            target.blit(water, (0, y0))
            base = int(cam * 0.2) % P
            for j in range(0, 120, 3):
                wob = int(math.sin(t * 0.004 + j * 0.35) * (1 + j * 0.05))
                x = -((base + wob) % P)
                area = pygame.Rect(0, j, P, 3)
                target.blit(refl, (x, y0 + j), area)
                if x + P < W:
                    target.blit(refl, (x + P, y0 + j), area)
        self.items.append(water_draw)

        # эстакада с машинами (передний план)
        road_y = H - 74
        near = pygame.Surface((P, H), pygame.SRCALPHA)
        pygame.draw.rect(near, (28, 30, 40), (0, road_y, P, 14))
        pygame.draw.line(near, (70, 74, 90), (0, road_y), (P, road_y), 2)
        for x in range(0, P, 160):
            pygame.draw.rect(near, (24, 26, 34), (x, road_y + 14, 12, H - road_y))
            pygame.draw.line(near, (60, 64, 80), (x + 80, road_y - 26), (x + 80, road_y), 2)
        lamps = [x + 80 for x in range(0, P, 160)]
        self.add_strip(near, 0.85)
        cars = [(rng.uniform(0, P), 1 if k % 2 else -1, rng.uniform(0.8, 1.2))
                for k in range(18)]

        def traffic(target, cam, t, yoff):
            y = road_y + yoff
            for lx in lamps:
                x = sx(lx, cam, 0.85)
                if -20 < x < W + 20:
                    draw_puff(target, x, y - 26, 12, (255, 220, 150), 90)
            for wx0, d, sp in cars:
                wx = wx0 + d * t * 0.11 * sp
                x = sx(wx, cam, 0.85)
                if not -40 < x < W + 40:
                    continue
                yy = y + (4 if d > 0 else 9)
                pygame.draw.rect(target, (40, 44, 56), (x - 9, yy - 4, 18, 5))
                head = x + 9 * d
                tail = x - 9 * d
                pygame.draw.line(target, (255, 250, 220), (head, yy - 2), (head + d * 24, yy - 2), 1)
                draw_puff(target, head, yy - 2, 5, (255, 250, 220), 200)
                draw_puff(target, tail, yy - 2, 4, (255, 40, 40), 200)
        self.items.append(traffic)

    # ==========================================================
    #  АРКТИКА: сияние, ледник, айсберги, станция, позёмка
    # ==========================================================

    def _build_arctic(self):
        rng = self.rng
        hz = 430
        self._aurora(rng, strength=1.0)

        sea = pygame.Surface((W, H - hz))
        vgrad(sea, 0, W, 0, H - hz, mix(self.bottom, (40, 80, 110), 0.5), (8, 22, 40))
        self.items.append(lambda s, c, t, y: s.blit(sea, (0, hz + y)))

        glacier_c = mix(self.bottom, (210, 230, 245), 0.5)
        f = Periodic(rng, [(5, 0.6), (11, 0.3), (23, 0.12)])
        gl, gpts = ridge_strip(f, hz - 18, 22, glacier_c, dark(glacier_c, 0.15), 0.05)
        for _ in range(70):
            x = rng.randint(0, P)
            y0 = hz - 18 - 22 * f(x) + 4
            pygame.draw.line(gl, (*dark(glacier_c, 0.1), 90), (x, y0),
                             (x + rng.randint(-3, 3), min(hz, y0 + rng.randint(6, 20))), 1)
        gl.fill((0, 0, 0, 0), (0, hz, P, H - hz))      # ниже горизонта — море
        pygame.draw.line(gl, light(glacier_c, 0.3), (0, hz - 1), (P, hz - 1), 2)
        self.add_strip(gl, 0.05)

        # айсберги на волне
        bergs = []
        for k in range(5):
            w = rng.randint(60, 160)
            hgt = rng.randint(24, 60)
            spr = pygame.Surface((w, hgt + 26), pygame.SRCALPHA)
            pts = [(0, hgt)]
            n = 6
            for i in range(1, n):
                pts.append((w * i / n, hgt * rng.uniform(0.0, 0.5)))
            pts.append((w, hgt))
            pygame.draw.polygon(spr, (236, 246, 252), pts)
            pygame.draw.polygon(spr, (190, 220, 236), [(p[0], p[1]) for p in pts[len(pts) // 2:]] + [(w * 0.5, hgt)])
            pygame.draw.polygon(spr, (90, 170, 200, 120), [(4, hgt), (w - 4, hgt), (w * 0.7, hgt + 24), (w * 0.25, hgt + 22)])
            bergs.append((rng.uniform(0, P), hz + rng.randint(14, 70), spr, rng.uniform(0, TAU),
                          0.25 + 0.4 * k / 5))

        def berg_draw(target, cam, t, yoff):
            for wx, y, spr, ph, par in sorted(bergs, key=lambda b: b[1]):
                x = sx(wx + t * 0.003, cam, par)
                if not -200 < x < W + 50:
                    continue
                bob = math.sin(t * 0.0012 + ph) * 2
                h = spr.get_height() - 26
                target.blit(spr, (x, y - h + bob + yoff))
                pygame.draw.line(target, (200, 230, 240), (x - 4, y + bob + yoff),
                                 (x + spr.get_width() + 4, y + bob + yoff), 1)
        self.items.append(berg_draw)

        # шельф с трещинами и полярной станцией
        shelf_c = (232, 242, 250)
        g = Periodic(rng, [(4, 0.5), (13, 0.2)])
        shelf, spts = ridge_strip(g, H - 70, 10, shelf_c, (170, 196, 214), 0.75)
        for _ in range(40):
            x = rng.randint(0, P)
            y = rng.randint(H - 60, H - 5)
            pts = [(x, y)]
            for _ in range(4):
                x += rng.randint(6, 20)
                y += rng.randint(-4, 4)
                pts.append((x, y))
            pygame.draw.lines(shelf, (150, 180, 200), False, pts, 1)
        st_x = rng.randint(300, P - 300)
        st_y = H - 70 - 10 * g(st_x) + 4
        pygame.draw.ellipse(shelf, (200, 210, 220), (st_x - 30, st_y - 26, 60, 50))
        pygame.draw.rect(shelf, (200, 70, 50), (st_x + 34, st_y - 16, 40, 18))
        pygame.draw.line(shelf, (80, 84, 90), (st_x + 84, st_y), (st_x + 84, st_y - 60), 2)
        self.add_strip(shelf, 0.75)

        def station(target, cam, t, yoff):
            x = sx(st_x, cam, 0.75)
            if not -120 < x < W + 120:
                return
            if (t % 1200) < 200:
                draw_puff(target, x + 84, st_y - 60 + yoff, 12, (255, 60, 50), 220)
            a = t * 0.003
            pygame.draw.line(target, (120, 124, 130), (x + 84, st_y - 52 + yoff),
                             (x + 84 + math.cos(a) * 12, st_y - 52 + yoff), 3)
            pygame.draw.rect(target, (255, 230, 150), (x + 40, st_y - 12 + yoff, 6, 5))
        self.items.append(station)

        drift = [(rng.uniform(0, W), rng.uniform(H - 80, H), rng.uniform(30, 80)) for _ in range(40)]

        def drift_draw(target, cam, t, yoff):
            for x0, y0, ln in drift:
                x = (x0 - cam * 1.1 - t * 0.25) % (W + 100) - 50
                pygame.draw.line(target, (240, 248, 255), (x, y0 + yoff), (x + ln, y0 - 2 + yoff), 1)
        self.items.append(drift_draw)
        self.items.append(snowfall(70, self.index + 3, 0.7))

    def _aurora(self, rng, strength=1.0):
        bands = [(rng.uniform(40, 90), rng.uniform(0.012, 0.03), rng.uniform(0, TAU),
                  rng.choice(((90, 255, 170), (120, 160, 255), (220, 120, 255), (90, 230, 255))))
                 for _ in range(3)]
        low = pygame.Surface((300, 110), pygame.SRCALPHA)
        state = {"t": -1e9, "img": None}

        def aurora(target, cam, t, yoff):
            if t - state["t"] > 90:
                low.fill((0, 0, 0, 0))
                for k, (base, freq, ph, col) in enumerate(bands):
                    for x in range(0, 300, 2):
                        y = base + math.sin(x * freq + t * 0.0005 * (1 + k * 0.3) + ph) * 16 \
                            + math.sin(x * freq * 2.7 + t * 0.0009 + ph) * 6
                        # «лучи» занавеса: яркий нижний край, вверх тает
                        ray = 0.55 + 0.45 * math.sin(x * 0.9 + t * 0.004 + k * 3)
                        a0 = (26 + 22 * math.sin(x * 0.05 + t * 0.002 + k)) * strength * ray
                        hgt = 22 + 16 * ray
                        for j in range(0, int(hgt), 3):
                            a = int(a0 * (1 - j / hgt) ** 1.5)
                            if a > 1:
                                pygame.draw.line(low, (*col, a), (x, y - j), (x, y - j - 3), 2)
                        pygame.draw.line(low, (*light(col, 0.5), int(a0 * 1.2)), (x, y), (x, y + 1), 2)
                state["img"] = pygame.transform.smoothscale(low, (W, 440))
                state["t"] = t
            target.blit(state["img"], (0, yoff - 40))
        self.items.append(aurora)

    # ==========================================================
    #  ОРБИТА: вращающаяся Земля, облака, атмосфера, МКС
    # ==========================================================

    def _build_orbit(self):
        rng = self.rng
        hz = 420
        R = 2200
        cy = hz + R
        band_h = H - hz + 10

        tex = pygame.Surface((P, band_h))
        vgrad(tex, 0, P, 0, band_h, (30, 90, 170), (10, 40, 100))
        for _ in range(26):
            cx_ = rng.randint(0, P)
            w = rng.randint(80, 320)
            col = rng.choice(((70, 120, 60), (110, 140, 70), (170, 150, 100), (60, 100, 60)))

            def land(xx, w=w, col=col):
                for _ in range(6):
                    ex = xx + rng.uniform(-w / 2, w / 2)
                    ey = rng.uniform(0, band_h)
                    pygame.draw.ellipse(tex, col, (ex, ey, rng.uniform(30, w), rng.uniform(10, 40)))
            wrap_draw(land, cx_, w)
        tex = tex.convert()
        clouds = pygame.Surface((P, band_h), pygame.SRCALPHA)
        for _ in range(160):
            x = rng.randint(0, P)
            y = rng.uniform(0, band_h)
            r = rng.randint(10, 40)

            def cl(xx, y=y, r=r):
                clouds.blit(pygame.transform.smoothscale(puff(r, (255, 255, 255)), (r * 4, r)),
                            (xx, y))
            wrap_draw(cl, x, r * 4)
        mask = pygame.Surface((W, band_h), pygame.SRCALPHA)
        pygame.draw.circle(mask, (255, 255, 255), (W // 2, cy - hz), R)
        night = pygame.Surface((W, band_h), pygame.SRCALPHA)
        for x in range(W):
            a = int(200 * clamp((W * 0.35 - x) / (W * 0.35), 0, 1))
            pygame.draw.line(night, (0, 0, 10, a), (x, 0), (x, band_h))
        atmo = pygame.Surface((W, band_h + 60), pygame.SRCALPHA)
        for k in range(30):
            a = int(90 * (1 - k / 30) ** 2)
            pygame.draw.circle(atmo, (110, 180, 255, a), (W // 2, cy - hz + 60), R + k, 2)
        buf = pygame.Surface((W, band_h), pygame.SRCALPHA)

        def earth(target, cam, t, yoff):
            buf.fill((0, 0, 0, 0))
            x = -(int(cam * 0.03 + t * 0.006) % P)
            buf.blit(tex, (x, 0))
            buf.blit(tex, (x + P, 0))
            x2 = -(int(cam * 0.045 + t * 0.010) % P)
            buf.blit(clouds, (x2, 0))
            buf.blit(clouds, (x2 + P, 0))
            buf.blit(night, (0, 0))
            buf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            target.blit(atmo, (0, hz - 60 + yoff))
            target.blit(buf, (0, hz + yoff))
        self.items.append(earth)

        def iss(target, cam, t, yoff):
            x = (t * 0.028) % (W + 600) - 300
            y = 150 + math.sin(t * 0.0002) * 20 + yoff
            pygame.draw.line(target, (180, 180, 190), (x - 40, y), (x + 40, y), 2)
            for dx in (-36, -24, 24, 36):
                pygame.draw.rect(target, (200, 150, 60), (x + dx - 5, y - 18, 10, 36))
                pygame.draw.rect(target, (120, 90, 40), (x + dx - 5, y - 18, 10, 36), 1)
            pygame.draw.rect(target, (220, 222, 226), (x - 14, y - 4, 28, 8))
            pygame.draw.rect(target, (200, 202, 206), (x - 4, y - 10, 8, 20))
            if (t % 2200) < 120:
                draw_puff(target, x + 30, y - 10, 10, (255, 255, 230), 220)
        self.items.append(iss)

    # ==========================================================
    #  ЗИМНИЙ ФРОНТ: лес, подбитая техника, дым, вспышки, снег
    # ==========================================================

    def _build_winter(self):
        rng = self.rng
        hz = 440
        snow_c = light(self.bottom, 0.35)
        far_c = mix(self.bottom, (70, 90, 120), 0.5)
        f = Periodic(rng, [(5, 0.6), (13, 0.3), (37, 0.15)])
        far, fpts = ridge_strip(f, hz, 14, far_c, far_c, 0.06)
        for x, y in fpts:
            pygame.draw.line(far, dark(far_c, 0.1), (x, y), (x, y - rng.randint(4, 12)), 2)
        self.add_strip(far, 0.06)

        def flashes(target, cam, t, yoff):
            slot = int(t // 700)
            if hash01(slot, 3) < 0.45:
                age = (t % 700) / 700.0
                x = hash01(slot, 9) * W
                draw_puff(target, x, hz - 6 + yoff, 30 * (1 - age) + 6, (255, 200, 120),
                          200 * (1 - age))
        self.items.append(flashes)

        g = Periodic(rng, [(3, 0.7), (8, 0.3)])
        mid, mpts = ridge_strip(g, hz + 50, 30, mix(snow_c, far_c, 0.25), snow_c, 0.25)
        for x, y in mpts[::3]:          # берёзы и ели
            if rng.random() < 0.6:
                hh = rng.randint(20, 40)
                if rng.random() < 0.5:
                    pygame.draw.line(mid, (230, 230, 226), (x, y + 6), (x, y + 6 - hh), 2)
                    pygame.draw.circle(mid, (*dark(far_c, 0.1), 160), (int(x), int(y + 6 - hh)), hh // 3)
                else:
                    pygame.draw.polygon(mid, dark(far_c, 0.3),
                                        [(x, y + 6 - hh), (x - hh * 0.3, y + 6), (x + hh * 0.3, y + 6)])
                    pygame.draw.line(mid, snow_c, (x - hh * 0.15, y + 6 - hh * 0.5), (x, y + 6 - hh * 0.9), 2)
        self.add_strip(mid, 0.25)

        near, npts = ridge_strip(Periodic(rng, [(4, 0.6), (9, 0.3)]), H - 70, 12,
                                 light(snow_c, 0.3), mix(snow_c, far_c, 0.2), 0.75)
        wrecks = []
        for k in range(3):
            x = rng.randint(100, P - 100)
            y = H - 62
            pygame.draw.rect(near, (60, 64, 58), (x - 30, y - 16, 60, 16))
            pygame.draw.rect(near, (70, 74, 66), (x - 14, y - 26, 28, 10))
            pygame.draw.line(near, (60, 64, 58), (x + 10, y - 22), (x + 46, y - 30), 4)
            pygame.draw.ellipse(near, (40, 40, 40), (x - 34, y - 6, 68, 10))
            wrecks.append((x, y - 26))
        for _ in range(10):            # противотанковые ежи
            x = rng.randint(0, P)
            y = rng.randint(H - 50, H - 20)
            for a in (0.6, -0.6, 1.57):
                pygame.draw.line(near, (50, 52, 56), (x - math.cos(a) * 9, y + math.sin(a) * 9),
                                 (x + math.cos(a) * 9, y - math.sin(a) * 9), 3)
        self.add_strip(near, 0.75)

        def wreck_smoke(target, cam, t, yoff):
            for wx, wy in wrecks:
                x = sx(wx, cam, 0.75)
                if not -100 < x < W + 100:
                    continue
                if (t // 90) % 2:
                    draw_puff(target, x, wy + yoff, 10, (255, 150, 60), 170)
                for k in range(9):
                    age = (t * 0.00028 + k / 9) % 1.0
                    draw_puff(target, x - age * 80 + math.sin(t * 0.002 + k) * 6,
                              wy + yoff - age * 170, 5 + age * 26, (60, 60, 64),
                              170 * (1 - age))
        self.items.append(wreck_smoke)
        self.items.append(snowfall(160, self.index + 11, 1.0))

    # ==========================================================
    #  ЛУНА: Земля в небе, кратеры, база, луноход
    # ==========================================================

    def _build_moon(self):
        rng = self.rng
        hz = 450
        er = 52
        earth = pygame.Surface((er * 2 + 20, er * 2 + 20), pygame.SRCALPHA)
        c = (er + 10, er + 10)
        pygame.draw.circle(earth, (90, 160, 255, 60), c, er + 8)
        pygame.draw.circle(earth, (36, 96, 190), c, er)
        for _ in range(8):
            pygame.draw.ellipse(earth, rng.choice(((80, 130, 70), (160, 140, 90))),
                                (c[0] + rng.randint(-er, er // 2), c[1] + rng.randint(-er, er // 2),
                                 rng.randint(14, 36), rng.randint(8, 22)))
        for _ in range(10):
            pygame.draw.ellipse(earth, (240, 245, 255, 190),
                                (c[0] + rng.randint(-er, er // 2), c[1] + rng.randint(-er, er // 2),
                                 rng.randint(16, 40), rng.randint(4, 9)))
        m = pygame.Surface(earth.get_size(), pygame.SRCALPHA)
        pygame.draw.circle(m, (255, 255, 255), c, er)
        m2 = earth.copy()
        earth_disc = clip_to(m2, m)
        shade = pygame.Surface(earth.get_size(), pygame.SRCALPHA)
        pygame.draw.circle(shade, (0, 0, 10, 210), (c[0] - er * 0.7, c[1] + er * 0.2), er)
        clip_to(shade, m)
        glow = pygame.Surface(earth.get_size(), pygame.SRCALPHA)
        pygame.draw.circle(glow, (90, 160, 255, 50), c, er + 8)
        ex, ey = int(W * 0.74), 150

        def earth_draw(target, cam, t, yoff):
            target.blit(glow, (ex - c[0], ey - c[1] + yoff * 0.2))
            target.blit(earth_disc, (ex - c[0], ey - c[1] + yoff * 0.2))
            target.blit(shade, (ex - c[0], ey - c[1] + yoff * 0.2))
        self.items.append(earth_draw)

        def craters(surf, n, ymin, ymax, col, scale):
            for _ in range(n):
                x = rng.randint(0, P)
                y = rng.randint(ymin, ymax)
                r = rng.randint(6, 26) * scale

                def one(xx, y=y, r=r):
                    pygame.draw.ellipse(surf, dark(col, 0.25), (xx - r, y - r * 0.3, r * 2, r * 0.6))
                    pygame.draw.arc(surf, light(col, 0.25), (xx - r, y - r * 0.3, r * 2, r * 0.6),
                                    math.pi, TAU, 2)
                wrap_draw(one, x, r * 2)

        grey = mix((150, 150, 150), self.bottom, 0.1)
        f = Periodic(rng, [(4, 0.6), (9, 0.3), (21, 0.1)])
        far, _ = ridge_strip(f, hz, 40, dark(grey, 0.35), dark(grey, 0.5), 0.05)
        self.add_strip(far, 0.05)
        g = Periodic(rng, [(3, 0.6), (7, 0.3)])
        mid, _ = ridge_strip(g, hz + 46, 24, dark(grey, 0.12), dark(grey, 0.3), 0.2)
        craters(mid, 40, hz + 60, H - 60, dark(grey, 0.15), 1.0)
        base_x = rng.randint(300, P - 300)
        by = hz + 70
        for k, (dx, r) in enumerate(((-40, 22), (0, 30), (44, 18))):
            pygame.draw.circle(mid, (220, 222, 226), (base_x + dx, by), r, draw_top_right=True,
                               draw_top_left=True)
            pygame.draw.line(mid, (120, 120, 126), (base_x + dx - r, by), (base_x + dx + r, by), 2)
        pygame.draw.line(mid, (160, 160, 166), (base_x + 70, by), (base_x + 70, by - 50), 2)
        pygame.draw.rect(mid, (40, 60, 140), (base_x - 110, by - 14, 40, 14))
        self.add_strip(mid, 0.2)

        def base_life(target, cam, t, yoff):
            x = sx(base_x, cam, 0.2)
            if not -150 < x < W + 150:
                return
            if (t % 1000) < 150:
                draw_puff(target, x + 70, by - 50 + yoff, 9, (255, 80, 60), 220)
            for k, dx in enumerate((-46, -6, 38)):
                if hash01(k, int(t // 900)) > 0.3:
                    pygame.draw.rect(target, (255, 230, 160), (x + dx, by - 8 + yoff, 5, 3))
        self.items.append(base_life)

        near, _ = ridge_strip(Periodic(rng, [(5, 0.6), (11, 0.3)]), H - 60, 14,
                              grey, dark(grey, 0.2), 0.7)
        craters(near, 30, H - 46, H - 6, grey, 1.4)
        self.add_strip(near, 0.7)

        def rover(target, cam, t, yoff):
            wx = (t * 0.03) % P
            x = sx(wx, cam, 0.7)
            if not -60 < x < W + 60:
                return
            y = H - 40 + yoff
            # пыль в вакууме летит по параболе и сразу оседает
            for k in range(10):
                age = (t * 0.0015 + k / 10) % 1.0
                px = x - 20 - age * 50
                py = y - 4 - 30 * age + 40 * age * age
                draw_puff(target, px, py, 3 + age * 4, (190, 190, 186), 160 * (1 - age))
            draw_rover(target, int(x), int(y), t)
        self.items.append(rover)

    # ==========================================================
    #  МАРС: мезы, дюны, пыльная буря, смерчи, Фобос, марсоход
    # ==========================================================

    def _build_mars(self):
        rng = self.rng
        hz = 430
        rust = mix((190, 96, 56), self.bottom, 0.25)

        def phobos(target, cam, t, yoff):
            x = (t * 0.006) % (W + 200) - 100
            y = 110 + yoff * 0.2
            pygame.draw.ellipse(target, (120, 104, 96), (x - 9, y - 6, 18, 12))
            pygame.draw.ellipse(target, (80, 66, 60), (x - 2, y - 5, 10, 10))
        self.items.append(phobos)

        f = Periodic(rng, [(3, 0.6), (8, 0.3)])
        far = pygame.Surface((P, H), pygame.SRCALPHA)
        fc = mix(rust, self.bottom, 0.55)
        x = 0
        while x < P:
            w = rng.randint(120, 300)
            hgt = rng.randint(40, 100)

            def one(xx, w=w, hgt=hgt):
                pygame.draw.polygon(far, fc, [(xx, hz), (xx + w * 0.2, hz - hgt),
                                              (xx + w * 0.8, hz - hgt), (xx + w, hz)])
                for k in range(1, 5):
                    yy = hz - hgt + hgt * k / 5
                    pygame.draw.line(far, dark(fc, 0.08), (xx + w * 0.2 * (1 - k / 5), yy),
                                     (xx + w - w * 0.2 * (1 - k / 5), yy), 1)
            wrap_draw(one, x, w)
            x += w + rng.randint(60, 260)
        pygame.draw.rect(far, fc, (0, hz, P, 4))
        self.add_strip(far, 0.05)

        mid, _ = ridge_strip(f, hz + 40, 26, mix(rust, self.bottom, 0.2), dark(rust, 0.15), 0.22)
        self.add_strip(mid, 0.22)
        self.items.append(dust_devil(rng.uniform(0, P), hz + 60, 0.3, light(rust, 0.25), 160, 2.0))

        storm = pygame.Surface((P, 140), pygame.SRCALPHA)
        for _ in range(90):
            sx_ = rng.randint(0, P)
            sy = rng.randint(10, 130)
            r = rng.randint(20, 60)

            def st(xx, sy=sy, r=r):
                storm.blit(pygame.transform.smoothscale(puff(r, light(rust, 0.2)), (r * 5, r)), (xx, sy))
            wrap_draw(st, sx_, r * 5)

        def storm_draw(target, cam, t, yoff):
            x = -(int(cam * 0.4 + t * 0.09) % P)
            storm.set_alpha(int(90 + 60 * math.sin(t * 0.0005)))
            target.blit(storm, (x, hz - 70 + yoff))
            target.blit(storm, (x + P, hz - 70 + yoff))
        self.items.append(storm_draw)

        near, _ = ridge_strip(Periodic(rng, [(4, 0.6), (13, 0.2)]), H - 64, 14,
                              light(rust, 0.05), dark(rust, 0.3), 0.7)
        for _ in range(160):
            x = rng.randint(0, P)
            y = rng.randint(H - 54, H - 4)
            r = rng.randint(2, 8)
            pygame.draw.ellipse(near, dark(rust, 0.4), (x, y, r * 2, r))
            pygame.draw.ellipse(near, light(rust, 0.15), (x, y, r * 2, r // 2 + 1))
        self.add_strip(near, 0.7)

        def rover(target, cam, t, yoff):
            wx = (t * 0.02) % P
            x = sx(wx, cam, 0.7)
            if not -60 < x < W + 60:
                return
            y = H - 42 + yoff
            for k in range(6):
                age = (t * 0.001 + k / 6) % 1.0
                draw_puff(target, x - 24 - age * 40, y - 4 - age * 14, 3 + age * 8,
                          light(rust, 0.2), 120 * (1 - age))
            draw_rover(target, int(x), int(y), t, body=(220, 210, 196))
        self.items.append(rover)

    # ==========================================================
    #  ТУМАННОСТЬ: газовые облака, вращающаяся галактика, комета
    # ==========================================================

    def _build_nebula(self):
        rng = self.rng
        pal = [mix(self.bottom, (200, 80, 200), 0.5), mix(self.top, (60, 120, 255), 0.6),
               mix(self.bottom, (255, 120, 150), 0.5), (70, 210, 220)]

        def gas_layer(n, alpha):
            low = pygame.Surface((P // 4, H // 4), pygame.SRCALPHA)
            for _ in range(n):
                x = rng.randint(0, P // 4)
                y = rng.randint(0, H // 4)
                r = rng.randint(8, 30)
                col = rng.choice(pal)
                spr = puff(r, col)

                def one(xx, y=y, r=r, spr=spr):
                    s = spr.copy()
                    s.set_alpha(alpha)
                    low.blit(s, (xx - r, y - r))
                one(x)
                if x + r > P // 4:
                    one(x - P // 4)
                if x - r < 0:
                    one(x + P // 4)
            return pygame.transform.smoothscale(low, (P, H))

        g1 = gas_layer(70, 70)
        g2 = gas_layer(50, 90)

        def gas(target, cam, t, yoff):
            for surf, par, sp, ph in ((g1, 0.02, 0.002, 0), (g2, 0.05, 0.004, 2)):
                x = -(int(cam * par + t * sp) % P)
                surf.set_alpha(int(170 + 70 * math.sin(t * 0.0004 + ph)))
                target.blit(surf, (x, yoff * 0.3))
                target.blit(surf, (x + P, yoff * 0.3))
        self.items.append(gas)

        gal = pygame.Surface((180, 180), pygame.SRCALPHA)
        for arm in range(2):
            for i in range(260):
                a = i * 0.045 + arm * math.pi
                r = 4 + i * 0.32
                x = 90 + math.cos(a) * r + rng.gauss(0, 2.5)
                y = 90 + math.sin(a) * r * 0.45 + rng.gauss(0, 1.5)
                pygame.draw.circle(gal, (210, 200, 255, int(160 * (1 - i / 260))), (int(x), int(y)), 1)
        gal.blit(puff(16, (255, 240, 220)), (74, 74))
        gal_cache = {}
        gx, gy = int(W * 0.2), 150

        def galaxy(target, cam, t, yoff):
            deg = int(t * 0.004) % 360 // 4 * 4
            spr = gal_cache.get(deg)
            if spr is None:
                spr = pygame.transform.rotozoom(gal, deg, 1.0)
                gal_cache[deg] = spr
            target.blit(spr, spr.get_rect(center=(gx - int(cam * 0.01) % 40, gy + int(yoff * 0.2))))
        self.items.append(galaxy)

        stars = [(rng.uniform(0, W), rng.uniform(0, H - 80), rng.uniform(0, TAU), rng.choice(pal))
                 for _ in range(26)]

        def twinkle(target, cam, t, yoff):
            for x, y, ph, col in stars:
                v = 0.5 + 0.5 * math.sin(t * 0.003 + ph)
                xx = (x - cam * 0.03) % W
                r = 1 + int(v * 2)
                pygame.draw.circle(target, light(col, 0.6), (int(xx), int(y)), r)
                if v > 0.85:
                    pygame.draw.line(target, light(col, 0.4), (xx - 7, y), (xx + 7, y), 1)
                    pygame.draw.line(target, light(col, 0.4), (xx, y - 7), (xx, y + 7), 1)
        self.items.append(twinkle)

        def comet(target, cam, t, yoff):
            period = 18000
            u = (t % period) / period
            if u > 0.4:
                return
            k = u / 0.4
            x = W + 100 - k * (W + 400)
            y = 60 + k * 220
            for i in range(14):
                draw_puff(target, x + i * 12, y - i * 4, 10 - i * 0.5, (200, 230, 255), 160 - i * 10)
            pygame.draw.circle(target, (255, 255, 255), (int(x), int(y)), 3)
        self.items.append(comet)


# ------------------------------------------------------------
#  кэш сцен
# ------------------------------------------------------------

_cache = {}


def get_scenery(theme, index):
    sc = _cache.get(index)
    if sc is None:
        if len(_cache) >= 2:
            _cache.pop(next(iter(_cache)))
        sc = Scenery(theme, index)
        _cache[index] = sc
    return sc
