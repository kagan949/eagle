 # -*- coding: utf-8 -*-
"""
НЕБЕСНЫЙ ШТУРМ — улучшенная версия игры «Самолёт против ракет».

Новое по сравнению со старой версией:
  * семь реальных моделей самолёта: СУ-57, F-22, МИГ-29, F-35, СУ-35С,
    F-15E и золотой X-02S «ФЕНИКС»;
  * десять базовых карт: океан, Сахара, Альпы, Мегаполис, Арктика, Орбита,
    Зимний фронт, Луна, Марс и Туманность; панорама каждой карты
    бесконечно прокручивается, когда самолёт летит вперёд;
  * бесконечные сектора: после десятой карты биомы, палитра, солнце,
    погода и названия генерируются заново и никогда не повторяются;
  * двенадцать базовых боссов: ТУ-160, B-1B, B-2, F-117, AC-130, МИГ-31,
    А-50, СУ-57, ТУ-95МС, B-52H, F-16C и СУ-34 — у каждого свой уровень,
    две фазы, рисунок и оружие; после 12-го сектора появляются их
    уникальные элитные модификации с новыми позывными, окраской,
    ракетами и спецприёмами: мины, эскорт, шторм, луч, рой и веер;
  * истребители противника — 15 реальных моделей: МиГ-29, МиГ-31, Су-35С,
    Су-57, Су-34, F-14B, F-15E, F-16C, F-22, F-35A, Rafale, Typhoon,
    J-20, JAS-39 и YF-23; у каждой свой силуэт, окраска, скорость и оружие;
  * F-117 «Nighthawk» — невидимка: на 30–50 секунд исчезает с экрана,
    оставляя лишь редкое эхо радара, и снова открывает огонь при возвращении;
  * YF-23 «Black Widow II» — второй невидимка: складывается в точку,
    пропадает на 40–60 секунд и появляется в другом месте боя;
  * боссы запускают настоящие ракеты: разгон, ограниченное наведение,
    дымный след и возможность сбить их огнём;
  * бонусы: жизнь, щит, двойной огонь, скорострельность, авиабомба,
    ведомый, ракеты и звёзды очков;
  * ведомый-напарник, которого можно получить из бонуса: сам стреляет,
    принимает на себя ракеты и погибает вместе с игроком;
  * самонаводящиеся ракеты игрока: клавиша X, боезапас и автопополнение;
  * комбо за серию убийств: множитель очков растёт до x4;
  * высота и атмосфера: зажав вверх у кромки экрана, самолёт медленно
    набирает высоту — атмосфера, стратосфера, граница космоса и орбита,
    небо темнеет постепенно, земля уходит вниз;
  * космические бомбардировщики с плазменными залпами и астероиды —
    новая угроза на больших высотах и на орбитальных картах;
  * боссы трёх уровней: первый — лёгкий, второй — средний,
    дальше сложность растёт вместе с номером сектора;
  * седьмой истребитель X-02S «ФЕНИКС» — единственный бессмертный борт;
  * статистика: общая сумма очков и рекорд по каждой карте;
  * эффектные взрывы: огненный шар, искры, обломки, дым и ударные волны;
  * плавный игровой цикл на 60 FPS.

Управление:
  Стрелки / WASD  — полёт и прокрутка карты
  ВВЕРХ у кромки  — медленный набор высоты до орбиты
  ВНИЗ у кромки   — снижение к земле
  ПРОБЕЛ          — огонь
  X               — самонаводящиеся ракеты
  P               — пауза
  ESC             — выход в меню
  R               — заново (после поражения)
"""

import asyncio
import json
import math
import random
from pathlib import Path

import pygame

from side_view import build_side_plane
from scenery import get_scenery

# ============================================================
#  НАСТРОЙКИ
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
SAVE_FILE = BASE_DIR / "highscore.json"

WIDTH, HEIGHT = 1200, 600
FPS = 60
MAX_LIVES = 3
BOSS_START_SCORE = 500
BOSS_RESPAWN_GAP = 600
TAU = math.pi * 2

THEMES = [
    {
        "name": "ТИХИЙ ОКЕАН",
        "scene": "ocean",
        "top": (24, 106, 196),
        "bottom": (180, 232, 248),
        "cloud_tint": None,
        "sun": (255, 246, 196),
        "sun_pos": (880, 166),
        "sun_radius": 34,
        "stars": False,
        "clouds": True,
    },
    {
        "name": "САХАРА",
        "scene": "desert",
        "top": (58, 136, 204),
        "bottom": (250, 206, 148),
        "cloud_tint": (255, 226, 190),
        "sun": (255, 238, 180),
        "sun_pos": (860, 190),
        "sun_radius": 46,
        "stars": False,
        "clouds": True,
    },
    {
        "name": "АЛЬПЫ",
        "scene": "mountains",
        "top": (32, 92, 168),
        "bottom": (206, 234, 250),
        "cloud_tint": None,
        "sun": (255, 250, 220),
        "sun_pos": (300, 120),
        "sun_radius": 30,
        "stars": False,
        "clouds": True,
    },
    {
        "name": "МЕГАПОЛИС",
        "scene": "city",
        "top": (18, 24, 66),
        "bottom": (244, 120, 96),
        "cloud_tint": (255, 180, 190),
        "sun": (255, 176, 96),
        "sun_pos": (900, 316),
        "sun_radius": 52,
        "stars": False,
        "clouds": True,
    },
    {
        "name": "АРКТИКА",
        "scene": "arctic",
        "top": (8, 22, 54),
        "bottom": (116, 194, 214),
        "cloud_tint": (190, 225, 245),
        "sun": (235, 245, 255),
        "sun_pos": (880, 150),
        "sun_radius": 32,
        "stars": True,
        "clouds": True,
    },
    {
        "name": "ОРБИТА",
        "scene": "orbit",
        "top": (2, 4, 16),
        "bottom": (12, 26, 54),
        "cloud_tint": None,
        "sun": (255, 250, 220),
        "sun_pos": (1070, 150),
        "sun_radius": 18,
        "stars": True,
        "clouds": False,
        "show_sun": False,
        "star_count": 260,
    },
    {
        "name": "ЗИМНИЙ ФРОНТ",
        "scene": "winter",
        "top": (28, 58, 104),
        "bottom": (216, 236, 248),
        "cloud_tint": (226, 240, 252),
        "sun": (255, 248, 226),
        "sun_pos": (250, 148),
        "sun_radius": 28,
        "stars": False,
        "clouds": True,
    },
    {
        "name": "ЛУНА",
        "scene": "moon",
        "top": (1, 2, 9),
        "bottom": (22, 26, 42),
        "cloud_tint": None,
        "sun": (235, 240, 248),
        "sun_pos": (0, 0),
        "sun_radius": 10,
        "stars": True,
        "clouds": False,
        "show_sun": False,
        "star_count": 320,
    },
    {
        "name": "МАРС",
        "scene": "mars",
        "top": (30, 12, 20),
        "bottom": (198, 96, 62),
        "cloud_tint": (240, 178, 146),
        "sun": (255, 226, 190),
        "sun_pos": (930, 128),
        "sun_radius": 15,
        "stars": True,
        "clouds": True,
        "show_sun": False,
        "star_count": 80,
    },
    {
        "name": "ТУМАННОСТЬ",
        "scene": "nebula",
        "top": (3, 2, 14),
        "bottom": (30, 8, 46),
        "cloud_tint": None,
        "sun": (255, 255, 255),
        "sun_pos": (0, 0),
        "sun_radius": 8,
        "stars": True,
        "clouds": False,
        "show_sun": False,
        "star_count": 360,
    },
]

PLANES = [
    {
        "name": "СУ-57",
        "role": "МНОГОЦЕЛЕВОЙ СТЕЛС",
        "speed": 7.2,
        "delay": 168,
        "shots": 1,
        "damage": 1,
        "style": "su57",
        "body": (132, 152, 172),
        "wing": (98, 116, 140),
        "dark": (44, 54, 68),
        "accent": (224, 62, 62),
        "glass": (120, 224, 248),
        "gun": {"style": "plasma", "color": (140, 238, 255),
                "core": (245, 255, 255), "speed": 16.5},
    },
    {
        "name": "F-22 RAPTOR",
        "role": "ПЕРЕХВАТЧИК",
        "speed": 8.8,
        "delay": 215,
        "shots": 1,
        "damage": 1,
        "style": "f22",
        "body": (156, 164, 174),
        "wing": (114, 124, 138),
        "dark": (56, 62, 72),
        "accent": (86, 174, 255),
        "glass": (150, 240, 255),
        "gun": {"style": "needle", "color": (120, 210, 255),
                "core": (238, 252, 255), "speed": 18.0},
    },
    {
        "name": "МИГ-29УБ",
        "role": "ФРОНТОВОЙ ИСТРЕБИТЕЛЬ",
        "speed": 6.4,
        "delay": 136,
        "shots": 1,
        "damage": 1,
        "style": "mig29",
        "body": (176, 198, 214),
        "wing": (122, 152, 178),
        "dark": (60, 78, 98),
        "accent": (236, 70, 70),
        "glass": (132, 236, 255),
        "gun": {"style": "tracer", "color": (255, 170, 90),
                "core": (255, 248, 210), "speed": 15.5},
    },
    {
        "name": "F-35 LIGHTNING II",
        "role": "СТЕЛС-УДАРНИК",
        "speed": 7.6,
        "delay": 178,
        "shots": 1,
        "damage": 1,
        "style": "f35",
        "body": (136, 146, 158),
        "wing": (100, 112, 126),
        "dark": (46, 54, 66),
        "accent": (104, 196, 255),
        "glass": (150, 242, 255),
        "gun": {"style": "pulse", "color": (140, 220, 255),
                "core": (250, 255, 255), "speed": 16.0},
    },
    {
        "name": "СУ-35С",
        "role": "ТЯЖЁЛЫЙ ИСТРЕБИТЕЛЬ",
        "speed": 7.0,
        "delay": 205,
        "shots": 1,
        "damage": 2,
        "style": "su35",
        "body": (158, 174, 190),
        "wing": (108, 132, 156),
        "dark": (50, 60, 74),
        "accent": (236, 74, 74),
        "glass": (132, 236, 255),
        "gun": {"style": "heavy", "color": (255, 186, 84),
                "core": (255, 246, 205), "speed": 15.0},
    },
    {
        "name": "F-15E STRIKE EAGLE",
        "role": "УДАРНЫЙ ИСТРЕБИТЕЛЬ",
        "speed": 6.8,
        "delay": 225,
        "shots": 2,
        "damage": 1,
        "style": "f15",
        "body": (132, 140, 150),
        "wing": (94, 104, 116),
        "dark": (44, 50, 58),
        "accent": (255, 192, 84),
        "glass": (168, 238, 224),
        "gun": {"style": "shell", "color": (255, 218, 120),
                "core": (255, 252, 225), "speed": 15.5},
    },
    {
        "name": "СУ-30СМ",
        "role": "ДВУХМЕСТНЫЙ СВЕРХМАНЁВРЕННЫЙ",
        "speed": 6.9,
        "delay": 160,
        "shots": 2,
        "damage": 1,
        "style": "su30",
        "body": (150, 168, 188),
        "wing": (104, 126, 152),
        "dark": (46, 58, 74),
        "accent": (255, 120, 80),
        "glass": (60, 120, 170),
        "gun": {"style": "tracer", "color": (255, 160, 90),
                "core": (255, 246, 210), "speed": 15.8},
        "missile_ammo": 8,
    },
    {
        "name": "F/A-18E SUPER HORNET",
        "role": "ПАЛУБНЫЙ ИСТРЕБИТЕЛЬ",
        "speed": 6.6,
        "delay": 150,
        "shots": 1,
        "damage": 2,
        "style": "fa18",
        "body": (150, 158, 168),
        "wing": (118, 126, 138),
        "dark": (44, 50, 60),
        "accent": (120, 200, 255),
        "glass": (110, 150, 120),
        "gun": {"style": "shell", "color": (255, 214, 120),
                "core": (255, 252, 225), "speed": 16.0},
        "missile_ammo": 7,
    },
    {
        "name": "EUROFIGHTER TYPHOON",
        "role": "ЕВРОПЕЙСКИЙ ПЕРЕХВАТЧИК",
        "speed": 8.0,
        "delay": 170,
        "shots": 1,
        "damage": 1,
        "style": "typhoon",
        "body": (140, 150, 162),
        "wing": (106, 116, 130),
        "dark": (40, 46, 56),
        "accent": (150, 230, 255),
        "glass": (90, 140, 190),
        "gun": {"style": "needle", "color": (140, 220, 255),
                "core": (240, 252, 255), "speed": 17.5},
    },
    {
        "name": "X-02S «ФЕНИКС»",
        "role": "БЕССМЕРТНЫЙ ПРОТОТИП",
        "speed": 8.4,
        "delay": 150,
        "shots": 2,
        "damage": 2,
        "style": "su57",
        "body": (206, 174, 92),
        "wing": (160, 132, 66),
        "dark": (58, 48, 26),
        "accent": (255, 214, 92),
        "glass": (255, 246, 190),
        "gun": {"style": "plasma", "color": (255, 214, 100),
                "core": (255, 255, 235), "speed": 17.0},
        "immortal": True,
        "missile_ammo": 10,
        "missile_reload": 3000,
    },
]

BOSS_KINDS = [
    {
        "name": "ТУ-160",
        "subtitle": "«БЕЛЫЙ ЛЕБЕДЬ» · СТРАТЕГИЧЕСКИЙ БОМБАРДИРОВЩИК",
        "color": (214, 70, 58),
        "accent": (238, 242, 248),
        "shot": (255, 150, 70),
        "radius": 8,
        "rate": 1.0,
        "hp_scale": 1.15,
        "missiles": 3,
        "shot_style": "shell",
    },
    {
        "name": "B-2 SPIRIT",
        "subtitle": "«ПРИЗРАК» · СТЕЛС-БОМБАРДИРОВЩИК",
        "color": (108, 122, 148),
        "accent": (110, 234, 255),
        "shot": (255, 96, 120),
        "radius": 7,
        "rate": 0.94,
        "hp_scale": 1.0,
        "missiles": 0,
        "shot_style": "plasma",
    },
    {
        "name": "AC-130",
        "subtitle": "«АНГЕЛ СМЕРТИ» · ГАНШИП ОГНЕВОЙ ПОДДЕРЖКИ",
        "color": (118, 152, 96),
        "accent": (255, 196, 82),
        "shot": (255, 178, 60),
        "radius": 9,
        "rate": 0.9,
        "hp_scale": 1.12,
        "missiles": 0,
        "shot_style": "shell",
    },
    {
        "name": "СУ-57",
        "subtitle": "«ХИЩНИК» · ЭЛИТНЫЙ ПЕРЕХВАТЧИК",
        "color": (168, 54, 74),
        "accent": (255, 84, 110),
        "shot": (255, 74, 128),
        "radius": 7,
        "rate": 0.82,
        "hp_scale": 0.9,
        "missiles": 2,
        "shot_style": "needle",
    },
    {
        "name": "B-1B LANCER",
        "subtitle": "«КОПЬЁ» · СВЕРХЗВУКОВОЙ БОМБАРДИРОВЩИК",
        "color": (206, 196, 176),
        "accent": (255, 186, 96),
        "shot": (255, 160, 72),
        "radius": 7,
        "rate": 0.87,
        "hp_scale": 1.12,
        "missiles": 0,
        "shot_style": "shell",
    },
    {
        "name": "F-117 NIGHTHAWK",
        "subtitle": "«НОЧНОЙ ЯСТРЕБ» · СТЕЛС-ШТУРМОВИК",
        "color": (54, 58, 70),
        "accent": (150, 255, 170),
        "shot": (120, 255, 160),
        "radius": 6,
        "rate": 0.80,
        "hp_scale": 0.95,
        "missiles": 0,
        "shot_style": "plasma",
    },
    {
        "name": "МИГ-31",
        "subtitle": "«ЛОВЧИЙ» · ТЯЖЁЛЫЙ ПЕРЕХВАТЧИК",
        "color": (146, 166, 190),
        "accent": (120, 210, 255),
        "shot": (110, 220, 255),
        "radius": 7,
        "rate": 0.84,
        "hp_scale": 0.95,
        "missiles": 3,
        "shot_style": "needle",
    },
    {
        "name": "А-50",
        "subtitle": "«ВСЕВИДЯЩЕЕ ОКО» · САМОЛЁТ ДРЛО",
        "color": (168, 182, 168),
        "accent": (255, 224, 120),
        "shot": (255, 210, 90),
        "radius": 9,
        "rate": 0.92,
        "hp_scale": 1.2,
        "missiles": 0,
        "shot_style": "plasma",
    },
    {
        "name": "ТУ-95МС",
        "subtitle": "«МЕДВЕДЬ» · СТРАТЕГИЧЕСКИЙ РАКЕТОНОСЕЦ",
        "color": (120, 128, 96),
        "accent": (255, 196, 110),
        "shot": (255, 176, 80),
        "radius": 8,
        "rate": 1.05,
        "hp_scale": 1.12,
        "missiles": 4,
        "shot_style": "shell",
    },
    {
        "name": "B-52H",
        "subtitle": "«СТРАТОФОРТРЕСС» · КОВРОВЫЙ БОМБАРДИРОВЩИК",
        "color": (128, 126, 100),
        "accent": (255, 220, 120),
        "shot": (255, 150, 70),
        "radius": 10,
        "rate": 0.82,
        "hp_scale": 1.3,
        "missiles": 0,
        "shot_style": "bomb",
    },
    {
        "name": "F-16C",
        "subtitle": "«ГАДЮКА» · ЛЁГКИЙ МНОГОЦЕЛЕВОЙ ИСТРЕБИТЕЛЬ",
        "color": (110, 132, 164),
        "accent": (120, 230, 255),
        "shot": (110, 230, 255),
        "radius": 6,
        "rate": 0.76,
        "hp_scale": 0.82,
        "missiles": 2,
        "shot_style": "needle",
    },
    {
        "name": "СУ-34",
        "subtitle": "«УТЁНОК» · ФРОНТОВОЙ БОМБАРДИРОВЩИК",
        "color": (150, 154, 142),
        "accent": (255, 170, 86),
        "shot": (255, 130, 80),
        "radius": 8,
        "rate": 0.9,
        "hp_scale": 1.0,
        "missiles": 2,
        "shot_style": "shell",
    },
]

BOSS_ORDER = (0, 8, 4, 10, 1, 9, 5, 11, 2, 6, 7, 3)


def boss_kind_for_map(map_index):
    if map_index < len(BOSS_ORDER):
        return BOSS_ORDER[map_index]
    # после первых 12 секторов порядок машин перемешивается детерминированно:
    # знакомые силуэты, но в новом порядке и с новым оружием
    cycle = map_index // len(BOSS_ORDER)
    position = map_index % len(BOSS_ORDER)
    order = list(BOSS_ORDER)
    random.Random(41017 + cycle * 977).shuffle(order)
    return order[position]


DIFFICULTY_NAMES = {1: "ЛЁГКИЙ", 2: "НОРМАЛЬНЫЙ", 3: "СЛОЖНЫЙ"}


# ============================================================
#  СОХРАНЕНИЕ
# ============================================================

def load_save():
    data = {
        "best_score": 0,
        "last_score": 0,
        "plane": 0,
        "difficulty": 1,
        "total_score": 0,
        "runs": 0,
        "bosses": 0,
        "map_best": {},
    }
    try:
        if SAVE_FILE.exists():
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                data["best_score"] = max(0, int(loaded.get("best_score", 0)))
                data["last_score"] = max(0, int(loaded.get("last_score", 0)))
                data["plane"] = int(loaded.get("plane", 0)) % len(PLANES)
                data["difficulty"] = min(3, max(1, int(loaded.get("difficulty", 1))))
                data["total_score"] = max(0, int(loaded.get("total_score", 0)))
                data["runs"] = max(0, int(loaded.get("runs", 0)))
                data["bosses"] = max(0, int(loaded.get("bosses", 0)))
                map_best = loaded.get("map_best", {})
                if isinstance(map_best, dict):
                    for name, value in map_best.items():
                        try:
                            data["map_best"][str(name)] = max(0, int(value))
                        except (TypeError, ValueError):
                            continue
    except (ValueError, OSError, TypeError):
        pass
    return data


def write_save(data):
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


# ============================================================
#  ШРИФТЫ И ТЕКСТ
# ============================================================

_fonts = {}


def get_font(size, bold=False):
    key = (int(size), bold)
    if key not in _fonts:
        if not pygame.font.get_init():
            pygame.font.init()
        path = None
        for name in ("Segoe UI", "Trebuchet MS", "Verdana", "Arial"):
            try:
                path = pygame.font.match_font(name, bold=bold)
            except Exception:
                path = None
            if path:
                break
        try:
            _fonts[key] = pygame.font.Font(path, int(size)) if path else pygame.font.SysFont(None, int(size), bold=bold)
        except Exception:
            _fonts[key] = pygame.font.SysFont(None, int(size), bold=bold)
    return _fonts[key]


def text_surf(text, size, color, bold=False):
    return get_font(size, bold).render(str(text), True, color)


def draw_text(target, text, size, color, pos, anchor="center", bold=False, shadow=None):
    surf = text_surf(text, size, color, bold)
    rect = surf.get_rect(**{anchor: pos})
    if shadow is not None:
        target.blit(text_surf(text, size, shadow, bold), rect.move(2, 2))
    target.blit(surf, rect)
    return rect


def with_alpha(surface, alpha):
    """Правильно уменьшает прозрачность даже у surface с per-pixel alpha."""
    alpha = max(0, min(255, int(alpha)))
    if alpha >= 255:
        return surface
    copy = surface.copy()
    copy.fill((255, 255, 255, alpha), special_flags=pygame.BLEND_RGBA_MULT)
    return copy


# ============================================================
#  ЦВЕТА И БАЗОВЫЕ ЭФФЕКТЫ
# ============================================================

def clamp(value, lo, hi):
    return max(lo, min(hi, value))


def mix_color(c1, c2, t):
    t = clamp(t, 0.0, 1.0)
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def lighten(color, amount):
    return tuple(min(255, int(c + (255 - c) * amount)) for c in color[:3])


def darken(color, amount):
    return tuple(max(0, int(c * (1.0 - amount))) for c in color[:3])


_glow_cache = {}


def glow_surface(color, radius):
    radius = max(2, int(radius))
    key = (tuple(color[:3]), radius)
    if key not in _glow_cache:
        surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for r in range(radius, 0, -1):
            k = 1.0 - r / radius
            alpha = int(70 * (k ** 2.0))
            if alpha > 0:
                pygame.draw.circle(surf, (*color[:3], alpha), (radius, radius), r)
        _glow_cache[key] = surf
    return _glow_cache[key]


def draw_glow(target, color, center, radius, offset=(0, 0)):
    radius = max(2, int(radius))
    surf = glow_surface(color, radius)
    target.blit(
        surf,
        (int(center[0] - radius + offset[0]), int(center[1] - radius + offset[1])),
    )


_soft_cache = {}


def draw_soft(target, color, center, radius, alpha):
    radius = max(2, int(radius))
    alpha = max(0, min(200, int(alpha)))
    if alpha <= 0:
        return
    bucket = (alpha // 20) * 20
    key = (tuple(color[:3]), radius, bucket)
    if key not in _soft_cache:
        surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for r in range(radius, 0, -1):
            k = 1.0 - r / radius
            a = int(bucket * (k ** 1.6))
            if a > 0:
                pygame.draw.circle(surf, (*color[:3], a), (radius, radius), r)
        _soft_cache[key] = surf
    target.blit(
        _soft_cache[key],
        (int(center[0] - radius), int(center[1] - radius)),
    )


def draw_panel(target, rect, fill=(10, 20, 38, 175), border=(255, 255, 255, 45),
               radius=14, border_width=2):
    surf = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(surf, fill, surf.get_rect(), border_radius=radius)
    if border:
        pygame.draw.rect(surf, border, surf.get_rect(), border_width, border_radius=radius)
    target.blit(surf, rect.topleft)


def draw_engine_flame(target, x, y, size, time_ms, direction=-1,
                      color_outer=(255, 130, 40), color_inner=(255, 245, 150)):
    flicker = 0.75 + 0.18 * math.sin(time_ms * 0.045 + x * 0.3) + 0.07 * math.sin(time_ms * 0.11)
    length = max(8.0, size * (4.6 + 3.4 * flicker))
    half = max(2.0, size * 0.55)
    outer = [
        (x, y - half),
        (x, y + half),
        (x + direction * length, y + direction * 0.0),
    ]
    inner = [
        (x, y - half * 0.55),
        (x, y + half * 0.55),
        (x + direction * length * 0.55, y),
    ]
    pygame.draw.polygon(target, color_outer, outer)
    pygame.draw.polygon(target, color_inner, inner)
    draw_glow(target, color_outer, (int(x + direction * length * 0.35), int(y)), int(18 + size * 1.2))


# ============================================================
#  БЕСКОНЕЧНЫЕ СЕКТОРА
# ============================================================

SCENE_NOUNS = {
    "ocean": ("ОКЕАН", "ПРИБОЙ", "АТОЛЛ", "ГЛУБИНА", "ЛАГУНА", "РИФ",
              "БУХТА", "МОРЕ", "ТЕЧЕНИЕ"),
    "desert": ("ПУСТЫНЯ", "ДЮНЫ", "БАРХАНЫ", "МИРАЖ", "КАНЬОН", "ПЕСКИ",
               "ОАЗИС", "СОЛОНЧАК"),
    "mountains": ("ХРЕБЕТ", "ПИКИ", "ПЕРЕВАЛ", "ЛЕДНИК", "ГОРЫ", "ПЛАТО",
                  "УЩЕЛЬЕ", "ВЕРШИНЫ"),
    "city": ("МЕГАПОЛИС", "РУИНЫ", "КВАРТАЛЫ", "НЕО-ГОРОД", "СТАЛЬ",
             "НЕОН", "ТРУЩОБЫ", "ПОРТ"),
    "arctic": ("АРКТИКА", "ТУНДРА", "ЛЬДЫ", "ПОЛЯРНЫЙ КРУГ", "СНЕГА",
               "АЙСБЕРГ", "СТУЖА"),
    "orbit": ("ОРБИТА", "СТАНЦИЯ", "КОЛЬЦО", "СПУТНИК", "ВАКУУМ",
              "ГОРИЗОНТ", "ЭШЕЛОН"),
    "winter": ("ЗИМА", "МЕТЕЛЬ", "ФРОНТ", "ХОЛОД", "СНЕГОПАД", "ТАЙГА",
               "ПУРГА", "НАСТ"),
    "moon": ("ЛУНА", "КРАТЕР", "СЕЛЕНА", "БАЗА", "ПЫЛЬ", "МОРЕ ТИШИНЫ",
             "ГРЯДА"),
    "mars": ("МАРС", "КРАСНЫЕ ДЮНЫ", "ОЛИМП", "КАНЬОН МАРИНЕР", "ПУСТОШЬ",
             "БУРЯ", "РЖАВЧИНА"),
    "nebula": ("ТУМАННОСТЬ", "ГИПЕРПРОСТРАНСТВО", "ПУЛЬСАР", "БЕЗДНА",
               "ЗВЕЗДНЫЙ ВЕТЕР", "КРАБ", "ЭХО"),
}

SECTOR_CALLSIGNS = (
    "ГРОЗА", "ВИХРЬ", "ЦЕРБЕР", "ФАНТОМ", "КОБРА", "ТАЙФУН",
    "ХИМЕРА", "АРГУС", "ЛЕВИАФАН", "ЦЕНТУРИОН", "НЕМЕЗИДА", "ОБСИДИАН",
    "МАРЕВО", "СИРОККО", "ПОЛЯРИС", "РАЗЛОМ", "ХАОС", "МЕТЕОР",
    "АЛЬБАТРОС", "КРОНОС", "ГОРГОНА", "ЭФИР", "ГЕЛИОС", "ТАРТАР",
)

THEME_MOODS = (
    {"key": "clear", "top": (30, 110, 190), "bottom": (190, 230, 250),
     "sun": (255, 246, 196), "stars": False, "clouds": True, "weather": None},
    {"key": "dusk", "top": (58, 24, 84), "bottom": (255, 150, 96),
     "sun": (255, 206, 130), "stars": False, "clouds": True, "weather": None},
    {"key": "night", "top": (4, 8, 26), "bottom": (26, 44, 72),
     "sun": (215, 232, 255), "stars": True, "clouds": True, "weather": None},
    {"key": "storm", "top": (26, 34, 48), "bottom": (88, 106, 124),
     "sun": (180, 200, 220), "stars": False, "clouds": True, "weather": "rain"},
    {"key": "snow", "top": (28, 58, 102), "bottom": (200, 226, 244),
     "sun": (240, 248, 255), "stars": False, "clouds": True, "weather": "snow"},
    {"key": "toxic", "top": (18, 44, 30), "bottom": (150, 200, 96),
     "sun": (220, 255, 170), "stars": False, "clouds": True, "weather": "rain"},
    {"key": "inferno", "top": (44, 10, 10), "bottom": (214, 94, 52),
     "sun": (255, 220, 150), "stars": False, "clouds": True, "weather": "dust"},
    {"key": "aurora", "top": (5, 14, 36), "bottom": (36, 104, 116),
     "sun": (220, 250, 255), "stars": True, "clouds": True, "weather": "aurora"},
    {"key": "alien", "top": (14, 6, 34), "bottom": (104, 48, 138),
     "sun": (240, 160, 255), "stars": True, "clouds": True, "weather": None},
    {"key": "morning", "top": (80, 140, 190), "bottom": (255, 222, 200),
     "sun": (255, 240, 190), "stars": False, "clouds": True, "weather": None},
)

SPACE_MOODS = (
    {"key": "void", "top": (1, 2, 9), "bottom": (20, 26, 48),
     "sun": (235, 240, 248), "stars": True, "clouds": False, "weather": "meteors"},
    {"key": "violet", "top": (4, 2, 16), "bottom": (32, 8, 50),
     "sun": (255, 210, 255), "stars": True, "clouds": False, "weather": None},
    {"key": "ion", "top": (0, 8, 18), "bottom": (10, 44, 64),
     "sun": (150, 230, 255), "stars": True, "clouds": False, "weather": "aurora"},
    {"key": "ember", "top": (12, 4, 6), "bottom": (58, 20, 24),
     "sun": (255, 180, 140), "stars": True, "clouds": False, "weather": None},
)

_generated_themes = {}
_theme_name_accents = {}


def _roman(number):
    if number <= 0 or number > 3999:
        return str(number)
    table = (
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    )
    result = []
    for value, glyph in table:
        while number >= value:
            number -= value
            result.append(glyph)
    return "".join(result)


def build_generated_theme(index):
    """Детерминированный новый сектор: биом, палитра, погода и имя."""
    rng = random.Random(100003 + index * 7919)
    # биом тоже перемешивается по циклам, чтобы сектора не шли по кругу
    cycle = index // len(THEMES)
    position = index % len(THEMES)
    biome_order = list(range(len(THEMES)))
    random.Random(9001 + cycle * 311).shuffle(biome_order)
    base = THEMES[biome_order[position]]
    scene = base.get("scene", "ocean")
    in_space = scene in ("orbit", "moon", "nebula")
    mood = rng.choice(SPACE_MOODS if in_space else THEME_MOODS)

    top = mix_color(base["top"], mood["top"], rng.uniform(0.45, 0.72))
    bottom = mix_color(base["bottom"], mood["bottom"], rng.uniform(0.40, 0.68))
    if in_space:
        top = darken(top, 0.40)
        bottom = darken(bottom, 0.24)

    sun = mix_color(base.get("sun", (255, 255, 240)), mood["sun"], 0.35)
    stars = bool(base.get("stars") or mood.get("stars"))
    clouds = bool(base.get("clouds", True) and mood.get("clouds", True))
    weather = mood.get("weather")
    if in_space:
        weather = rng.choices(
            (None, "meteors", "aurora"), weights=(45, 40, 15), k=1
        )[0]
    elif weather and rng.random() < 0.25:
        weather = None

    cloud_tint = base.get("cloud_tint") or mood.get("sun")
    if cloud_tint and weather in ("rain", "snow"):
        cloud_tint = mix_color(cloud_tint, (150, 160, 175), 0.45)

    noun = rng.choice(SCENE_NOUNS.get(scene, ("СЕКТОР",)))
    callsign = SECTOR_CALLSIGNS[(index * 7 + index // 5) % len(SECTOR_CALLSIGNS)]
    name = f"{noun} · {callsign} {_roman(index + 1)}"

    theme = {
        "name": name,
        "scene": scene,
        "top": top,
        "bottom": bottom,
        "cloud_tint": cloud_tint if clouds else None,
        "sun": sun,
        "sun_pos": (rng.randint(170, WIDTH - 170), rng.randint(80, 330)),
        "sun_radius": rng.randint(18, 48),
        "stars": stars,
        "star_count": rng.randint(140, 340),
        "clouds": clouds,
        "show_sun": bool(base.get("show_sun", True)) and not in_space,
        "weather": weather,
        "weather_intensity": round(rng.uniform(0.7, 1.35), 2),
        "generated": True,
    }
    _theme_name_accents[name] = (top, bottom)
    return theme


def get_theme(index):
    """До 10-го сектора — ручные карты, дальше бесконечная генерация."""
    if index < len(THEMES):
        return THEMES[index]
    theme = _generated_themes.get(index)
    if theme is None:
        theme = build_generated_theme(index)
        if len(_generated_themes) >= 40:
            # старые сектора уже не понадобятся: освобождаем память
            oldest = next(iter(_generated_themes))
            del _generated_themes[oldest]
        _generated_themes[index] = theme
    return theme


def _trim_generated_cache(cache, current_index, keep=5):
    if current_index < len(THEMES):
        return
    generated = [key for key in cache if key >= len(THEMES) and key != current_index]
    while len(generated) > keep:
        del cache[generated.pop(0)]


# ---- процедурные боссы ----

BOSS_VARIANT_ACCENTS = (
    (96, 226, 255), (255, 138, 92), (196, 132, 255),
    (120, 255, 168), (255, 112, 180), (255, 214, 96),
)
BOSS_VARIANT_PATTERNS = ("mines", "drones", "storm", "laser", "swarm", "sweep")
BOSS_PATTERN_STYLE = {
    "mines": "orb",
    "drones": "plasma",
    "storm": "plasma",
    "laser": "needle",
    "swarm": "orb",
    "sweep": "shell",
}
BOSS_PATTERN_TITLE = {
    "mines": "МИННОЕ ПОЛЕ",
    "drones": "ЭСКОРТ",
    "storm": "ПЛАЗМЕННЫЙ ШТОРМ",
    "laser": "ЛУЧЕВОЙ ЗАЛП",
    "swarm": "РОЙ РАКЕТ",
    "sweep": "ВЕЕР ОГНЯ",
}


def get_boss_config(map_index):
    """Возвращает (базовый вид, конфиг). Начиная с 13-го сектора — элитные
    модификации с уникальными позывными, окраской и спецприёмом."""
    kind = boss_kind_for_map(map_index)
    base = BOSS_KINDS[kind]
    cfg = dict(base)
    if map_index < len(BOSS_ORDER):
        cfg["pattern"] = None
        cfg["elite"] = False
        return kind, cfg

    cycle = map_index // len(BOSS_ORDER)
    callsign = SECTOR_CALLSIGNS[
        (map_index * 5 + cycle * 3) % len(SECTOR_CALLSIGNS)
    ]
    accent = BOSS_VARIANT_ACCENTS[(map_index + kind) % len(BOSS_VARIANT_ACCENTS)]
    role = base["subtitle"].split("·")[-1].strip()
    pattern = BOSS_VARIANT_PATTERNS[(map_index + cycle * 2) % len(BOSS_VARIANT_PATTERNS)]
    cfg["name"] = f"{base['name']}-{_roman(cycle + 1)} «{callsign}»"
    cfg["color"] = mix_color(base["color"], accent, 0.42)
    cfg["accent"] = accent
    cfg["shot"] = mix_color(base["shot"], accent, 0.5)
    cfg["hp_scale"] = base.get("hp_scale", 1.0) * (1.0 + min(0.55, cycle * 0.06))
    cfg["rate"] = base.get("rate", 1.0) * max(0.74, 1.0 - cycle * 0.035)
    cfg["missiles"] = min(6, int(base.get("missiles", 0)) + (1 if cycle >= 1 else 0))
    cfg["pattern"] = pattern
    cfg["shot_style"] = BOSS_PATTERN_STYLE.get(pattern, cfg.get("shot_style", "orb"))
    cfg["scale"] = round(0.94 + ((map_index * 13) % 17) / 100.0, 2)
    cfg["subtitle"] = (f"«{callsign}» · {role} · ЭЛИТНАЯ МОДИФИКАЦИЯ · "
                       f"{BOSS_PATTERN_TITLE[pattern]}")
    cfg["elite"] = True
    return kind, cfg


# ============================================================
#  ФОНЫ
# ============================================================

_sky_cache = {}
_star_cache = {}


def _scene_ocean(sky, theme, rng):
    horizon = 438
    for y in range(horizon, HEIGHT):
        t = (y - horizon) / max(1, HEIGHT - horizon)
        color = mix_color((30, 118, 172), (8, 52, 92), t)
        pygame.draw.line(sky, color, (0, y), (WIDTH, y))

    sun_x, sun_y = theme["sun_pos"]
    for _ in range(55):
        x = rng.randint(0, WIDTH)
        y = horizon + rng.randint(4, 150)
        length = rng.randint(8, 44)
        tint = mix_color((100, 200, 220), (255, 244, 190), rng.random())
        pygame.draw.line(sky, tint, (x, y), (x + length, y), 1)
    draw_soft(sky, (255, 230, 170), (sun_x, horizon + 24), 150, 45)

    islands = ((170, 250, 58), (760, 340, 70), (1090, 170, 44))
    for cx, width, height in islands:
        points = [
            (cx - width // 2, horizon + 8),
            (cx - width // 3, horizon - height // 3),
            (cx - width // 6, horizon - height),
            (cx + width // 9, horizon - height + 8),
            (cx + width // 3, horizon - height // 4),
            (cx + width // 2, horizon + 8),
        ]
        pygame.draw.polygon(sky, (58, 112, 92), points)
        pygame.draw.polygon(sky, (74, 132, 100), [
            (cx - width // 5, horizon + 2),
            (cx - width // 12, horizon - height + 16),
            (cx + width // 8, horizon - height + 10),
            (cx + width // 4, horizon + 2),
        ])
        for offset in (-width // 8, 0, width // 7):
            base_x = cx + offset
            top_y = horizon - height + 12
            pygame.draw.line(sky, (40, 74, 62), (base_x, top_y), (base_x, top_y - 22), 2)
            for dx in (-8, 0, 8):
                pygame.draw.line(sky, (48, 90, 70), (base_x, top_y - 20),
                                 (base_x + dx, top_y - 30), 2)
        pygame.draw.line(sky, (150, 210, 210), (cx - width // 2, horizon + 8),
                         (cx + width // 2, horizon + 8), 2)

    for _ in range(25):
        x = rng.randint(0, WIDTH)
        y = horizon + rng.randint(16, 140)
        pygame.draw.circle(sky, (220, 245, 250), (x, y), rng.choice((1, 1, 2)))


def _scene_desert(sky, theme, rng):
    horizon = 420
    sun_x, sun_y = theme["sun_pos"]
    draw_soft(sky, (255, 220, 150), (sun_x, sun_y), 210, 60)
    draw_soft(sky, (245, 190, 110), (WIDTH // 2, horizon + 20), 520, 55)

    for layer, (base_y, color) in enumerate((
        (horizon + 20, (224, 182, 120)),
        (horizon + 70, (210, 158, 100)),
        (horizon + 130, (188, 132, 82)),
    )):
        points = [(-40, HEIGHT)]
        x = -40
        while x < WIDTH + 80:
            x += rng.randint(60, 150)
            points.append((x, base_y - rng.randint(6, 34)))
            x += rng.randint(70, 160)
            points.append((x, base_y + rng.randint(2, 14)))
        points.extend(((WIDTH + 40, HEIGHT), (-40, HEIGHT)))
        pygame.draw.polygon(sky, color, points)

    for cx, base_y, width, height in ((200, horizon + 6, 190, 128), (330, horizon + 12, 110, 76)):
        pygame.draw.polygon(sky, (160, 116, 72), [
            (cx - width // 2, base_y), (cx, base_y - height), (cx + width // 2, base_y)
        ])
        pygame.draw.polygon(sky, (190, 146, 92), [
            (cx - width // 3, base_y), (cx, base_y - height + 8),
            (cx + width // 8, base_y - height // 3),
        ])
        pygame.draw.line(sky, (140, 98, 60), (cx, base_y - height), (cx, base_y), 1)

    for _ in range(18):
        x = rng.randint(0, WIDTH)
        y = rng.randint(120, horizon - 20)
        pygame.draw.line(sky, (250, 222, 176), (x, y), (x + rng.randint(20, 70), y), 1)


def _scene_mountains(sky, theme, rng):
    horizon = 432
    draw_soft(sky, (235, 245, 255), (WIDTH // 2, horizon + 30), 560, 55)

    layers = (
        (horizon, (132, 158, 184), 210),
        (horizon + 34, (96, 122, 152), 170),
        (horizon + 74, (62, 86, 112), 140),
    )
    for base_y, color, max_height in layers:
        peaks = []
        x = -60
        while x < WIDTH + 100:
            width = rng.randint(70, 150)
            height = rng.randint(max_height // 2, max_height)
            peaks.append((x, height, width))
            x += width + rng.randint(30, 90)
        for x, height, width in peaks:
            pygame.draw.polygon(sky, color, [
                (x - width, base_y + 30), (x, base_y - height), (x + width, base_y + 30)
            ])
        if color[0] > 80:
            for x, height, width in peaks:
                tip_y = base_y - height
                snow = [
                    (x, tip_y),
                    (x + width * 0.24, tip_y + height * 0.26),
                    (x + width * 0.10, tip_y + height * 0.22),
                    (x - width * 0.05, tip_y + height * 0.30),
                    (x - width * 0.18, tip_y + height * 0.20),
                ]
                pygame.draw.polygon(sky, (238, 246, 252), snow)

    pygame.draw.polygon(sky, (38, 58, 76), [
        (-40, HEIGHT), (-40, horizon + 118), (180, horizon + 92), (360, horizon + 126),
        (620, horizon + 96), (880, horizon + 120), (WIDTH + 40, horizon + 90),
        (WIDTH + 40, HEIGHT),
    ])
    for _ in range(30):
        x = rng.randint(0, WIDTH)
        y = horizon + rng.randint(120, 170)
        pygame.draw.polygon(sky, (28, 44, 58), [
            (x, y), (x - 5, y + 20), (x + 5, y + 20)
        ])


def _scene_city(sky, theme, rng):
    horizon = 448
    draw_soft(sky, (255, 170, 110), (WIDTH // 2, horizon), 520, 60)

    y = horizon - 150
    x = -30
    while x < WIDTH + 40:
        width = rng.randint(38, 86)
        height = rng.randint(60, 230)
        top = horizon - height
        color = (24, 22, 42) if rng.random() < 0.65 else (34, 30, 52)
        pygame.draw.rect(sky, color, (x, top, width, height + 30))
        if rng.random() < 0.25:
            pygame.draw.rect(sky, color, (x + width // 2 - 2, top - rng.randint(18, 44), 3, 44))
        for wy in range(top + 12, horizon - 6, 14):
            for wx in range(x + 7, x + width - 6, 12):
                if rng.random() < 0.34:
                    lit = rng.choice(((255, 208, 110), (255, 226, 150), (160, 220, 255)))
                    pygame.draw.rect(sky, lit, (wx, wy, 3, 5))
        x += width + rng.randint(6, 20)

    pygame.draw.rect(sky, (20, 18, 36), (0, horizon, WIDTH, HEIGHT - horizon))
    for _ in range(80):
        x = rng.randint(0, WIDTH)
        y = horizon + rng.randint(8, HEIGHT - horizon - 12)
        color = rng.choice(((255, 186, 90), (255, 220, 130), (120, 170, 230)))
        pygame.draw.line(sky, color, (x, y), (x + rng.randint(8, 34), y), 1)

    tower_x = 1010
    pygame.draw.polygon(sky, (16, 16, 30), [
        (tower_x - 24, horizon), (tower_x - 4, 176), (tower_x + 4, 176), (tower_x + 24, horizon)
    ])
    pygame.draw.line(sky, (255, 70, 60), (tower_x, 176), (tower_x, 162), 3)
    draw_glow(sky, (255, 80, 60), (tower_x, 160), 12)


def _scene_arctic(sky, theme, rng):
    horizon = 452
    aurora = pygame.Surface((WIDTH, 330), pygame.SRCALPHA)
    for band in range(4):
        points_top = []
        points_bottom = []
        for x in range(0, WIDTH + 40, 40):
            wave = math.sin(x * 0.006 + band * 1.7) * 34 + math.sin(x * 0.013 + band) * 18
            points_top.append((x, 38 + band * 34 + wave))
            points_bottom.append((x, 92 + band * 34 + wave * 1.5))
        polygon = points_top + points_bottom[::-1]
        color = (60, 255, 180, 26) if band % 2 == 0 else (70, 170, 255, 22)
        pygame.draw.polygon(aurora, color, polygon)
    sky.blit(aurora, (0, 0))

    for y in range(horizon, HEIGHT):
        t = (y - horizon) / max(1, HEIGHT - horizon)
        color = mix_color((150, 210, 224), (92, 156, 184), t)
        pygame.draw.line(sky, color, (0, y), (WIDTH, y))

    for cx, width, height in ((150, 260, 62), (620, 340, 80), (1060, 220, 54)):
        points = [
            (cx - width // 2, horizon + 10),
            (cx - width // 4, horizon - height // 2),
            (cx - width // 10, horizon - height),
            (cx + width // 6, horizon - height + 12),
            (cx + width // 2, horizon + 10),
        ]
        pygame.draw.polygon(sky, (208, 238, 248), points)
        pygame.draw.polygon(sky, (168, 214, 232), [
            (cx - width // 4, horizon + 10),
            (cx - width // 10, horizon - height + 20),
            (cx + width // 8, horizon - height + 24),
            (cx + width // 5, horizon + 10),
        ])

    for _ in range(40):
        x = rng.randint(0, WIDTH)
        y = horizon + rng.randint(8, HEIGHT - horizon - 8)
        pygame.draw.line(sky, (238, 250, 255), (x, y), (x + rng.randint(10, 50), y), 1)
        if rng.random() < 0.4:
            pygame.draw.circle(sky, (255, 255, 255), (x, y - 4), 1)


def _scene_orbit(sky, theme, rng):
    draw_soft(sky, (40, 110, 220), (WIDTH // 2, 470), 620, 80)
    earth_rect = pygame.Rect(-500, 468, WIDTH + 1000, 1500)
    pygame.draw.ellipse(sky, (18, 78, 138), earth_rect)
    pygame.draw.ellipse(sky, (30, 112, 176), earth_rect, 5)

    land = [
        (60, 510, 190, 54), (300, 540, 150, 46), (520, 500, 230, 70),
        (790, 550, 170, 60), (990, 505, 200, 50), (1160, 570, 140, 58),
    ]
    for x, y, w, h in land:
        pygame.draw.polygon(sky, (62, 126, 82), [
            (x, y + h // 2), (x + w // 4, y), (x + w // 2, y + h // 4),
            (x + w * 3 // 4, y + h // 8), (x + w, y + h // 2),
            (x + w * 3 // 4, y + h), (x + w // 3, y + h * 3 // 4),
        ])
        pygame.draw.polygon(sky, (92, 150, 96), [
            (x + w // 4, y + h // 2), (x + w // 2, y + h // 3),
            (x + w * 3 // 4, y + h // 2), (x + w // 2, y + h * 3 // 4),
        ])

    clouds = pygame.Surface((WIDTH, 260), pygame.SRCALPHA)
    for _ in range(16):
        x = rng.randint(-100, WIDTH)
        y = 500 + rng.randint(0, 190)
        w = rng.randint(80, 240)
        h = rng.randint(12, 24)
        pygame.draw.ellipse(clouds, (245, 252, 255, rng.randint(40, 90)), (x, y, w, h))
    sky.blit(clouds, (0, 0))

    draw_soft(sky, (110, 220, 255), (WIDTH // 2, 468), 700, 45)
    for _ in range(60):
        x = rng.randint(0, WIDTH)
        y = rng.randint(0, 430)
        pygame.draw.circle(sky, (235, 245, 255), (x, y), rng.choice((1, 1, 2)))


def _scene_winter(sky, theme, rng):
    horizon = 430
    draw_soft(sky, (225, 240, 255), (WIDTH // 2, horizon + 20), 560, 55)

    # дальние заснеженные хребты
    for base_y, color, max_h in (
        (horizon + 6, (128, 154, 184), 196),
        (horizon + 44, (88, 116, 150), 152),
    ):
        x = -90
        while x < WIDTH + 140:
            width = rng.randint(90, 180)
            height = rng.randint(max_h // 2, max_h)
            pygame.draw.polygon(sky, color, [
                (x - width, base_y + 44), (x, base_y - height), (x + width, base_y + 44)
            ])
            pygame.draw.polygon(sky, (238, 246, 253), [
                (x, base_y - height),
                (x + width * 0.20, base_y - height * 0.76),
                (x + width * 0.05, base_y - height * 0.80),
                (x - width * 0.14, base_y - height * 0.72),
            ])
            x += width + rng.randint(46, 120)

    # снежное поле
    for y in range(horizon, HEIGHT):
        t = (y - horizon) / max(1, HEIGHT - horizon)
        color = mix_color((188, 212, 232), (243, 249, 255), t)
        pygame.draw.line(sky, color, (0, y), (WIDTH, y))

    for base_y, color in (
        (horizon + 20, (176, 203, 226)),
        (horizon + 72, (208, 227, 243)),
        (horizon + 138, (230, 241, 251)),
    ):
        points = [(-40, HEIGHT)]
        x = -40
        while x < WIDTH + 80:
            x += rng.randint(80, 160)
            points.append((x, base_y - rng.randint(4, 22)))
        points.extend(((WIDTH + 40, HEIGHT), (-40, HEIGHT)))
        pygame.draw.polygon(sky, color, points)

    # еловый лес
    for _ in range(48):
        x = rng.randint(0, WIDTH)
        base = rng.randint(horizon + 12, HEIGHT - 6)
        scale = rng.uniform(0.42, 1.0)
        pygame.draw.line(sky, (56, 48, 44), (x, base),
                         (x, base - int(11 * scale)), max(1, int(2 * scale)))
        for k in range(3):
            half = int((16 - k * 3.6) * scale)
            top = base - int((18 + k * 15) * scale)
            bottom = base - int((3 + k * 13) * scale)
            pygame.draw.polygon(sky, (30, 62, 54), [
                (x, top), (x - half, bottom), (x + half, bottom)
            ])
            pygame.draw.polygon(sky, (216, 236, 246), [
                (x, top),
                (x - half * 0.55, bottom - (bottom - top) * 0.28),
                (x + half * 0.18, bottom - (bottom - top) * 0.36),
            ])

    # позёмка и снежинки
    for _ in range(130):
        x = rng.randint(0, WIDTH)
        y = rng.randint(0, HEIGHT)
        pygame.draw.circle(sky, (252, 254, 255), (x, y), rng.choice((1, 1, 2)))
    for _ in range(34):
        x = rng.randint(0, WIDTH)
        y = horizon + rng.randint(14, 150)
        pygame.draw.line(sky, (246, 251, 255), (x, y),
                         (x + rng.randint(14, 52), y), 1)


def _scene_moon(sky, theme, rng):
    # Земля над лунным горизонтом
    earth_x, earth_y, earth_r = 948, 162, 62
    draw_soft(sky, (70, 150, 255), (earth_x, earth_y), 160, 72)
    pygame.draw.circle(sky, (16, 58, 116), (earth_x, earth_y), earth_r)
    pygame.draw.circle(sky, (46, 116, 196), (earth_x, earth_y), earth_r)

    for _ in range(11):
        cx = earth_x + rng.randint(-earth_r + 12, earth_r - 12)
        cy = earth_y + rng.randint(-earth_r + 10, earth_r - 10)
        rx = rng.randint(7, 24)
        ry = rng.randint(5, 15)
        pygame.draw.ellipse(sky, (70, 140, 96),
                            (cx - rx, cy - ry, rx * 2, ry * 2))
    for _ in range(16):
        angle = rng.uniform(0, TAU)
        radius = rng.uniform(0, earth_r * 0.82)
        cx = earth_x + math.cos(angle) * radius
        cy = earth_y + math.sin(angle) * radius
        pygame.draw.ellipse(sky, (226, 242, 255),
                            (cx - 11, cy - 3, 22, 6))
    pygame.draw.circle(sky, (120, 190, 255), (earth_x, earth_y), earth_r, 2)

    shade = pygame.Surface((earth_r * 2 + 4, earth_r * 2 + 4), pygame.SRCALPHA)
    pygame.draw.circle(shade, (0, 0, 6, 110),
                       (earth_r + 20, earth_r + 2), earth_r)
    sky.blit(shade, (earth_x - earth_r - 2, earth_y - earth_r - 2))

    # лунная поверхность
    horizon = 464
    for y in range(horizon, HEIGHT):
        t = (y - horizon) / max(1, HEIGHT - horizon)
        color = mix_color((104, 106, 114), (44, 46, 54), t)
        pygame.draw.line(sky, color, (0, y), (WIDTH, y))
    pygame.draw.line(sky, (150, 152, 160), (0, horizon), (WIDTH, horizon), 2)

    for _ in range(30):
        cx = rng.randint(-50, WIDTH + 50)
        cy = rng.randint(horizon + 8, HEIGHT + 24)
        rx = rng.randint(12, 78)
        ry = rng.randint(5, 22)
        pygame.draw.ellipse(sky, (52, 54, 62),
                            (cx - rx, cy - ry, rx * 2, ry * 2))
        pygame.draw.ellipse(sky, (136, 138, 146),
                            (cx - rx, cy - ry, rx * 2, ry * 2), 2)
        pygame.draw.arc(sky, (168, 170, 178),
                        (cx - rx, cy - ry, rx * 2, ry * 2),
                        math.pi * 0.05, math.pi * 0.92, 2)

    for _ in range(18):
        x = rng.randint(0, WIDTH)
        y = rng.randint(horizon + 30, HEIGHT - 4)
        size = rng.randint(2, 7)
        pygame.draw.polygon(sky, (70, 72, 80), [
            (x, y), (x + size, y + size // 2), (x + size // 2, y + size)
        ])
        pygame.draw.line(sky, (146, 148, 156),
                         (x, y), (x + size, y + size // 2), 1)


def _scene_mars(sky, theme, rng):
    horizon = 426
    sun_x, sun_y = theme["sun_pos"]
    draw_soft(sky, (255, 214, 170), (sun_x, sun_y), 110, 48)
    pygame.draw.circle(sky, (255, 232, 200), (sun_x, sun_y),
                       theme["sun_radius"])

    # Фобос и Деймос
    pygame.draw.circle(sky, (202, 192, 178), (168, 96), 9)
    pygame.draw.circle(sky, (140, 132, 122), (168, 96), 9, 1)
    pygame.draw.circle(sky, (176, 168, 158), (242, 146), 4)
    pygame.draw.circle(sky, (120, 114, 106), (242, 146), 4, 1)

    # Олимп
    vx = 848
    pygame.draw.polygon(sky, (118, 54, 40), [
        (vx - 300, horizon + 10), (vx - 92, horizon - 118),
        (vx + 34, horizon - 118), (vx + 312, horizon + 10),
    ])
    pygame.draw.polygon(sky, (154, 76, 52), [
        (vx - 150, horizon - 84), (vx - 42, horizon - 124),
        (vx + 40, horizon - 116), (vx + 168, horizon + 2),
        (vx - 110, horizon + 2),
    ])
    pygame.draw.ellipse(sky, (86, 38, 32),
                        (vx - 54, horizon - 130, 104, 16))
    pygame.draw.ellipse(sky, (208, 116, 78),
                        (vx - 46, horizon - 130, 88, 8), 1)

    for base_y, color in (
        (horizon + 12, (178, 86, 58)),
        (horizon + 64, (150, 64, 46)),
        (horizon + 132, (120, 48, 38)),
    ):
        points = [(-40, HEIGHT)]
        x = -40
        while x < WIDTH + 80:
            x += rng.randint(60, 150)
            points.append((x, base_y - rng.randint(6, 30)))
            x += rng.randint(70, 160)
            points.append((x, base_y + rng.randint(2, 16)))
        points.extend(((WIDTH + 40, HEIGHT), (-40, HEIGHT)))
        pygame.draw.polygon(sky, color, points)

    # камни и пыльные вихри
    for _ in range(26):
        x = rng.randint(0, WIDTH)
        y = rng.randint(horizon + 24, HEIGHT - 6)
        size = rng.randint(2, 9)
        pygame.draw.ellipse(sky, (92, 40, 32),
                            (x, y, size * 2, size))
        pygame.draw.line(sky, (196, 100, 66),
                         (x + 1, y + 1), (x + size * 2 - 1, y + 1), 1)
    for _ in range(26):
        x = rng.randint(0, WIDTH)
        y = rng.randint(80, horizon - 30)
        pygame.draw.line(sky, (232, 154, 116), (x, y),
                         (x + rng.randint(20, 64), y), 1)


def _scene_nebula(sky, theme, rng):
    nebula = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    blobs = (
        (250, 190, 250, 70, (118, 44, 196)),
        (440, 280, 190, 56, (210, 62, 150)),
        (880, 200, 240, 66, (44, 122, 208)),
        (1030, 330, 180, 50, (142, 60, 212)),
        (620, 430, 280, 56, (52, 150, 190)),
    )
    for cx, cy, rx, ry, color in blobs:
        for _ in range(9):
            px = cx + rng.randint(-rx, rx)
            py = cy + rng.randint(-ry, ry)
            draw_soft(nebula, color, (px, py), rng.randint(56, 160),
                      rng.randint(8, 18))

    for _ in range(110):
        x = rng.randint(0, WIDTH)
        y = rng.randint(0, HEIGHT)
        alpha = rng.randint(40, 140)
        pygame.draw.circle(nebula, (220, 228, 255, alpha), (x, y),
                           rng.choice((1, 1, 2)))
    sky.blit(nebula, (0, 0))

    # далёкая планета с кольцами
    planet = pygame.Surface((620, 440), pygame.SRCALPHA)
    pc = (310, 220)
    draw_soft(planet, (96, 70, 170), pc, 200, 34)
    for ring_r, width, color in (
        (196, 2, (140, 190, 240, 120)),
        (176, 4, (96, 142, 220, 105)),
        (216, 1, (196, 156, 236, 90)),
    ):
        pygame.draw.ellipse(
            planet, color,
            (pc[0] - ring_r, pc[1] - int(ring_r * 0.30),
             ring_r * 2, int(ring_r * 0.60)), width,
        )
    pygame.draw.circle(planet, (34, 30, 62), pc, 112)
    pygame.draw.circle(planet, (66, 56, 116), pc, 106)
    pygame.draw.circle(planet, (100, 84, 168), pc, 106, 3)
    for offset in (-54, -18, 22, 58):
        pygame.draw.arc(planet, (112, 96, 180),
                        (pc[0] - 106, pc[1] - 106 + offset, 212, 212),
                        0.25, 2.4, 2)
    planet = pygame.transform.rotozoom(planet, -14, 0.92)
    sky.blit(planet, (860, 238))


def build_sky(theme_index):
    """Дальний фон: градиент, солнце и звёзды. Он не двигается — это «небо»."""
    if theme_index in _sky_cache:
        return _sky_cache[theme_index]

    theme = get_theme(theme_index)
    sky = pygame.Surface((WIDTH, HEIGHT)).convert()

    for y in range(HEIGHT):
        color = mix_color(theme["top"], theme["bottom"], y / (HEIGHT - 1))
        pygame.draw.line(sky, color, (0, y), (WIDTH, y))

    if theme["stars"]:
        stars = pygame.Surface((WIDTH + 300, HEIGHT), pygame.SRCALPHA)
        rng = random.Random(777 + theme_index)
        count = theme.get("star_count", 150)
        for _ in range(count):
            x = rng.randint(0, WIDTH + 300)
            y = rng.randint(0, HEIGHT - 120)
            radius = rng.choice((1, 1, 1, 2))
            alpha = rng.randint(70, 220)
            pygame.draw.circle(stars, (235, 242, 255, alpha), (x, y), radius)
        for _ in range(10):
            x = rng.randint(0, WIDTH)
            y = rng.randint(0, HEIGHT - 180)
            pygame.draw.circle(stars, (255, 255, 255), (x, y), 2)
            pygame.draw.circle(stars, (255, 255, 255, 50), (x, y), 5)
        _star_cache[theme_index] = stars
        _trim_generated_cache(_star_cache, theme_index, keep=4)
        sky.blit(stars, (0, 0))

    if theme.get("show_sun", True):
        sun_x, sun_y = theme["sun_pos"]
        sun_color = theme["sun"]
        draw_soft(sky, lighten(sun_color, 0.15), (sun_x, sun_y),
                  int(theme["sun_radius"] * 3.0), 55)
        pygame.draw.circle(sky, sun_color, (sun_x, sun_y), theme["sun_radius"])
        pygame.draw.circle(
            sky,
            lighten(sun_color, 0.45),
            (sun_x - theme["sun_radius"] // 3, sun_y - theme["sun_radius"] // 3),
            max(4, theme["sun_radius"] // 3),
        )
        if theme["stars"]:
            for dx, dy, r in ((-12, -8, 7), (10, 12, 9), (18, -16, 4), (-20, 16, 5)):
                pygame.draw.circle(sky, (168, 180, 205), (sun_x + dx, sun_y + dy), r)

    _sky_cache[theme_index] = sky
    _trim_generated_cache(_sky_cache, theme_index, keep=5)
    return sky


_scene_cache = {}


def build_scene(theme_index):
    """Панорама земли/города/океана шириной в два экрана.

    Вторая половина — зеркальная копия первой, поэтому шов при
    бесконечной прокрутке карты незаметен.
    """
    if theme_index in _scene_cache:
        return _scene_cache[theme_index]

    theme = get_theme(theme_index)
    layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    rng = random.Random(4242 + theme_index)
    scene = theme.get("scene")
    if scene == "ocean":
        _scene_ocean(layer, theme, rng)
    elif scene == "desert":
        _scene_desert(layer, theme, rng)
    elif scene == "mountains":
        _scene_mountains(layer, theme, rng)
    elif scene == "city":
        _scene_city(layer, theme, rng)
    elif scene == "arctic":
        _scene_arctic(layer, theme, rng)
    elif scene == "orbit":
        _scene_orbit(layer, theme, rng)
    elif scene == "winter":
        _scene_winter(layer, theme, rng)
    elif scene == "moon":
        _scene_moon(layer, theme, rng)
    elif scene == "mars":
        _scene_mars(layer, theme, rng)
    elif scene == "nebula":
        _scene_nebula(layer, theme, rng)

    if scene not in ("ocean", "orbit", "moon", "nebula"):
        haze_color = lighten(theme["bottom"], 0.18)
        draw_soft(layer, haze_color, (WIDTH // 2, HEIGHT + 40), 520, 55)

    panorama = pygame.Surface((WIDTH * 2, HEIGHT), pygame.SRCALPHA)
    panorama.blit(layer, (0, 0))
    panorama.blit(pygame.transform.flip(layer, True, False), (WIDTH, 0))
    _scene_cache[theme_index] = panorama
    _trim_generated_cache(_scene_cache, theme_index, keep=4)
    return panorama


_weather_cache = {}


def build_weather_layer(theme_index):
    """Слой осадков/сияния для процедурных секторов."""
    if theme_index in _weather_cache:
        return _weather_cache[theme_index]
    theme = get_theme(theme_index)
    weather = theme.get("weather")
    if not weather:
        _weather_cache[theme_index] = None
        return None

    intensity = float(theme.get("weather_intensity", 1.0))
    rng = random.Random(91001 + theme_index * 131)
    layer = pygame.Surface((WIDTH * 2, HEIGHT), pygame.SRCALPHA)

    if weather == "rain":
        for _ in range(int(190 * intensity)):
            x = rng.randint(0, WIDTH * 2 - 1)
            y = rng.randint(-30, HEIGHT)
            length = rng.randint(10, 24)
            alpha = rng.randint(55, 130)
            pygame.draw.line(layer, (170, 200, 232, alpha),
                             (x, y), (x - length // 2, y + length), 1)
    elif weather == "snow":
        for _ in range(int(170 * intensity)):
            x = rng.randint(0, WIDTH * 2 - 1)
            y = rng.randint(0, HEIGHT - 1)
            r = rng.randint(1, 3)
            alpha = rng.randint(90, 190)
            pygame.draw.circle(layer, (238, 248, 255, alpha), (x, y), r)
    elif weather == "dust":
        for _ in range(int(120 * intensity)):
            x = rng.randint(0, WIDTH * 2 - 1)
            y = rng.randint(0, HEIGHT - 1)
            length = rng.randint(14, 40)
            alpha = rng.randint(40, 100)
            pygame.draw.line(layer, (224, 196, 150, alpha),
                             (x, y), (x + length, y - 2), 1)
    elif weather == "meteors":
        for _ in range(int(26 * intensity)):
            x = rng.randint(0, WIDTH * 2 - 1)
            y = rng.randint(0, HEIGHT - 1)
            length = rng.randint(25, 70)
            alpha = rng.randint(70, 160)
            color = rng.choice(((255, 226, 180, alpha), (180, 220, 255, alpha)))
            pygame.draw.line(layer, color, (x, y), (x - length, y + length // 3), 2)
            pygame.draw.circle(layer, (255, 255, 240, alpha), (x, y), 1)
    elif weather == "aurora":
        palette = ((80, 255, 180, 26), (120, 150, 255, 24),
                   (255, 120, 220, 18), (90, 225, 255, 20))
        for band in range(4):
            color = palette[band % len(palette)]
            base_y = 90 + band * 92
            top = []
            bottom = []
            for x in range(0, WIDTH * 2 + 40, 40):
                yy = base_y + int(math.sin(x * 0.006 + band * 1.7) * 42)
                top.append((x, yy))
                bottom.append((x, yy + 96))
            pygame.draw.polygon(layer, color, top + bottom[::-1])

    _weather_cache[theme_index] = layer
    _trim_generated_cache(_weather_cache, theme_index, keep=4)
    return layer


_menu_bg_cache = None


def build_menu_background():
    global _menu_bg_cache
    if _menu_bg_cache is not None:
        return _menu_bg_cache

    surf = pygame.Surface((WIDTH, HEIGHT)).convert()
    img = load_image("background.jpg")
    if img is not None:
        iw, ih = img.get_size()
        scale = max(WIDTH / iw, HEIGHT / ih)
        scaled = pygame.transform.smoothscale(img, (max(1, int(iw * scale)), max(1, int(ih * scale))))
        # лёгкое размытие прячет старый заголовок с картинки и оставляет атмосферу
        small = pygame.transform.smoothscale(scaled, (max(8, WIDTH // 10), max(8, HEIGHT // 10)))
        blurred = pygame.transform.smoothscale(small, (WIDTH, HEIGHT))
        surf.blit(blurred, (0, 0))
    else:
        for y in range(HEIGHT):
            color = mix_color((16, 35, 70), (60, 100, 150), y / HEIGHT)
            pygame.draw.line(surf, color, (0, y), (WIDTH, y))
        draw_glow(surf, (80, 150, 255), (WIDTH // 2, 120), 300)

    veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    veil.fill((4, 10, 24, 172))
    surf.blit(veil, (0, 0))

    bottom = pygame.Surface((WIDTH, 100), pygame.SRCALPHA)
    for y in range(100):
        alpha = int(130 * (y / 99) ** 1.2)
        pygame.draw.line(bottom, (3, 8, 18, alpha), (0, y), (WIDTH, y))
    surf.blit(bottom, (0, HEIGHT - 100))

    _menu_bg_cache = surf
    return surf


_vignette_cache = None


def get_vignette():
    global _vignette_cache
    if _vignette_cache is None:
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for i in range(80):
            alpha = int(100 * (1.0 - i / 80) ** 2.2)
            pygame.draw.rect(surf, (2, 5, 16, alpha), (i, i, WIDTH - i * 2, HEIGHT - i * 2), 1)
        _vignette_cache = surf
    return _vignette_cache


# ============================================================
#  АТМОСФЕРА И КОСМОС
# ============================================================

_space_star_layer = None
_atmo_gradient = None
_earth_limb = None


def get_space_star_layer():
    """Звёздное небо для высотного режима: появляется поверх любой карты."""
    global _space_star_layer
    if _space_star_layer is None:
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        rng = random.Random(2027)
        for _ in range(330):
            x = rng.randint(0, WIDTH)
            y = rng.randint(0, HEIGHT - 40)
            radius = rng.choice((1, 1, 1, 2))
            alpha = rng.randint(80, 235)
            color = rng.choice(((232, 240, 255), (200, 220, 255),
                                (255, 248, 220), (220, 235, 255)))
            pygame.draw.circle(surf, (*color, alpha), (x, y), radius)
        for _ in range(18):
            x = rng.randint(0, WIDTH)
            y = rng.randint(0, HEIGHT - 100)
            radius = rng.choice((2, 3))
            pygame.draw.circle(surf, (255, 255, 255, 245), (x, y), radius)
            pygame.draw.circle(surf, (180, 215, 255, 55), (x, y), radius * 4)
        _space_star_layer = surf
    return _space_star_layer


def get_atmo_gradient():
    """Тёмная синева, которая плавно проявляется при наборе высоты."""
    global _atmo_gradient
    if _atmo_gradient is None:
        surf = pygame.Surface((WIDTH, HEIGHT)).convert()
        for y in range(HEIGHT):
            t = y / max(1, HEIGHT - 1)
            color = mix_color((2, 5, 16), (20, 64, 124), t ** 1.3)
            pygame.draw.line(surf, color, (0, y), (WIDTH, y))
        _atmo_gradient = surf
    return _atmo_gradient


def get_earth_limb():
    """Кривизна Земли и свечение атмосферы внизу экрана."""
    global _earth_limb
    if _earth_limb is None:
        h = 240
        surf = pygame.Surface((WIDTH, h), pygame.SRCALPHA)
        planet = pygame.Rect(-700, 60, WIDTH + 1400, 1400)
        draw_soft(surf, (70, 150, 255), (WIDTH // 2, 62), 430, 52)
        pygame.draw.ellipse(surf, (8, 24, 58, 250), planet)
        pygame.draw.ellipse(surf, (34, 92, 164, 235), planet.inflate(-10, -10), 2)
        for i in range(7):
            alpha = 130 - i * 16
            if alpha > 0:
                glow_rect = planet.inflate(i * 14, i * 14)
                pygame.draw.ellipse(surf, (90, 180, 255, alpha), glow_rect, 2)
        rng = random.Random(5150)
        for _ in range(120):
            x = rng.randint(20, WIDTH - 20)
            y = rng.randint(125, h - 6)
            color = rng.choice(((255, 222, 150), (255, 244, 190), (140, 200, 255)))
            pygame.draw.circle(surf, (*color, rng.randint(40, 120)), (x, y), 1)
        _earth_limb = surf
    return _earth_limb


# ============================================================
#  ПРОЦЕДУРНАЯ ГРАФИКА
# ============================================================

def _star_shape(surf, center, radius, color):
    points = []
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        r = radius if i % 2 == 0 else radius * 0.42
        points.append((center[0] + math.cos(angle) * r, center[1] + math.sin(angle) * r))
    pygame.draw.polygon(surf, color, points)


_PLANE_ART_W = 128
_PLANE_ART_H = 66
_PLANE_SS = 4


def _build_plane_surface_legacy(spec, size=None):
    """Старый профильный рисунок (оставлен как резерв)."""
    if size is None:
        size = (_PLANE_ART_W, _PLANE_ART_H)
    S = _PLANE_SS
    surf = pygame.Surface((_PLANE_ART_W * S, _PLANE_ART_H * S), pygame.SRCALPHA)

    body = spec["body"]
    wing = spec["wing"]
    dark = spec["dark"]
    accent = spec["accent"]
    glass = spec["glass"]
    style = spec["style"]
    cy = 33

    light_body = lighten(body, 0.22)
    light_wing = lighten(wing, 0.34)
    mid_wing = lighten(wing, 0.12)
    panel = darken(wing, 0.12)
    deep = darken(dark, 0.2)

    def pts(points):
        return [(round(x * S), round(y * S)) for x, y in points]

    def poly(points, color):
        pygame.draw.polygon(surf, color, pts(points))

    def edge(points, color=dark, width=1.0):
        pygame.draw.lines(surf, color, True, pts(points),
                          max(1, int(round(width * S))))

    def line(points, color, width=1.0):
        pygame.draw.lines(surf, color, False, pts(points),
                          max(1, int(round(width * S))))

    def circle(color, center, radius, width=0):
        pygame.draw.circle(surf, color,
                           (int(center[0] * S), int(center[1] * S)),
                           max(1, int(radius * S)),
                           max(0, int(round(width * S))))

    def star(center, radius, color):
        out = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = radius if i % 2 == 0 else radius * 0.42
            out.append(((center[0] + math.cos(a) * r) * S,
                        (center[1] + math.sin(a) * r) * S))
        pygame.draw.polygon(surf, color, out)

    # ---- геометрия конкретной модели ----
    fin_far = None
    canards = None
    stab = None
    irs = False
    usa_roundel = False
    marking = None
    twin_engine = False

    if style == "su57":
        fuselage = [
            (127, 31), (119, 27.5), (106, 26), (90, 25.8), (74, 26.4),
            (58, 27.2), (42, 27.7), (26, 28.3), (13, 29.8), (6, 31.4),
            (7, 34.8), (16, 36.8), (30, 38.2), (48, 39.6), (66, 40.6),
            (84, 40.4), (100, 39.4), (114, 37.4), (124, 34.4),
        ]
        far_wing = [(88, 31), (40, 52), (24, 58), (46, 35)]
        fin = [(38, 31), (20, 7), (13, 10), (22, 31)]
        stab = [(30, 36), (11, 43), (5, 41), (19, 35)]
        canopy_frame = [(78, 26), (83, 21), (91, 18.5), (99, 19.2),
                        (106, 22), (110, 26)]
        canopy_glass = [(82, 25), (86, 22), (92, 20.5), (98, 21),
                        (103, 23), (105, 25)]
        intake = [(58, 37), (76, 37), (73, 42), (54, 41)]
        fin_color = darken(body, 0.14)
        marking = "russia"
        twin_engine = True

    elif style == "f22":
        fuselage = [
            (126, 30.5), (117, 27), (104, 25.2), (88, 25), (72, 25.6),
            (56, 26.2), (40, 26.8), (24, 28), (12, 29.6), (5, 31.2),
            (6, 34.8), (16, 37), (32, 38.8), (52, 40.2), (72, 40.8),
            (90, 40), (106, 38), (118, 35.2), (126, 33.2),
        ]
        far_wing = [(86, 31), (38, 49), (20, 55), (46, 35)]
        fin = [(34, 31), (18, 9), (10, 12), (20, 31)]
        stab = [(28, 36), (8, 42), (2, 40), (16, 35)]
        canopy_frame = [(76, 25), (81, 20), (89, 17.6), (97, 18.6),
                        (103, 21.5), (107, 25)]
        canopy_glass = [(80, 24), (84, 21), (90, 19.6), (96, 20.4),
                        (100, 22.5), (102, 24)]
        intake = [(54, 36.6), (72, 36.6), (69, 41.5), (50, 40.5)]
        fin_color = darken(body, 0.2)
        usa_roundel = True
        twin_engine = True

    elif style == "f35":
        fuselage = [
            (124, 30.6), (116, 27.2), (104, 25.4), (90, 25), (76, 25.5),
            (62, 26.2), (46, 27), (30, 28), (16, 29.4), (7, 31.4),
            (7, 35), (16, 37.4), (32, 39.4), (50, 41), (68, 41.4),
            (84, 40.2), (100, 38.2), (114, 35.2), (124, 33.4),
        ]
        far_wing = [(84, 31), (40, 48), (26, 54), (46, 35)]
        fin = [(32, 31), (13, 8), (6, 11), (16, 31)]
        stab = [(28, 36), (10, 42), (4, 40), (16, 35)]
        canopy_frame = [(78, 25.5), (84, 20.2), (93, 18), (101, 19),
                        (107, 22), (110, 25.5)]
        canopy_glass = [(82, 24.6), (86, 21.4), (93, 19.8), (99, 20.8),
                        (103, 23), (105, 24.6)]
        intake = [(56, 36.8), (78, 36.8), (75, 42.4), (54, 41.4)]
        fin_color = darken(body, 0.2)
        usa_roundel = True

    elif style == "su35":
        fuselage = [
            (128, 31), (120, 27.4), (107, 25.5), (91, 25), (75, 25.4),
            (59, 26), (41, 26.8), (25, 28.4), (13, 30), (6, 31.6),
            (7, 35), (16, 37.6), (32, 39.5), (50, 41), (68, 41.6),
            (86, 40.6), (104, 38.4), (118, 35.4), (128, 34),
        ]
        far_wing = [(88, 31), (38, 53), (22, 59), (46, 35)]
        fin_far = [(36, 32), (26, 12), (19, 14), (29, 32)]
        fin = [(42, 30), (28, 4), (19, 7), (31, 31)]
        stab = [(30, 36), (8, 43), (2, 41), (16, 35)]
        canopy_frame = [(74, 25), (80, 20), (89, 17.8), (98, 18.8),
                        (104, 21.5), (108, 25)]
        canopy_glass = [(78, 24.2), (83, 21.2), (90, 19.8), (96, 20.8),
                        (100, 22.8), (102, 24.2)]
        intake = [(54, 36.4), (76, 36.4), (72, 42), (51, 41)]
        canards = [(64, 25.2), (78, 24.2), (85, 26), (72, 28), (62, 27)]
        fin_color = mid_wing
        marking = "russia"
        twin_engine = True

    elif style == "f15":
        fuselage = [
            (124, 30), (115, 26.6), (101, 25.4), (85, 25.4), (69, 26),
            (53, 26.8), (37, 27.5), (22, 29), (10, 30.6), (4, 32),
            (5, 35), (15, 37.6), (31, 39.6), (51, 41.6), (71, 42),
            (89, 41), (105, 39), (117, 36.2), (124, 33.6),
        ]
        far_wing = [(86, 31), (36, 52), (20, 58), (44, 35)]
        fin_far = [(32, 32), (22, 13), (14, 15), (25, 32)]
        fin = [(38, 30), (24, 6), (15, 9), (28, 31)]
        stab = [(30, 37), (8, 44), (2, 42), (16, 36)]
        canopy_frame = [(76, 25), (82, 20), (92, 18.2), (101, 19.2),
                        (107, 22), (110, 25)]
        canopy_glass = [(80, 24.2), (85, 21.2), (93, 19.8), (99, 20.8),
                        (104, 23), (106, 24.2)]
        intake = [(50, 36.8), (68, 36.8), (65, 41.8), (47, 40.8)]
        fin_color = darken(body, 0.16)
        usa_roundel = True
        twin_engine = True

    elif style == "f16":
        # лёгкий F-16: компактный фюзеляж, один киль, чёрный нос
        fuselage = [
            (124, 30.4), (115, 26.8), (102, 25.2), (86, 24.8), (70, 25.4),
            (54, 26), (38, 27), (22, 28.2), (10, 29.8), (4, 31.6),
            (5, 35), (14, 37.6), (32, 39.6), (52, 40.8), (70, 41.0),
            (88, 40.0), (104, 38.0), (117, 35.2), (124, 32.8),
        ]
        far_wing = [(84, 31), (34, 49), (22, 54), (45, 35)]
        fin = [(36, 30), (22, 7), (13, 10), (26, 31)]
        stab = [(28, 36), (9, 43), (3, 41), (16, 35)]
        canopy_frame = [(72, 24.6), (79, 19.4), (88, 17.0), (97, 18.0),
                        (104, 21.0), (108, 24.6)]
        canopy_glass = [(75, 23.8), (81, 20.4), (88, 18.8), (95, 19.6),
                        (100, 22.0), (102, 23.8)]
        intake = [(46, 36.2), (66, 36.2), (63, 41.8), (43, 40.8)]
        fin_color = darken(body, 0.14)
        marking = "usa"

    elif style == "f14":
        # тяжёлый палубный F-14: огромные крылья и два киля
        fuselage = [
            (128, 30.0), (119, 26.4), (105, 24.8), (88, 24.4), (71, 24.9),
            (54, 25.6), (38, 26.4), (24, 27.8), (13, 29.6), (5, 31.4),
            (6, 35.0), (16, 38.0), (34, 40.0), (54, 41.6), (74, 41.8),
            (92, 40.6), (108, 38.2), (120, 35.4), (128, 33.2),
        ]
        far_wing = [(88, 30), (8, 60), (0, 56), (46, 34)]
        fin_far = [(32, 32), (18, 11), (10, 14), (23, 32)]
        fin = [(42, 30), (28, 5), (19, 8), (31, 31)]
        stab = [(28, 37), (6, 45), (0, 43), (14, 36)]
        canopy_frame = [(76, 24.5), (82, 19.6), (92, 17.4), (102, 18.4),
                        (109, 21.4), (112, 24.5)]
        canopy_glass = [(79, 23.7), (84, 20.8), (92, 19.2), (100, 20.2),
                        (105, 22.4), (106, 23.7)]
        intake = [(48, 36.4), (72, 36.4), (68, 43.0), (45, 42.0)]
        fin_color = mid_wing
        marking = "usa"
        twin_engine = True

    elif style == "rafale":
        # французский Rafale: дельта, канарды и один киль
        fuselage = [
            (124, 30.6), (116, 27.0), (103, 25.2), (87, 24.8), (70, 25.3),
            (54, 26.0), (38, 26.8), (24, 28.0), (12, 29.6), (5, 31.4),
            (6, 35.0), (16, 37.6), (34, 39.6), (54, 41.0), (72, 41.2),
            (89, 40.0), (104, 37.6), (116, 34.6), (124, 32.8),
        ]
        far_wing = [(84, 31), (22, 54), (31, 43), (46, 34)]
        fin = [(34, 31), (16, 7), (8, 10), (20, 31)]
        canards = [(62, 24.6), (79, 23.4), (88, 26.4), (74, 29.6), (60, 27.4)]
        canopy_frame = [(74, 24.8), (80, 20.0), (89, 17.7), (98, 18.6),
                        (105, 21.4), (108, 24.8)]
        canopy_glass = [(77, 24.0), (82, 21.2), (89, 19.7), (96, 20.6),
                        (101, 22.6), (103, 24.0)]
        intake = [(50, 36.6), (68, 36.6), (65, 42.2), (47, 41.2)]
        fin_color = mid_wing
        marking = "france"
        twin_engine = True

    elif style == "typhoon":
        # Eurofighter Typhoon: широкая дельта с канардами
        fuselage = [
            (126, 30.4), (118, 26.8), (105, 25.0), (89, 24.6), (72, 25.1),
            (56, 25.8), (40, 26.6), (26, 27.8), (14, 29.4), (6, 31.4),
            (7, 35.0), (17, 37.6), (35, 39.8), (55, 41.2), (73, 41.4),
            (91, 40.2), (106, 37.8), (118, 34.8), (126, 33.0),
        ]
        far_wing = [(86, 31), (18, 56), (6, 51), (46, 34)]
        fin = [(36, 30), (18, 5), (10, 8), (22, 31)]
        canards = [(60, 25.0), (81, 23.0), (90, 27.0), (76, 30.0), (58, 28.0)]
        canopy_frame = [(74, 24.6), (80, 19.8), (89, 17.5), (99, 18.4),
                        (106, 21.2), (109, 24.6)]
        canopy_glass = [(77, 23.8), (83, 21.0), (90, 19.5), (97, 20.4),
                        (102, 22.4), (104, 23.8)]
        intake = [(48, 36.4), (70, 36.4), (67, 42.4), (45, 41.4)]
        fin_color = darken(body, 0.10)
        marking = "uk"
        twin_engine = True

    elif style == "j20":
        # китайский J-20: длинный фюзеляж, канарды и два киля
        fuselage = [
            (128, 30.6), (120, 27.0), (107, 25.4), (92, 24.8), (76, 25.2),
            (60, 26.0), (44, 26.8), (28, 28.0), (15, 29.8), (6, 31.6),
            (7, 35.0), (17, 37.8), (35, 39.8), (55, 41.2), (74, 41.4),
            (92, 40.2), (108, 37.8), (120, 34.8), (128, 32.8),
        ]
        far_wing = [(86, 30), (20, 55), (10, 50), (46, 34)]
        fin_far = [(32, 32), (20, 10), (12, 13), (24, 32)]
        fin = [(42, 30), (30, 5), (20, 8), (32, 31)]
        canards = [(70, 24.4), (88, 22.6), (97, 26.6), (80, 29.8), (68, 27.2)]
        canopy_frame = [(72, 24.8), (79, 20.0), (89, 17.6), (99, 18.8),
                        (106, 21.8), (109, 24.8)]
        canopy_glass = [(76, 24.0), (82, 21.2), (90, 19.6), (97, 20.8),
                        (103, 22.8), (104, 24.0)]
        intake = [(50, 36.6), (72, 36.6), (68, 43.0), (47, 42.0)]
        fin_color = darken(body, 0.12)
        marking = "china"
        twin_engine = True

    elif style == "gripen":
        # лёгкий JAS-39 Gripen: компактная дельта с канардами
        fuselage = [
            (120, 30.6), (112, 27.0), (100, 25.4), (86, 25.0), (70, 25.4),
            (54, 26.0), (38, 27.0), (24, 28.2), (12, 29.8), (5, 31.6),
            (6, 35.0), (16, 37.6), (34, 39.6), (53, 40.8), (70, 41.0),
            (86, 40.0), (100, 37.6), (112, 34.8), (120, 32.8),
        ]
        far_wing = [(80, 31), (26, 51), (17, 47), (42, 35)]
        fin = [(34, 31), (17, 8), (9, 11), (20, 31)]
        canards = [(60, 25.0), (77, 23.8), (85, 26.8), (72, 29.8), (58, 27.6)]
        canopy_frame = [(70, 24.8), (77, 20.0), (86, 17.8), (95, 18.8),
                        (102, 21.6), (105, 24.8)]
        canopy_glass = [(73, 24.0), (79, 21.2), (86, 19.8), (93, 20.8),
                        (98, 22.8), (100, 24.0)]
        intake = [(46, 36.4), (64, 36.4), (61, 42.0), (43, 41.0)]
        fin_color = mid_wing
        marking = "sweden"

    elif style == "mig31":
        # тяжёлый перехватчик МиГ-31: длинный фюзеляж и два киля
        fuselage = [
            (130, 30.0), (121, 26.6), (108, 24.8), (92, 24.2), (75, 24.6),
            (58, 25.2), (42, 26.0), (26, 27.4), (14, 29.2), (6, 31.2),
            (7, 35.0), (17, 38.0), (35, 40.0), (55, 41.6), (75, 41.8),
            (93, 40.8), (109, 38.4), (121, 35.4), (130, 33.2),
        ]
        far_wing = [(88, 30), (26, 54), (13, 60), (46, 34)]
        fin_far = [(30, 32), (18, 9), (10, 12), (22, 32)]
        fin = [(42, 30), (30, 4), (21, 7), (33, 31)]
        stab = [(28, 37), (5, 45), (0, 43), (14, 36)]
        canopy_frame = [(78, 24.4), (84, 19.6), (94, 17.4), (103, 18.6),
                        (109, 21.6), (112, 24.4)]
        canopy_glass = [(81, 23.6), (86, 20.8), (94, 19.2), (101, 20.4),
                        (106, 22.4), (107, 23.6)]
        intake = [(46, 36.4), (72, 36.4), (68, 43.0), (44, 42.0)]
        fin_color = mid_wing
        marking = "russia"
        irs = True
        twin_engine = True

    elif style == "su34":
        # фронтовой бомбардировщик Су-34: канарды и широкий фонарь
        fuselage = [
            (130, 30.0), (122, 26.4), (109, 24.6), (93, 24.2), (76, 24.8),
            (60, 25.6), (44, 26.4), (28, 27.8), (15, 29.6), (6, 31.6),
            (7, 35.0), (17, 38.0), (35, 40.0), (55, 41.4), (75, 41.6),
            (93, 40.4), (109, 38.0), (122, 35.0), (130, 32.8),
        ]
        far_wing = [(86, 30), (34, 55), (20, 61), (46, 34)]
        fin_far = [(32, 32), (22, 12), (14, 15), (26, 32)]
        fin = [(42, 30), (30, 5), (21, 8), (33, 31)]
        stab = [(28, 37), (5, 45), (0, 43), (14, 36)]
        canards = [(62, 25), (79, 23.8), (87, 26.8), (74, 29.8), (60, 27.6)]
        canopy_frame = [(70, 24.4), (78, 19.8), (91, 17.8), (104, 19.2),
                        (110, 22.4), (112, 24.6)]
        canopy_glass = [(73, 23.6), (80, 20.8), (91, 19.4), (102, 20.6),
                        (107, 23.0), (108, 23.8)]
        intake = [(48, 36.6), (72, 36.6), (68, 43.0), (45, 42.0)]
        fin_color = darken(body, 0.12)
        marking = "russia"
        twin_engine = True

    elif style == "f117":
        # F-117 Nighthawk: гранёный чёрный «призрак»
        fuselage = [
            (126, 31.6), (117, 27.6), (104, 26.4), (88, 26.6), (70, 27.2),
            (52, 28.0), (34, 29.2), (18, 30.6), (8, 32.2), (5, 34.0),
            (9, 36.4), (24, 38.2), (44, 39.6), (64, 40.2), (84, 39.6),
            (102, 38.0), (116, 35.4), (126, 33.6),
        ]
        far_wing = [(86, 31), (30, 59), (8, 52), (54, 35)]
        fin_far = [(30, 33), (18, 14), (11, 16), (24, 33)]
        fin = [(38, 32), (24, 11), (17, 13), (28, 32)]
        canopy_frame = [(74, 26.2), (81, 22.4), (90, 20.8), (99, 21.8),
                        (106, 24.6), (109, 26.4)]
        canopy_glass = [(78, 25.4), (84, 22.8), (90, 21.8), (97, 22.6),
                        (102, 24.6), (104, 25.4)]
        intake = [(50, 36.8), (70, 36.8), (67, 41.6), (47, 40.8)]
        fin_color = darken(body, 0.22)
        marking = "none"
        twin_engine = True

    else:
        # МиГ-29 и вражеская версия
        fuselage = [
            (125, 30), (118, 26.6), (108, 24.8), (96, 24), (80, 24.3),
            (64, 25), (48, 25.8), (32, 26.5), (18, 28), (8, 30),
            (5, 31.6), (6, 35), (14, 37.4), (28, 39), (46, 40.4),
            (64, 41.2), (82, 40.6), (98, 39.4), (108, 37.4),
            (119, 34.6), (125, 33.4),
        ]
        far_wing = [(88, 31), (36, 50), (22, 57), (44, 35)]
        fin_far = [(34, 32), (25, 13), (18, 15), (27, 32)]
        fin = [(40, 30), (28, 4), (19, 7), (30, 31)]
        stab = [(28, 36), (6, 43), (0, 41), (14, 35)]
        canopy_frame = [(74, 24.6), (80, 19.8), (89, 17.3), (98, 18.2),
                        (105, 21.2), (109, 24.6)]
        canopy_glass = [(78, 23.8), (83, 21), (90, 19.5), (96, 20.2),
                        (101, 22.4), (103, 23.8)]
        intake = [(52, 36.4), (74, 36.4), (71, 42), (50, 41)]
        fin_color = mid_wing
        irs = True
        marking = "russia"
        twin_engine = True

    # ---- дальнее крыло ----
    poly(far_wing, light_wing)
    poly([far_wing[1], far_wing[2], far_wing[3]], mid_wing)
    edge(far_wing, dark, 1.2)
    line([far_wing[0], far_wing[3]], panel, 1)
    line([far_wing[0], far_wing[1]], lighten(wing, 0.62), 1)
    line([far_wing[1], far_wing[2]], lighten(wing, 0.55), 1)

    # ---- горизонтальный стабилизатор (за фюзеляжем) ----
    if stab is not None:
        poly(stab, mid_wing)
        edge(stab, dark, 1)

    # ---- фюзеляж ----
    poly(fuselage, body)
    edge(fuselage, dark, 1.6)
    line([(12, cy - 2.6), (118, cy - 3.2)], light_body, 1)
    line([(14, cy + 4.2), (114, cy + 3.4)], darken(body, 0.22), 1)

    # ---- воздухозаборник ----
    poly(intake, darken(dark, 0.1))
    line([(intake[0][0] + 3, intake[0][1] + 2),
          (intake[1][0] - 4, intake[1][1] + 1)], lighten(dark, 0.34), 1)

    # ---- кили ----
    if fin_far is not None:
        poly(fin_far, darken(fin_color, 0.16))
        edge(fin_far, dark, 1)
    poly(fin, fin_color)
    edge(fin, dark, 1.2)
    line([fin[0], fin[1]], lighten(fin_color, 0.3), 1)
    line([fin[1], fin[2]], accent, 1)

    # ---- наплывы / канарды ----
    if canards is not None:
        poly(canards, mid_wing)
        edge(canards, dark, 1)
        line([canards[0], canards[1]], lighten(wing, 0.4), 1)

    # ---- сопло ----
    if twin_engine:
        for ny in (cy - 4.0, cy + 3.2):
            nozzle = [(4, ny - 2.2), (15, ny - 2.5),
                      (15, ny + 2.5), (4, ny + 2.2)]
            poly(nozzle, deep)
            edge(nozzle, darken(dark, 0.35), 1)
            for i in range(3):
                line([(6, ny - 1.4 + i * 1.4), (13, ny - 1.4 + i * 1.4)],
                     (74, 78, 88), 0.6)
            circle(accent, (13.5, ny), 1.4)
    else:
        nozzle = [(4, cy - 3), (15, cy - 3.4), (15, cy + 3.4), (4, cy + 3)]
        poly(nozzle, deep)
        edge(nozzle, darken(dark, 0.35), 1)
        for i in range(3):
            line([(6, cy - 2 + i * 2), (13, cy - 2 + i * 2)], (74, 78, 88), 0.6)
        circle(accent, (13.5, cy), 1.8)

    # ---- кабина ----
    poly(canopy_frame, (20, 28, 40))
    poly(canopy_glass, glass)
    edge(canopy_glass, darken(glass, 0.35), 0.8)
    line(canopy_glass[:4], lighten(glass, 0.6), 1)
    line([canopy_frame[5], canopy_frame[0]], dark, 1)

    # ---- прибор ИК (МиГ-29) ----
    if irs:
        circle(dark, (112, cy - 7.5), 3)
        circle(glass, (112, cy - 7.5), 2.2)
        circle(lighten(glass, 0.55), (111, cy - 8.2), 0.8)

    # ---- опознавательный знак ----
    mark = marking or ("usa" if usa_roundel else "russia")
    if mark == "usa":
        circle((44, 73, 128), (46, cy - 1), 5.2)
        star((46, cy - 1), 3.4, (225, 236, 246))
        circle((44, 73, 128), (46, cy - 1), 5.2, 0.7)
    elif mark == "france":
        circle((36, 64, 160), (46, cy - 1), 5.2)
        circle((240, 242, 248), (46, cy - 1), 3.4)
        circle((214, 54, 62), (46, cy - 1), 1.8)
    elif mark == "china":
        circle((196, 38, 42), (46, cy - 1), 5.2)
        star((46, cy - 1), 3.2, (255, 214, 92))
    elif mark == "sweden":
        circle((42, 88, 170), (46, cy - 1), 5.2)
        line([(41, cy - 1), (51, cy - 1)], (250, 210, 70), 1.0)
        line([(46, cy - 6), (46, cy + 4)], (250, 210, 70), 1.0)
    elif mark == "uk":
        circle((34, 70, 150), (46, cy - 1), 5.2)
        circle((240, 244, 250), (46, cy - 1), 3.7)
        circle((206, 48, 58), (46, cy - 1), 2.0)
        line([(46, cy - 1), (51, cy - 1)], (34, 70, 150), 0.7)
        line([(46, cy - 1), (46, cy + 4)], (34, 70, 150), 0.7)
    elif mark == "none":
        pass
    else:
        star((46, cy - 1), 5, accent)
        circle((244, 249, 255), (46, cy - 1), 1.5)

    # ---- панели и мелкие детали ----
    line([(60, cy - 5), (60, cy + 5)], panel, 0.7)
    line([(72, cy - 6), (72, cy + 5)], panel, 0.7)
    line([(84, cy + 4), (96, cy + 4)], panel, 0.6)
    circle((255, 92, 80), (far_wing[2][0] + 2, far_wing[2][1] - 2), 1.3)
    line([(120, cy - 2.5), (125, cy - 2)], (40, 44, 52), 1)

    # ---- подвесная ракета на внешнем пилоне ----
    if not spec.get("hide_missiles", False):
        mx = int(far_wing[1][0]) + 8
        my = int(far_wing[1][1]) + 1
        line([(mx - 2, my - 5), (mx + 1, my - 1)], dark, 0.8)
        poly([(mx + 1, my - 2), (mx + 16, my - 2), (mx + 20, my), (mx + 16, my + 2),
              (mx + 1, my + 1)], (198, 204, 214))
        poly([(mx + 16, my - 2), (mx + 21, my), (mx + 16, my + 2)], accent)
        line([(mx + 6, my - 1), (mx + 14, my - 1)], (248, 250, 255), 0.6)
        circle((255, 210, 140), (mx + 1, my), 0.9)

    return pygame.transform.smoothscale(surf, size)


_PLANE_STATIONS = (126, 120, 112, 102, 90, 76, 60, 44, 30, 17, 7)

# Топ-down силуэты реальных машин: нос вправо, крылья симметричны.
# body  — полуширины фюзеляжа в станциях _PLANE_STATIONS;
# wing  — верхняя половина крыла (x, dy), нижняя строится зеркально;
# stab  — горизонтальное оперение, canard — ПГО, lerx — наплывы;
# fin   — один или два киля, engine — число сопел.
_PLANE_LAYOUTS = {
    "mig29": {
        "body": (0.7, 1.4, 2.4, 3.4, 4.6, 5.4, 5.6, 5.0, 4.2, 3.2, 2.6),
        "wing": [(86, 4.0), (50, 24.0), (38, 27.0), (56, 5.0)],
        "stab": [(32, 3.2), (10, 14.0), (4, 15.0), (18, 4.2)],
        "lerx": [(100, 2.8), (82, 3.2), (74, 5.8), (94, 5.6)],
        "intake": [(78, 3.6), (64, 4.2), (58, 6.0), (76, 5.6)],
        "canopy": (108, 76, 4.4),
        "fin": "twin", "fin_span": 5.6,
        "engine": "twin", "nozzle": "round",
        "mark": "russia", "mark_pos": (58, 14),
        "hp": [(62, 15), (50, 20)], "irst": True, "radome": 112,
    },
    "f15": {
        "body": (0.8, 1.5, 2.6, 3.8, 5.0, 6.0, 6.2, 5.8, 5.0, 4.0, 3.2),
        "wing": [(88, 4.0), (38, 25.0), (24, 28.0), (56, 6.0)],
        "stab": [(34, 3.5), (12, 15.0), (6, 16.0), (20, 4.5)],
        "lerx": None,
        "intake": [(82, 4.0), (66, 4.6), (60, 6.4), (80, 5.8)],
        "canopy": (110, 78, 4.8),
        "fin": "twin", "fin_span": 6.0,
        "engine": "twin", "nozzle": "round",
        "mark": "usa", "mark_pos": (58, 13),
        "hp": [(64, 10), (50, 17)], "radome": 112,
    },
    "su35": {
        "body": (0.8, 1.6, 2.6, 3.8, 5.0, 5.8, 6.0, 5.6, 4.8, 3.8, 3.0),
        "wing": [(84, 4.0), (38, 25.0), (24, 27.5), (54, 6.0)],
        "stab": [(32, 3.5), (10, 15.0), (3, 16.0), (18, 4.5)],
        "lerx": [(102, 3.0), (84, 3.4), (74, 6.0), (94, 5.8)],
        "intake": [(82, 3.8), (64, 4.4), (58, 6.4), (80, 5.8)],
        "canopy": (108, 74, 4.6),
        "fin": "twin", "fin_span": 6.0,
        "engine": "twin", "nozzle": "round",
        "mark": "russia", "mark_pos": (58, 12),
        "hp": [(64, 10), (50, 17)], "irst": True, "radome": 112,
    },
    "su57": {
        "body": (0.9, 1.7, 2.8, 4.0, 5.4, 6.2, 6.4, 5.8, 4.8, 3.6, 2.8),
        "wing": [(88, 4.0), (34, 24.0), (18, 26.0), (52, 6.0)],
        "stab": [(32, 3.5), (8, 14.0), (2, 15.0), (16, 4.5)],
        "lerx": [(100, 3.0), (86, 3.6), (78, 6.0), (96, 5.6)],
        "intake": [(82, 4.0), (64, 4.6), (58, 6.4), (80, 6.0)],
        "canopy": (110, 74, 4.7),
        "fin": "twin", "fin_span": 7.0,
        "engine": "twin", "nozzle": "flat",
        "mark": "russia", "mark_pos": (58, 12),
        "hp": [(62, 11), (46, 17)], "radome": 112, "dsi": True,
    },
    "f22": {
        "body": (0.7, 1.4, 2.4, 3.6, 5.0, 5.8, 6.0, 5.4, 4.4, 3.2, 2.6),
        "wing": [(92, 4.0), (56, 24.0), (30, 26.0), (46, 6.0)],
        "stab": [(34, 3.0), (10, 13.0), (4, 14.0), (18, 4.0)],
        "lerx": None,
        "intake": [(82, 3.8), (66, 4.4), (60, 6.0), (80, 5.6)],
        "canopy": (107, 76, 4.4),
        "fin": "twin", "fin_span": 6.4,
        "engine": "twin", "nozzle": "flat",
        "mark": "usa", "mark_pos": (62, 14),
        "hp": [(68, 10), (56, 18)], "radome": 110, "dsi": True,
    },
    "f35": {
        "body": (0.8, 1.5, 2.5, 3.6, 4.8, 5.6, 5.6, 5.0, 4.2, 3.2, 2.6),
        "wing": [(88, 4.0), (48, 20.0), (34, 22.0), (58, 6.0)],
        "stab": [(32, 3.0), (12, 11.0), (6, 12.0), (18, 4.0)],
        "lerx": None,
        "intake": [(80, 3.8), (64, 4.4), (58, 6.0), (78, 5.6)],
        "canopy": (108, 76, 5.0),
        "fin": "twin", "fin_span": 6.0,
        "engine": "single", "nozzle": "round",
        "mark": "usa", "mark_pos": (60, 12),
        "hp": [(66, 9), (54, 15)], "radome": 110, "dsi": True,
    },
    "f16": {
        "body": (0.7, 1.3, 2.2, 3.2, 4.2, 4.8, 4.6, 4.0, 3.4, 2.8, 2.2),
        "wing": [(84, 4.0), (50, 18.0), (40, 20.0), (58, 5.0)],
        "stab": [(32, 3.0), (10, 11.0), (4, 12.0), (18, 4.0)],
        "lerx": None,
        "intake": [(74, 3.2), (62, 4.0), (58, 5.2), (72, 4.6)],
        "canopy": (99, 68, 5.2),
        "fin": "single", "fin_span": 5.0,
        "engine": "single", "nozzle": "round",
        "mark": "usa", "mark_pos": (60, 10),
        "hp": [(66, 7), (54, 13)], "radome": 106,
    },
    "mig31": {
        "body": (0.8, 1.5, 2.4, 3.6, 4.8, 5.8, 6.1, 5.8, 5.0, 3.8, 3.0),
        "wing": [(90, 4.0), (36, 26.0), (22, 28.0), (58, 6.0)],
        "stab": [(36, 3.5), (10, 16.0), (3, 17.0), (18, 4.5)],
        "lerx": None,
        "intake": [(82, 3.8), (62, 5.0), (54, 7.2), (78, 6.6)],
        "canopy": (112, 78, 4.6),
        "fin": "twin", "fin_span": 6.2,
        "engine": "twin", "nozzle": "round",
        "mark": "russia", "mark_pos": (58, 13),
        "hp": [(64, 10), (52, 18)], "irst": True, "radome": 114,
    },
    "f14": {
        "body": (0.7, 1.4, 2.2, 3.2, 4.4, 5.4, 5.6, 5.2, 4.4, 3.4, 2.8),
        "wing": [(90, 4.5), (48, 24.0), (32, 26.0), (48, 6.5)],
        "stab": [(34, 3.5), (10, 15.0), (4, 16.0), (18, 4.5)],
        "lerx": [(98, 3.0), (88, 3.4), (80, 6.0), (94, 5.8)],
        "intake": [(82, 4.0), (66, 4.8), (60, 6.6), (80, 6.0)],
        "canopy": (112, 78, 4.6),
        "fin": "twin", "fin_span": 6.0,
        "engine": "twin", "nozzle": "round",
        "mark": "usa", "mark_pos": (58, 13),
        "hp": [(64, 11), (52, 18)], "radome": 114, "swing": True,
    },
    "rafale": {
        "body": (0.7, 1.4, 2.4, 3.4, 4.6, 5.4, 5.4, 4.8, 4.0, 3.0, 2.4),
        "wing": [(94, 4.0), (26, 22.0), (12, 24.0), (38, 6.0)],
        "stab": None,
        "canard": [(84, 3.0), (66, 7.0), (58, 8.5), (74, 4.5)],
        "intake": [(78, 3.6), (64, 4.2), (58, 5.8), (76, 5.4)],
        "canopy": (106, 76, 4.4),
        "fin": "single", "fin_span": 5.0,
        "engine": "twin", "nozzle": "round",
        "mark": "france", "mark_pos": (56, 11),
        "hp": [(66, 10), (50, 13)], "radome": 110,
    },
    "typhoon": {
        "body": (0.8, 1.5, 2.5, 3.6, 4.8, 5.6, 5.6, 5.0, 4.2, 3.2, 2.6),
        "wing": [(94, 4.0), (18, 24.0), (4, 26.0), (34, 6.0)],
        "stab": None,
        "canard": [(88, 3.0), (68, 9.0), (58, 10.5), (78, 4.5)],
        "intake": [(78, 3.6), (64, 4.2), (58, 5.8), (76, 5.4)],
        "canopy": (109, 76, 4.6),
        "fin": "single", "fin_span": 5.2,
        "engine": "twin", "nozzle": "round",
        "mark": "uk", "mark_pos": (56, 12),
        "hp": [(66, 10), (50, 13)], "radome": 111,
    },
    "j20": {
        "body": (0.8, 1.6, 2.6, 3.8, 5.0, 5.8, 5.8, 5.2, 4.4, 3.4, 2.8),
        "wing": [(92, 4.0), (30, 24.0), (14, 26.0), (44, 6.0)],
        "stab": [(34, 3.0), (10, 14.0), (4, 15.0), (18, 4.0)],
        "lerx": [(98, 3.0), (86, 3.4), (78, 5.8), (96, 5.4)],
        "canard": [(90, 3.0), (72, 10.0), (60, 12.0), (80, 4.6)],
        "intake": [(80, 3.8), (64, 4.4), (58, 6.2), (78, 5.8)],
        "canopy": (111, 74, 4.6),
        "fin": "twin", "fin_span": 7.0,
        "engine": "twin", "nozzle": "round",
        "mark": "china", "mark_pos": (58, 12),
        "hp": [(66, 10), (50, 16)], "radome": 113, "dsi": True,
    },
    "gripen": {
        "body": (0.7, 1.3, 2.2, 3.2, 4.4, 5.2, 5.2, 4.6, 3.8, 2.9, 2.3),
        "wing": [(84, 4.0), (38, 18.0), (28, 20.0), (52, 5.0)],
        "stab": None,
        "canard": [(78, 3.0), (62, 7.0), (54, 8.0), (70, 4.5)],
        "intake": [(74, 3.2), (62, 4.0), (58, 5.4), (72, 4.8)],
        "canopy": (102, 74, 4.4),
        "fin": "single", "fin_span": 4.6,
        "engine": "single", "nozzle": "round",
        "mark": "sweden", "mark_pos": (60, 9),
        "hp": [(66, 7), (54, 11)], "radome": 108,
    },
    "su34": {
        "body": (1.6, 3.2, 4.4, 5.4, 6.0, 6.0, 5.6, 5.2, 4.4, 3.4, 2.6),
        "wing": [(86, 4.0), (36, 24.0), (20, 26.0), (52, 6.0)],
        "stab": [(34, 3.5), (10, 15.0), (4, 16.0), (18, 4.5)],
        "lerx": [(98, 3.0), (84, 3.4), (76, 6.0), (94, 5.8)],
        "canard": [(86, 3.0), (70, 7.5), (60, 9.0), (78, 4.5)],
        "intake": [(80, 4.0), (62, 4.6), (56, 6.6), (78, 6.0)],
        "canopy": (112, 72, 6.2),
        "fin": "twin", "fin_span": 6.2,
        "engine": "twin", "nozzle": "round",
        "mark": "russia", "mark_pos": (58, 12),
        "hp": [(64, 10), (50, 16)], "irst": True, "radome": 110,
        "side_by_side": True,
    },
    "yf23": {
        "body": (0.8, 1.5, 2.5, 3.6, 4.8, 5.6, 5.8, 5.4, 4.6, 3.4, 2.8),
        "wing": [(96, 4.0), (56, 24.0), (24, 26.0), (44, 6.0)],
        "stab": None,
        "lerx": None,
        "intake": [(82, 3.8), (66, 4.4), (60, 6.2), (80, 5.8)],
        "canopy": (110, 76, 4.4),
        "fin": "twin", "fin_span": 8.0,
        "engine": "twin", "nozzle": "flat",
        "mark": "usa", "mark_pos": (66, 15),
        "hp": [(68, 10), (52, 19)], "radome": 112, "dsi": True,
    },
    "f117": {
        "body": (1.2, 2.2, 3.2, 4.2, 5.2, 5.8, 5.8, 5.2, 4.4, 3.4, 2.8),
        "wing": [(98, 4.0), (48, 22.0), (14, 25.0), (40, 7.0)],
        "stab": None,
        "lerx": None,
        "intake": [(78, 3.8), (64, 4.4), (58, 6.0), (76, 5.6)],
        "canopy": (108, 82, 3.8),
        "fin": "twin", "fin_span": 7.0,
        "engine": "twin", "nozzle": "flat",
        "mark": "none", "mark_pos": None,
        "hp": [], "radome": 110, "faceted": True,
    },
}


def build_plane_surface(spec, size=None):
    """Реалистичный самолёт в виде сверху: нос вправо.

    У каждой модели своя форма крыла, оперения, кабины, воздухозаборников
    и сопел: МиГ-29 и Су-27 узнаются по двум килям, F-16 — по пузырю
    кабины и одному килю, F-14 — по стреловидным крыльям, Rafale,
    Typhoon и Gripen — по дельта-крылу с ПГО, F-22 и F-35 — по ромбам
    и скошенным килям, J-20 — по длинному фюзеляжу и канардам.
    Рисунок идёт в 4x и сглаживается, поэтому силуэт остаётся чистым.
    """
    if size is None:
        size = (_PLANE_ART_W, _PLANE_ART_H)
    S = _PLANE_SS
    surf = pygame.Surface((_PLANE_ART_W * S, _PLANE_ART_H * S), pygame.SRCALPHA)

    body = tuple(spec["body"])
    wing = tuple(spec["wing"])
    dark = tuple(spec["dark"])
    accent = tuple(spec["accent"])
    glass = tuple(spec["glass"])
    style = spec.get("style", "mig29")
    layout = _PLANE_LAYOUTS.get(style, _PLANE_LAYOUTS["mig29"])
    cy = 33.0

    light_body = lighten(body, 0.20)
    shade_body = darken(body, 0.16)
    light_wing = lighten(wing, 0.22)
    mid_wing = lighten(wing, 0.06)
    panel = darken(wing, 0.18)
    deep = darken(dark, 0.24)
    fin_color = darken(body, 0.12)

    def pts(points):
        return [(round(x * S), round(y * S)) for x, y in points]

    def poly(points, color):
        pygame.draw.polygon(surf, color, pts(points))

    def edge(points, color=dark, width=1.0):
        pygame.draw.lines(surf, color, True, pts(points),
                          max(1, int(round(width * S))))

    def line(points, color, width=1.0):
        pygame.draw.lines(surf, color, False, pts(points),
                          max(1, int(round(width * S))))

    def circle(color, center, radius, width=0):
        pygame.draw.circle(surf, color,
                           (int(center[0] * S), int(center[1] * S)),
                           max(1, int(radius * S)),
                           max(0, int(round(width * S))))

    def ellipse(color, center, rx, ry, width=0):
        rect = pygame.Rect(0, 0, max(1, int(rx * 2 * S)),
                           max(1, int(ry * 2 * S)))
        rect.center = (int(center[0] * S), int(center[1] * S))
        pygame.draw.ellipse(surf, color, rect,
                            max(0, int(round(width * S))))

    def star(center, radius, color):
        out = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = radius if i % 2 == 0 else radius * 0.42
            out.append(((center[0] + math.cos(a) * r) * S,
                        (center[1] + math.sin(a) * r) * S))
        pygame.draw.polygon(surf, color, out)

    def sym(points, sign):
        return [(x, cy + sign * dy) for x, dy in points]

    def shrink(points, k=0.78):
        cx0 = sum(p[0] for p in points) / len(points)
        cy0 = sum(p[1] for p in points) / len(points)
        return [(cx0 + (x - cx0) * k, cy0 + (y - cy0) * k)
                for x, y in points]

    def planform(points, sign, fill):
        p = sym(points, sign)
        poly(p, fill)
        # тёмная панель у задней кромки — крыло читается объёмнее
        root_mid = ((points[0][0] + points[3][0]) / 2.0,
                    (points[0][1] + points[3][1]) / 2.0)
        tip_mid = ((points[1][0] + points[2][0]) / 2.0,
                   (points[1][1] + points[2][1]) / 2.0)
        poly([(tip_mid[0], cy + sign * tip_mid[1]),
              (points[2][0], cy + sign * points[2][1]),
              (points[3][0], cy + sign * points[3][1]),
              (root_mid[0], cy + sign * root_mid[1])],
             darken(fill, 0.12))
        edge(p, dark, 1.1)
        line([p[0], p[1]], lighten(fill, 0.55), 0.9)
        line([(root_mid[0], cy + sign * root_mid[1]),
              (tip_mid[0], cy + sign * tip_mid[1])], panel, 0.6)
        line([(tip_mid[0], cy + sign * tip_mid[1]),
              (points[2][0], cy + sign * points[2][1])], panel, 0.5)

    def roundel(kind, sign, pos, radius):
        if not pos or kind == "none":
            return
        x, y = pos[0], cy + sign * pos[1]
        r = radius
        if kind == "usa":
            circle((44, 76, 132), (x, y), r)
            star((x, y), r * 0.72, (238, 246, 255))
            circle((44, 76, 132), (x, y), r, 0.6)
        elif kind == "russia":
            circle((238, 244, 250), (x, y), r)
            circle((52, 86, 160), (x, y), r * 0.9)
            star((x, y), r * 0.78, (206, 46, 48))
        elif kind == "france":
            circle((36, 64, 160), (x, y), r)
            circle((240, 242, 248), (x, y), r * 0.64)
            circle((214, 54, 62), (x, y), r * 0.34)
        elif kind == "china":
            circle((196, 38, 42), (x, y), r)
            star((x, y), r * 0.68, (255, 214, 92))
        elif kind == "sweden":
            circle((42, 88, 170), (x, y), r)
            line([(x - r * 0.8, y), (x + r * 0.8, y)],
                 (250, 210, 70), 1.0)
            line([(x, y - r * 0.8), (x, y + r * 0.8)],
                 (250, 210, 70), 1.0)
        elif kind == "uk":
            circle((34, 70, 150), (x, y), r)
            circle((240, 244, 250), (x, y), r * 0.72)
            circle((206, 48, 58), (x, y), r * 0.38)
            line([(x - r * 0.9, y), (x + r * 0.9, y)], (34, 70, 150), 0.6)
            line([(x, y - r * 0.9), (x, y + r * 0.9)], (34, 70, 150), 0.6)

    # ---- горизонтальное оперение (под крылом) ----
    if layout.get("stab"):
        for sign in (-1, 1):
            p = sym(layout["stab"], sign)
            poly(p, mid_wing)
            edge(p, dark, 1.0)
            line([p[0], p[1]], lighten(wing, 0.45), 0.7)

    # ---- крылья ----
    for sign in (-1, 1):
        planform(layout["wing"], sign, light_wing)
        if layout.get("lerx"):
            p = sym(layout["lerx"], sign)
            poly(p, mid_wing)
            edge(p, dark, 0.9)
            line([p[0], p[1]], lighten(wing, 0.5), 0.7)
        if layout.get("canard"):
            p = sym(layout["canard"], sign)
            poly(p, mid_wing)
            edge(p, dark, 1.0)
            line([p[0], p[1]], lighten(wing, 0.62), 0.9)
            line([p[2], p[3]], accent, 0.9)

    # ---- фюзеляж ----
    widths = layout["body"]
    stations = _PLANE_STATIONS
    upper = [(x, cy - w) for x, w in zip(stations, widths)]
    lower = [(x, cy + w) for x, w in zip(stations, widths)]
    hull = upper + list(reversed(lower))
    poly(hull, body)
    poly(upper + [(x, cy) for x in reversed(stations)], light_body)
    poly([(x, cy) for x in stations] + list(reversed(lower)), shade_body)
    edge(hull, dark, 1.5)
    line([(120, cy - 1.0), (78, cy - 0.9)], lighten(body, 0.42), 0.8)
    line([(114, cy + 1.6), (26, cy + 1.4)], darken(body, 0.26), 0.8)

    # ---- воздухозаборники ----
    if layout.get("intake"):
        for sign in (-1, 1):
            p = sym(layout["intake"], sign)
            poly(p, deep)
            edge(p, dark, 0.9)
            line([p[0], p[1]], lighten(dark, 0.38), 0.8)
            if layout.get("dsi"):
                ellipse(darken(body, 0.22),
                        (p[0][0] + 3, cy + sign * (p[0][1] + 0.8)), 2.4, 1.5)
                ellipse(lighten(body, 0.2),
                        (p[0][0] + 2, cy + sign * (p[0][1] + 0.3)), 2.2, 1.0,
                        width=0.5)

    # ---- фонарь кабины ----
    cf, cb, ch = layout["canopy"]
    c_pts = [
        (cf, cy - 0.3), (cf - 4, cy - ch * 0.55),
        (cf - 11, cy - ch * 0.86), (cf - 19, cy - ch),
        (cb + 8, cy - ch), (cb, cy - ch * 0.5),
        (cb, cy + ch * 0.5), (cb + 8, cy + ch),
        (cf - 19, cy + ch), (cf - 11, cy + ch * 0.86),
        (cf - 4, cy + ch * 0.55),
    ]
    poly(c_pts, (18, 24, 34))
    glass_pts = shrink(c_pts, 0.72)
    poly(glass_pts, glass)
    edge(glass_pts, darken(glass, 0.38), 0.7)
    line([glass_pts[1], glass_pts[2], glass_pts[3]],
         lighten(glass, 0.55), 0.8)
    line([(cf - 8, cy - ch * 0.82), (cf - 8, cy + ch * 0.82)],
         darken(glass, 0.35), 0.6)
    circle(lighten(glass, 0.7), (cf - 6, cy - ch * 0.45), 0.9)
    if layout.get("side_by_side"):
        line([(cb + 2, cy), (cf - 4, cy)], (18, 26, 36), 0.9)
        for yy in (cy - 2.2, cy + 2.2):
            circle((24, 30, 40), (cf - 12, yy), 1.5)
            circle(lighten(glass, 0.35), (cf - 11.4, yy), 0.7)
    else:
        circle((24, 30, 40), (cf - 13, cy), 1.6)
        circle(lighten(glass, 0.35), (cf - 12.4, cy - 0.4), 0.7)

    # ---- кили ----
    if layout.get("fin") == "twin":
        span = layout.get("fin_span", 6.0)
        for sign in (-1, 1):
            p = [(36, cy + sign * 1.0), (31, cy + sign * 3.6),
                 (14, cy + sign * span), (10, cy + sign * (span - 1.6)),
                 (23, cy + sign * 3.4), (34, cy + sign * 0.8)]
            poly(p, fin_color)
            edge(p, dark, 1.0)
            line([p[1], p[2]], lighten(fin_color, 0.45), 0.9)
            line([p[2], p[3]], accent, 0.9)
    else:
        # один киль рисуем чуть выше оси — так он читается с высоты
        span = layout.get("fin_span", 5.0)
        p = [(36, cy - 0.8), (31, cy - span - 0.6),
             (13, cy - span + 0.2), (9, cy - 1.2),
             (22, cy + 2.6), (34, cy + 1.2)]
        poly(p, fin_color)
        edge(p, dark, 1.0)
        line([(31, cy - span + 0.2), (13, cy - span + 1.0)],
             accent, 0.9)
        line([p[1], p[2]], lighten(fin_color, 0.45), 0.9)

    # ---- сопла ----
    if layout.get("engine") == "twin":
        for sign in (-1, 1):
            ny = cy + sign * 3.4
            if layout.get("nozzle") == "flat":
                rect = pygame.Rect(int(3 * S), int((ny - 2.4) * S),
                                   int(13 * S), int(4.8 * S))
                pygame.draw.rect(surf, deep, rect, border_radius=int(1.4 * S))
                pygame.draw.rect(surf, darken(dark, 0.35), rect, max(1, S // 2),
                                 border_radius=int(1.4 * S))
                line([(4, ny), (14, ny)], (64, 70, 82), 0.8)
                line([(14, ny - 1.8), (14, ny + 1.8)], accent, 0.9)
            else:
                p = [(3, ny - 2.6), (14, ny - 2.2), (17, ny),
                     (14, ny + 2.2), (3, ny + 2.6)]
                poly(p, deep)
                edge(p, darken(dark, 0.4), 0.9)
                line([(4, ny - 1.5), (14, ny - 1.5)], (78, 84, 96), 0.6)
                line([(4, ny + 1.5), (14, ny + 1.5)], (50, 54, 64), 0.6)
                circle(accent, (15.4, ny), 1.2)
    else:
        ny = cy
        p = [(3, ny - 3.8), (14, ny - 3.3), (18, ny),
             (14, ny + 3.3), (3, ny + 3.8)]
        poly(p, deep)
        edge(p, darken(dark, 0.4), 1.0)
        line([(4, ny - 2.4), (15, ny - 2.1)], (80, 86, 98), 0.7)
        line([(4, ny + 2.4), (15, ny + 2.1)], (48, 52, 62), 0.7)
        circle(accent, (16, ny), 1.5)

    # ---- опознавательные знаки на крыльях ----
    mark = layout.get("mark", "russia")
    mark_pos = layout.get("mark_pos")
    if mark_pos:
        radius = 4.4 if layout["wing"][1][1] > 22 else 3.6
        for sign in (-1, 1):
            roundel(mark, sign, mark_pos, radius)

    # ---- аэронавигационные огни на законцовках ----
    if not layout.get("faceted"):
        tip = layout["wing"][1]
        circle((255, 92, 80), (tip[0] - 1, cy - tip[1]), 1.15)
        circle((110, 255, 160), (tip[0] - 1, cy + tip[1]), 1.15)
        line([(tip[0] - 4, cy - tip[1] - 1.2), (tip[0] - 1, cy - tip[1])],
             (255, 160, 140), 0.5)
        line([(tip[0] - 4, cy + tip[1] + 1.2), (tip[0] - 1, cy + tip[1])],
             (150, 255, 190), 0.5)

    # ---- панели, антенны, датчики ----
    for x in (98, 86, 72, 56, 38, 24):
        line([(x, cy - 1.8), (x, cy + 1.8)], panel, 0.55)
    if layout.get("swing"):
        for sign in (-1, 1):
            circle(dark, (76, cy + sign * 9.5), 2.0, 0.7)
            line([(82, cy + sign * 7), (74, cy + sign * 11)], panel, 0.6)
    radome = layout.get("radome", 112)
    line([(radome, cy - 2.6), (radome, cy + 2.6)], darken(body, 0.3), 0.7)
    line([(126, cy), (127.4, cy)], (208, 214, 224), 0.7)
    if layout.get("irst"):
        circle((20, 26, 34), (cf + 3, cy), 2.1)
        circle(glass, (cf + 3, cy), 1.5)
        circle(lighten(glass, 0.6), (cf + 2.4, cy - 0.5), 0.5)
    if layout.get("refuel"):
        line([(112, cy - 2.0), (120, cy - 4.2)], darken(body, 0.3), 0.8)
    if layout.get("faceted"):
        line([(120, cy - 2.2), (108, cy - 4.0), (94, cy - 5.2)], panel, 0.6)
        line([(120, cy + 2.2), (108, cy + 4.0), (94, cy + 5.2)], panel, 0.6)

    # ---- ракеты на пилонах (только у вражеских машин) ----
    if spec.get("show_missiles") and not spec.get("hide_missiles"):
        for hx, hdy in layout.get("hp", ())[:1]:
            for sign in (-1, 1):
                my = cy + sign * hdy
                line([(hx - 1, cy + sign * max(3.0, hdy - 4.0)), (hx - 1, my)],
                     deep, 1.0)
                missile = [(hx - 8, my - 1.1), (hx + 5, my - 1.1),
                           (hx + 10, my), (hx + 5, my + 1.1),
                           (hx - 8, my + 1.1)]
                poly(missile, (188, 194, 204))
                edge(missile, (84, 90, 102), 0.5)
                poly([(hx + 5, my - 1.1), (hx + 10, my),
                      (hx + 5, my + 1.1)], accent)
                poly([(hx - 8, my - 1.1), (hx - 11, my - 2.2),
                      (hx - 10, my - 0.3)], (166, 172, 184))
                poly([(hx - 8, my + 1.1), (hx - 11, my + 2.2),
                      (hx - 10, my + 0.3)], (166, 172, 184))
                line([(hx - 4, my - 0.5), (hx + 3, my - 0.5)],
                     (244, 248, 252), 0.4)

    return pygame.transform.smoothscale(surf, size)


def build_enemy_plane_surface(colors=None, jet_style="su35"):
    """Вражеский истребитель: реалистичный силуэт и подвесное оружие."""
    enemy_spec = {
        "name": "ВРАГ",
        "speed": 4,
        "delay": 200,
        "style": jet_style,
        "body": (128, 144, 162),
        "wing": (92, 108, 128),
        "dark": (38, 46, 60),
        "accent": (228, 92, 80),
        "glass": (170, 230, 255),
    }
    if colors:
        enemy_spec.update(colors)
    stealth = (jet_style == "f117")
    if stealth:
        enemy_spec["hide_missiles"] = True
    enemy_spec["show_missiles"] = not stealth
    base = build_plane_surface(enemy_spec, (140, 72))

    # ---- лёгкая боевая тонировка поверх силуэта ----
    detail = pygame.Surface(base.get_size(), pygame.SRCALPHA)
    w, h = base.get_size()
    cy = h // 2
    accent = tuple(enemy_spec["accent"])

    # быстрые штрихи на фюзеляже и крыльях
    for x in (int(w * 0.28), int(w * 0.40), int(w * 0.52)):
        pygame.draw.line(detail, (10, 14, 20, 45),
                         (x, cy - 8), (x, cy + 8), 1)
    pygame.draw.line(detail, (255, 255, 255, 36),
                     (int(w * 0.16), cy - 2), (int(w * 0.70), cy - 3), 1)

    # красный носовой ободок — метка вражеской эскадрильи
    if not stealth:
        pygame.draw.arc(detail, (*accent, 170),
                        pygame.Rect(int(w * 0.79), cy - 8,
                                    int(w * 0.11), 16),
                        -1.1, 1.1, 2)
        pygame.draw.circle(detail, (*accent, 220),
                           (int(w * 0.86), cy), 2)

    base.blit(detail, (0, 0))
    return pygame.transform.flip(base, True, False)


def build_space_bomber_surface():
    """Космический бомбардировщик: тёмная броня и энергетические контуры."""
    S = 2
    w, h = 240, 120
    surf = pygame.Surface((w * S, h * S), pygame.SRCALPHA)

    def pts(points):
        return [(int(x * S), int(y * S)) for x, y in points]

    def poly(points, color):
        pygame.draw.polygon(surf, color, pts(points))

    def line(points, color, width=1):
        pygame.draw.lines(surf, color, False, pts(points), max(1, int(width * S)))

    def circle(color, center, radius, width=0):
        pygame.draw.circle(surf, color, (int(center[0] * S), int(center[1] * S)),
                           int(radius * S), int(width * S))

    hull_dark = (22, 28, 44)
    hull = (38, 48, 68)
    hull_light = (64, 80, 108)
    energy = (86, 220, 255)
    energy_dim = (44, 138, 184)
    glow_pink = (190, 120, 255)
    hazard = (232, 164, 70)

    draw_soft(surf, (50, 150, 235), (w // 2 * S, h // 2 * S), 92 * S, 42)

    # несущие плоскости
    poly([(96, 44), (36, 6), (14, 12), (52, 52), (104, 52)], hull)
    poly([(96, 76), (36, 114), (14, 108), (52, 68), (104, 68)], hull)
    line([(36, 6), (14, 12), (52, 52)], hull_light, 1.5)
    line([(36, 114), (14, 108), (52, 68)], hull_light, 1.5)
    line([(96, 44), (52, 52)], energy_dim, 1)
    line([(96, 76), (52, 68)], energy_dim, 1)

    # законцовки с огнями
    circle((255, 84, 76), (8, 8), 3)
    circle((120, 255, 170), (8, 112), 3)

    # корпус
    poly([(28, 60), (66, 42), (146, 38), (204, 44), (226, 54),
          (238, 60), (226, 68), (204, 78), (146, 84), (66, 80), (28, 62)], hull_dark)
    line([(30, 58), (70, 41), (148, 37), (206, 43), (230, 53),
          (240, 60)], hull_light, 1.2)
    line([(30, 64), (70, 81), (148, 85), (206, 79), (230, 69),
          (240, 61)], (14, 18, 28), 1.2)
    poly([(74, 52), (150, 47), (198, 51), (170, 58), (96, 58)], hull)
    poly([(74, 70), (150, 75), (198, 71), (170, 64), (96, 64)], hull)

    # кабина
    poly([(196, 50), (210, 46), (224, 54), (228, 60), (210, 59), (198, 58)], (8, 16, 28))
    poly([(199, 52), (210, 49), (220, 56), (222, 59), (207, 57)], (120, 226, 255))
    line([(202, 53), (216, 55)], (235, 255, 255), 1)

    # энергетическое ядро
    circle(energy_dim, (124, 60), 14)
    circle((16, 24, 38), (124, 60), 12)
    circle(energy, (124, 60), 7)
    circle((235, 255, 255), (124, 60), 3)
    for sx, sy in ((108, 60), (140, 60)):
        line([(sx, sy), (124, 60)], energy_dim, 1)

    # двигатели
    for ny in (44, 66):
        poly([(20, ny), (46, ny - 4), (46, ny + 14), (20, ny + 10)], hull_dark)
        poly([(6, ny + 2), (20, ny), (20, ny + 10), (6, ny + 8)], (18, 24, 36))
        line([(8, ny + 3), (8, ny + 7)], energy, 2)
        circle(energy, (10, ny + 5), 3)

    # орудийные порты и турели
    for tx, ty in ((158, 42), (158, 78), (104, 46), (104, 74)):
        circle((72, 88, 116), (tx, ty), 5)
        circle((12, 16, 26), (tx, ty), 3)
        circle(energy, (tx, ty), 1.5)
    poly([(210, 58), (230, 56), (230, 64), (210, 62)], (20, 26, 40))
    line([(224, 58), (238, 57)], energy, 1.5)
    line([(224, 62), (238, 63)], energy, 1.5)

    # ракетные пилоны
    for px, py in ((56, 88), (84, 92), (56, 32), (84, 28)):
        pygame.draw.rect(surf, (16, 22, 34),
                         (px * S, py * S, 30 * S, 7 * S), border_radius=3 * S)
        pygame.draw.rect(surf, hazard, (px * S + 20 * S, py * S + 1 * S,
                                        5 * S, 5 * S), border_radius=2 * S)
        line([(px + 4, py + 3), (px + 24, py + 3)], (90, 110, 140), 1)

    # панели и предупреждающие полосы
    for x in (70, 92, 176):
        line([(x, 46), (x + 3, 76)], (12, 16, 26), 1)
    for i in range(3):
        line([(146 + i * 8, 86), (152 + i * 8, 86)], hazard, 1)
    circle((228, 64, 72), (168, 58), 4)
    circle((255, 214, 180), (168, 58), 1.5)

    # фиолетовое свечение вдоль корпуса
    line([(60, 60), (100, 59)], glow_pink, 1)
    line([(100, 61), (140, 61)], glow_pink, 1)

    return pygame.transform.flip(
        pygame.transform.smoothscale(surf, (216, 108)), True, False
    )


def build_missile_surface():
    surf = pygame.Surface((74, 28), pygame.SRCALPHA)
    # сопло
    pygame.draw.rect(surf, (55, 55, 62), (60, 8, 12, 12), border_radius=3)
    # корпус
    body = [(8, 14), (20, 4), (52, 5), (62, 9), (62, 19), (52, 23), (20, 24)]
    pygame.draw.polygon(surf, (182, 188, 196), body)
    pygame.draw.lines(surf, (74, 80, 92), True, body, 2)
    # нос
    pygame.draw.polygon(surf, (215, 72, 62), [(20, 4), (1, 14), (20, 24)])
    # стабилизаторы
    pygame.draw.polygon(surf, (120, 40, 40), [(46, 5), (64, 0), (58, 9)])
    pygame.draw.polygon(surf, (120, 40, 40), [(46, 23), (64, 28), (58, 19)])
    # полоса
    pygame.draw.rect(surf, (176, 48, 44), (30, 5, 8, 18))
    pygame.draw.line(surf, (240, 242, 248), (22, 8), (48, 8), 2)
    pygame.draw.circle(surf, (255, 190, 110), (66, 14), 3)
    return surf


_rocket_cache = {}


def build_rocket_surface(color):
    key = tuple(color[:3])
    if key in _rocket_cache:
        return _rocket_cache[key]
    surf = pygame.Surface((54, 16), pygame.SRCALPHA)
    dark = darken(color, 0.62)
    body = (208, 212, 220)
    # сопло
    pygame.draw.rect(surf, (48, 50, 58), (2, 5, 9, 6), border_radius=2)
    # корпус
    pygame.draw.polygon(surf, body, [(10, 8), (16, 3), (42, 4), (48, 8),
                                     (42, 12), (16, 13)])
    pygame.draw.lines(surf, (78, 84, 96), True,
                      [(10, 8), (16, 3), (42, 4), (48, 8),
                       (42, 12), (16, 13)], 1)
    # нос
    pygame.draw.polygon(surf, color, [(42, 4), (53, 8), (42, 12)])
    # стабилизаторы
    pygame.draw.polygon(surf, dark, [(12, 4), (21, 0), (18, 6)])
    pygame.draw.polygon(surf, dark, [(12, 12), (21, 16), (18, 10)])
    # боевая часть и полоса
    pygame.draw.rect(surf, dark, (26, 4, 8, 8))
    pygame.draw.line(surf, (248, 250, 255), (19, 6), (38, 6), 1)
    pygame.draw.circle(surf, (255, 214, 140), (7, 8), 2)
    _rocket_cache[key] = surf
    return surf


def build_boss_surface(kind):
    if kind == 0:
        # ================= ТУ-160 «БЕЛЫЙ ЛЕБЕДЬ» =================
        surf = pygame.Surface((350, 190), pygame.SRCALPHA)
        cy = 95
        dark = (76, 84, 98)
        body = (232, 238, 246)
        wing = (198, 210, 224)
        panel = (216, 224, 234)
        accent = (214, 54, 54)
        glass = (86, 166, 220)

        def poly(points, color):
            pygame.draw.polygon(surf, color, points)

        def line(points, color, width=2):
            pygame.draw.lines(surf, color, False, points, width)

        # изменяемая стреловидность: широкие крылья как у остальных машин
        poly([(70, 86), (190, 16), (316, 22), (286, 88)], wing)
        poly([(70, 104), (190, 174), (316, 168), (286, 102)], wing)
        line([(70, 82), (190, 16), (316, 22)], dark, 3)
        line([(70, 108), (190, 174), (316, 168)], dark, 3)
        poly([(96, 84), (190, 32), (292, 38), (264, 86)], panel)
        poly([(96, 106), (190, 158), (292, 152), (264, 104)], panel)
        line([(100, 82), (188, 36)], (244, 248, 254), 2)
        line([(100, 108), (188, 154)], (244, 248, 254), 2)
        line([(268, 48), (310, 52)], dark, 1)
        line([(268, 142), (310, 138)], dark, 1)

        # четыре двигателя в двух гондолах
        for ex, ey in ((238, 48), (286, 52), (238, 142), (286, 138)):
            pygame.draw.ellipse(surf, dark, (ex - 32, ey - 11, 64, 22))
            pygame.draw.ellipse(surf, wing, (ex - 30, ey - 9, 60, 18))
            pygame.draw.ellipse(surf, (172, 184, 200), (ex - 26, ey - 6, 52, 12), 1)
            pygame.draw.circle(surf, (38, 42, 50), (ex + 30, ey), 8)
            pygame.draw.circle(surf, accent, (ex + 32, ey), 4)
            pygame.draw.circle(surf, (255, 236, 198), (ex + 33, ey), 2)

        # фюзеляж
        fuselage = [
            (2, cy), (18, 84), (48, 78), (122, 74), (226, 76), (300, 80),
            (340, 86), (346, 92), (340, 100), (300, 106), (226, 110),
            (122, 112), (48, 108), (18, 102),
        ]
        poly(fuselage, body)
        pygame.draw.lines(surf, dark, True, fuselage, 3)
        line([(28, 91), (330, 91)], (250, 252, 255), 1)
        line([(58, 78), (58, 108)], dark, 1)
        line([(244, 80), (244, 106)], dark, 1)
        line([(292, 82), (324, 86)], (188, 200, 214), 1)

        # кабина и штанга дозаправки
        poly([(20, 88), (42, 80), (64, 84), (60, 96), (28, 100)], dark)
        poly([(25, 89), (42, 83), (59, 86), (55, 94), (31, 97)], glass)
        line([(30, 90), (42, 85), (52, 88)], (238, 252, 255), 1)
        line([(2, cy), (24, cy - 10)], (164, 174, 190), 2)

        # хвостовое оперение
        poly([(254, 86), (332, 26), (346, 32), (310, 92)], wing)
        poly([(254, 104), (332, 164), (318, 174), (286, 108)], wing)
        pygame.draw.lines(surf, dark, True,
                          [(254, 86), (332, 26), (346, 32), (310, 92)], 2)
        pygame.draw.lines(surf, dark, True,
                          [(254, 104), (332, 164), (318, 174), (286, 108)], 2)
        line([(276, 78), (324, 38)], accent, 4)
        line([(276, 112), (322, 156)], accent, 3)
        _star_shape(surf, (142, cy), 10, accent)

        # ракеты на крыльях
        for my in (68, 120):
            pygame.draw.rect(surf, (220, 226, 236), (104, my, 82, 7),
                             border_radius=3)
            pygame.draw.polygon(surf, accent, [(104, my), (92, my + 3), (104, my + 6)])
            pygame.draw.polygon(surf, dark, [(186, my), (196, my + 3), (186, my + 6)])
            line([(112, my + 2), (174, my + 2)], (246, 250, 255), 1)

        return surf

    if kind == 1:
        # ================= B-2 SPIRIT =================
        surf = pygame.Surface((336, 164), pygame.SRCALPHA)
        cy = 82
        dark = (18, 22, 32)
        shell = (48, 56, 72)
        panel = (62, 72, 92)
        accent = (112, 236, 255)

        def poly(points, color):
            pygame.draw.polygon(surf, color, points)

        def line(points, color, width=2):
            pygame.draw.lines(surf, color, False, points, width)

        outer = [
            (3, 82), (66, 58), (158, 10), (260, 18), (330, 40),
            (318, 82), (330, 124), (260, 146), (158, 154), (66, 106),
        ]
        poly(outer, shell)
        pygame.draw.lines(surf, dark, True, outer, 4)
        poly([(44, 80), (164, 30), (250, 34), (300, 50), (274, 80),
              (300, 114), (250, 130), (164, 134)], panel)
        line([(66, 58), (158, 10), (260, 18)], (86, 100, 126), 2)
        line([(66, 106), (158, 154), (260, 146)], (86, 100, 126), 2)

        # кабина и датчики
        poly([(30, 73), (64, 66), (84, 74), (72, 84), (38, 84)], dark)
        poly([(32, 74), (62, 68), (76, 74), (65, 81), (39, 81)], (24, 40, 56))
        line([(40, 76), (60, 72), (68, 75)], accent, 1)
        pygame.draw.circle(surf, accent, (16, 82), 3)
        pygame.draw.circle(surf, (255, 90, 90), (318, 80), 3)

        # пилообразная задняя кромка
        for x in range(222, 318, 18):
            pygame.draw.polygon(surf, dark, [(x, 120 + (x // 18) % 2 * 8),
                                             (x + 10, 126), (x + 3, 134)])
        # люки вооружения
        for x in (150, 204):
            pygame.draw.rect(surf, dark, (x, 61, 36, 8), border_radius=3)
            pygame.draw.rect(surf, (30, 34, 46), (x + 3, 63, 30, 4), border_radius=2)
        # разъёмы панелей
        line([(92, 70), (154, 42)], (80, 92, 118), 1)
        line([(92, 94), (154, 122)], (80, 92, 118), 1)
        line([(210, 42), (282, 56)], (80, 92, 118), 1)
        line([(210, 122), (282, 108)], (80, 92, 118), 1)
        _star_shape(surf, (116, 82), 7, (170, 210, 232))
        return surf

    if kind == 2:
        # ================= AC-130 «АНГЕЛ СМЕРТИ» =================
        surf = pygame.Surface((344, 184), pygame.SRCALPHA)
        cy = 96
        dark = (46, 56, 44)
        body = (112, 126, 96)
        wing = (96, 112, 82)
        accent = (255, 196, 82)

        def poly(points, color):
            pygame.draw.polygon(surf, color, points)

        def line(points, color, width=2):
            pygame.draw.lines(surf, color, False, points, width)

        # высоко расположенное крыло
        poly([(142, 34), (320, 28), (316, 60), (152, 66)], wing)
        line([(142, 34), (320, 28)], dark, 3)
        for ex in (188, 232, 276, 312):
            pygame.draw.rect(surf, dark, (ex - 16, 22, 32, 18), border_radius=6)
            pygame.draw.ellipse(surf, (206, 212, 208, 120), (ex - 30, 4, 60, 20), 2)
            pygame.draw.ellipse(surf, (182, 190, 188, 90), (ex - 22, 10, 44, 14), 2)
            pygame.draw.circle(surf, dark, (ex, 32), 5)
            pygame.draw.circle(surf, accent, (ex, 34), 2)

        # фюзеляж
        fuselage = [
            (3, 94), (22, 82), (58, 74), (130, 70), (226, 71), (298, 76),
            (330, 83), (340, 90), (330, 97), (298, 104), (226, 109),
            (130, 110), (58, 106), (22, 101),
        ]
        poly(fuselage, body)
        pygame.draw.lines(surf, dark, True, fuselage, 3)
        poly([(8, 92), (30, 86), (54, 88), (48, 98), (20, 98)], dark)
        poly([(30, 87), (48, 86), (54, 91), (46, 94), (28, 94)], (120, 190, 220))
        line([(32, 90), (42, 89), (48, 92)], (235, 250, 255), 1)
        line([(4, 96), (14, 96)], dark, 2)

        # хвост
        poly([(266, 90), (326, 60), (340, 64), (312, 92)], wing)
        poly([(268, 96), (332, 108), (328, 118), (296, 106)], wing)
        pygame.draw.lines(surf, dark, True, [(266, 90), (326, 60), (340, 64), (312, 92)], 2)
        line([(282, 84), (320, 70)], accent, 1)

        # бортовые пушки
        pygame.draw.rect(surf, (34, 38, 32), (34, 110, 78, 9), border_radius=3)
        pygame.draw.rect(surf, (26, 28, 26), (18, 111, 22, 7), border_radius=3)
        pygame.draw.rect(surf, (34, 38, 32), (72, 122, 48, 6), border_radius=2)
        pygame.draw.rect(surf, (26, 28, 26), (58, 123, 20, 4), border_radius=2)
        pygame.draw.circle(surf, accent, (100, 114), 3)
        pygame.draw.circle(surf, accent, (123, 125), 2)

        # опознавательные знаки
        _star_shape(surf, (108, 90), 7, (226, 234, 238))
        pygame.draw.circle(surf, (56, 70, 52), (108, 90), 12, 2)
        line([(160, 78), (160, 102)], dark, 1)
        line([(222, 76), (222, 104)], dark, 1)
        return surf

    if kind == 4:
        # ================= B-1B LANCER «КОПЬЁ» =================
        surf = pygame.Surface((340, 164), pygame.SRCALPHA)
        cy = 82
        dark = (78, 76, 80)
        body = (222, 220, 210)
        wing = (186, 184, 174)
        accent = (236, 160, 64)
        glass = (96, 176, 220)

        def poly(points, color):
            pygame.draw.polygon(surf, color, points)

        def line(points, color, width=2):
            pygame.draw.lines(surf, color, False, points, width)

        # крылья обратной стреловидности
        poly([(88, 76), (236, 18), (304, 24), (252, 80)], wing)
        poly([(88, 88), (236, 146), (304, 140), (252, 84)], wing)
        line([(88, 72), (236, 18), (304, 24)], dark, 3)
        line([(88, 92), (236, 146), (304, 140)], dark, 3)
        poly([(108, 77), (232, 30), (282, 34), (238, 77)], (204, 202, 192))
        poly([(108, 87), (232, 134), (282, 130), (238, 87)], (204, 202, 192))
        line([(112, 79), (230, 34)], (232, 230, 222), 2)
        line([(112, 85), (230, 130)], (232, 230, 222), 2)

        # четыре двигателя
        for ex, ey in ((246, 44), (286, 48), (246, 120), (286, 116)):
            pygame.draw.ellipse(surf, dark, (ex - 34, ey - 11, 66, 22))
            pygame.draw.ellipse(surf, wing, (ex - 32, ey - 9, 62, 18))
            pygame.draw.circle(surf, (40, 38, 40), (ex + 26, ey), 8)
            pygame.draw.circle(surf, accent, (ex + 30, ey), 4)
            pygame.draw.circle(surf, (255, 236, 194), (ex + 31, ey), 2)

        # фюзеляж
        fuselage = [
            (3, cy), (20, 74), (54, 68), (150, 66), (252, 70), (314, 75),
            (334, 80), (336, 88), (312, 94), (252, 98), (150, 101), (54, 96),
            (20, 90),
        ]
        poly(fuselage, body)
        pygame.draw.lines(surf, dark, True, fuselage, 3)
        line([(30, 84), (310, 84)], (246, 244, 234), 1)
        line([(58, 70), (58, 94)], dark, 1)
        line([(242, 72), (242, 96)], dark, 1)

        # кабина
        poly([(22, 80), (42, 72), (62, 76), (58, 88), (30, 90)], dark)
        poly([(26, 81), (42, 75), (57, 78), (54, 85), (32, 87)], glass)
        line([(31, 82), (42, 77), (51, 80)], (238, 252, 255), 1)
        line([(3, 82), (20, 72)], (170, 168, 160), 2)

        # хвостовое оперение
        poly([(266, 74), (326, 42), (338, 46), (318, 79)], wing)
        poly([(266, 90), (326, 122), (338, 118), (318, 87)], wing)
        pygame.draw.lines(surf, dark, True,
                          [(266, 74), (326, 42), (338, 46), (318, 79)], 2)
        pygame.draw.lines(surf, dark, True,
                          [(266, 90), (326, 122), (338, 118), (318, 87)], 2)
        line([(282, 68), (320, 48)], accent, 3)
        _star_shape(surf, (126, 82), 8, accent)
        for my in (60, 104):
            pygame.draw.rect(surf, (218, 216, 206), (112, my, 78, 6),
                             border_radius=3)
            pygame.draw.polygon(surf, accent, [(112, my), (101, my + 3), (112, my + 6)])
        return surf

    if kind == 5:
        # ================= F-117 NIGHTHAWK «НОЧНОЙ ЯСТРЕБ» =================
        surf = pygame.Surface((306, 154), pygame.SRCALPHA)
        cy = 76
        dark = (14, 16, 22)
        body = (54, 58, 68)
        wing = (72, 78, 92)
        accent = (142, 255, 170)
        glass = (104, 210, 156)

        def poly(points, color):
            pygame.draw.polygon(surf, color, points)

        def line(points, color, width=2):
            pygame.draw.lines(surf, color, False, points, width)

        outer = [
            (3, cy), (112, 26), (264, 22), (300, 40), (268, cy),
            (300, 112), (264, 132), (112, 126),
        ]
        poly(outer, body)
        pygame.draw.lines(surf, dark, True, outer, 4)
        poly([(12, cy), (118, 40), (244, 36), (206, cy), (244, 116), (118, 112)], wing)
        line([(12, cy), (118, 40), (244, 36)], (92, 100, 116), 2)
        line([(12, cy), (118, 112), (244, 116)], (92, 100, 116), 2)
        line([(206, cy), (244, 36)], (40, 44, 54), 2)
        line([(206, cy), (244, 116)], (40, 44, 54), 2)

        # фасеточная кабина
        poly([(28, cy - 14), (66, cy - 20), (92, cy - 6), (64, cy + 4), (34, cy + 2)], dark)
        poly([(33, cy - 12), (64, cy - 17), (84, cy - 6), (61, cy), (37, cy - 1)], (34, 58, 52))
        line([(38, cy - 10), (62, cy - 14), (76, cy - 7)], accent, 1)
        line([(28, cy - 14), (92, cy - 6)], (18, 22, 30), 2)

        # хищные грани и выхлоп
        line([(110, 30), (150, cy), (110, 122)], (38, 42, 52), 1)
        line([(150, cy), (252, 38)], (38, 42, 52), 1)
        line([(150, cy), (252, 114)], (38, 42, 52), 1)
        for dy in (-43, 43):
            pygame.draw.rect(surf, (20, 24, 30), (250, cy + dy - 6, 34, 12),
                             border_radius=3)
            pygame.draw.rect(surf, accent, (254, cy + dy - 2, 24, 4),
                             border_radius=2)
            pygame.draw.circle(surf, (230, 255, 236), (286, cy + dy), 2)

        _star_shape(surf, (126, cy), 7, (160, 230, 176))
        line([(48, cy + 18), (74, cy + 26)], accent, 1)
        return surf

    if kind == 6:
        # ================= МИГ-31 «ЛОВЧИЙ» =================
        surf = pygame.Surface((336, 168), pygame.SRCALPHA)
        cy = 84
        dark = (58, 72, 90)
        body = (166, 182, 198)
        wing = (128, 146, 166)
        accent = (96, 200, 255)
        glass = (110, 210, 240)

        def poly(points, color):
            pygame.draw.polygon(surf, color, points)

        def line(points, color, width=2):
            pygame.draw.lines(surf, color, False, points, width)

        # крылья
        poly([(86, 78), (206, 20), (286, 26), (232, 80)], wing)
        poly([(86, 90), (206, 148), (286, 142), (232, 88)], wing)
        poly([(104, 79), (204, 31), (264, 36), (224, 77)], (154, 172, 190))
        poly([(104, 89), (204, 137), (264, 132), (224, 91)], (154, 172, 190))
        line([(86, 75), (206, 20), (286, 26)], dark, 3)
        line([(86, 93), (206, 148), (286, 142)], dark, 3)

        # ракеты под крыльями
        for my in (45, 123):
            pygame.draw.rect(surf, (206, 212, 220), (128, my, 92, 6),
                             border_radius=3)
            pygame.draw.polygon(surf, accent, [(128, my), (116, my + 3), (128, my + 6)])
            pygame.draw.polygon(surf, dark, [(220, my), (230, my + 3), (220, my + 6)])

        # фюзеляж
        fuselage = [
            (2, cy), (18, 76), (54, 68), (150, 66), (246, 70), (312, 76),
            (334, 82), (334, 88), (312, 94), (246, 100), (150, 104), (54, 100),
            (18, 92),
        ]
        poly(fuselage, body)
        pygame.draw.lines(surf, dark, True, fuselage, 3)
        line([(26, 86), (306, 86)], (216, 228, 240), 1)
        line([(56, 70), (56, 100)], dark, 1)
        line([(236, 72), (236, 99)], dark, 1)

        # кабина
        poly([(20, 82), (44, 72), (66, 76), (62, 90), (28, 92)], dark)
        poly([(24, 83), (44, 75), (61, 78), (57, 87), (30, 89)], glass)
        line([(29, 84), (44, 77), (54, 80)], (238, 252, 255), 1)

        # двойные кили
        poly([(252, 72), (318, 30), (330, 34), (296, 76)], wing)
        poly([(252, 96), (318, 138), (330, 134), (296, 92)], wing)
        pygame.draw.lines(surf, dark, True,
                          [(252, 72), (318, 30), (330, 34), (296, 76)], 2)
        pygame.draw.lines(surf, dark, True,
                          [(252, 96), (318, 138), (330, 134), (296, 92)], 2)
        line([(272, 66), (312, 39)], accent, 2)
        line([(272, 102), (312, 129)], accent, 2)

        # сопла
        for ey in (74, 94):
            pygame.draw.ellipse(surf, (34, 40, 50), (312, ey - 8, 24, 16))
            pygame.draw.ellipse(surf, (92, 98, 110), (315, ey - 5, 17, 10), 2)

        _star_shape(surf, (120, 84), 8, accent)
        line([(158, 76), (158, 94)], (90, 108, 128), 1)
        return surf

    if kind == 7:
        # ================= А-50 «ВСЕВИДЯЩЕЕ ОКО» =================
        surf = pygame.Surface((350, 190), pygame.SRCALPHA)
        cy = 102
        dark = (72, 82, 72)
        body = (176, 188, 178)
        wing = (144, 158, 146)
        accent = (255, 216, 110)
        glass = (120, 196, 220)

        def poly(points, color):
            pygame.draw.polygon(surf, color, points)

        def line(points, color, width=2):
            pygame.draw.lines(surf, color, False, points, width)

        # прямые крылья
        poly([(128, 82), (316, 46), (330, 66), (150, 100)], wing)
        poly([(128, 122), (316, 158), (330, 138), (150, 104)], wing)
        line([(128, 78), (316, 46), (330, 66)], dark, 3)
        line([(128, 126), (316, 158), (330, 138)], dark, 3)
        line([(146, 94), (310, 58)], (188, 206, 190), 2)
        line([(146, 110), (310, 146)], (188, 206, 190), 2)

        # четыре турбовинтовых двигателя
        for ex, ey in ((228, 72), (260, 67), (292, 62), (318, 58)):
            pygame.draw.ellipse(surf, dark, (ex - 18, ey - 6, 36, 12))
            pygame.draw.ellipse(surf, (110, 124, 108), (ex - 16, ey - 4, 32, 8))
            pygame.draw.rect(surf, (196, 204, 194), (ex - 24, ey - 2, 8, 4))
            pygame.draw.circle(surf, (44, 50, 44), (ex + 16, ey), 4)
            pygame.draw.circle(surf, (214, 220, 212), (ex + 16, ey), 10, 1)
            pygame.draw.arc(surf, (228, 234, 226),
                            (ex + 6, ey - 10, 20, 20), 0.3, 1.5, 2)
            pygame.draw.arc(surf, (166, 174, 166),
                            (ex + 6, ey - 10, 20, 20), 2.6, 3.8, 2)

        # фюзеляж
        fuselage = [
            (3, cy), (24, 88), (70, 80), (170, 78), (252, 81), (318, 86),
            (342, 96), (344, 106), (318, 114), (252, 121), (170, 124),
            (70, 120), (24, 108),
        ]
        poly(fuselage, body)
        pygame.draw.lines(surf, dark, True, fuselage, 3)
        line([(28, 100), (324, 100)], (226, 238, 228), 1)
        line([(76, 82), (76, 118)], dark, 1)
        line([(258, 84), (258, 118)], dark, 1)

        # кабина
        poly([(22, 98), (50, 90), (74, 94), (68, 108), (30, 110)], dark)
        poly([(27, 99), (50, 93), (68, 96), (63, 105), (33, 106)], glass)
        line([(32, 100), (50, 95), (60, 98)], (238, 252, 255), 1)

        # хвост
        poly([(268, 100), (326, 68), (340, 72), (312, 103)], wing)
        poly([(268, 104), (330, 132), (326, 142), (300, 112)], wing)
        pygame.draw.lines(surf, dark, True,
                          [(268, 100), (326, 68), (340, 72), (312, 103)], 2)

        # радиодом на стойках
        line([(138, 78), (140, 62)], dark, 2)
        line([(169, 78), (169, 62)], dark, 2)
        line([(198, 78), (196, 62)], dark, 2)
        pygame.draw.ellipse(surf, (54, 62, 54), (108, 34, 122, 30))
        pygame.draw.ellipse(surf, (198, 208, 196), (110, 36, 118, 26))
        pygame.draw.ellipse(surf, (84, 100, 84), (110, 36, 118, 26), 2)
        pygame.draw.ellipse(surf, (146, 162, 144), (122, 40, 94, 18), 1)
        line([(112, 49), (226, 49)], (108, 124, 108), 1)
        line([(169, 38), (169, 60)], (108, 124, 108), 1)
        pygame.draw.circle(surf, accent, (169, 49), 4)
        pygame.draw.circle(surf, (255, 248, 220), (169, 49), 2)

        _star_shape(surf, (106, 100), 7, accent)
        line([(266, 92), (310, 78)], accent, 2)
        return surf

    if kind == 8:
        # ================= ТУ-95МС «МЕДВЕДЬ» =================
        surf = pygame.Surface((364, 206), pygame.SRCALPHA)
        cy = 104
        dark = (54, 60, 44)
        body = (166, 174, 142)
        wing = (140, 148, 116)
        panel = (184, 190, 160)
        accent = (214, 64, 54)
        glass = (94, 180, 210)

        def poly(points, color):
            pygame.draw.polygon(surf, color, points)

        def line(points, color, width=2):
            pygame.draw.lines(surf, color, False, points, width)

        # прямые крылья большого размаха
        poly([(60, 92), (300, 26), (342, 34), (286, 102)], wing)
        poly([(60, 116), (300, 182), (342, 174), (286, 106)], wing)
        line([(60, 88), (300, 26), (342, 34)], dark, 3)
        line([(60, 120), (300, 182), (342, 174)], dark, 3)
        poly([(86, 92), (294, 38), (318, 42), (272, 96)], panel)
        poly([(86, 116), (294, 170), (318, 166), (272, 112)], panel)
        line([(92, 90), (288, 42)], (202, 208, 178), 2)
        line([(92, 118), (288, 166)], (202, 208, 178), 2)

        # четыре турбовинтовых двигателя
        for ex, ey in ((208, 62), (252, 58), (208, 150), (252, 154)):
            pygame.draw.ellipse(surf, dark, (ex - 34, ey - 8, 68, 16))
            pygame.draw.ellipse(surf, (108, 118, 90), (ex - 32, ey - 6, 64, 12))
            pygame.draw.rect(surf, (196, 202, 172), (ex - 28, ey - 2, 8, 4))
            pygame.draw.circle(surf, (48, 52, 40), (ex + 30, ey), 4)
            pygame.draw.circle(surf, (210, 216, 186), (ex + 30, ey), 14, 1)
            pygame.draw.arc(surf, (230, 236, 206),
                            (ex + 16, ey - 14, 28, 28), 0.4, 1.5, 2)
            pygame.draw.arc(surf, (166, 174, 146),
                            (ex + 16, ey - 14, 28, 28), 2.6, 3.7, 2)

        # фюзеляж
        fuselage = [
            (2, cy), (20, 92), (58, 84), (150, 80), (250, 82), (322, 86),
            (346, 94), (350, 102), (340, 112), (310, 118), (250, 122),
            (150, 126), (58, 122), (20, 110),
        ]
        poly(fuselage, body)
        pygame.draw.lines(surf, dark, True, fuselage, 3)
        line([(28, 100), (334, 100)], (216, 224, 190), 1)
        line([(70, 84), (70, 122)], dark, 1)
        line([(246, 86), (246, 120)], dark, 1)

        # кабина
        poly([(20, 96), (46, 88), (72, 92), (66, 106), (28, 108)], dark)
        poly([(25, 97), (46, 91), (66, 94), (61, 103), (31, 104)], glass)
        line([(30, 98), (46, 93), (57, 96)], (238, 252, 255), 1)

        # хвост
        poly([(258, 94), (332, 42), (346, 48), (312, 104)], wing)
        poly([(258, 106), (340, 160), (326, 174), (292, 116)], wing)
        pygame.draw.lines(surf, dark, True,
                          [(258, 94), (332, 42), (346, 48), (312, 104)], 2)
        line([(280, 88), (326, 52)], accent, 4)
        line([(282, 118), (328, 154)], accent, 3)
        # кормовая пушечная установка
        pygame.draw.circle(surf, dark, (340, cy), 9)
        pygame.draw.circle(surf, (94, 102, 80), (340, cy), 6)
        pygame.draw.circle(surf, accent, (346, cy), 3)

        _star_shape(surf, (136, 104), 10, accent)
        for my in (76, 132):
            pygame.draw.rect(surf, (214, 218, 190), (104, my, 84, 7),
                             border_radius=3)
            pygame.draw.polygon(surf, accent, [(104, my), (92, my + 3), (104, my + 6)])
        return surf

    if kind == 9:
        # ================= B-52H «СТРАТОФОРТРЕСС» =================
        surf = pygame.Surface((388, 220), pygame.SRCALPHA)
        cy = 110
        dark = (48, 52, 38)
        body = (154, 154, 124)
        wing = (130, 134, 102)
        panel = (172, 172, 138)
        accent = (226, 194, 82)
        glass = (92, 170, 200)

        def poly(points, color):
            pygame.draw.polygon(surf, color, points)

        def line(points, color, width=2):
            pygame.draw.lines(surf, color, False, points, width)

        # огромные прямые крылья
        poly([(66, 98), (330, 28), (370, 40), (300, 108)], wing)
        poly([(66, 122), (330, 192), (370, 180), (300, 112)], wing)
        line([(66, 94), (330, 28), (370, 40)], dark, 3)
        line([(66, 126), (330, 192), (370, 180)], dark, 3)
        poly([(92, 98), (324, 42), (344, 48), (286, 102)], panel)
        poly([(92, 122), (324, 178), (344, 172), (286, 118)], panel)
        line([(100, 96), (318, 46)], (188, 190, 154), 2)
        line([(100, 124), (318, 174)], (188, 190, 154), 2)

        # восемь двигателей — по четыре в ряд сверху и снизу
        for ey in (64, 156):
            for ex in (204, 238, 272, 306):
                pygame.draw.ellipse(surf, dark, (ex - 16, ey - 7, 40, 14))
                pygame.draw.ellipse(surf, (104, 108, 82), (ex - 14, ey - 5, 36, 10))
                pygame.draw.circle(surf, (34, 36, 28), (ex + 22, ey - 2), 4)
                pygame.draw.circle(surf, (34, 36, 28), (ex + 22, ey + 2), 4)
                pygame.draw.circle(surf, accent, (ex + 25, ey), 2)

        # фюзеляж
        fuselage = [
            (2, cy), (20, 96), (58, 88), (156, 84), (258, 86), (330, 90),
            (356, 98), (362, 106), (352, 118), (320, 124), (258, 128),
            (156, 132), (58, 128), (20, 116),
        ]
        poly(fuselage, body)
        pygame.draw.lines(surf, dark, True, fuselage, 3)
        line([(28, 106), (340, 106)], (210, 210, 176), 1)
        line([(72, 88), (72, 128)], dark, 1)
        line([(252, 90), (252, 126)], dark, 1)
        line([(310, 94), (340, 110)], (58, 62, 44), 1)

        # кабина
        poly([(20, 102), (48, 94), (76, 98), (70, 112), (28, 114)], dark)
        poly([(25, 103), (48, 97), (70, 100), (65, 109), (31, 110)], glass)
        line([(30, 104), (48, 99), (60, 102)], (238, 252, 255), 1)

        # высокий киль
        poly([(266, 102), (342, 36), (360, 42), (326, 112)], wing)
        poly([(286, 110), (348, 152), (338, 168), (306, 120)], wing)
        pygame.draw.lines(surf, dark, True,
                          [(266, 102), (342, 36), (360, 42), (326, 112)], 2)
        line([(290, 96), (344, 48)], accent, 4)
        line([(294, 120), (340, 150)], accent, 3)

        _star_shape(surf, (142, 110), 10, accent)
        # подкрыльевые баки
        for my in (80, 140):
            pygame.draw.ellipse(surf, (146, 148, 116), (108, my - 5, 64, 12))
            pygame.draw.ellipse(surf, dark, (108, my - 5, 64, 12), 1)
        return surf

    if kind == 10:
        # ================= F-16C «ГАДЮКА» =================
        surf = pygame.Surface((314, 160), pygame.SRCALPHA)
        cy = 80
        dark = (50, 60, 76)
        body = (150, 162, 178)
        wing = (116, 132, 152)
        panel = (180, 190, 204)
        accent = (96, 220, 255)
        glass = (150, 240, 255)

        def poly(points, color):
            pygame.draw.polygon(surf, color, points)

        def line(points, color, width=2):
            pygame.draw.lines(surf, color, False, points, width)

        # крылья
        poly([(82, 78), (198, 24), (268, 30), (214, 80)], wing)
        poly([(82, 84), (198, 136), (268, 130), (214, 82)], wing)
        line([(82, 74), (198, 24), (268, 30)], dark, 3)
        line([(82, 88), (198, 136), (268, 130)], dark, 3)
        poly([(102, 78), (196, 35), (248, 40), (206, 78)], panel)
        poly([(102, 84), (196, 125), (248, 120), (206, 84)], panel)
        line([(106, 76), (194, 39)], (208, 218, 230), 1)
        line([(106, 86), (194, 121)], (208, 218, 230), 1)

        # фюзеляж
        fuselage = [
            (2, cy), (16, 72), (44, 66), (110, 64), (204, 68), (264, 72),
            (294, 76), (304, 82), (296, 90), (264, 94), (204, 96), (110, 98),
            (44, 94), (16, 88),
        ]
        poly(fuselage, body)
        pygame.draw.lines(surf, dark, True, fuselage, 3)
        line([(26, 82), (286, 82)], (214, 224, 238), 1)
        line([(62, 66), (62, 96)], dark, 1)
        line([(212, 70), (212, 95)], dark, 1)

        # кабина
        poly([(18, 78), (42, 68), (68, 72), (64, 86), (26, 88)], dark)
        poly([(23, 79), (43, 71), (63, 75), (59, 84), (28, 86)], glass)
        line([(28, 80), (43, 73), (54, 76)], (240, 252, 255), 1)

        # киль
        poly([(222, 72), (280, 24), (292, 28), (270, 78)], wing)
        pygame.draw.lines(surf, dark, True,
                          [(222, 72), (280, 24), (292, 28), (270, 78)], 2)
        line([(244, 64), (282, 34)], accent, 3)

        # сопло
        pygame.draw.ellipse(surf, (38, 44, 56), (288, cy - 10, 24, 20))
        pygame.draw.ellipse(surf, (100, 108, 122), (292, cy - 6, 16, 12), 2)
        pygame.draw.circle(surf, accent, (300, cy), 3)

        _star_shape(surf, (122, 80), 8, accent)
        # ракета на пилоне
        for my in (66, 94):
            pygame.draw.rect(surf, (216, 222, 232), (112, my, 74, 6),
                             border_radius=3)
            pygame.draw.polygon(surf, accent, [(112, my), (102, my + 3), (112, my + 6)])
        return surf

    if kind == 11:
        # ================= СУ-34 «УТЁНОК» =================
        surf = pygame.Surface((342, 184), pygame.SRCALPHA)
        cy = 90
        dark = (58, 64, 58)
        body = (158, 168, 158)
        wing = (124, 138, 130)
        panel = (186, 194, 184)
        accent = (96, 200, 255)
        glass = (132, 226, 246)

        def poly(points, color):
            pygame.draw.polygon(surf, color, points)

        def line(points, color, width=2):
            pygame.draw.lines(surf, color, False, points, width)

        # крылья
        poly([(84, 84), (210, 22), (298, 28), (236, 86)], wing)
        poly([(84, 96), (210, 158), (298, 152), (236, 94)], wing)
        line([(84, 80), (210, 22), (298, 28)], dark, 3)
        line([(84, 100), (210, 158), (298, 152)], dark, 3)
        poly([(104, 84), (208, 34), (278, 39), (226, 84)], panel)
        poly([(104, 96), (208, 146), (278, 141), (226, 96)], panel)
        line([(108, 82), (206, 38)], (210, 218, 208), 1)
        line([(108, 98), (206, 142)], (210, 218, 208), 1)

        # два двигателя
        for ey in (76, 104):
            pygame.draw.ellipse(surf, dark, (250, ey - 10, 68, 20))
            pygame.draw.ellipse(surf, wing, (252, ey - 8, 64, 16))
            pygame.draw.circle(surf, (38, 42, 38), (316, ey), 7)
            pygame.draw.circle(surf, accent, (318, ey), 3)

        # фюзеляж
        fuselage = [
            (2, cy), (18, 78), (48, 72), (118, 68), (214, 70), (282, 74),
            (326, 80), (336, 88), (330, 96), (282, 102), (214, 106),
            (118, 108), (48, 104), (18, 98),
        ]
        poly(fuselage, body)
        pygame.draw.lines(surf, dark, True, fuselage, 3)
        line([(26, 88), (316, 88)], (222, 230, 220), 1)
        line([(62, 72), (62, 106)], dark, 1)
        line([(230, 74), (230, 103)], dark, 1)

        # широкий нос с кабиной «плечом к плечу»
        poly([(16, 84), (42, 72), (76, 74), (88, 80), (80, 94), (42, 100), (20, 96)], dark)
        poly([(22, 84), (44, 76), (72, 77), (81, 81), (74, 90), (42, 96), (26, 93)], glass)
        line([(28, 85), (46, 79), (66, 80)], (242, 252, 255), 1)
        line([(52, 78), (52, 90)], (30, 60, 74), 1)

        # канарды
        poly([(92, 70), (132, 66), (142, 72), (102, 76)], wing)
        edge = [(92, 74), (132, 70), (142, 72)]
        pygame.draw.lines(surf, dark, False, edge, 1)

        # двойное хвостовое оперение
        poly([(246, 78), (312, 30), (324, 34), (288, 82)], wing)
        poly([(246, 98), (318, 142), (306, 156), (278, 104)], wing)
        pygame.draw.lines(surf, dark, True,
                          [(246, 78), (312, 30), (324, 34), (288, 82)], 2)
        line([(266, 72), (308, 42)], accent, 3)
        line([(268, 108), (310, 138)], accent, 3)

        _star_shape(surf, (142, 90), 9, accent)
        # бомбы и ракеты
        for my in (62, 118):
            pygame.draw.rect(surf, (208, 214, 206), (104, my, 86, 7),
                             border_radius=3)
            pygame.draw.polygon(surf, accent, [(104, my), (92, my + 3), (104, my + 6)])
            pygame.draw.polygon(surf, dark, [(190, my), (200, my + 3), (190, my + 6)])
        return surf

    # ================= СУ-57 «ХИЩНИК» =================
    spec = {
        "name": "ХИЩНИК",
        "speed": 9,
        "delay": 120,
        "style": "su57",
        "body": (58, 64, 80),
        "wing": (42, 48, 64),
        "dark": (18, 20, 30),
        "accent": (255, 74, 98),
        "glass": (255, 92, 120),
    }
    return pygame.transform.flip(
        build_plane_surface(spec, (306, 158)), True, False
    )


# ============================================================
#  ЗНАЧКИ БОНУСОВ
# ============================================================

_drop_icons = {}
DROP_COLORS = {
    "heart": (255, 86, 116),
    "shield": (72, 180, 255),
    "double": (255, 200, 76),
    "rapid": (120, 255, 190),
    "bomb": (255, 140, 70),
    "wingman": (150, 210, 255),
    "star": (255, 230, 100),
    "missile": (255, 122, 220),
}
DROP_LABELS = {
    "heart": "ЖИЗНЬ",
    "shield": "ЩИТ",
    "double": "x2",
    "rapid": "СКОРОСТРЕЛ",
    "bomb": "БОМБА",
    "wingman": "ВЕДОМЫЙ",
    "star": "+300",
    "missile": "+2 РАКЕТЫ",
}


def get_drop_icon(kind):
    if kind in _drop_icons:
        return _drop_icons[kind]

    surf = pygame.Surface((36, 36), pygame.SRCALPHA)

    if kind == "heart":
        pygame.draw.circle(surf, (110, 6, 26), (11, 13), 10)
        pygame.draw.circle(surf, (110, 6, 26), (25, 13), 10)
        pygame.draw.polygon(surf, (110, 6, 26), [(1, 17), (35, 17), (18, 35)])
        pygame.draw.circle(surf, (255, 88, 116), (11, 13), 8)
        pygame.draw.circle(surf, (255, 88, 116), (25, 13), 8)
        pygame.draw.polygon(surf, (255, 88, 116), [(4, 17), (32, 17), (18, 31)])
        pygame.draw.circle(surf, (255, 205, 215), (12, 9), 3)

    elif kind == "shield":
        outer = [(18, 2), (33, 8), (30, 23), (18, 34), (6, 23), (3, 8)]
        inner = [(18, 6), (29, 10), (27, 21), (18, 30), (9, 21), (7, 10)]
        pygame.draw.polygon(surf, (10, 40, 80), outer)
        pygame.draw.polygon(surf, (72, 180, 255), inner)
        pygame.draw.polygon(surf, (170, 235, 255), inner, 2)
        pygame.draw.lines(surf, (225, 250, 255), False, [(18, 9), (18, 26)], 2)
        pygame.draw.lines(surf, (225, 250, 255), False, [(11, 15), (25, 15)], 2)
        pygame.draw.circle(surf, (235, 252, 255), (13, 10), 2)

    elif kind == "double":
        pygame.draw.lines(surf, (150, 94, 18), False, [(8, 10), (18, 18), (8, 26)], 7)
        pygame.draw.lines(surf, (150, 94, 18), False, [(18, 10), (28, 18), (18, 26)], 7)
        pygame.draw.lines(surf, (255, 206, 80), False, [(8, 10), (18, 18), (8, 26)], 4)
        pygame.draw.lines(surf, (255, 238, 170), False, [(18, 10), (28, 18), (18, 26)], 4)
        pygame.draw.circle(surf, (255, 255, 230), (14, 14), 2)

    elif kind == "rapid":
        pygame.draw.polygon(surf, (14, 70, 54), [
            (21, 2), (8, 20), (17, 20), (12, 34), (30, 13), (20, 13)
        ])
        pygame.draw.polygon(surf, (120, 255, 190), [
            (21, 4), (11, 19), (19, 19), (15, 31), (27, 13), (19, 13)
        ])
        pygame.draw.line(surf, (225, 255, 240), (20, 8), (16, 18), 2)
        pygame.draw.circle(surf, (235, 255, 246), (24, 8), 1)

    elif kind == "bomb":
        pygame.draw.circle(surf, (94, 34, 14), (16, 22), 12)
        pygame.draw.circle(surf, (58, 58, 66), (16, 22), 10)
        pygame.draw.circle(surf, (255, 140, 70), (13, 19), 4)
        pygame.draw.rect(surf, (94, 34, 14), (22, 10, 9, 9), border_radius=2)
        pygame.draw.polygon(surf, (255, 170, 80), [(25, 3), (31, 10), (23, 10)])
        pygame.draw.line(surf, (255, 220, 160), (24, 11), (29, 6), 2)
        pygame.draw.circle(surf, (255, 220, 170), (18, 6), 2)

    elif kind == "wingman":
        outer = [(2, 24), (14, 12), (24, 18), (34, 12), (28, 24), (18, 29), (10, 29)]
        inner = [(6, 23), (15, 15), (22, 20), (30, 15), (25, 23), (18, 26), (12, 26)]
        pygame.draw.polygon(surf, (18, 44, 74), outer)
        pygame.draw.polygon(surf, (150, 210, 255), inner)
        pygame.draw.polygon(surf, (225, 245, 255), [
            (18, 16), (25, 21), (18, 24), (11, 21)
        ])
        pygame.draw.circle(surf, (240, 252, 255), (18, 20), 2)
        pygame.draw.line(surf, (92, 160, 220), (16, 28), (12, 33), 2)
        pygame.draw.line(surf, (92, 160, 220), (20, 28), (24, 33), 2)

    elif kind == "star":
        _star_shape(surf, (18, 18), 15, (126, 82, 10))
        _star_shape(surf, (18, 18), 13, (255, 196, 40))
        _star_shape(surf, (18, 18), 8, (255, 238, 150))
        pygame.draw.circle(surf, (255, 255, 235), (14, 12), 2)

    elif kind == "missile":
        pygame.draw.polygon(surf, (68, 30, 64), [
            (3, 22), (10, 14), (28, 14), (33, 18), (28, 23), (10, 23)
        ])
        pygame.draw.polygon(surf, (212, 218, 228), [
            (6, 21), (12, 15), (27, 15), (31, 18), (27, 22), (12, 22)
        ])
        pygame.draw.polygon(surf, (255, 122, 220), [(27, 15), (35, 18), (27, 22)])
        pygame.draw.polygon(surf, (255, 122, 220), [(10, 15), (16, 9), (14, 16)])
        pygame.draw.polygon(surf, (255, 122, 220), [(10, 22), (16, 27), (14, 21)])
        pygame.draw.rect(surf, (88, 34, 84), (4, 17, 5, 3), border_radius=2)
        pygame.draw.circle(surf, (255, 246, 170), (4, 18), 2)
        pygame.draw.line(surf, (255, 220, 250), (15, 17), (25, 17), 1)

    _drop_icons[kind] = surf
    return surf


# ============================================================
#  ОБЛАКА
# ============================================================

_cloud_base = None


def get_cloud_base():
    global _cloud_base
    if _cloud_base is None:
        img = load_image("cloud.png")
        if img is None:
            img = pygame.Surface((140, 80), pygame.SRCALPHA)
            for cx, cy, r in ((45, 48, 30), (75, 36, 34), (104, 50, 27), (72, 56, 30)):
                pygame.draw.circle(img, (250, 252, 255, 235), (cx, cy), r)
        _cloud_base = img
    return _cloud_base


def load_image(name):
    path = BASE_DIR / name
    if not path.exists():
        return None
    try:
        img = pygame.image.load(str(path))
        try:
            img = img.convert_alpha()
        except pygame.error:
            pass
        return img
    except pygame.error:
        return None


class Cloud:
    def __init__(self, theme_index, initial=False):
        base = get_cloud_base()
        target_w = random.randint(75, 185)
        ratio = target_w / max(1, base.get_width())
        self.surf = pygame.transform.smoothscale(
            base, (target_w, max(20, int(base.get_height() * ratio)))
        )

        tint = get_theme(theme_index).get("cloud_tint")
        if tint:
            tinted = self.surf.copy()
            tinted.fill((*tint, 255), special_flags=pygame.BLEND_RGBA_MULT)
            self.surf = tinted

        self.surf = with_alpha(self.surf, random.randint(65, 150))

        if initial:
            x = random.randint(-60, WIDTH)
        else:
            x = WIDTH + random.randint(20, 260)
        y = random.randint(-10, HEIGHT - 140)
        self.rect = self.surf.get_rect(topleft=(x, y))
        self.speed = random.uniform(0.35, 1.15)

    def update(self, dt, drift=0.0):
        self.rect.x -= int(round((self.speed + drift) * dt / 16.67))
        if self.rect.right < -20:
            return False
        return True

    def draw(self, screen, ox=0, oy=0):
        screen.blit(self.surf, (self.rect.x + ox, self.rect.y + oy))


# ============================================================
#  ЧАСТИЦЫ И ЭФФЕКТЫ
# ============================================================

SPARK_COLORS = [
    (255, 255, 235),
    (255, 240, 140),
    (255, 190, 70),
    (255, 128, 48),
    (255, 70, 40),
]


class Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "color",
                 "size", "gravity", "drag", "kind", "rot", "spin")

    def __init__(self, x, y, vx, vy, life, color, size,
                 gravity=0.0, drag=0.97, kind="glow", rot=0.0, spin=0.0):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = max(1, life)
        self.color = color
        self.size = size
        self.gravity = gravity
        self.drag = drag
        self.kind = kind
        self.rot = rot
        self.spin = spin

    @property
    def dead(self):
        return self.life <= 0

    def update(self, dt):
        f = dt / 16.67
        self.life -= dt
        self.x += self.vx * f
        self.y += self.vy * f
        self.vy += self.gravity * f
        self.vx *= self.drag ** f
        self.vy *= self.drag ** f
        self.rot += self.spin * f

    def draw(self, screen, ox=0, oy=0):
        if self.life <= 0:
            return
        t = self.life / self.max_life
        cx = int(self.x + ox)
        cy = int(self.y + oy)
        if self.kind == "glow":
            radius = max(2, int(self.size * (0.35 + 0.65 * t)))
            draw_glow(screen, self.color, (cx, cy), radius)
        elif self.kind == "fire":
            radius = max(3, int(self.size * (0.45 + 0.75 * t)))
            draw_glow(screen, self.color, (cx, cy), radius + 4)
            pygame.draw.circle(screen, lighten(self.color, 0.28),
                               (cx, cy), max(2, int(radius * 0.55)))
            if t > 0.45:
                pygame.draw.circle(screen, (255, 252, 220),
                                   (cx, cy), max(1, int(radius * 0.22)))
        elif self.kind == "smoke":
            radius = int(self.size * (1.5 - 0.5 * t))
            draw_soft(screen, self.color, (cx, cy), radius, int(55 * t))
        elif self.kind == "debris":
            length = max(2, int(self.size * (0.7 + 0.5 * t)))
            angle = self.rot
            dx = math.cos(angle) * length
            dy = math.sin(angle) * length
            pygame.draw.line(screen, darken(self.color, 0.35),
                             (cx - dx, cy - dy), (cx + dx, cy + dy),
                             max(2, int(self.size * 0.45)))
            pygame.draw.line(screen, self.color, (cx - dx * 0.4, cy - dy * 0.4),
                             (cx + dx * 0.6, cy + dy * 0.6), 1)
        elif self.kind == "spark":
            length = 1.5 + min(10.0, math.hypot(self.vx, self.vy) * 1.4)
            if self.vx or self.vy:
                norm = math.hypot(self.vx, self.vy)
                dx = self.vx / norm * length
                dy = self.vy / norm * length
                pygame.draw.line(screen, self.color, (cx, cy),
                                 (int(cx - dx), int(cy - dy)),
                                 max(1, min(3, int(self.size * 0.35))))
                pygame.draw.circle(screen, (255, 250, 220), (cx, cy),
                                   max(1, int(self.size * 0.18)))


class Shockwave:
    __slots__ = ("x", "y", "age", "duration", "max_radius", "color", "width", "broken")

    def __init__(self, pos, max_radius=70, duration=360, color=(255, 235, 170),
                 width=3, broken=False):
        self.x, self.y = pos
        self.age = 0.0
        self.duration = duration
        self.max_radius = max_radius
        self.color = color
        self.width = width
        self.broken = broken

    @property
    def dead(self):
        return self.age >= self.duration

    def update(self, dt):
        self.age += dt

    def draw(self, screen, ox=0, oy=0):
        t = clamp(self.age / self.duration, 0.0, 1.0)
        radius = int(self.max_radius * (1 - (1 - t) ** 3))
        alpha = int(190 * (1 - t))
        if radius < 2 or alpha <= 0:
            return
        size = radius * 2 + 8
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        color = (*self.color[:3], alpha)
        thickness = max(1, int(self.width * (1 - t) + 1))
        if self.broken:
            arc_rect = pygame.Rect(4, 4, radius * 2, radius * 2)
            for i in range(3):
                start = self.age * 0.008 + i * TAU / 3
                pygame.draw.arc(surf, color, arc_rect, start, start + 1.05, thickness)
        else:
            pygame.draw.circle(surf, color, (size // 2, size // 2), radius, thickness)
        screen.blit(surf, (int(self.x - size // 2 + ox), int(self.y - size // 2 + oy)))


class Explosion:
    __slots__ = ("x", "y", "age", "duration", "scale", "seed")

    def __init__(self, pos, scale=1.0):
        self.x, self.y = pos
        self.age = 0.0
        self.duration = 480.0 + 150.0 * scale
        self.scale = scale
        self.seed = random.random() * TAU

    @property
    def dead(self):
        return self.age >= self.duration

    def update(self, dt):
        self.age += dt

    def draw(self, screen, ox=0, oy=0):
        t = clamp(self.age / self.duration, 0.0, 1.0)
        if t >= 1.0:
            return
        fade = (1.0 - t) ** 1.25
        grow = 1.0 - (1.0 - t) ** 2.2
        radius = max(6, int(self.scale * (24 + 82 * grow)))
        size = radius * 2 + 26
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        cx = cy = size // 2
        wobble = math.sin(self.seed + t * 10.0) * radius * 0.08

        layers = (
            ((116, 26, 18), 1.00, 55, 6, 0.46, 0.58),
            ((228, 64, 24), 0.86, 115, 5, 0.36, 0.56),
            ((255, 126, 38), 0.72, 185, 4, 0.27, 0.58),
            ((255, 202, 84), 0.47, 235, 2, 0.16, 0.48),
            ((255, 246, 196), 0.24, 255, 1, 0.0, 1.00),
        )
        for color, factor, alpha, lobes, spread, lobe_scale in layers:
            a = int(alpha * fade)
            if a <= 0:
                continue
            if lobes <= 1:
                pygame.draw.circle(
                    surf, (*color, a), (cx, cy), max(2, int(radius * factor))
                )
                continue
            for i in range(lobes):
                angle = self.seed * 1.7 + i * TAU / lobes + t * 2.2
                dist = radius * spread * (0.75 + 0.25 * math.sin(self.seed + i * 2.1))
                lx = cx + int(math.cos(angle) * dist + wobble * factor)
                ly = cy + int(math.sin(angle) * dist + wobble * 0.55 * factor)
                lr = max(2, int(radius * factor * lobe_scale))
                pygame.draw.circle(surf, (*color, a), (lx, ly), lr)

        # рваные языки пламени по краям
        if t < 0.72:
            for i in range(5):
                angle = self.seed + i * 1.45 + t * 4.0
                dist = radius * (0.72 + 0.16 * math.sin(self.seed + i))
                fx = cx + int(math.cos(angle) * dist)
                fy = cy + int(math.sin(angle) * dist)
                pygame.draw.circle(surf, (255, 150, 50, int(110 * fade)),
                                   (fx, fy), max(3, int(radius * 0.19)))

        screen.blit(surf, (int(self.x - cx + ox), int(self.y - cy + oy)))


class FloatingText:
    __slots__ = ("x", "y", "text", "color", "size", "age", "duration")

    def __init__(self, pos, text, color, size=20, duration=950):
        self.x, self.y = pos
        self.text = text
        self.color = color
        self.size = size
        self.age = 0.0
        self.duration = duration

    @property
    def dead(self):
        return self.age >= self.duration

    def update(self, dt):
        self.age += dt
        self.y -= 0.55 * dt / 16.67

    def draw(self, screen, ox=0, oy=0):
        t = clamp(self.age / self.duration, 0.0, 1.0)
        alpha = int(255 * (1 - t) ** 0.9)
        surf = with_alpha(text_surf(self.text, self.size, self.color, bold=True), alpha)
        shadow = with_alpha(text_surf(self.text, self.size, (0, 0, 0), bold=True), alpha // 2)
        rect = surf.get_rect(center=(int(self.x + ox), int(self.y + oy)))
        screen.blit(shadow, rect.move(2, 2))
        screen.blit(surf, rect)


# ============================================================
#  ИГРОК
# ============================================================

class Player:
    def __init__(self, spec):
        self.spec = spec
        # вид строго сбоку: нос вправо, шасси убрано
        self.base_surf, self.meta = build_side_plane(spec, 160)
        # тангаж: заранее повёрнутые кадры от -8° до +8°
        self.pitch_surfs = {
            a: pygame.transform.rotozoom(self.base_surf, a, 1.0)
            for a in range(-8, 9)
        }
        self.rect = self.base_surf.get_rect(center=(110, HEIGHT // 2))
        self.speed = spec["speed"]
        self.bank = 0
        self.pitch = 0.0

    def hitbox(self):
        return self.rect.inflate(-int(self.rect.w * 0.3), -int(self.rect.h * 0.4))

    def local_point(self, key):
        """Точка самолёта (сопло, крыло, киль) на экране с учётом тангажа."""
        x, y = self.meta[key]
        a = math.radians(self.pitch)
        rx = x * math.cos(a) + y * math.sin(a)
        ry = -x * math.sin(a) + y * math.cos(a)
        return (self.rect.centerx + rx, self.rect.centery + ry)

    def update(self, keys, dt):
        dx = dy = 0
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += 1
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += 1

        if dx and dy:
            dx *= 0.7071
            dy *= 0.7071

        f = dt / 16.67
        self.rect.x += int(round(dx * self.speed * f))
        self.rect.y += int(round(dy * self.speed * f))
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

        if dy < 0:
            self.bank = 1
        elif dy > 0:
            self.bank = -1
        else:
            self.bank = 0
        # плавный подъём/опускание носа, как у настоящей машины
        target = 7.0 * self.bank
        self.pitch += (target - self.pitch) * min(1.0, 0.12 * f)

    def draw(self, screen, ox, oy, time_ms, shield=False, double=False,
             invuln=False, immortal=False):
        surf = self.pitch_surfs.get(int(round(self.pitch)), self.base_surf)
        center = (self.rect.centerx + ox, self.rect.centery + oy)
        draw_rect = surf.get_rect(center=center)

        if immortal:
            pulse = 1.0 + 0.06 * math.sin(time_ms * 0.008)
            draw_soft(screen, (255, 205, 90), center,
                      int(draw_rect.w * 0.78 * pulse), 34)
            for i in range(3):
                angle = time_ms * 0.0024 + i * TAU / 3
                px = center[0] + math.cos(angle) * draw_rect.w * 0.48
                py = center[1] + math.sin(angle) * draw_rect.h * 0.62
                draw_glow(screen, (255, 226, 130), (int(px), int(py)), 9)

        nx, ny = self.local_point("nozzle")
        draw_engine_flame(
            screen, int(nx + ox), int(ny + oy),
            4.6 if immortal else 3.8, time_ms,
            direction=-1,
            color_outer=(255, 196, 74) if immortal else (255, 126, 42),
            color_inner=(255, 250, 205) if immortal else (255, 246, 158),
        )
        if immortal:
            draw_glow(screen, (255, 244, 190),
                      (int(center[0] - draw_rect.w * 0.46), center[1]), 15)

        if invuln and int(time_ms / 90) % 2 == 0:
            screen.blit(with_alpha(surf, 120), draw_rect)
        else:
            screen.blit(surf, draw_rect)

        # аэронавигационный огонь на крыле (видна левая сторона — красный)
        # и белый проблесковый маяк на киле
        wx, wy = self.local_point("wingtip")
        light = (int(wx + ox), int(wy + oy))
        if int(time_ms / 300) % 2:
            draw_glow(screen, (255, 80, 70), light, 7)
        pygame.draw.circle(screen, (255, 80, 70), light, 2)
        if int(time_ms) % 1100 < 90:
            fx, fy = self.local_point("fintip")
            draw_glow(screen, (255, 255, 255), (int(fx + ox), int(fy + oy)), 10)

        if shield:
            pulse = 1.0 + 0.05 * math.sin(time_ms * 0.012)
            radius = int(max(self.rect.w, self.rect.h) * 0.66 * pulse)
            draw_soft(screen, (40, 130, 225), center, radius + 14, 35)
            shield_rect = pygame.Rect(0, 0, radius * 2, int(radius * 1.5))
            shield_rect.center = center
            pygame.draw.ellipse(screen, (110, 225, 255), shield_rect, 2)
            for i in range(2):
                start = time_ms * 0.0035 + i * math.pi
                pygame.draw.arc(screen, (210, 250, 255), shield_rect.inflate(8, 8),
                                start, start + 1.05, 3)

        if double:
            rect = text_surf("x2", 18, (255, 220, 110), bold=True).get_rect(
                center=(center[0], draw_rect.top - 13)
            )
            screen.blit(text_surf("x2", 18, (70, 40, 0), bold=True), rect.move(1, 1))
            screen.blit(text_surf("x2", 18, (255, 220, 110), bold=True), rect)


class Wingman:
    """Ведомый: держится позади игрока, сам стреляет и ловит ракеты."""

    def __init__(self, spec, level=1):
        self.spec = spec
        self.level = max(1, min(3, level))
        self.base_surf, self.meta = build_side_plane(spec, 92)
        self.rect = self.base_surf.get_rect(center=(70, HEIGHT // 2 + 60))
        self.x = float(self.rect.centerx)
        self.y = float(self.rect.centery)
        self.max_hp = 2 + self.level
        self.hp = self.max_hp
        self.fire_cd = 800.0
        self.hit_cd = 0.0
        self.bob = random.random() * TAU
        self.dead = False

    def upgrade(self):
        self.level = min(3, self.level + 1)
        self.max_hp = 2 + self.level
        self.hp = self.max_hp

    def hit(self):
        if self.hit_cd > 0 or self.dead:
            return False
        self.hp -= 1
        self.hit_cd = 800.0
        if self.hp <= 0:
            self.dead = True
        return True

    def update(self, dt, game):
        f = dt / 16.67
        self.hit_cd = max(0.0, self.hit_cd - dt)
        self.bob += 0.055 * f

        target_x = game.player.rect.centerx - 82
        target_y = game.player.rect.centery + 58 + math.sin(self.bob) * 8
        k = min(1.0, 0.11 * f)
        self.x += (target_x - self.x) * k
        self.y += (target_y - self.y) * k
        self.rect.center = (int(round(self.x)), int(round(self.y)))
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

        self.fire_cd -= dt
        if self.fire_cd <= 0 and not game.game_over:
            self.fire_cd = max(240.0, 560 - self.level * 90) + random.randint(-40, 60)
            damage = 1 if self.level < 3 else 2
            offsets = (0,) if self.level < 2 else (-7, 7)
            for offset in offsets:
                pos = (self.rect.right - 2, self.rect.centery + offset)
                game.player_bullets.append(
                    Bullet(pos, (140, 225, 255), 14.5, damage)
                )
                game.add_particle(pos[0] + 8, pos[1], 0, 0, 75,
                                  (190, 240, 255), 12)

    def draw(self, screen, ox, oy, time_ms):
        center = (self.rect.centerx + ox, self.rect.centery + oy)
        rect = self.base_surf.get_rect(center=center)
        nx, ny = self.meta["nozzle"]
        draw_engine_flame(
            screen, int(center[0] + nx), int(center[1] + ny), 2.6, time_ms,
            direction=-1, color_outer=(90, 180, 255),
            color_inner=(225, 248, 255),
        )
        if self.hit_cd > 0 and int(time_ms / 70) % 2 == 0:
            screen.blit(with_alpha(self.base_surf, 110), rect)
        else:
            screen.blit(self.base_surf, rect)
        for i in range(self.level):
            pygame.draw.circle(screen, (255, 214, 120),
                               (rect.centerx - 7 + i * 7, rect.bottom + 5), 2)


# ============================================================
#  СНАРЯДЫ
# ============================================================

class Bullet:
    def __init__(self, pos, color=(255, 240, 130), speed=15.0, damage=1,
                 style="tracer", core=None):
        self.style = style
        self.color = color
        self.core = core or (255, 255, 235)
        self.speed = speed
        self.damage = int(damage)
        sizes = {
            "tracer": (22, 8),
            "shell": (20, 9),
            "needle": (32, 6),
            "plasma": (16, 14),
            "pulse": (16, 12),
            "heavy": (24, 12),
        }
        w, h = sizes.get(style, (20, 8))
        self.rect = pygame.Rect(0, 0, w, h)
        self.rect.center = pos
        self.dead = False
        self.trail_timer = 0.0

    def update(self, dt, game):
        f = dt / 16.67
        self.rect.x += int(round(self.speed * f))
        if self.rect.left > WIDTH + 30:
            self.dead = True
            return
        self.trail_timer -= dt
        if self.trail_timer <= 0:
            game.add_particle(
                self.rect.left + random.randint(-4, 2),
                self.rect.centery + random.randint(-2, 2),
                -1.2, random.uniform(-0.25, 0.25),
                random.randint(90, 170), self.color, random.randint(3, 6),
            )
            self.trail_timer = 34 if self.style in ("rapid", "needle") else 42

    def draw(self, screen, ox, oy, time_ms):
        center = (self.rect.centerx + ox, self.rect.centery + oy)
        rect = self.rect.move(ox, oy)

        if self.style == "needle":
            draw_glow(screen, self.color, center, 16)
            tail_x = rect.left + 2
            nose_x = rect.right
            pygame.draw.line(screen, darken(self.color, 0.55),
                             (tail_x, center[1]), (nose_x, center[1]), 5)
            pygame.draw.line(screen, self.color,
                             (tail_x, center[1]), (nose_x, center[1]), 3)
            pygame.draw.line(screen, self.core,
                             (tail_x + 4, center[1]), (nose_x, center[1]), 1)
        elif self.style == "plasma":
            pulse = 1.0 + 0.12 * math.sin(time_ms * 0.03 + rect.x * 0.1)
            draw_glow(screen, self.color, center, int(20 * pulse))
            pygame.draw.circle(screen, darken(self.color, 0.5),
                               center, self.rect.h // 2 + 1)
            pygame.draw.circle(screen, self.color, center, self.rect.h // 2 - 2)
            pygame.draw.circle(screen, self.core, center, 2)
            pygame.draw.circle(screen, self.color, center, self.rect.h // 2 + 3, 1)
        elif self.style == "pulse":
            draw_glow(screen, self.color, center, 18)
            pygame.draw.circle(screen, darken(self.color, 0.45),
                               center, self.rect.h // 2)
            pygame.draw.circle(screen, self.color, center, self.rect.h // 2 - 2)
            pygame.draw.circle(screen, self.core, center, 2)
        elif self.style in ("heavy", "shell"):
            draw_glow(screen, self.color, center, 14)
            pygame.draw.rect(screen, darken(self.color, 0.6), rect.inflate(2, 2),
                             border_radius=4)
            pygame.draw.rect(screen, self.color, rect, border_radius=4)
            if self.style == "heavy":
                pygame.draw.rect(screen, self.core, rect.inflate(-8, -6),
                                 border_radius=2)
                pygame.draw.line(screen, darken(self.color, 0.35),
                                 (rect.left + 6, rect.centery),
                                 (rect.right - 6, rect.centery), 2)
            else:
                pygame.draw.ellipse(screen, self.core, rect.inflate(-8, -4))
                pygame.draw.line(screen, darken(self.color, 0.3),
                                 (rect.left + 4, rect.centery),
                                 (rect.right - 4, rect.centery), 1)
        else:
            draw_glow(screen, self.color, center, 16)
            pygame.draw.ellipse(screen, darken(self.color, 0.55), rect.inflate(3, 3))
            pygame.draw.ellipse(screen, self.color, rect)
            pygame.draw.ellipse(screen, self.core, rect.inflate(-8, -4))


class EnemyShot:
    def __init__(self, pos, angle, speed, color, radius=7, trail=True, homing=0.0,
                 style="orb", gravity=0.0):
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.speed = speed
        self.color = color
        self.radius = radius
        self.trail = trail
        self.homing = homing
        self.style = style
        self.gravity = gravity
        self.age = 0.0
        self.rect = pygame.Rect(0, 0, radius * 2, radius * 2)
        self.rect.center = pos
        self.dead = False
        self.trail_timer = 0.0

    def update(self, dt, game):
        f = dt / 16.67
        self.age += dt
        if self.homing > 0 and self.age < 1500 and game.player_alive():
            target = math.atan2(
                game.player.rect.centery - self.rect.centery,
                game.player.rect.centerx - self.rect.centerx,
            )
            current = math.atan2(self.vy, self.vx)
            diff = (target - current + math.pi) % TAU - math.pi
            max_turn = self.homing * f
            current += clamp(diff, -max_turn, max_turn)
            self.vx = math.cos(current) * self.speed
            self.vy = math.sin(current) * self.speed

        if self.gravity:
            self.vy += self.gravity * f
            self.vx *= 0.998 ** f
            self.speed = math.hypot(self.vx, self.vy)

        self.rect.x += int(round(self.vx * f))
        self.rect.y += int(round(self.vy * f))
        if (self.rect.right < -40 or self.rect.left > WIDTH + 40
                or self.rect.top > HEIGHT + 60 or self.rect.bottom < -40):
            self.dead = True
            return
        if self.trail:
            self.trail_timer -= dt
            if self.trail_timer <= 0:
                if self.style == "bomb":
                    game.add_particle(
                        self.rect.centerx + random.randint(-3, 3),
                        self.rect.top - 2,
                        random.uniform(-0.3, 0.3), random.uniform(-1.1, -0.3),
                        random.randint(260, 460), (120, 116, 122),
                        random.randint(5, 9), kind="smoke",
                    )
                    self.trail_timer = 55
                else:
                    game.add_particle(
                        self.rect.centerx, self.rect.centery,
                        -self.vx * 0.08, -self.vy * 0.08,
                        130, self.color, max(3, self.radius - 2),
                    )
                    self.trail_timer = 45

    def draw(self, screen, ox, oy, time_ms):
        center = (self.rect.centerx + ox, self.rect.centery + oy)
        pulse = 1.0 + 0.12 * math.sin(time_ms * 0.02 + self.rect.x)
        if self.style == "needle":
            speed = max(0.001, math.hypot(self.vx, self.vy))
            dx, dy = self.vx / speed, self.vy / speed
            tail = (center[0] - dx * 16, center[1] - dy * 16)
            nose = (center[0] + dx * 8, center[1] + dy * 8)
            draw_glow(screen, self.color, center, 16)
            pygame.draw.line(screen, darken(self.color, 0.55), tail, nose,
                             self.radius + 2)
            pygame.draw.line(screen, self.color, tail, nose, max(2, self.radius - 2))
            pygame.draw.line(screen, (255, 255, 245), tail, nose, 1)
        elif self.style == "shell":
            speed = max(0.001, math.hypot(self.vx, self.vy))
            dx, dy = self.vx / speed, self.vy / speed
            tail = (center[0] - dx * 10, center[1] - dy * 10)
            nose = (center[0] + dx * 10, center[1] + dy * 10)
            draw_glow(screen, self.color, center, 14)
            pygame.draw.line(screen, darken(self.color, 0.6), tail, nose,
                             self.radius + 1)
            pygame.draw.line(screen, self.color, tail, nose,
                             max(2, self.radius - 1))
            pygame.draw.circle(screen, (255, 248, 220), nose,
                               max(2, self.radius // 3))
        elif self.style == "bomb":
            draw_glow(screen, (255, 170, 90), center, 15)
            pygame.draw.ellipse(screen, (40, 42, 48),
                                (center[0] - self.radius,
                                 center[1] - self.radius + 2,
                                 self.radius * 2, self.radius * 2 + 4))
            pygame.draw.ellipse(screen, (90, 94, 104),
                                (center[0] - self.radius + 2,
                                 center[1] - self.radius + 4,
                                 self.radius * 2 - 4, self.radius * 2))
            pygame.draw.polygon(screen, (60, 64, 72), [
                (center[0] - self.radius, center[1] - self.radius + 2),
                (center[0] - self.radius - 5, center[1] - self.radius - 4),
                (center[0] - self.radius + 3, center[1] - self.radius + 1),
            ])
            pygame.draw.polygon(screen, (60, 64, 72), [
                (center[0] + self.radius, center[1] - self.radius + 2),
                (center[0] + self.radius + 5, center[1] - self.radius - 4),
                (center[0] + self.radius - 3, center[1] - self.radius + 1),
            ])
            pygame.draw.circle(screen, (255, 220, 160),
                               (center[0], center[1] - self.radius + 3), 2)
        elif self.style == "plasma":
            draw_glow(screen, self.color, center, int(self.radius * 3.2 * pulse))
            pygame.draw.circle(screen, darken(self.color, 0.55), center,
                               self.radius + 2, 2)
            pygame.draw.circle(screen, self.color, center, self.radius)
            pygame.draw.circle(screen, (245, 255, 255), center,
                               max(2, self.radius // 3))
            pygame.draw.circle(screen, self.color, center,
                               self.radius + 5, 1)
        else:
            draw_glow(screen, self.color, center, int(self.radius * 2.8 * pulse))
            pygame.draw.circle(screen, darken(self.color, 0.55), center, self.radius + 2)
            pygame.draw.circle(screen, self.color, center, self.radius)
            pygame.draw.circle(screen, (255, 255, 245), center, max(2, self.radius // 3))


class HomingMissile:
    """Настоящая ракета: залп, разгон, дымный след и ограниченное наведение."""

    shootable = True
    style = "missile"

    def __init__(self, pos, angle, color=(255, 150, 70), max_speed=6.4,
                 turn_rate=1.9, delay=0.0, hp=2):
        self.x = float(pos[0])
        self.y = float(pos[1])
        self.angle = float(angle)
        self.color = color
        self.speed = 2.0
        self.max_speed = max_speed
        self.turn_rate = turn_rate
        self.delay = float(delay)
        self.hp = int(hp)
        self.age = 0.0
        self.dead = False
        self.launched = False
        self.smoke_timer = 0.0
        self.rect = pygame.Rect(0, 0, 26, 12)
        self.rect.center = (int(self.x), int(self.y))
        self.launch_flash = 150.0

    @property
    def vx(self):
        return math.cos(self.angle) * self.speed

    @property
    def vy(self):
        return math.sin(self.angle) * self.speed

    def hit(self, damage=1):
        self.hp -= int(damage)
        return self.hp <= 0

    def _launch_burst(self, game):
        """Вспышка и клуб дыма на пилоне в момент схода ракеты."""
        tail_x = self.x - math.cos(self.angle) * 14
        tail_y = self.y - math.sin(self.angle) * 14
        game.add_particle(tail_x, tail_y, 0, 0, 240,
                          (255, 240, 190), 18, kind="fire")
        for _ in range(5):
            game.add_particle(
                tail_x + random.uniform(-4, 4),
                tail_y + random.uniform(-4, 4),
                -math.cos(self.angle) * random.uniform(0.4, 1.5)
                + random.uniform(-0.25, 0.25),
                -math.sin(self.angle) * random.uniform(0.4, 1.5)
                + random.uniform(-0.25, 0.25),
                random.randint(420, 760),
                random.choice(((112, 114, 126), (86, 88, 100), (146, 146, 156))),
                random.randint(9, 16), kind="smoke", gravity=-0.02,
            )

    def update(self, dt, game):
        if self.delay > 0:
            self.delay -= dt
            if self.delay > 0:
                return
        if not self.launched:
            self.launched = True
            self.launch_flash = 160.0
            self._launch_burst(game)
        self.launch_flash = max(0.0, self.launch_flash - dt)
        self.age += dt
        f = dt / 16.67

        # ракета ускоряется после схода с пилона
        self.speed = min(self.max_speed, self.speed + 4.6 * (dt / 1000.0))
        if self.age > 180 and game.player_alive():
            target = math.atan2(
                game.player.rect.centery - self.rect.centery,
                game.player.rect.centerx - self.rect.centerx,
            )
            diff = (target - self.angle + math.pi) % TAU - math.pi
            max_turn = self.turn_rate * (dt / 1000.0)
            self.angle += clamp(diff, -max_turn, max_turn)

        self.x += math.cos(self.angle) * self.speed * f
        self.y += math.sin(self.angle) * self.speed * f
        self.rect.center = (int(round(self.x)), int(round(self.y)))

        if (self.rect.right < -60 or self.rect.left > WIDTH + 60
                or self.rect.top > HEIGHT + 60 or self.rect.bottom < -60
                or self.age > 7000):
            self.dead = True
            return

        self.smoke_timer -= dt
        if self.smoke_timer <= 0:
            tail_x = self.rect.centerx - math.cos(self.angle) * 12
            tail_y = self.rect.centery - math.sin(self.angle) * 12
            game.add_particle(
                tail_x + random.uniform(-2, 2), tail_y + random.uniform(-2, 2),
                -math.cos(self.angle) * 0.35 + random.uniform(-0.25, 0.25),
                -math.sin(self.angle) * 0.35 + random.uniform(-0.25, 0.25),
                random.randint(520, 900),
                random.choice(((96, 98, 108), (120, 122, 132), (76, 78, 90))),
                random.randint(6, 11), kind="smoke", gravity=-0.02,
            )
            if random.random() < 0.45:
                game.add_particle(
                    tail_x, tail_y,
                    -math.cos(self.angle) * random.uniform(0.6, 1.2)
                    + random.uniform(-0.2, 0.2),
                    -math.sin(self.angle) * random.uniform(0.6, 1.2)
                    + random.uniform(-0.2, 0.2),
                    random.randint(220, 480), (255, 196, 110),
                    random.randint(2, 4), kind="spark",
                )
            self.smoke_timer = random.uniform(38, 52)

    def draw(self, screen, ox, oy, time_ms):
        if self.delay > 0:
            return
        center = (self.rect.centerx + ox, self.rect.centery + oy)
        degrees = -math.degrees(self.angle)
        sprite = pygame.transform.rotozoom(build_rocket_surface(self.color), degrees, 1.0)
        tail = (center[0] - math.cos(self.angle) * 24,
                center[1] - math.sin(self.angle) * 24)
        draw_glow(screen, self.color, tail, 14)
        if self.launch_flash > 0:
            flash = int(18 + 10 * math.sin(time_ms * 0.08))
            draw_glow(screen, (255, 236, 180), tail, flash)
        flame_tip = (tail[0] - math.cos(self.angle) * 12,
                     tail[1] - math.sin(self.angle) * 12)
        pygame.draw.line(screen, (255, 150, 60), tail, flame_tip, 5)
        pygame.draw.line(screen, (255, 240, 170), tail, flame_tip, 2)
        screen.blit(sprite, sprite.get_rect(center=center))
        # маркер захвата в первые полсекунды
        if self.age < 520:
            pulse = 7 + int(3 * math.sin(time_ms * 0.03))
            pygame.draw.circle(screen, (255, 90, 80), center, pulse, 1)
            pygame.draw.line(screen, (255, 120, 100),
                             (center[0] - pulse, center[1]),
                             (center[0] - pulse + 4, center[1]), 1)


class PlayerMissile:
    """Ракета игрока: сама выбирает цель, догоняет её и взрывается."""

    def __init__(self, pos, target=None, color=(255, 214, 100), damage=12,
                 speed=10.5, turn_rate=4.6):
        self.x = float(pos[0])
        self.y = float(pos[1])
        self.angle = 0.0
        self.speed = 3.2
        self.max_speed = float(speed)
        self.turn_rate = float(turn_rate)
        self.color = tuple(color[:3])
        self.damage = int(damage)
        self.target = target
        self.age = 0.0
        self.dead = False
        self.smoke_timer = 0.0
        self.launch_flash = 180.0
        self.rect = pygame.Rect(0, 0, 26, 12)
        self.rect.center = (int(self.x), int(self.y))

    def _target_alive(self, game):
        target = self.target
        if target is None:
            return False
        if target is game.boss:
            return not target.dead and not target.entering
        return not getattr(target, "dead", True)

    def _acquire_target(self, game):
        candidates = [e for e in game.enemies if not e.dead]
        if (game.boss is not None and not game.boss.dead
                and not game.boss.entering):
            candidates.append(game.boss)
        if not candidates:
            self.target = None
            return

        def distance(obj):
            dx = obj.rect.centerx - self.x
            dy = obj.rect.centery - self.y
            # цели впереди немного приоритетнее
            return dx * dx + dy * dy - max(0, dx) * 5000

        self.target = min(candidates, key=distance)

    def update(self, dt, game):
        f = dt / 16.67
        self.age += dt
        self.launch_flash = max(0.0, self.launch_flash - dt)
        self.speed = min(self.max_speed, self.speed + 8.5 * (dt / 1000.0))

        if self.age > 110:
            if not self._target_alive(game):
                self._acquire_target(game)
            if self.target is not None:
                target_x, target_y = self.target.rect.center
                desired = math.atan2(target_y - self.y, target_x - self.x)
                diff = (desired - self.angle + math.pi) % TAU - math.pi
                max_turn = self.turn_rate * (dt / 1000.0)
                self.angle += clamp(diff, -max_turn, max_turn)

        self.x += math.cos(self.angle) * self.speed * f
        self.y += math.sin(self.angle) * self.speed * f
        self.rect.center = (int(round(self.x)), int(round(self.y)))

        if (self.rect.right < -80 or self.rect.left > WIDTH + 80
                or self.rect.top > HEIGHT + 80 or self.rect.bottom < -80
                or self.age > 6500):
            self.dead = True
            return

        self.smoke_timer -= dt
        if self.smoke_timer <= 0:
            tail_x = self.rect.centerx - math.cos(self.angle) * 14
            tail_y = self.rect.centery - math.sin(self.angle) * 14
            game.add_particle(
                tail_x + random.uniform(-2, 2), tail_y + random.uniform(-2, 2),
                -math.cos(self.angle) * 0.25 + random.uniform(-0.3, 0.3),
                -math.sin(self.angle) * 0.25 + random.uniform(-0.3, 0.3),
                random.randint(500, 850),
                random.choice(((230, 236, 248), (200, 210, 230), (180, 195, 220))),
                random.randint(5, 9), kind="smoke", gravity=-0.015,
            )
            if random.random() < 0.5:
                game.add_particle(
                    tail_x, tail_y,
                    -math.cos(self.angle) * random.uniform(0.5, 1.1)
                    + random.uniform(-0.2, 0.2),
                    -math.sin(self.angle) * random.uniform(0.5, 1.1)
                    + random.uniform(-0.2, 0.2),
                    random.randint(160, 340), self.color,
                    random.randint(2, 4), kind="spark",
                )
            self.smoke_timer = random.uniform(34, 48)

    def draw(self, screen, ox, oy, time_ms):
        center = (self.rect.centerx + ox, self.rect.centery + oy)
        tail = (center[0] - math.cos(self.angle) * 24,
                center[1] - math.sin(self.angle) * 24)
        flame_tip = (tail[0] - math.cos(self.angle) * 13,
                     tail[1] - math.sin(self.angle) * 13)
        draw_glow(screen, self.color, tail, 16)
        if self.launch_flash > 0:
            draw_glow(screen, (255, 250, 220), tail,
                      int(18 + 9 * math.sin(time_ms * 0.08)))
        pygame.draw.line(screen, (255, 150, 60), tail, flame_tip, 5)
        pygame.draw.line(screen, (255, 244, 190), tail, flame_tip, 2)
        sprite = pygame.transform.rotozoom(
            build_rocket_surface(self.color), -math.degrees(self.angle), 0.9
        )
        screen.blit(sprite, sprite.get_rect(center=center))
        # показывает, что ракета захватила цель
        if self.target is not None and self.age < 900:
            pulse = 5 + int(2 * math.sin(time_ms * 0.04))
            pygame.draw.circle(screen, self.color, center, pulse + 7, 1)


# ============================================================
#  ПРОТИВНИКИ
# ============================================================

_missile_base = None
_enemy_plane_base = None


# ============================================================
#  ВРАЖЕСКИЕ САМОЛЁТЫ В ПРОФИЛЬ
# ============================================================

_ENEMY_ART = {}


def threat_skill(level, depth):
    """Мастерство пилотов противника 0..1: растёт с сектором и сложностью."""
    return clamp(0.12 + depth * 0.075 + (level - 1) * 0.14, 0.0, 1.0)


def enemy_side_art(key, colors, jet_style, width):
    """Силуэт противника сбоку: нос влево (летит навстречу игроку)."""
    art = _ENEMY_ART.get(key)
    if art is None:
        spec = {"style": jet_style, "plain": True}
        spec.update(colors or {})
        right, meta = build_side_plane(spec, width)
        nx, ny = meta["nozzle"]
        art = {
            "right": right,
            "left": pygame.transform.flip(right, True, False),
            "nozzle": (-nx, ny),            # для силуэта носом влево
            "rot": {},
        }
        _ENEMY_ART[key] = art
    return art


def enemy_rotated(art, left, deg):
    """Повёрнутый по тангажу кадр (кэшируется по 3°)."""
    cache_key = (left, deg)
    surf = art["rot"].get(cache_key)
    if surf is None:
        base = art["left"] if left else art["right"]
        angle = -deg if left else deg
        surf = pygame.transform.rotozoom(base, angle, 1.0) if deg else base
        art["rot"][cache_key] = surf
    return surf


def draw_jet_flame(target, x, y, angle, size, time_ms,
                   color_outer=(255, 130, 40), color_inner=(255, 245, 150)):
    """Факел форсажа в произвольном направлении angle (рад, куда бьёт струя)."""
    flicker = (0.75 + 0.18 * math.sin(time_ms * 0.045 + x * 0.3)
               + 0.07 * math.sin(time_ms * 0.11))
    length = max(8.0, size * (4.6 + 3.4 * flicker))
    half = max(2.0, size * 0.55)
    ca, sa = math.cos(angle), math.sin(angle)
    px, py = -sa, ca
    outer = [(x + px * half, y + py * half), (x - px * half, y - py * half),
             (x + ca * length, y + sa * length)]
    inner = [(x + px * half * 0.55, y + py * half * 0.55),
             (x - px * half * 0.55, y - py * half * 0.55),
             (x + ca * length * 0.55, y + sa * length * 0.55)]
    pygame.draw.polygon(target, color_outer, outer)
    pygame.draw.polygon(target, color_inner, inner)
    draw_glow(target, color_outer,
              (int(x + ca * length * 0.35), int(y + sa * length * 0.35)),
              int(14 + size * 1.2))


class Missile:
    """Крылатая ракета. С 3-го сектора довольно точно доворачивает на цель,
    дальше — всё резче. Нос всегда смотрит по вектору скорости."""

    _rot = {}

    def __init__(self, level, map_index):
        global _missile_base
        if _missile_base is None:
            _missile_base = build_missile_surface()
        self.surf = _missile_base
        self.x = float(WIDTH + random.randint(60, 180))
        self.y = float(random.randint(50, HEIGHT - 50))
        self.rect = self.surf.get_rect(center=(int(self.x), int(self.y)))
        self.speed = random.uniform(3.6, 5.4) + level * 0.45 + min(30, map_index) * 0.25
        depth = max(0, map_index)
        self.track = 0.0 if depth < 2 else min(1.6, 0.25 + 0.12 * (depth - 2) + level * 0.08)
        self.heading = math.pi
        self.dead = False
        self.trail_timer = 0.0
        self.smoke_phase = random.random() * TAU
        self._last_center = self.rect.center

    def _image(self):
        deg = int(round(math.degrees(math.atan2(-math.sin(self.heading),
                                                -math.cos(self.heading))) / 3.0)) * 3
        img = Missile._rot.get(deg)
        if img is None:
            img = pygame.transform.rotozoom(self.surf, -deg, 1.0) if deg else self.surf
            Missile._rot[deg] = img
        return img

    def update(self, dt, game):
        f = dt / 16.67
        if self.rect.center != self._last_center:
            self.x, self.y = float(self.rect.centerx), float(self.rect.centery)
        if self.track > 0 and game.player_alive():
            px, py = game.player.rect.center
            if self.x > px + 90:           # развернуться назад ракета не может
                desired = math.atan2(py - self.y, px - self.x)
                diff = (desired - self.heading + math.pi) % TAU - math.pi
                step = self.track * dt / 1000.0
                self.heading += clamp(diff, -step, step)
                p = math.atan2(-math.sin(self.heading), -math.cos(self.heading))
                p = clamp(p, -0.6, 0.6)
                self.heading = math.atan2(-math.sin(p), -math.cos(p))
        else:
            self.heading += math.sin(game.anim_time * 0.002 + self.smoke_phase) * 0.002 * f
        self.x += math.cos(self.heading) * self.speed * f
        self.y += math.sin(self.heading) * self.speed * f
        img = self._image()
        self.rect = img.get_rect(center=(int(self.x), int(self.y)))
        self._last_center = self.rect.center
        if self.rect.right < -40 or self.y < -60 or self.y > HEIGHT + 60:
            self.dead = True
            return
        self.trail_timer -= dt
        if self.trail_timer <= 0:
            back = self.heading + math.pi
            half = self.surf.get_width() * 0.5
            tx = self.x + math.cos(back) * half
            ty = self.y + math.sin(back) * half
            game.add_particle(
                tx + random.randint(-3, 3), ty + random.randint(-3, 3),
                math.cos(back) * random.uniform(0.3, 1.6), random.uniform(-0.3, 0.3),
                random.randint(160, 280), (255, 150, 60), random.randint(3, 7),
            )
            game.add_particle(
                tx, ty, math.cos(back) * random.uniform(0.2, 1.0), random.uniform(-0.2, 0.2),
                random.randint(350, 650), (95, 90, 100), random.randint(8, 14),
                kind="smoke", gravity=-0.02,
            )
            self.trail_timer = 45

    def draw(self, screen, ox, oy, time_ms):
        img = self._image()
        back = self.heading + math.pi
        half = self.surf.get_width() * 0.5 - 3
        draw_jet_flame(screen, self.x + ox + math.cos(back) * half,
                       self.y + oy + math.sin(back) * half, back, 3.4, time_ms,
                       (255, 160, 60), (255, 244, 170))
        screen.blit(img, img.get_rect(center=(int(self.x + ox), int(self.y + oy))))


class Fighter:
    """Вражеский истребитель — реальные модели ВВС со своим оружием."""

    _surf_cache = {}
    _label_cache = {}
    _TWIN_ENGINE = {
        "mig29", "f15", "su35", "su57", "f22",
        "mig31", "f14", "rafale", "typhoon", "j20", "su34",
    }
    _SHORT_NAME = {
        "mig29": "МиГ-29", "f15": "F-15E", "su35": "Су-35С",
        "su57": "Су-57", "f22": "F-22", "f35": "F-35A",
        "f16": "F-16C", "mig31": "МиГ-31", "f14": "F-14B",
        "rafale": "RAFALE", "typhoon": "TYPHOON", "j20": "J-20",
        "gripen": "JAS-39", "su34": "Су-34",
    }
    VARIANTS = (
        {
            "id": "mig29", "name": "МиГ-29 «ФУЛЬКРУМ»",
            "title": "МиГ-29 «ФУЛЬКРУМ»",
            "color": (255, 168, 110), "style": "tracer",
            "shots": 2, "spread": 0.07, "radius": 5,
            "speed": 5.8, "fire": (1900, 2600), "scale": 0.98,
            "jet_style": "mig29", "weight": 34, "growth": -0.30,
            "colors": {
                "body": (154, 162, 170), "wing": (112, 122, 132),
                "dark": (44, 48, 56), "accent": (255, 150, 80),
                "glass": (152, 224, 255),
            },
            "flame": (255, 158, 92),
        },
        {
            "id": "f15", "name": "F-15E «STRIKE EAGLE»",
            "title": "F-15E «STRIKE EAGLE»",
            "color": (255, 150, 80), "style": "shell",
            "shots": 3, "spread": 0.14, "radius": 6,
            "speed": 4.2, "fire": (2300, 3200), "scale": 1.10,
            "jet_style": "f15", "weight": 30, "growth": -0.25,
            "colors": {
                "body": (138, 146, 124), "wing": (98, 106, 84),
                "dark": (42, 46, 34), "accent": (255, 160, 80),
                "glass": (214, 242, 210),
            },
            "flame": (255, 150, 70),
        },
        {
            "id": "su35", "name": "Су-35С «ФЛАНКЕР-Э»",
            "title": "Су-35С «ФЛАНКЕР-Э»",
            "color": (255, 118, 96), "style": "heavy",
            "shots": 3, "spread": 0.18, "radius": 6,
            "speed": 4.4, "fire": (2400, 3300), "scale": 1.04,
            "jet_style": "su35", "weight": 24, "growth": 0.05,
            "colors": {
                "body": (144, 158, 176), "wing": (104, 118, 138),
                "dark": (38, 46, 60), "accent": (230, 92, 84),
                "glass": (168, 232, 255),
            },
            "flame": (255, 140, 90),
        },
        {
            "id": "su57", "name": "Су-57 «ФЕЛОН»",
            "title": "Су-57 «ФЕЛОН»",
            "color": (140, 200, 255), "style": "needle",
            "shots": 2, "spread": 0.05, "radius": 4,
            "speed": 5.2, "fire": (2000, 2700), "scale": 1.0,
            "jet_style": "su57", "weight": 4, "growth": 0.40,
            "min_sector": 4, "homing": 0.008,
            "colors": {
                "body": (118, 128, 146), "wing": (86, 96, 114),
                "dark": (32, 38, 50), "accent": (120, 198, 255),
                "glass": (196, 240, 255),
            },
            "flame": (110, 190, 255),
        },
        {
            "id": "f22", "name": "F-22 «РАПТОР»",
            "title": "F-22 «РАПТОР»",
            "color": (160, 230, 255), "style": "needle",
            "shots": 1, "spread": 0.0, "radius": 4,
            "speed": 5.6, "fire": (1900, 2500), "scale": 1.0,
            "jet_style": "f22", "weight": 4, "growth": 0.38,
            "min_sector": 5, "homing": 0.014,
            "colors": {
                "body": (124, 134, 148), "wing": (92, 100, 112),
                "dark": (34, 38, 46), "accent": (120, 190, 235),
                "glass": (180, 226, 255),
            },
            "flame": (120, 196, 255),
        },
        {
            "id": "f35", "name": "F-35A «LIGHTNING II»",
            "title": "F-35A «LIGHTNING II»",
            "color": (150, 255, 180), "style": "pulse",
            "shots": 2, "spread": 0.08, "radius": 5,
            "speed": 4.8, "fire": (1800, 2600), "scale": 0.98,
            "jet_style": "f35", "weight": 6, "growth": 0.35,
            "min_sector": 2,
            "colors": {
                "body": (110, 122, 134), "wing": (80, 92, 106),
                "dark": (30, 38, 48), "accent": (120, 255, 180),
                "glass": (200, 255, 235),
            },
            "flame": (110, 255, 170),
        },
        {
            "id": "f16", "name": "F-16C «FIGHTING FALCON»",
            "title": "F-16C «FIGHTING FALCON»",
            "color": (255, 190, 120), "style": "tracer",
            "shots": 2, "spread": 0.045, "radius": 4,
            "speed": 6.1, "fire": (1500, 2100), "scale": 0.88,
            "jet_style": "f16", "weight": 26, "growth": 0.02,
            "min_sector": 1,
            "colors": {
                "body": (168, 176, 186), "wing": (120, 128, 140),
                "dark": (40, 44, 52), "accent": (230, 76, 72),
                "glass": (170, 230, 255),
            },
            "flame": (255, 165, 90),
        },
        {
            "id": "mig31", "name": "МиГ-31 «FOXHOUND»",
            "title": "МиГ-31 «FOXHOUND»",
            "color": (255, 132, 92), "style": "heavy",
            "shots": 2, "spread": 0.04, "radius": 7,
            "speed": 6.3, "fire": (2600, 3400), "scale": 1.14,
            "jet_style": "mig31", "weight": 14, "growth": 0.10,
            "min_sector": 3,
            "colors": {
                "body": (168, 176, 190), "wing": (118, 128, 144),
                "dark": (40, 48, 62), "accent": (225, 90, 80),
                "glass": (170, 225, 255),
            },
            "flame": (255, 150, 80),
        },
        {
            "id": "f14", "name": "F-14B «TOMCAT»",
            "title": "F-14B «TOMCAT»",
            "color": (255, 140, 88), "style": "shell",
            "shots": 3, "spread": 0.20, "radius": 6,
            "speed": 4.0, "fire": (2500, 3400), "scale": 1.12,
            "jet_style": "f14", "weight": 12, "growth": 0.12,
            "min_sector": 4,
            "colors": {
                "body": (150, 158, 168), "wing": (108, 116, 128),
                "dark": (38, 44, 52), "accent": (220, 80, 70),
                "glass": (160, 225, 255),
            },
            "flame": (255, 140, 80),
        },
        {
            "id": "rafale", "name": "Dassault «RAFALE»",
            "title": "Dassault «RAFALE»",
            "color": (140, 205, 255), "style": "pulse",
            "shots": 2, "spread": 0.10, "radius": 5,
            "speed": 5.0, "fire": (2100, 2900), "scale": 1.0,
            "jet_style": "rafale", "weight": 16, "growth": 0.20,
            "min_sector": 5, "homing": 0.006,
            "colors": {
                "body": (120, 128, 142), "wing": (88, 96, 110),
                "dark": (30, 36, 46), "accent": (245, 170, 90),
                "glass": (182, 232, 255),
            },
            "flame": (255, 170, 100),
        },
        {
            "id": "typhoon", "name": "Eurofighter «TYPHOON»",
            "title": "Eurofighter «TYPHOON»",
            "color": (120, 220, 255), "style": "needle",
            "shots": 2, "spread": 0.06, "radius": 4,
            "speed": 5.4, "fire": (2200, 3000), "scale": 1.02,
            "jet_style": "typhoon", "weight": 15, "growth": 0.22,
            "min_sector": 5, "homing": 0.010,
            "colors": {
                "body": (138, 146, 158), "wing": (100, 110, 122),
                "dark": (36, 42, 52), "accent": (120, 220, 255),
                "glass": (180, 235, 255),
            },
            "flame": (120, 210, 255),
        },
        {
            "id": "j20", "name": "Chengdu J-20 «MIGHTY DRAGON»",
            "title": "Chengdu J-20 «MIGHTY DRAGON»",
            "color": (255, 190, 90), "style": "plasma",
            "shots": 2, "spread": 0.05, "radius": 6,
            "speed": 4.8, "fire": (2000, 2800), "scale": 1.06,
            "jet_style": "j20", "weight": 10, "growth": 0.42,
            "min_sector": 7, "homing": 0.012,
            "colors": {
                "body": (96, 104, 118), "wing": (70, 78, 92),
                "dark": (26, 30, 40), "accent": (255, 190, 90),
                "glass": (200, 240, 255),
            },
            "flame": (255, 180, 100),
        },
        {
            "id": "gripen", "name": "Saab JAS-39 «GRIPEN»",
            "title": "Saab JAS-39 «GRIPEN»",
            "color": (250, 214, 80), "style": "tracer",
            "shots": 2, "spread": 0.06, "radius": 4,
            "speed": 5.2, "fire": (1400, 2000), "scale": 0.90,
            "jet_style": "gripen", "weight": 12, "growth": 0.32,
            "min_sector": 6,
            "colors": {
                "body": (120, 136, 150), "wing": (88, 104, 120),
                "dark": (32, 40, 50), "accent": (250, 214, 80),
                "glass": (190, 240, 255),
            },
            "flame": (255, 200, 90),
        },
        {
            "id": "su34", "name": "Су-34 «FULLBACK»",
            "title": "Су-34 «FULLBACK»",
            "color": (255, 120, 90), "style": "shell",
            "shots": 3, "spread": 0.16, "radius": 7,
            "speed": 3.8, "fire": (2600, 3500), "scale": 1.16,
            "jet_style": "su34", "weight": 9, "growth": 0.30,
            "min_sector": 8,
            "colors": {
                "body": (118, 126, 100), "wing": (86, 94, 72),
                "dark": (34, 40, 30), "accent": (240, 120, 90),
                "glass": (210, 240, 220),
            },
            "flame": (255, 150, 80),
        },
    )

    # ---------- лётные характеристики и ИИ ----------

    def __init__(self, level, map_index, leader=None, slot=(0, 0)):
        depth = max(0, map_index)
        self.depth = depth
        if leader is not None:
            self.variant = leader.variant
        else:
            available = [v for v in self.VARIANTS
                         if depth >= v.get("min_sector", 0)]
            weights = [max(1.0, v.get("weight", 20)
                           + v.get("growth", 0.0) * min(40, depth))
                       for v in available]
            self.variant = random.choices(available, weights=weights, k=1)[0]
        self.key = self.variant["id"]
        self.art = enemy_side_art(
            self.key, self.variant["colors"],
            self.variant.get("jet_style", "su35"),
            int(150 * self.variant.get("scale", 1.0)),
        )
        self.surf = self.art["left"]

        # мастерство пилота растёт с каждым сектором и со сложностью
        self.skill = threat_skill(level, depth)
        self.cruise = (random.uniform(2.0, 2.9) + level * 0.35
                       + min(24, depth) * 0.15
                       + self.variant["speed"] * 0.35)
        self.speed = self.cruise
        self.turn_rate = 0.85 + 1.75 * self.skill          # рад/с
        self.max_pitch = math.radians(30 + 20 * self.skill)

        if leader is not None:
            self.x = leader.x + slot[0]
            self.y = clamp(leader.y + slot[1], 50, HEIGHT - 70)
        else:
            self.x = float(WIDTH + random.randint(80, 220))
            self.y = float(random.randint(85, HEIGHT - 110))
        self.heading = math.pi + random.uniform(-0.08, 0.08)
        self.leader = leader
        self.slot = slot

        self.state = "attack"
        self.reversal = (depth >= 4 and leader is None
                         and random.random() < min(0.6, 0.12 * (depth - 3)))
        self.reversed = False
        self.reverse_dir = 1
        self.break_target = None

        self.fire_timer = random.randint(700, 1600)
        self.burst_left = 0
        self.burst_gap = 0.0
        self.jink_timer = 0.0
        self.jink_dir = 0

        self.max_hp = (1 + min(5, depth // 3)
                       + (1 if level >= 3 and depth >= 2 else 0))
        self.hp = self.max_hp
        self.hit_flash = 0.0

        self.dead = False
        self.trail_timer = 0.0
        self.age = 0.0
        self._p_last = None
        self._p_vel = (0.0, 0.0)
        self._draw_cache = None
        self.rect = self.surf.get_rect(center=(int(self.x), int(self.y)))
        self._last_center = self.rect.center

    # ---- служебное ----

    def hit(self, damage):
        self.hp -= int(damage)
        self.hit_flash = 110.0
        return self.hp <= 0

    def facing_left(self):
        return math.cos(self.heading) < 0

    def pitch(self):
        """Угол тангажа (рад): + нос вверх, независимо от направления."""
        c, s = math.cos(self.heading), math.sin(self.heading)
        return math.atan2(-s, -c) if c < 0 else math.atan2(-s, c)

    def _heading_from_pitch(self, p, left):
        return math.atan2(-math.sin(p), -math.cos(p) if left else math.cos(p))

    def _sprite(self):
        left = self.facing_left()
        deg = math.degrees(self.pitch())
        q = int(round(deg / 3.0)) * 3
        q = int(clamp(q, -90, 90))
        return enemy_rotated(self.art, left, q), left, q

    def nose_point(self):
        half = self.art["left"].get_width() * 0.47
        return (self.x + math.cos(self.heading) * half,
                self.y + math.sin(self.heading) * half)

    def nozzle_point(self, left, q):
        nx, ny = self.art["nozzle"]
        if not left:
            nx = -nx
        a = math.radians(-q if left else q)
        return (self.x + nx * math.cos(a) + ny * math.sin(a),
                self.y - nx * math.sin(a) + ny * math.cos(a))

    def _track_player(self, game, f):
        px, py = game.player.rect.center
        if self._p_last is not None and f > 0:
            vx = (px - self._p_last[0]) / f
            vy = (py - self._p_last[1]) / f
            k = 0.2
            self._p_vel = (self._p_vel[0] + (vx - self._p_vel[0]) * k,
                           self._p_vel[1] + (vy - self._p_vel[1]) * k)
        self._p_last = (px, py)
        return px, py

    def _threatened(self, game):
        """Летят ли прямо в нас пули игрока (для противоракетного манёвра)."""
        ahead = -1 if self.facing_left() else 1
        for bullet in game.player_bullets:
            dx = (bullet.rect.centerx - self.x) * -ahead
            if 0 < dx < 280 and abs(bullet.rect.centery - self.y) < 30:
                return True
        return False

    # ---- кадр ----

    def update(self, dt, game):
        f = dt / 16.67
        secs = dt / 1000.0
        self.age += dt
        self.hit_flash = max(0.0, self.hit_flash - dt)
        if self.rect.center != self._last_center:      # перенос извне
            self.x, self.y = float(self.rect.centerx), float(self.rect.centery)

        alive = game.player_alive()
        if alive:
            px, py = self._track_player(game, f)
        else:
            px, py = (-400, self.y)
        left = self.facing_left()

        # ---------- смена тактики ----------
        if self.state == "attack":
            passed = (self.x < px + 150) if left else (self.x > px - 150)
            if passed or not alive:
                if self.reversal and not self.reversed and left and alive:
                    self.state = "reverse"
                    # горка (иммельман) из нижней половины, переворот вниз — из верхней
                    self.reverse_dir = 1 if self.y > HEIGHT * 0.45 else -1
                else:
                    self.state = "break"
                    away = -1 if self.y < py else 1
                    if self.y < 110:
                        away = 1
                    elif self.y > HEIGHT - 130:
                        away = -1
                    self.break_target = (-1 if left else 1, away)

        # ---------- желаемый курс ----------
        turn = self.turn_rate
        throttle = self.cruise
        desired = None
        free_turn = False

        if self.state == "reverse":
            free_turn = True
            turn = self.turn_rate * 1.25 + 0.6
            throttle = self.cruise * 1.1
            self.heading += self.reverse_dir * turn * secs
            if math.cos(self.heading) > 0.9 and math.sin(self.heading) * self.reverse_dir < 0.45:
                self.reversed = True
                self.state = "attack"
                self.fire_timer = min(self.fire_timer, 500)
        elif self.state == "break":
            sx, sy = self.break_target
            desired = math.atan2(sy * 0.75, sx)
            throttle = self.cruise * 1.35          # форсаж на выходе
        else:
            leader = self.leader
            if leader is not None and (leader.dead or leader.state != "attack"):
                self.leader = leader = None
            if leader is not None:
                # держим место в строю за ведущим
                lx = leader.x + self.slot[0] + math.cos(leader.heading) * 120
                ly = leader.y + self.slot[1] + math.sin(leader.heading) * 120
                desired = math.atan2(ly - self.y, lx - self.x)
                gap = (self.x - (leader.x + self.slot[0])) * (-1 if left else 1)
                throttle = leader.speed * (1.0 + clamp(gap / 300.0, -0.25, 0.35))
            else:
                # перехват с упреждением: чем опытнее пилот, тем точнее
                dist = math.hypot(px - self.x, py - self.y)
                t = dist / 6.0
                lead = self.skill * 0.9
                ax = px + self._p_vel[0] * t * lead
                ay = py + self._p_vel[1] * t * lead
                desired = math.atan2(ay - self.y, ax - self.x)

            # уклонение от очереди игрока
            self.jink_timer = max(0.0, self.jink_timer - dt)
            if (self.jink_timer <= 0 and self.skill > 0.3 and alive
                    and random.random() < self.skill * 0.08 * f
                    and self._threatened(game)):
                self.jink_timer = 380 + 260 * self.skill
                self.jink_dir = random.choice((-1, 1))
            if self.jink_timer > 0 and desired is not None:
                desired = self.heading + self.jink_dir * 1.2
                turn *= 1.7

        if desired is not None:
            # не врезаться в землю и не уходить за верх экрана
            if self.y > HEIGHT - 80:
                desired = math.atan2(-0.6, -1 if left else 1)
            elif self.y < 55:
                desired = math.atan2(0.6, -1 if left else 1)
            diff = (desired - self.heading + math.pi) % TAU - math.pi
            step = turn * secs
            self.heading += clamp(diff, -step, step)

        if not free_turn:
            # ограничение тангажа: самолёт не встаёт свечкой в обычном полёте
            left = self.facing_left()
            p = clamp(self.pitch(), -self.max_pitch, self.max_pitch)
            self.heading = self._heading_from_pitch(p, left)

        # ---------- энергия: на горке теряем скорость, в пике разгоняемся ----------
        self.speed += math.sin(self.heading) * 0.05 * f
        self.speed += (throttle - self.speed) * 0.025 * f
        self.speed = clamp(self.speed, self.cruise * 0.55, self.cruise * 1.7)

        self.x += math.cos(self.heading) * self.speed * f
        self.y += math.sin(self.heading) * self.speed * f
        self.y = clamp(self.y, 24, HEIGHT - 40)

        surf, left, q = self._sprite()
        self._draw_cache = (surf, left, q)
        w, h = surf.get_size()
        self.rect = pygame.Rect(0, 0, int(w * 0.82), int(h * 0.8))
        self.rect.center = (int(self.x), int(self.y))
        self._last_center = self.rect.center

        if (self.x < -160 or self.x > WIDTH + 260
                or (self.x > WIDTH + 40 and not self.facing_left()
                    and self.age > 2000)):
            self.dead = True
            return

        # ---------- инверсионный дым за соплом ----------
        self.trail_timer -= dt
        if self.trail_timer <= 0:
            nx, ny = self.nozzle_point(left, q)
            back = self.heading + math.pi
            game.add_particle(
                nx, ny + random.uniform(-1.5, 1.5),
                math.cos(back) * random.uniform(0.4, 1.2),
                math.sin(back) * random.uniform(0.4, 1.2),
                random.randint(120, 220), self.variant["flame"],
                random.randint(3, 5),
            )
            if self.state == "break" or self.speed > self.cruise * 1.2:
                game.add_particle(
                    nx, ny, math.cos(back) * 0.4, math.sin(back) * 0.4,
                    random.randint(300, 520), (128, 130, 140),
                    random.randint(5, 8), kind="smoke", gravity=-0.01,
                )
            self.trail_timer = 60

        # ---------- огонь: только по курсу носа ----------
        if not alive or not (30 < self.x < WIDTH - 30):
            return
        to_player = math.atan2(py - self.y, px - self.x)
        err = abs((to_player - self.heading + math.pi) % TAU - math.pi)
        homing = self.variant.get("homing", 0.0)
        cone = 0.10 + 0.14 * self.skill + (0.30 if homing else 0.0)
        dist = math.hypot(px - self.x, py - self.y)

        self.fire_timer -= dt
        if self.burst_left > 0:
            self.burst_gap -= dt
            if self.burst_gap <= 0:
                self._volley(game, to_player)
                self.burst_left -= 1
                self.burst_gap = 120.0
        elif (self.fire_timer <= 0 and self.state == "attack"
              and err < cone and dist < 780):
            self.burst_left = 1 + int(self.skill * 2.6)
            self.burst_gap = 0.0
            low, high = self.variant["fire"]
            self.fire_timer = max(
                520, random.randint(low, high) * (1.15 - 0.55 * self.skill)
                - game.level * 120
            )

    def _volley(self, game, to_player):
        count = self.variant["shots"]
        spread = self.variant["spread"]
        # пушка смотрит по оси самолёта; опытный пилот чуть «доворачивает»
        diff = (to_player - self.heading + math.pi) % TAU - math.pi
        aim = self.heading + clamp(diff, -0.12, 0.12) * self.skill
        speed = (random.uniform(3.6, 4.8) + game.level * 0.4
                 + min(3.0, self.depth * 0.09))
        nose = self.nose_point()
        for i in range(count):
            offset = (i - (count - 1) / 2) * spread
            game.spawn_enemy_shot(
                nose, aim + offset, speed, self.variant["color"],
                radius=self.variant["radius"], style=self.variant["style"],
                homing=self.variant.get("homing", 0.0),
            )
        game.add_particle(nose[0], nose[1], 0, 0, 70, (255, 240, 200), 9)

    def draw(self, screen, ox, oy, time_ms):
        if self._draw_cache is None:
            self._draw_cache = self._sprite()
        surf, left, q = self._draw_cache
        center = (int(self.x + ox), int(self.y + oy))
        nx, ny = self.nozzle_point(left, q)
        boost = 1.35 if (self.state != "attack" or self.speed > self.cruise * 1.2) else 1.0
        draw_jet_flame(screen, nx + ox, ny + oy, self.heading + math.pi,
                       3.4 * boost, time_ms, self.variant["flame"],
                       (255, 240, 190))
        rect = surf.get_rect(center=center)
        screen.blit(surf, rect)
        if self.hit_flash > 0:
            draw_glow(screen, (255, 240, 210), center, 16)
        if self.max_hp > 1 and self.hp < self.max_hp:
            bar = pygame.Rect(0, 0, 40, 4)
            bar.midbottom = (center[0], rect.top - 2)
            pygame.draw.rect(screen, (20, 24, 30), bar)
            fill = bar.copy()
            fill.w = int(bar.w * max(0, self.hp) / self.max_hp)
            pygame.draw.rect(screen, (255, 110, 80), fill)
        # короткая бирка модели при входе в кадр — чтобы машины читались
        if self.age < 2600 and -40 < rect.x < WIDTH:
            name = self._SHORT_NAME.get(self.variant["id"], "")
            if name:
                label = self._label_cache.get(name)
                if label is None:
                    label = text_surf(name, 11, (228, 240, 255), bold=True)
                    self._label_cache[name] = label
                fade = clamp((2600 - self.age) / 700.0, 0.0, 1.0)
                label = with_alpha(label, int(220 * fade))
                screen.blit(label, label.get_rect(
                    midbottom=(rect.centerx, rect.top - 8)))


class SpaceBomber:
    """Космический бомбардировщик: живучий, с плазменными залпами."""

    _art = None
    _white = None

    def __init__(self, level, map_index):
        if SpaceBomber._art is None:
            SpaceBomber._art = build_space_bomber_surface()
            white = SpaceBomber._art.copy()
            white.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
            SpaceBomber._white = white
        self.surf = SpaceBomber._art
        self.max_hp = 8 + level * 2 + min(6, map_index + 2)
        self.hp = self.max_hp
        self.rect = self.surf.get_rect(
            center=(WIDTH + random.randint(140, 280),
                    random.randint(110, HEIGHT - 140))
        )
        self.base_y = self.rect.centery
        self.speed = (random.uniform(0.9, 1.4) + level * 0.08
                      + min(24, map_index) * 0.05)
        self.phase = random.random() * TAU
        self.fire_timer = random.randint(1400, 2400)
        self.dead = False
        self.hit_flash = 0.0
        self.engine_timer = 0.0
        self.age = 0.0

    def hit(self, damage):
        self.hp -= int(damage)
        self.hit_flash = 120.0
        if self.hp <= 0:
            self.dead = True
        return self.dead

    def update(self, dt, game):
        f = dt / 16.67
        self.age += dt
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.rect.x -= int(round(self.speed * f))
        self.phase += 0.016 * f
        self.rect.centery = int(clamp(
            self.base_y + math.sin(self.phase) * 48, 64, HEIGHT - 84
        ))
        if self.rect.right < -90:
            self.dead = True
            return

        self.engine_timer -= dt
        if self.engine_timer <= 0:
            for dy in (-20, 20):
                game.add_particle(
                    self.rect.right - 12, self.rect.centery + dy + random.randint(-3, 3),
                    random.uniform(0.5, 1.5), random.uniform(-0.25, 0.25),
                    random.randint(160, 300), (110, 220, 255),
                    random.randint(3, 7), kind="glow",
                )
            self.engine_timer = 55

        if self.rect.right < WIDTH - 80 and game.player_alive():
            self.fire_timer -= dt
            if self.fire_timer <= 0:
                px, py = game.player.rect.center
                base = math.atan2(py - self.rect.centery, px - self.rect.centerx)
                shots = 4 if self.hp < self.max_hp * 0.5 else 3
                for i in range(shots):
                    offset = (i - (shots - 1) / 2) * 0.13
                    game.spawn_enemy_shot(
                        self.rect.midleft, base + offset,
                        3.5 + game.level * 0.3,
                        (110, 210, 255), radius=6, style="plasma",
                    )
                if random.random() < 0.45:
                    game.spawn_enemy_shot(
                        self.rect.midleft, base,
                        2.4 + game.level * 0.1,
                        (214, 150, 255), radius=9,
                        homing=0.5, style="orb",
                    )
                self.fire_timer = max(
                    1300, random.randint(2200, 3000) - game.level * 130
                )

    def draw(self, screen, ox, oy, time_ms):
        rect = self.rect.move(ox, oy)
        draw_engine_flame(screen, rect.right - 8, rect.centery - 20, 6.0,
                          time_ms, direction=1,
                          color_outer=(90, 190, 255),
                          color_inner=(235, 255, 255))
        draw_engine_flame(screen, rect.right - 8, rect.centery + 20, 6.0,
                          time_ms, direction=1,
                          color_outer=(90, 190, 255),
                          color_inner=(235, 255, 255))
        draw_glow(screen, (90, 200, 255),
                  (rect.left + 46, rect.centery), 34)
        pulse = 0.5 + 0.5 * math.sin(time_ms * 0.005 + self.phase)
        pygame.draw.ellipse(
            screen, (90, 200, 255),
            rect.inflate(18, 18), max(1, int(1 + pulse))
        )
        surf = SpaceBomber._white if self.hit_flash > 0 else self.surf
        screen.blit(surf, rect)

        if self.hit_flash > 0:
            draw_glow(screen, (255, 255, 255), rect.center, 46)

        # полоска прочности
        if self.hp < self.max_hp:
            bar = pygame.Rect(rect.centerx - 52, rect.top - 14, 104, 7)
            pygame.draw.rect(screen, (10, 18, 30), bar, border_radius=4)
            fill_w = int(bar.w * clamp(self.hp / self.max_hp, 0.0, 1.0))
            if fill_w > 2:
                pygame.draw.rect(screen, (90, 205, 255),
                                 (bar.x, bar.y, fill_w, bar.h), border_radius=4)
            pygame.draw.rect(screen, (150, 200, 240), bar, 1, border_radius=4)


_asteroid_cache = {}


def build_asteroid_surface(size, seed):
    key = (size, seed)
    if key in _asteroid_cache:
        return _asteroid_cache[key]
    rng = random.Random(seed)
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    cx = cy = size // 2
    radius = size * 0.42
    points = []
    for i in range(12):
        angle = i * TAU / 12
        wobble = rng.uniform(0.72, 1.06)
        points.append((cx + math.cos(angle) * radius * wobble,
                       cy + math.sin(angle) * radius * wobble))
    pygame.draw.polygon(surf, (78, 72, 76), points)
    inner = []
    for i in range(12):
        angle = i * TAU / 12
        wobble = rng.uniform(0.48, 0.78)
        inner.append((cx + math.cos(angle) * radius * wobble,
                      cy + math.sin(angle) * radius * wobble))
    pygame.draw.polygon(surf, (116, 106, 108), inner)
    pygame.draw.lines(surf, (28, 24, 30), True, points, 2)
    # холодный блик от звёзд
    pygame.draw.lines(surf, (150, 176, 205), False, points[:5], 1)
    for _ in range(rng.randint(3, 6)):
        cr = rng.randint(max(2, size // 18), max(3, size // 8))
        x = rng.randint(cr + 3, size - cr - 3)
        y = rng.randint(cr + 3, size - cr - 3)
        pygame.draw.circle(surf, (42, 40, 46), (x, y), cr)
        pygame.draw.circle(surf, (104, 98, 104), (x, y), cr, 1)
        pygame.draw.circle(surf, (150, 144, 150), (x - cr // 3, y - cr // 3), max(1, cr // 3))
    for _ in range(8):
        x = rng.randint(4, size - 4)
        y = rng.randint(4, size - 4)
        pygame.draw.circle(surf, (130, 126, 132), (x, y), 1)
    _asteroid_cache[key] = surf
    return surf


class Asteroid:
    """Осколок космического мусора: можно сбить или протаранить."""

    def __init__(self, level, map_index):
        size = random.randint(34, 74)
        self.base = build_asteroid_surface(size, random.randint(1, 99999))
        self.rect = self.base.get_rect(
            center=(WIDTH + random.randint(40, 160),
                    random.randint(80, HEIGHT - 90))
        )
        self.speed = random.uniform(1.6, 3.4) + level * 0.05
        self.rot = random.uniform(0, 360)
        self.spin = random.uniform(-0.9, 0.9)
        self.drift = random.uniform(-0.3, 0.3)
        self.hp = 2 + level // 2
        self.dead = False
        self.dust_timer = 0.0

    def hit(self, damage):
        self.hp -= int(damage)
        if self.hp <= 0:
            self.dead = True
        return self.dead

    def update(self, dt, game):
        f = dt / 16.67
        self.rect.x -= int(round(self.speed * f))
        self.rect.y += int(round(self.drift * f))
        self.rot = (self.rot + self.spin * f) % 360
        if self.rect.right < -30:
            self.dead = True
            return
        self.dust_timer -= dt
        if self.dust_timer <= 0:
            game.add_particle(
                self.rect.centerx + random.randint(-8, 8),
                self.rect.centery + random.randint(-8, 8),
                random.uniform(0.2, 0.9), random.uniform(-0.2, 0.2),
                random.randint(150, 280), (120, 112, 120),
                random.randint(1, 3), kind="smoke",
            )
            self.dust_timer = random.randint(90, 190)

    def draw(self, screen, ox, oy, time_ms):
        img = pygame.transform.rotozoom(self.base, self.rot, 1.0)
        screen.blit(img, img.get_rect(center=(self.rect.centerx + ox,
                                              self.rect.centery + oy)))


# ---- новые типы врагов ----

def build_kamikaze_surface():
    """Реальный ударный самолёт сбоку с предупреждающей окраской: идёт на таран."""
    art = enemy_side_art(
        "kamikaze",
        {
            "body": (108, 96, 86), "wing": (78, 68, 60),
            "dark": (30, 26, 22), "accent": (232, 92, 64),
            "glass": (216, 238, 228),
        },
        "f15", 112,
    )
    base = art["left"]
    w, h = base.get_size()
    # косые предупреждающие полосы на фюзеляже (только по силуэту)
    stripes = pygame.Surface((w, h), pygame.SRCALPHA)
    for x in (int(w * 0.42), int(w * 0.50), int(w * 0.58)):
        pygame.draw.line(stripes, (236, 72, 52), (x, 0), (x + 8, h), 4)
    mask = base.copy()
    mask.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
    stripes.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    base.blit(stripes, (0, 0))
    art["rot"].clear()
    return base


def build_shield_drone_surface():
    surf = pygame.Surface((104, 76), pygame.SRCALPHA)
    hull = (46, 56, 76)
    light = (82, 98, 126)
    glass = (96, 220, 255)
    pygame.draw.ellipse(surf, (22, 28, 40), (8, 28, 88, 34))
    pygame.draw.ellipse(surf, hull, (10, 26, 84, 30))
    pygame.draw.ellipse(surf, light, (20, 30, 64, 18), 2)
    pygame.draw.ellipse(surf, (26, 34, 50), (34, 16, 36, 46))
    pygame.draw.ellipse(surf, light, (36, 18, 32, 42), 1)
    pygame.draw.circle(surf, (10, 18, 30), (52, 38), 14)
    pygame.draw.circle(surf, (40, 148, 190), (52, 38), 11)
    pygame.draw.circle(surf, glass, (52, 38), 7)
    pygame.draw.circle(surf, (235, 255, 255), (52, 38), 3)
    for side in (-1, 1):
        px = 22 if side < 0 else 82
        pygame.draw.ellipse(surf, hull, (px - 8, 24, 16, 9))
        pygame.draw.ellipse(surf, (18, 24, 36), (px - 4, 27, 8, 4))
        pygame.draw.circle(surf, (120, 255, 190), (px, 28), 2)
    for x in (28, 42, 62, 76):
        pygame.draw.line(surf, (70, 84, 108), (x, 32), (x + 2, 50), 1)
    pygame.draw.line(surf, (120, 235, 255), (40, 57), (64, 57), 1)
    return surf


def build_boss_mine_surface():
    surf = pygame.Surface((52, 52), pygame.SRCALPHA)
    cx = cy = 26
    for i in range(10):
        angle = i * TAU / 10
        x = cx + math.cos(angle) * 21
        y = cy + math.sin(angle) * 21
        pygame.draw.line(surf, (88, 82, 92), (cx, cy), (x, y), 3 if i % 2 == 0 else 2)
        pygame.draw.circle(surf, (200, 120, 90), (int(x), int(y)), 2)
    pygame.draw.circle(surf, (44, 38, 48), (cx, cy), 16)
    pygame.draw.circle(surf, (96, 88, 100), (cx, cy), 13)
    pygame.draw.circle(surf, (28, 24, 32), (cx, cy), 9)
    pygame.draw.circle(surf, (255, 122, 86), (cx, cy), 6)
    pygame.draw.circle(surf, (255, 224, 160), (cx, cy), 2)
    pygame.draw.circle(surf, (150, 140, 150), (cx - 5, cy - 5), 2)
    return surf


class Kamikaze:
    """Дрон-смертник: наводится на игрока и рассыпается осколками."""

    _art = None

    def __init__(self, level, map_index):
        if Kamikaze._art is None:
            Kamikaze._art = build_kamikaze_surface()
        self.surf = Kamikaze._art
        self.max_hp = 2 + min(4, map_index // 7)
        self.hp = self.max_hp
        self.rect = self.surf.get_rect(
            center=(WIDTH + random.randint(70, 180),
                    random.randint(80, HEIGHT - 90))
        )
        self.base_y = self.rect.centery
        self.speed = random.uniform(2.5, 3.2) + level * 0.2 + min(24, map_index) * 0.035
        self.phase = random.random() * TAU
        self.dead = False
        self.hit_flash = 0.0
        self.trail_timer = 0.0
        self.pitch = 0          # градусы, + нос вверх

    def _image(self):
        return enemy_rotated(_ENEMY_ART["kamikaze"], True, self.pitch)

    def hit(self, damage):
        self.hp -= int(damage)
        self.hit_flash = 120.0
        if self.hp <= 0:
            self.dead = True
        return self.dead

    def on_death(self, game):
        for i in range(7):
            angle = i * TAU / 7 + random.uniform(-0.12, 0.12)
            game.spawn_enemy_shot(
                self.rect.center, angle, 2.3 + game.level * 0.2,
                (255, 156, 84), radius=5, style="orb",
            )
        game.spawn_explosion(self.rect.center, 0.9, shake=False)

    def update(self, dt, game):
        f = dt / 16.67
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.rect.x -= int(round(self.speed * f))
        target_y = game.player.rect.centery if game.player_alive() else self.base_y
        steer = clamp((target_y - self.rect.centery) / 90.0, -1.0, 1.0)
        self.rect.y += int(round(steer * 2.6 * f))
        # нос смотрит по траектории пикирования/кабрирования
        climb = math.degrees(math.atan2(-steer * 2.6, self.speed))
        self.pitch = int(round(climb / 3.0)) * 3
        self.rect.y = clamp(self.rect.y, 26, HEIGHT - 56)
        if self.rect.right < -40:
            self.dead = True
            return

        self.trail_timer -= dt
        if self.trail_timer <= 0:
            game.add_particle(
                self.rect.right - 4, self.rect.centery + random.randint(-4, 4),
                random.uniform(0.6, 1.6), random.uniform(-0.3, 0.3),
                random.randint(150, 280), (255, 142, 76),
                random.randint(3, 6), kind="fire",
            )
            self.trail_timer = 45

    def draw(self, screen, ox, oy, time_ms):
        rect = self.rect.move(ox, oy)
        nx, ny = _ENEMY_ART["kamikaze"]["nozzle"]
        a = math.radians(-self.pitch)
        fx = rect.centerx + nx * math.cos(a) + ny * math.sin(a)
        fy = rect.centery - nx * math.sin(a) + ny * math.cos(a)
        draw_jet_flame(screen, fx, fy, math.radians(self.pitch),
                       4.0, time_ms, (255, 120, 60), (255, 236, 180))
        pulse = 0.5 + 0.5 * math.sin(time_ms * 0.02 + self.phase)
        draw_glow(screen, (255, 92, 64), rect.center, 10 + int(5 * pulse))
        surf = self._image()
        rect = surf.get_rect(center=rect.center)
        if self.hit_flash > 0 and int(time_ms / 55) % 2 == 0:
            surf = surf.copy()
            surf.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
        screen.blit(surf, rect)
        if self.hp < self.max_hp:
            bar = pygame.Rect(rect.centerx - 20, rect.top - 9, 40, 4)
            pygame.draw.rect(screen, (20, 14, 14), bar, border_radius=2)
            fill = int(bar.w * clamp(self.hp / self.max_hp, 0.0, 1.0))
            if fill > 1:
                pygame.draw.rect(screen, (255, 140, 80),
                                 (bar.x, bar.y, fill, bar.h), border_radius=2)


class ShieldDrone:
    """Тяжёлый дрон с энергощитом: сначала ломаем щит, потом корпус."""

    _art = None

    def __init__(self, level, map_index):
        if ShieldDrone._art is None:
            ShieldDrone._art = build_shield_drone_surface()
        self.surf = ShieldDrone._art
        self.max_hp = 5 + level + min(6, map_index // 2)
        self.hp = self.max_hp
        self.max_shield = 3 + level + min(4, map_index // 4)
        self.shield = self.max_shield
        self.rect = self.surf.get_rect(
            center=(WIDTH + random.randint(90, 210),
                    random.randint(100, HEIGHT - 110))
        )
        self.base_y = self.rect.centery
        self.speed = random.uniform(1.0, 1.6) + min(18, map_index) * 0.03
        self.phase = random.random() * TAU
        self.ring_angle = random.uniform(0, TAU)
        self.fire_timer = random.randint(1500, 2400)
        self.dead = False
        self.hit_flash = 0.0

    def hit(self, damage):
        damage = int(damage)
        self.hit_flash = 130.0
        if self.shield > 0:
            absorbed = min(self.shield, damage)
            self.shield -= absorbed
            damage -= absorbed
        if damage > 0:
            self.hp -= damage
        if self.hp <= 0:
            self.dead = True
        return self.dead

    def update(self, dt, game):
        f = dt / 16.67
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.rect.x -= int(round(self.speed * f))
        self.phase += 0.022 * f
        self.ring_angle += 0.045 * f
        self.rect.centery = int(clamp(
            self.base_y + math.sin(self.phase) * 34, 80, HEIGHT - 100
        ))
        if self.rect.right < -70:
            self.dead = True
            return

        if self.rect.right < WIDTH - 70 and game.player_alive():
            self.fire_timer -= dt
            if self.fire_timer <= 0:
                px, py = game.player.rect.center
                base = math.atan2(py - self.rect.centery, px - self.rect.centerx)
                for offset in (-0.09, 0.09):
                    game.spawn_enemy_shot(
                        self.rect.midleft, base + offset,
                        3.2 + game.level * 0.3, (120, 218, 255),
                        radius=6, style="plasma",
                    )
                self.fire_timer = random.randint(1900, 2700)

    def draw(self, screen, ox, oy, time_ms):
        rect = self.rect.move(ox, oy)
        center = rect.center
        draw_glow(screen, (90, 210, 255), center, 34)
        if self.shield > 0:
            ratio = clamp(self.shield / self.max_shield, 0.0, 1.0)
            radius = int(44 + 3 * math.sin(time_ms * 0.006 + self.phase))
            color = (110, 230, 255) if ratio > 0.35 else (255, 180, 110)
            for i in range(6):
                a1 = self.ring_angle + i * TAU / 6
                a2 = a1 + TAU / 12
                pygame.draw.arc(
                    screen, color,
                    (center[0] - radius, center[1] - radius,
                     radius * 2, radius * 2), -a2, -a1, 2,
                )
            pygame.draw.arc(
                screen, (220, 252, 255),
                (center[0] - radius - 4, center[1] - radius - 4,
                 (radius + 4) * 2, (radius + 4) * 2),
                -self.ring_angle, -self.ring_angle + 1.2, 1,
            )
        surf = self.surf
        if self.hit_flash > 0 and int(time_ms / 55) % 2 == 0:
            surf = self.surf.copy()
            surf.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
        screen.blit(surf, rect)
        total = self.max_hp + self.max_shield
        current = max(0, self.hp) + max(0, self.shield)
        if current < total:
            bar = pygame.Rect(rect.centerx - 32, rect.top - 12, 64, 5)
            pygame.draw.rect(screen, (12, 20, 32), bar, border_radius=3)
            fill = int(bar.w * clamp(current / total, 0.0, 1.0))
            if fill > 1:
                pygame.draw.rect(screen, (100, 220, 255),
                                 (bar.x, bar.y, fill, bar.h), border_radius=3)
            if self.shield > 0:
                shield_w = int(bar.w * clamp(self.shield / total, 0.0, 1.0))
                pygame.draw.rect(screen, (235, 255, 255),
                                 (bar.x, bar.y, max(1, shield_w), bar.h),
                                 border_radius=3)


class StealthFighter:
    """F-117 «Nighthawk»: на время исчезает с радаров и глаза.

    Цикл: видимый заход -> кладка на 30-50 секунд -> короткое окно охоты.
    В невидимости самолёт почти не двигается и не стреляет, но каждый
    третий-четвёртый удар слышен тихим «эхом» на месте цели.
    """

    _art = None
    _small_art = None
    _label = None

    def __init__(self, level, map_index):
        if StealthFighter._art is None:
            StealthFighter._art = enemy_side_art(
                "f117",
                {
                    "body": (44, 46, 58), "wing": (30, 32, 42),
                    "dark": (14, 16, 24), "accent": (168, 116, 255),
                    "glass": (196, 162, 255),
                },
                "f117", 150,
            )["left"]
            small = pygame.transform.smoothscale(
                StealthFighter._art,
                (max(1, int(StealthFighter._art.get_width() * 0.28)),
                 max(1, int(StealthFighter._art.get_height() * 0.28))),
            )
            StealthFighter._small_art = small
        if StealthFighter._label is None:
            StealthFighter._label = text_surf(
                "F-117 «NIGHTHAWK»", 11, (210, 186, 255), bold=True
            )

        self.surf = StealthFighter._art
        self.small = StealthFighter._small_art
        self.max_hp = 2 + map_index // 10
        self.hp = self.max_hp
        self.rect = self.surf.get_rect(
            center=(WIDTH + random.randint(90, 200),
                    random.randint(90, HEIGHT - 100))
        )
        self.base_y = self.rect.centery
        self.hover_x = random.randint(WIDTH - 430, WIDTH - 170)
        self.speed = (random.uniform(3.0, 3.7) + level * 0.25
                      + min(24, map_index) * 0.05)
        self.phase = random.random() * TAU
        self.fire_timer = random.randint(1500, 2400)
        self.dead = False
        self.hit_flash = 0.0
        self.age = 0.0
        self.visible = True
        self.cloak_timer = random.randint(6500, 9500)
        self.cloak_time = (random.randint(28000, 44000)
                           + min(12, map_index) * 700)
        self.cloak_flash = 0.0
        self.max_age = random.randint(70000, 100000)

    def hit(self, damage):
        self.hp -= int(damage)
        self.hit_flash = 120.0
        if self.hp <= 0:
            self.dead = True
        elif not self.visible:
            # попал по «невидимке» — она выдаёт себя и теряет кладку
            self.visible = True
            self.cloak_timer = 4200.0
            self.cloak_flash = 900.0
        return self.dead

    def _set_visible(self, visible, game):
        if visible == self.visible:
            return
        self.visible = visible
        self.cloak_flash = 700.0
        if visible:
            self.cloak_timer = random.randint(6500, 9500)
            self.fire_timer = min(self.fire_timer, 420)
            if -20 < self.rect.centerx < WIDTH + 20:
                game.texts.append(FloatingText(
                    (self.rect.centerx, self.rect.top - 18),
                    "ЦЕЛЬ ОТКРЫТА", (220, 196, 255), 14, 900,
                ))
        else:
            self.cloak_timer = self.cloak_time
            game.shockwaves.append(Shockwave(
                self.rect.center, max_radius=58, duration=420,
                color=(172, 124, 255), width=2, broken=True,
            ))
            if -20 < self.rect.centerx < WIDTH + 20:
                game.texts.append(FloatingText(
                    (self.rect.centerx, self.rect.top - 18),
                    "КОНТАКТ ПОТЕРЯН", (196, 156, 255), 14, 900,
                ))
            for _ in range(8):
                angle = random.uniform(0, TAU)
                game.add_particle(
                    self.rect.centerx, self.rect.centery,
                    math.cos(angle) * random.uniform(0.6, 2.2),
                    math.sin(angle) * random.uniform(0.6, 2.2),
                    random.randint(220, 420), (168, 124, 255),
                    random.randint(2, 4), kind="glow",
                )

    def update(self, dt, game):
        f = dt / 16.67
        self.age += dt
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.cloak_flash = max(0.0, self.cloak_flash - dt)

        self.cloak_timer -= dt
        if self.cloak_timer <= 0:
            self._set_visible(not self.visible, game)

        # в кладке аппарат почти не выдаёт себя и медленно патрулирует;
        # спустя минуту-полторы «призрак» уходит из зоны боя
        leaving = self.age > self.max_age
        if leaving:
            self.rect.x -= int(round(self.speed * 1.8 * f))
        elif self.visible:
            speed_factor = 1.0 if self.age < 2000 else 0.26
            self.rect.x -= int(round(self.speed * speed_factor * f))
            # не даём «призраку» уйти за левую кромку: он остаётся в зоне
            if self.rect.centerx < 150:
                self.rect.centerx = 150
        else:
            self.rect.x += int(round((self.hover_x - self.rect.x) * 0.015 * f))
        self.phase += (0.03 if self.visible else 0.012) * f
        self.rect.centery = int(clamp(
            self.base_y + math.sin(self.phase) * 62, 50, HEIGHT - 80
        ))
        if self.rect.right < -70:
            self.dead = True
            return

        if (self.visible and not leaving and self.rect.right < WIDTH - 50
                and game.player_alive()):
            self.fire_timer -= dt
            if self.fire_timer <= 0:
                px, py = game.player.rect.center
                base = math.atan2(py - self.rect.centery,
                                  px - self.rect.centerx)
                for offset in (-0.05, 0.05):
                    game.spawn_enemy_shot(
                        self.rect.midleft, base + offset,
                        4.2 + game.level * 0.3, (206, 148, 255),
                        radius=4, style="needle", homing=0.012,
                    )
                self.fire_timer = random.randint(1500, 2200)

    def draw(self, screen, ox, oy, time_ms):
        rect = self.rect.move(ox, oy)
        if self.visible or self.hit_flash > 0:
            nx, ny = _ENEMY_ART["f117"]["nozzle"]
            draw_engine_flame(screen, rect.centerx + nx, rect.centery + ny, 2.6,
                              time_ms, direction=1,
                              color_outer=(160, 110, 255),
                              color_inner=(232, 220, 255))
            draw_glow(screen, (162, 112, 255), rect.center, 18)
            self.surf.set_alpha(255)
            screen.blit(self.surf, rect)
            self.surf.set_alpha(None)
            if self.cloak_flash > 0:
                draw_glow(screen, (210, 176, 255), rect.center,
                          int(22 + self.cloak_flash / 40))
            pygame.draw.circle(screen, (205, 158, 255),
                               (rect.right - 20, rect.top + 4), 2)
            screen.blit(StealthFighter._label, StealthFighter._label.get_rect(
                midbottom=(rect.centerx, rect.top - 6)))
            return

        # переход в невидимость: силуэт сжимается и гаснет
        if self.cloak_flash > 0:
            t = clamp(self.cloak_flash / 700.0, 0.0, 1.0)
            scale = 0.28 + 0.72 * t
            body = pygame.transform.smoothscale(
                self.surf,
                (max(1, int(self.surf.get_width() * scale)),
                 max(1, int(self.surf.get_height() * scale))),
            )
            body.set_alpha(int(240 * t))
            screen.blit(body, body.get_rect(center=rect.center))
            draw_glow(screen, (172, 128, 255), rect.center,
                      int(10 + 16 * t))
            return

        # полная невидимость: раз в 2.6 секунды короткое «эхо» радара
        ping = (time_ms + self.phase * 900) % 2600
        if ping < 360:
            t = 1.0 - ping / 360.0
            echo_alpha = int(18 + 38 * t)
            echo = pygame.Surface((52, 52), pygame.SRCALPHA)
            pygame.draw.circle(echo, (168, 124, 255, echo_alpha),
                               (26, 26), int(8 + 12 * (1 - t)), 1)
            pygame.draw.circle(echo, (220, 190, 255, echo_alpha // 2),
                               (26, 26), int(3 + 4 * (1 - t)))
            screen.blit(echo, echo.get_rect(center=rect.center))
            self.small.set_alpha(int(28 + 30 * t))
            screen.blit(self.small, self.small.get_rect(center=rect.center))
            self.small.set_alpha(None)


class ShrinkingFighter:
    """YF-23 «Black Widow II» — истребитель-фантом.

    Цикл: короткий видимый заход, затем машина складывается в точку —
    силуэт уменьшается и растворяется — и исчезает на 38-58 секунд.
    Возвращается в другом месте с вспышкой и сразу открывает огонь.
    Пока аппарат прозрачен, попасть в него нельзя.
    """

    _art = None
    _label = None

    def __init__(self, level, map_index):
        if ShrinkingFighter._art is None:
            ShrinkingFighter._art = enemy_side_art(
                "yf23",
                {
                    "body": (74, 82, 98), "wing": (54, 62, 78),
                    "dark": (20, 24, 34), "accent": (104, 220, 255),
                    "glass": (176, 236, 255),
                },
                "yf23", 160,
            )["left"]
        if ShrinkingFighter._label is None:
            ShrinkingFighter._label = text_surf(
                "YF-23 «BLACK WIDOW II»", 11, (150, 230, 255), bold=True
            )

        self.surf = ShrinkingFighter._art
        self.max_hp = 3 + map_index // 12
        self.hp = self.max_hp
        self.rect = self.surf.get_rect(
            center=(WIDTH + random.randint(90, 210),
                    random.randint(90, HEIGHT - 100))
        )
        self.base_y = self.rect.centery
        self.hover_x = random.randint(WIDTH - 430, WIDTH - 170)
        self.hover_y = self.base_y
        self.speed = (random.uniform(4.0, 4.8) + level * 0.3
                      + min(24, map_index) * 0.06)
        self.phase = random.random() * TAU
        self.fire_timer = random.randint(1400, 2300)
        self.dead = False
        self.hit_flash = 0.0
        self.age = 0.0
        self.state = "visible"
        self.state_timer = random.randint(5200, 8000)
        self.cloak_time = (random.randint(42000, 60000)
                           + min(10, map_index) * 800)
        self.max_age = random.randint(95000, 130000)
        self.scale = 1.0
        self.alpha = 255
        self.intangible = False
        self.reveal_flash = 0.0

    def _set_state(self, state, game):
        self.state = state
        if state == "hiding":
            self.state_timer = 850.0
            self.intangible = True
            game.shockwaves.append(Shockwave(
                self.rect.center, max_radius=66, duration=460,
                color=(110, 220, 255), width=2, broken=True,
            ))
            for _ in range(10):
                angle = random.uniform(0, TAU)
                game.add_particle(
                    self.rect.centerx, self.rect.centery,
                    math.cos(angle) * random.uniform(0.4, 2.6),
                    math.sin(angle) * random.uniform(0.4, 2.6),
                    random.randint(220, 430), (120, 220, 255),
                    random.randint(2, 4), kind="glow",
                )
            if -20 < self.rect.centerx < WIDTH + 20:
                game.texts.append(FloatingText(
                    (self.rect.centerx, self.rect.top - 18),
                    "КОНТАКТ ПОТЕРЯН", (150, 226, 255), 14, 900,
                ))
        elif state == "hidden":
            self.state_timer = self.cloak_time
            self.scale = 0.0
            self.alpha = 0
        elif state == "revealing":
            self.state_timer = 780.0
            new_x = random.randint(int(WIDTH * 0.56), WIDTH - 150)
            new_y = random.randint(80, HEIGHT - 95)
            self.rect.center = (new_x, new_y)
            self.base_y = new_y
            self.hover_x = new_x
            self.hover_y = new_y
            self.phase = random.random() * TAU
            self.scale = 0.16
            self.alpha = 0
            self.intangible = True
            self.fire_timer = 520.0
            self.reveal_flash = 900.0
            game.shockwaves.append(Shockwave(
                self.rect.center, max_radius=82, duration=520,
                color=(150, 235, 255), width=3, broken=True,
            ))
            for _ in range(14):
                angle = random.uniform(0, TAU)
                game.add_particle(
                    self.rect.centerx, self.rect.centery,
                    math.cos(angle) * random.uniform(0.8, 3.4),
                    math.sin(angle) * random.uniform(0.8, 3.4),
                    random.randint(260, 520), (170, 240, 255),
                    random.randint(2, 5), kind="glow",
                )
            if -20 < self.rect.centerx < WIDTH + 20:
                game.texts.append(FloatingText(
                    (self.rect.centerx, self.rect.top - 18),
                    "ФАНТОМ ОБНАРУЖЕН", (170, 240, 255), 14, 900,
                ))
        elif state == "visible":
            self.state_timer = random.randint(5200, 8000)
            self.scale = 1.0
            self.alpha = 255
            self.intangible = False
            self.fire_timer = min(self.fire_timer, 380.0)

    def hit(self, damage):
        self.hp -= int(damage)
        self.hit_flash = 120.0
        if self.hp <= 0:
            self.dead = True
        return self.dead

    def update(self, dt, game):
        f = dt / 16.67
        self.age += dt
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.reveal_flash = max(0.0, self.reveal_flash - dt)
        self.state_timer -= dt

        if self.state == "hiding":
            t = 1.0 - clamp(self.state_timer / 850.0, 0.0, 1.0)
            self.scale = 1.0 - 0.84 * t
            self.alpha = int(255 * (1.0 - t) ** 0.85)
            if self.state_timer <= 0:
                self._set_state("hidden", game)
        elif self.state == "hidden":
            if self.state_timer <= 0:
                self._set_state("revealing", game)
        elif self.state == "revealing":
            t = 1.0 - clamp(self.state_timer / 780.0, 0.0, 1.0)
            self.scale = 0.16 + 0.84 * t
            self.alpha = int(255 * t)
            if self.state_timer <= 0:
                self._set_state("visible", game)
        elif self.state == "visible" and self.state_timer <= 0:
            self._set_state("hiding", game)

        leaving = self.age > self.max_age
        if leaving:
            self.rect.x -= int(round(self.speed * 2.0 * f))
        elif self.state in ("visible", "revealing"):
            if self.rect.centerx > self.hover_x:
                self.rect.x -= int(round(self.speed * 0.40 * f))
            else:
                self.rect.x += int(round((self.hover_x - self.rect.x) * 0.012 * f))
        elif self.state == "hidden":
            # под невидимостью аппарат незаметно смещается в новую точку
            self.rect.x += int(round((self.hover_x - self.rect.x) * 0.006 * f))
            self.rect.y += int(round((self.hover_y - self.rect.y) * 0.006 * f))

        if self.state in ("visible", "revealing"):
            self.phase += 0.032 * f
            self.rect.centery = int(clamp(
                self.base_y + math.sin(self.phase) * 48, 46, HEIGHT - 74
            ))
        if self.rect.right < -80:
            self.dead = True
            return

        if (self.state == "visible" and not leaving
                and self.rect.right < WIDTH - 50 and game.player_alive()):
            self.fire_timer -= dt
            if self.fire_timer <= 0:
                px, py = game.player.rect.center
                base = math.atan2(py - self.rect.centery,
                                  px - self.rect.centerx)
                for offset in (-0.055, 0.055):
                    game.spawn_enemy_shot(
                        self.rect.midleft, base + offset,
                        4.4 + game.level * 0.28, (150, 226, 255),
                        radius=4, style="needle", homing=0.014,
                    )
                self.fire_timer = random.randint(1450, 2250)

    def draw(self, screen, ox, oy, time_ms):
        rect = self.rect.move(ox, oy)

        if self.state == "hidden":
            # редкий холодный «след» фантома — почти не выдаёт цель
            ping = (time_ms + self.phase * 800) % 3400
            if ping < 300:
                t = 1.0 - ping / 300.0
                echo = pygame.Surface((58, 58), pygame.SRCALPHA)
                alpha = int(8 + 20 * t)
                pygame.draw.circle(echo, (110, 220, 255, alpha),
                                   (29, 29), int(7 + 13 * (1 - t)), 1)
                pygame.draw.circle(echo, (190, 245, 255, alpha // 2),
                                   (29, 29), int(2 + 4 * (1 - t)))
                screen.blit(echo, echo.get_rect(center=rect.center))
            return

        scale = clamp(self.scale, 0.16, 1.0)
        if scale >= 0.999:
            img = self.surf
        else:
            img = pygame.transform.smoothscale(
                self.surf,
                (max(1, int(self.surf.get_width() * scale)),
                 max(1, int(self.surf.get_height() * scale))),
            )
        img_rect = img.get_rect(center=rect.center)

        if self.alpha < 255:
            img = img.copy()
            img.set_alpha(self.alpha)

        if self.state in ("visible", "revealing") and scale > 0.55:
            nx, ny = _ENEMY_ART["yf23"]["nozzle"]
            for dy in (0,):
                draw_engine_flame(
                    screen, img_rect.centerx + nx * scale,
                    img_rect.centery + (ny + dy) * scale,
                    3.0 * scale, time_ms, direction=1,
                    color_outer=(110, 210, 255),
                    color_inner=(235, 255, 255),
                )
            draw_glow(screen, (110, 214, 255), img_rect.center,
                      int(14 * scale) + 4)
        if self.state == "hiding":
            draw_glow(screen, (130, 225, 255), img_rect.center,
                      int(10 + 22 * self.scale))

        screen.blit(img, img_rect)
        if self.hit_flash > 0:
            draw_glow(screen, (255, 245, 220), img_rect.center,
                      int(16 * scale) + 6)
        if self.reveal_flash > 0:
            draw_glow(screen, (190, 250, 255), img_rect.center,
                      int(20 + self.reveal_flash / 45))

        if self.state == "visible" and self.age < 5200:
            fade = clamp((5200 - self.age) / 800.0, 0.0, 1.0)
            label = with_alpha(ShrinkingFighter._label, int(225 * fade))
            screen.blit(label, label.get_rect(
                midbottom=(img_rect.centerx, img_rect.top - 6)))


class BossMine:
    """Мина босса: дрейфует к игроку и взрывается круговым залпом."""

    _art = None

    def __init__(self, level, map_index, pos=None):
        if BossMine._art is None:
            BossMine._art = build_boss_mine_surface()
        self.surf = BossMine._art
        if pos is None:
            pos = (WIDTH - 320, random.randint(120, HEIGHT - 140))
        self.rect = self.surf.get_rect(center=pos)
        self.hp = 2
        self.life = random.randint(2600, 3400)
        self.rot = random.uniform(0, 360)
        self.spin = random.choice((-1, 1)) * random.uniform(0.5, 1.2)
        self.drift_x = random.uniform(-1.0, -0.4)
        self.drift_y = random.uniform(-0.3, 0.3)
        self.dead = False
        self.hit_flash = 0.0

    def hit(self, damage):
        self.hp -= int(damage)
        self.hit_flash = 120.0
        if self.hp <= 0:
            self.dead = True
        return self.dead

    def burst(self, game):
        for i in range(9):
            angle = i * TAU / 9 + random.uniform(-0.1, 0.1)
            game.spawn_enemy_shot(
                self.rect.center, angle, 2.4 + game.level * 0.2,
                (255, 154, 96), radius=5, style="orb",
            )
        game.spawn_explosion(self.rect.center, 0.65, shake=False)

    def on_death(self, game):
        self.burst(game)

    def update(self, dt, game):
        f = dt / 16.67
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.life -= dt
        self.rect.x += int(round(self.drift_x * f))
        self.rect.y += int(round(self.drift_y * f))
        self.rot = (self.rot + self.spin * f) % 360
        if self.rect.y < 40 or self.rect.y > HEIGHT - 50:
            self.drift_y = -self.drift_y
        if self.life <= 0 or self.rect.right < -30:
            if self.life <= 0:
                self.burst(game)
            self.dead = True

    def draw(self, screen, ox, oy, time_ms):
        img = pygame.transform.rotozoom(self.surf, self.rot, 1.0)
        rect = img.get_rect(center=(self.rect.centerx + ox,
                                    self.rect.centery + oy))
        blink = 0.5 + 0.5 * math.sin(time_ms * 0.018)
        if self.life < 900:
            blink = 0.5 + 0.5 * math.sin(time_ms * 0.05)
        draw_glow(screen, (255, 116, 82), rect.center, 18 + int(10 * blink))
        screen.blit(img, rect)
        pygame.draw.circle(screen, (255, 172, 120), rect.center,
                           int(16 + 4 * blink), 1)


_solid_masks = {}


def _solid_mask(size):
    key = (max(1, int(size[0])), max(1, int(size[1])))
    mask = _solid_masks.get(key)
    if mask is None:
        mask = pygame.mask.Mask(key, fill=True)
        _solid_masks[key] = mask
    return mask


# ---- боссы в профиль ----

BOSS_STYLE = {
    0: "tu160", 1: "b2", 2: "ac130", 3: "su57", 4: "b1b", 5: "f117",
    6: "mig31", 7: "a50", 8: "tu95", 9: "b52", 10: "f16", 11: "su34",
}
BOSS_HEAVY = {0, 1, 2, 4, 7, 8, 9}          # тяжёлые: медленные и плавные
BOSS_SKIN = {
    0: {"body": (232, 236, 242), "wing": (206, 212, 222), "dark": (70, 78, 92),
        "glass": (60, 90, 130)},
    1: {"body": (86, 90, 102), "wing": (70, 74, 86), "dark": (28, 30, 38),
        "glass": (40, 50, 70)},
    2: {"body": (120, 128, 118), "wing": (96, 104, 94), "dark": (40, 44, 40),
        "glass": (50, 70, 90)},
    3: {"body": (64, 70, 86), "wing": (46, 52, 66), "dark": (18, 20, 30),
        "glass": (255, 92, 120)},
    4: {"body": (128, 130, 128), "wing": (104, 106, 104), "dark": (40, 42, 44),
        "glass": (50, 60, 80)},
    5: {"body": (48, 50, 62), "wing": (34, 36, 46), "dark": (14, 16, 24),
        "glass": (120, 255, 170)},
    6: {"body": (168, 176, 190), "wing": (128, 138, 154), "dark": (40, 48, 62),
        "glass": (150, 220, 255)},
    7: {"body": (206, 210, 210), "wing": (170, 176, 178), "dark": (60, 64, 70),
        "glass": (60, 90, 130)},
    8: {"body": (192, 196, 198), "wing": (160, 166, 170), "dark": (60, 64, 70),
        "glass": (60, 90, 130)},
    9: {"body": (126, 130, 134), "wing": (96, 104, 92), "dark": (42, 44, 46),
        "glass": (50, 60, 80)},
    10: {"body": (150, 160, 174), "wing": (114, 124, 138), "dark": (40, 44, 52),
         "glass": (170, 230, 255)},
    11: {"body": (150, 158, 166), "wing": (112, 124, 136), "dark": (40, 46, 54),
         "glass": (180, 230, 240)},
}
_boss_art_cache = {}


def build_boss_side(kind, scale=1.0, accent=None):
    """Босс сбоку, нос влево. Возвращает (surface, meta) — точки относительно центра."""
    key = (kind, round(scale, 2), accent)
    if key in _boss_art_cache:
        return _boss_art_cache[key]
    heavy = kind in BOSS_HEAVY
    width = int((430 if heavy else 330) * scale)
    spec = {"style": BOSS_STYLE[kind], "plain": True}
    spec.update(BOSS_SKIN[kind])
    if accent is not None:
        # элитная модификация: окраска смещена к цвету позывного
        spec["body"] = mix_color(spec["body"], accent, 0.22)
        spec["wing"] = mix_color(spec["wing"], accent, 0.30)
    right, meta = build_side_plane(spec, width)
    left = pygame.transform.flip(right, True, False)

    def mirror(p):
        return (-p[0], p[1])

    m = {
        "exhausts": [mirror(p) for p in meta["exhausts"]],
        "props": [(-x, y, r) for x, y, r in meta["props"]],
        "nose": mirror(meta["nose"]),
        "wingtip": mirror(meta["wingtip"]),
        "fintip": mirror(meta["fintip"]),
        "dome": ((-meta["dome"][0],) + tuple(meta["dome"][1:])
                 if meta["dome"] else None),
    }
    _boss_art_cache[key] = (left, m)
    return left, m


class Boss:
    def __init__(self, kind, max_hp, level, map_index, boss_level=None,
                 config=None):
        self.kind = kind
        self.config = config if config is not None else BOSS_KINDS[kind]
        scale = float(self.config.get("scale", 1.0))
        accent = tuple(self.config["accent"]) if self.config.get("elite") else None
        self.base_surf, self.meta = build_boss_side(kind, scale, accent)
        self.heavy = kind in BOSS_HEAVY
        self._frames = {}
        self.mask = pygame.mask.from_surface(self.base_surf)
        self.white_surf = self.base_surf.copy()
        self.white_surf.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)

        self.max_hp = int(max_hp)
        self.hp = float(self.max_hp)
        self.phase = 1
        self.level = level
        self.map_index = map_index
        if boss_level is None:
            boss_level = 1 + map_index // 2 + (level - 1)
        self.boss_level = max(1, int(boss_level))
        self.volley_toggle = False
        self.special_toggle = False
        self.pattern = self.config.get("pattern")

        self.rect = self.base_surf.get_rect()
        self.half_h = self.rect.h / 2
        self.target_x = WIDTH - self.rect.w // 2 - 30
        self.x = float(WIDTH + self.rect.w // 2 + 36)
        self.y = float(HEIGHT // 2)
        self.rect.center = (int(self.x), int(self.y))
        self.orbit_time = 0.0

        self.phase_offset = random.random() * TAU
        self.attack_timer = 900.0
        # Первый босс — учебный, второй — средний. Дальше темп растёт,
        # но остаётся честным: игрок всегда видит залп заранее.
        tier_ease = 1.35 if map_index == 0 else (1.15 if map_index == 1 else 1.0)
        delay_floor = 560.0 if self.config.get("elite") else 650.0
        self.attack_delay = max(
            delay_floor,
            (1520 - self.boss_level * 70)
            * float(self.config.get("rate", 1.0)) * tier_ease,
        )
        self.hit_flash = 0.0
        self.muzzle_timer = 0.0
        self.entering = True
        self.angle_offset = random.random() * TAU
        # лётная модель
        self.vx = 0.0
        self.vy = 0.0
        self.pitch = 0.0
        self.wp = (self.target_x, self.y)
        self.wp_timer = 0.0
        self.min_y = 108 + self.half_h
        self.max_y = HEIGHT - 12 - self.half_h

    @property
    def dead(self):
        return self.hp <= 0

    def set_phase(self, phase):
        if phase > self.phase:
            self.phase = phase
            self.attack_delay = max(380.0, self.attack_delay * 0.62)
            self.hit_flash = 250
            self.attack_timer = min(self.attack_timer, 500)

    def hit(self, damage=1):
        self.hp = max(0.0, self.hp - damage)
        self.hit_flash = 130

    def collides_rect(self, rect):
        """Точное попадание по силуэту, а не по прозрачному прямоугольнику."""
        if self.entering or not self.rect.colliderect(rect):
            return False
        offset = (rect.x - self.rect.x, rect.y - self.rect.y)
        return self.mask.overlap(_solid_mask(rect.size), offset) is not None

    # ---------- кадры с тангажом ----------

    def _frame(self, deg):
        frame = self._frames.get(deg)
        if frame is None:
            if deg == 0:
                surf = self.base_surf
            else:
                # нос слева: «нос вверх» — поворот по часовой стрелке
                surf = pygame.transform.rotozoom(self.base_surf, -deg, 1.0)
            white = surf.copy()
            white.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
            frame = (surf, pygame.mask.from_surface(surf), white)
            self._frames[deg] = frame
        return frame

    def local(self, p):
        """Точка силуэта (нос влево, отн. центра) на экране с учётом тангажа."""
        a = math.radians(-self.pitch)
        x, y = p
        return (self.x + x * math.cos(a) + y * math.sin(a),
                self.y - x * math.sin(a) + y * math.cos(a))

    # ---------- полёт ----------

    def _pick_waypoint(self, game_player_y=None):
        w = self.base_surf.get_width()
        right = WIDTH - w * 0.5 - 24
        left = max(WIDTH * 0.52, WIDTH - w * 1.15)
        if self.heavy:
            # тяжёлая машина держит эшелон и плавно меняет высоту
            self.wp = (random.uniform(left + 40, right),
                       random.uniform(self.min_y, self.max_y))
            self.wp_timer = random.uniform(3200, 5200)
        else:
            if (game_player_y is not None and self.phase == 2
                    and random.random() < 0.45):
                # атака: бросок на высоту игрока с выходом из пикирования
                self.wp = (left - 120, clamp(game_player_y, self.min_y, self.max_y))
                self.wp_timer = 1600
            else:
                self.wp = (random.uniform(left, right),
                           random.uniform(self.min_y, self.max_y))
                self.wp_timer = random.uniform(1500, 2800)

    def update(self, dt, time_ms, player_y=None):
        """Возвращает True, когда босс должен выстрелить."""
        f = dt / 16.67
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.muzzle_timer = max(0.0, self.muzzle_timer - dt)

        h = self.base_surf.get_height()
        self.min_y = 108 + h * 0.5
        self.max_y = HEIGHT - 12 - h * 0.5
        if self.min_y > self.max_y:
            self.min_y = self.max_y = HEIGHT / 2

        if self.heavy:
            max_acc = 0.045 + 0.01 * self.phase
            max_vy = 1.4 + 0.3 * self.phase
            max_vx = 1.2
            cruise = 5.0
            max_pitch = 7.0
        else:
            max_acc = 0.16 + 0.06 * self.phase
            max_vy = 3.6 + 0.8 * self.phase
            max_vx = 3.4
            cruise = 6.0
            max_pitch = 18.0

        if self.entering:
            # заход справа со снижением на рабочую высоту
            dist = self.x - self.target_x
            self.vx = -clamp(dist * 0.035, 1.2, 5.0)
            ty = HEIGHT / 2 + math.sin(self.phase_offset) * 60
            self.vy += clamp((ty - self.y) * 0.004 - self.vy * 0.06,
                             -max_acc, max_acc) * f
            if dist <= 4:
                self.entering = False
                self.attack_timer = 900.0
                self._pick_waypoint()
        else:
            self.wp_timer -= dt
            dx = self.wp[0] - self.x
            dy = self.wp[1] - self.y
            if self.wp_timer <= 0 or (abs(dx) < 24 and abs(dy) < 18):
                self._pick_waypoint(player_y)
                dx = self.wp[0] - self.x
                dy = self.wp[1] - self.y
            # «прибытие»: желаемая скорость падает у точки, разгон ограничен
            want_vx = clamp(dx * 0.02, -max_vx, max_vx)
            want_vy = clamp(dy * 0.02, -max_vy, max_vy)
            self.vx += clamp(want_vx - self.vx, -max_acc, max_acc) * f
            self.vy += clamp(want_vy - self.vy, -max_acc, max_acc) * f

        # турбулентность — тяжёлую машину слегка покачивает
        bump = math.sin(time_ms * 0.0017 + self.phase_offset) * (0.12 if self.heavy else 0.05)
        self.x += self.vx * f
        self.y += (self.vy + bump) * f
        if self.y < self.min_y:
            self.y, self.vy = self.min_y, max(0.0, self.vy)
        elif self.y > self.max_y:
            self.y, self.vy = self.max_y, min(0.0, self.vy)

        # тангаж следует за вертикальной скоростью (угол траектории)
        target_pitch = clamp(math.degrees(math.atan2(-self.vy, cruise)),
                             -max_pitch, max_pitch)
        self.pitch += (target_pitch - self.pitch) * min(1.0, 0.08 * f)

        deg = int(round(self.pitch))
        surf, self.mask, _ = self._frame(deg)
        self.rect = surf.get_rect(center=(int(round(self.x)), int(round(self.y))))
        self.half_h = self.rect.h / 2

        if self.entering:
            return False

        self.attack_timer -= dt
        if self.attack_timer <= 0:
            self.attack_timer = self.attack_delay + random.randint(-120, 180)
            self.muzzle_timer = 130
            return True
        return False

    def draw(self, screen, ox, oy, time_ms):
        deg = int(round(self.pitch))
        surf, _, white = self._frame(deg)
        center = (int(round(self.x)) + ox, int(round(self.y)) + oy)
        rect = surf.get_rect(center=center)

        def L(p):
            x, y = self.local(p)
            return (x + ox, y + oy)

        accent = self.config["accent"]
        if self.phase == 2:
            pulse = 1.0 + 0.08 * math.sin(time_ms * 0.009)
            draw_glow(screen, self.config["color"], center, int(125 * pulse))

        # факелы двигателей — по оси машины
        exhaust_angle = math.radians(self.pitch)
        hot = (255, 140, 64) if self.kind not in (1, 5, 6, 10) else (90, 190, 255)
        if self.kind == 5:
            hot = (80, 220, 130)
        size = 4.0 if self.heavy else 5.6
        if self.phase == 2:
            size *= 1.25
        for p in self.meta["exhausts"]:
            fx, fy = L(p)
            draw_jet_flame(screen, fx, fy, exhaust_angle, size, time_ms,
                           hot, (255, 244, 200))

        screen.blit(surf, rect)

        # винты: вид сбоку — мерцающий диск и лопасть
        for i, (px, py, r) in enumerate(self.meta["props"]):
            cx, cy = L((px, py))
            disc = pygame.Surface((14, int(r * 2) + 4), pygame.SRCALPHA)
            pygame.draw.ellipse(disc, (210, 214, 220, 70), disc.get_rect())
            screen.blit(disc, disc.get_rect(center=(int(cx - 4), int(cy))))
            for k in range(2):
                ang = time_ms * 0.045 + i * 1.3 + k * math.pi / 2
                ln = r * math.cos(ang)
                pygame.draw.line(screen, (60, 62, 66), (cx - 4, cy),
                                 (cx - 4, cy - ln), 2)
            pygame.draw.circle(screen, (90, 92, 96), (int(cx - 4), int(cy)), 3)

        # вращающийся обтекатель А-50
        if self.meta["dome"]:
            dx, dy, rx, ry = self.meta["dome"]
            cx, cy = L((dx, dy))
            sweep = math.sin(time_ms * 0.0028)
            pygame.draw.line(screen, (255, 236, 150),
                             (cx + sweep * rx * 0.9, cy - ry * 0.6),
                             (cx + sweep * rx * 0.9, cy + ry * 0.6), 3)

        # бортовые огни
        if int(time_ms / 320) % 2:
            wx, wy = L(self.meta["wingtip"])
            draw_glow(screen, (255, 80, 70), (int(wx), int(wy)), 8)
        if int(time_ms) % 1200 < 90:
            fx, fy = L(self.meta["fintip"])
            draw_glow(screen, (255, 255, 255), (int(fx), int(fy)), 12)

        # залп: вспышка у носа или у бортовых пушек AC-130
        if self.muzzle_timer > 0:
            nx, ny = L(self.meta["nose"])
            draw_glow(screen, (255, 220, 140), (int(nx), int(ny)), 18)

        if self.config.get("elite") or self.phase == 2:
            nx, ny = L(self.meta["nose"])
            pulse = 0.6 + 0.4 * math.sin(time_ms * 0.006 + self.phase_offset)
            draw_glow(screen, accent, (int(nx + 18), int(ny)),
                      18 + int(8 * pulse))
            pygame.draw.circle(screen, accent, (int(nx + 18), int(ny)), 3)

        if self.hit_flash > 0:
            alpha = int(180 * min(1.0, self.hit_flash / 130))
            screen.blit(with_alpha(white, alpha), rect)


# ============================================================
#  БОНУСЫ
# ============================================================

class Drop:
    def __init__(self, theme_index, kind=None, pos=None):
        if kind is None:
            kinds = ("heart", "shield", "double", "rapid", "bomb",
                     "wingman", "star", "missile")
            kind = random.choices(kinds, weights=(20, 22, 16, 12, 7, 5, 8, 10), k=1)[0]
        self.kind = kind
        self.theme_index = theme_index
        self.surf = get_drop_icon(kind)
        if pos is None:
            pos = (random.randint(130, WIDTH - 90), -30)
        self.rect = self.surf.get_rect(center=pos)
        self.speed_y = random.uniform(2.1, 3.3)
        self.speed_x = random.uniform(-0.6, 0.6)
        self.phase = random.random() * TAU
        self.dead = False

    @property
    def color(self):
        return DROP_COLORS[self.kind]

    def update(self, dt):
        f = dt / 16.67
        self.rect.y += int(round(self.speed_y * f))
        self.rect.x += int(round((self.speed_x + math.sin(self.phase) * 0.55) * f))
        self.phase += 0.035 * f
        if self.rect.top > HEIGHT + 30:
            self.dead = True

    def draw(self, screen, ox, oy, time_ms):
        center = (self.rect.centerx + ox, self.rect.centery + oy)
        pulse = 1.0 + 0.13 * math.sin(time_ms * 0.008 + self.phase)
        draw_glow(screen, self.color, center, int(26 * pulse))
        rect = self.surf.get_rect(center=center)
        screen.blit(self.surf, rect)
        ring_radius = int(21 + 3 * math.sin(time_ms * 0.006 + self.phase))
        pygame.draw.circle(screen, self.color, center, ring_radius, 1)

        label = DROP_LABELS.get(self.kind, "")
        label_color = (255, 240, 245)
        label_surf = text_surf(label, 12, label_color, bold=True)
        shadow = text_surf(label, 12, (10, 18, 32), bold=True)
        label_rect = label_surf.get_rect(center=(center[0], center[1] + 28))
        screen.blit(shadow, label_rect.move(1, 1))
        screen.blit(label_surf, label_rect)


# ============================================================
#  ИГРА
# ============================================================

class Game:
    def __init__(self, plane_index, level, screen=None, save_data=None):
        self.screen = screen if screen is not None else pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("НЕБЕСНЫЙ ШТУРМ — Опасный полёт")
        self.clock = pygame.time.Clock()
        self.plane_index = int(plane_index) % len(PLANES)
        self.level = int(clamp(level, 1, 3))
        self.save_data = save_data if save_data is not None else load_save()
        self.best_score = int(self.save_data.get("best_score", 0))
        self.reset()

    # --------------------------------------------------------
    #  СБРОС
    # --------------------------------------------------------

    def reset(self):
        spec = PLANES[self.plane_index]
        self.player = Player(spec)
        self.wingman = None
        self.enemies = []
        self.player_bullets = []
        self.player_missiles = []
        self.enemy_bullets = []
        self.drops = []
        self.clouds = [Cloud(0, initial=True) for _ in range(6)]
        self.particles = []
        self.explosions = []
        self.shockwaves = []
        self.texts = []

        self.score = 0
        self.lives = MAX_LIVES
        self.map_index = 0
        self.boss = None
        self.boss_state = "none"  # none / warning / active / victory
        self.boss_progress_start = 0
        self.boss_next_score = BOSS_START_SCORE
        self.warning_timer = 0.0
        self.victory_timer = 0.0

        self.enemy_timer = 750.0
        self.cloud_timer = 1600.0
        self.drop_timer = 3600.0
        self.shoot_cd = 0.0

        self.missile_max = max(1, int(spec.get("missile_ammo", 6)))
        self.missile_ammo = self.missile_max
        self.missile_reload_time = float(spec.get("missile_reload", 5200))
        self.missile_reload = 0.0
        self.missile_cd = 0.0

        self.shield_timer = 0.0
        self.double_timer = 0.0
        self.rapid_timer = 0.0
        self.invuln_timer = 0.0
        self.hit_cd = 0.0
        self.engine_timer = 0.0

        self.combo = 0
        self.combo_timer = 0.0
        self.max_combo = 0

        self.altitude = 0.0
        self.altitude_stage = 0
        self.climbing = False
        self.camera_x = 0.0
        self.fly_forward = 0.0

        self.sector_start_score = 0
        self.bosses_killed = 0
        self.stats_committed = False

        self.game_over = False
        self.game_over_timer = 0.0
        self.paused = False

        self.shake = 0.0
        self.flash_color = (255, 255, 255)
        self.flash_alpha = 0.0

        self.anim_time = 0.0
        self.banner_timer = 2400.0
        self.banner_text = f"СЕКТОР 1 · {THEMES[0]['name']}"

    # --------------------------------------------------------
    #  СВОЙСТВА И МЕЛОЧИ
    # --------------------------------------------------------

    @property
    def theme_index(self):
        return self.map_index

    def player_alive(self):
        return not self.game_over

    def add_particle(self, x, y, vx, vy, life, color, size,
                     gravity=0.0, drag=0.97, kind="glow", rot=0.0, spin=0.0):
        if len(self.particles) > 480:
            self.particles.pop(0)
        self.particles.append(Particle(x, y, vx, vy, life, color, size,
                                       gravity, drag, kind, rot, spin))

    def add_shake(self, amount):
        self.shake = min(26.0, self.shake + amount)

    def set_flash(self, color, alpha):
        self.flash_color = color
        self.flash_alpha = max(self.flash_alpha, alpha)

    def add_score(self, points):
        self.score += points
        if self.score > self.best_score:
            self.best_score = self.score

    def register_kill(self, base_points, pos=None):
        """Убийство продлевает комбо и повышает множитель очков."""
        self.combo += 1
        self.combo_timer = 3000.0
        self.max_combo = max(self.max_combo, self.combo)
        multiplier = 1.0 + min(3, self.combo // 5) * 0.5
        points = int(round(base_points * multiplier))
        self.add_score(points)
        if pos is not None and multiplier > 1.0:
            self.texts.append(FloatingText(
                (pos[0], pos[1] - 20), f"x{multiplier:g}", (255, 206, 110),
                15, 720,
            ))
        if self.combo >= 5 and self.combo % 5 == 0:
            self.texts.append(FloatingText(
                (WIDTH // 2, 138), f"СЕРИЯ x{self.combo}!",
                (255, 226, 140), 26, 1050,
            ))
            self.set_flash((255, 200, 90), 22)
            self.add_shake(1.6)
        if self.combo >= 10 and self.combo % 10 == 0 \
                and self.missile_ammo < self.missile_max:
            self.missile_ammo += 1
            self.texts.append(FloatingText(
                (self.player.rect.centerx, self.player.rect.centery - 46),
                "+1 РАКЕТА", (255, 160, 230), 15, 900,
            ))
        return points

    def spawn_enemy_shot(self, pos, angle, speed, color, radius=7, trail=True,
                         homing=0.0, style="orb", gravity=0.0):
        self.enemy_bullets.append(
            EnemyShot(pos, angle, speed, color, radius, trail, homing,
                      style=style, gravity=gravity)
        )

    # --------------------------------------------------------
    #  СПАВН
    # --------------------------------------------------------

    def enemy_cap(self):
        return 12 + min(14, self.map_index // 2)

    def spawn_enemy(self):
        if self.boss_state != "none" or len(self.enemies) >= self.enemy_cap():
            return
        scene = get_theme(self.theme_index).get("scene")
        in_space = (self.altitude >= 0.78
                    or scene in ("orbit", "moon", "nebula"))
        depth = self.map_index
        roll = random.random()
        if in_space:
            if depth >= 8 and roll < 0.06:
                enemy = ShrinkingFighter(self.level, depth)
            elif depth >= 7 and roll < 0.10:
                enemy = StealthFighter(self.level, depth)
            elif roll < 0.22:
                enemy = Asteroid(self.level, depth)
            elif roll < 0.48:
                enemy = SpaceBomber(self.level, depth)
            elif depth >= 5 and roll < 0.56:
                enemy = ShieldDrone(self.level, depth)
            elif depth >= 3 and roll < 0.66:
                enemy = Kamikaze(self.level, depth)
            elif roll < 0.88:
                enemy = Missile(self.level, depth)
            else:
                enemy = Fighter(self.level, depth)
        else:
            # чем дальше сектор, тем больше новых типов в воздухе;
            # в атмосфере летают только реальные модели самолётов
            if depth >= 6 and roll < 0.09:
                enemy = ShrinkingFighter(self.level, depth)
            elif depth >= 4 and roll < 0.21:
                enemy = StealthFighter(self.level, depth)
            elif depth >= 2 and roll < 0.29:
                enemy = Kamikaze(self.level, depth)
            elif roll < 0.65:
                enemy = Missile(self.level, depth)
            else:
                enemy = Fighter(self.level, depth)
        self.enemies.append(enemy)
        if isinstance(enemy, Fighter):
            self.spawn_wingmen(enemy, depth)

    def spawn_wingmen(self, leader, depth):
        """С 3-го сектора истребители ходят парами, с 7-го — звеньями по 4."""
        if depth < 2:
            return
        slots = []
        if depth >= 6 and random.random() < min(0.55, 0.12 * (depth - 5)):
            slots = [(70, 46), (110, -44), (180, 4)]          # «четвёрка»
        elif random.random() < min(0.75, 0.25 + 0.08 * depth):
            slots = [(74, 44)]                                 # пара
        for slot in slots:
            if len(self.enemies) >= self.enemy_cap() + 2:
                break
            self.enemies.append(Fighter(self.level, depth, leader=leader, slot=slot))

    def place_enemy(self, enemy, pos):
        enemy.rect.center = (int(pos[0]), int(pos[1]))
        if hasattr(enemy, "base_y"):
            enemy.base_y = int(pos[1])
        self.enemies.append(enemy)

    def spawn_drop(self, kind=None, pos=None):
        self.drops.append(Drop(self.theme_index, kind, pos=pos))

    def record_map_progress(self):
        name = get_theme(self.theme_index)["name"]
        points = max(0, self.score - self.sector_start_score)
        map_best = self.save_data.setdefault("map_best", {})
        if points > int(map_best.get(name, 0)):
            map_best[name] = points

    def commit_run_stats(self):
        if self.stats_committed:
            return
        self.stats_committed = True
        self.record_map_progress()
        data = self.save_data
        self.best_score = max(self.best_score, self.score)
        data["best_score"] = self.best_score
        data["last_score"] = self.score
        data["total_score"] = int(data.get("total_score", 0)) + self.score
        data["runs"] = int(data.get("runs", 0)) + 1
        data["bosses"] = int(data.get("bosses", 0)) + self.bosses_killed
        data["plane"] = self.plane_index
        data["difficulty"] = self.level
        write_save(data)

    def spawn_cloud(self):
        if not get_theme(self.theme_index).get("clouds", True):
            return
        if len(self.clouds) < 12:
            self.clouds.append(Cloud(self.theme_index))

    def enemy_interval(self):
        depth = min(self.map_index, 40)
        interval = max(190, 860 - self.level * 150 - depth * 14)
        return interval + random.randint(-80, 130)

    # --------------------------------------------------------
    #  ЭФФЕКТЫ
    # --------------------------------------------------------

    def spawn_explosion(self, pos, scale=1.0, shake=True):
        x, y = pos
        if len(self.explosions) > 18:
            self.explosions.pop(0)
        self.explosions.append(Explosion(pos, scale))

        # огненный шар
        for _ in range(max(5, int(9 * scale))):
            angle = random.uniform(0, TAU)
            speed = random.uniform(0.2, 2.0) * scale
            self.add_particle(
                x + random.uniform(-10, 10) * scale,
                y + random.uniform(-10, 10) * scale,
                math.cos(angle) * speed, math.sin(angle) * speed,
                random.randint(260, 620),
                random.choice(((255, 196, 80), (255, 142, 48),
                                (242, 96, 34), (220, 66, 28))),
                random.randint(7, int(18 + 7 * scale)),
                gravity=-0.018, drag=0.91, kind="fire",
            )

        # искры
        for _ in range(max(10, int(26 * scale))):
            angle = random.uniform(0, TAU)
            speed = random.uniform(1.5, 8.0 * scale)
            self.add_particle(
                x, y,
                math.cos(angle) * speed, math.sin(angle) * speed,
                random.randint(300, 850),
                random.choice(SPARK_COLORS),
                random.randint(3, int(7 + 3 * scale)),
                gravity=0.09, drag=0.984, kind="spark",
            )

        # обломки
        for _ in range(max(3, int(8 * scale))):
            angle = random.uniform(0, TAU)
            speed = random.uniform(1.2, 5.0 * scale)
            self.add_particle(
                x, y,
                math.cos(angle) * speed, math.sin(angle) * speed,
                random.randint(450, 1100),
                random.choice(((116, 120, 130), (74, 78, 88), (150, 80, 52))),
                random.randint(3, int(6 + 2 * scale)),
                gravity=0.24, drag=0.992, kind="debris",
                rot=random.uniform(0, TAU), spin=random.uniform(-0.45, 0.45),
            )

        # дым
        for _ in range(max(4, int(9 * scale))):
            self.add_particle(
                x + random.uniform(-18, 18) * scale,
                y + random.uniform(-18, 18) * scale,
                random.uniform(-0.8, 0.8), random.uniform(-1.3, -0.2),
                random.randint(620, 1500),
                random.choice(((70, 72, 84), (92, 92, 104), (56, 58, 70))),
                random.randint(14, int(24 + 10 * scale)),
                gravity=-0.015, drag=0.986, kind="smoke",
            )

        # ударные волны
        self.shockwaves.append(
            Shockwave(pos, max_radius=int(72 * scale), duration=int(330 + 50 * scale),
                      color=(255, 238, 180), width=3, broken=True)
        )
        if scale >= 1.25:
            self.shockwaves.append(
                Shockwave((x, y), max_radius=int(108 * scale),
                          duration=int(470 + 80 * scale),
                          color=(255, 160, 80), width=2, broken=True)
            )
        self.add_particle(x, y, 0, 0, 210, (255, 255, 224), int(30 * scale), kind="fire")

        self.set_flash((255, 240, 200), int(42 * scale))
        if shake:
            self.add_shake(6.0 * scale)

    def spawn_shield_burst(self, pos):
        x, y = pos
        for i in range(18):
            angle = TAU * i / 18
            self.add_particle(
                x + math.cos(angle) * 26, y + math.sin(angle) * 20,
                math.cos(angle) * 2.6, math.sin(angle) * 2.0,
                420, (110, 225, 255), 6, drag=0.94,
            )
        self.shockwaves.append(Shockwave(pos, 54, 300, (130, 230, 255), 2))
        self.set_flash((110, 220, 255), 55)
        self.add_shake(4)

    # --------------------------------------------------------
    #  БОСС
    # --------------------------------------------------------

    def start_boss_warning(self):
        self.boss_state = "warning"
        self.warning_timer = 2100.0
        self.set_flash((220, 40, 40), 60)
        self.add_shake(6)
        # перед боссом даём короткий щит, чтобы первые схватки были мягче
        self.shield_timer = max(self.shield_timer, 6000)
        for enemy in self.enemies:
            self.spawn_explosion(enemy.rect.center, 0.5, shake=False)
        self.enemies.clear()
        for shot in self.enemy_bullets:
            shot.dead = True

    def current_boss_level(self):
        return max(1, 1 + self.map_index + (self.level - 1))

    def boss_tier_name(self):
        number = self.map_index + 1
        if number <= 1:
            return "ЛЁГКИЙ"
        if number == 2:
            return "СРЕДНИЙ"
        if number <= 4:
            return "СЛОЖНЫЙ"
        return "ЭЛИТНЫЙ"

    def spawn_boss(self):
        kind, cfg = get_boss_config(self.map_index)
        boss_level = self.current_boss_level()
        tier_mult = 0.55 if self.map_index == 0 else (0.82 if self.map_index == 1 else 1.0)
        hp = int((100 + boss_level * 30)
                 * float(cfg.get("hp_scale", 1.0)) * tier_mult)
        self.boss = Boss(kind, max(80, hp), self.level, self.map_index,
                         boss_level=boss_level, config=cfg)
        self.boss_state = "active"
        self.set_flash((180, 40, 60), 60)
        self.add_shake(10)
        self.banner_text = (f"БОСС УР.{boss_level} · {self.boss_tier_name()}: "
                            f"{cfg['name']}")
        self.banner_timer = 1900

    def launch_boss_missiles(self, boss, count, color):
        """Залп настоящих ракет с пилонов: разгон, след и ограниченное наведение."""
        if self.map_index == 0:
            return
        # на втором боссе одна ракета, дальше залп постепенно растёт
        count = max(1, min(count, 1 + max(0, boss.boss_level - 2) // 2))
        px, py = self.player.rect.center
        w, h = boss.rect.size
        # точки подвески вдоль крыла, а не в одной точке фюзеляжа
        station_x = (0.24, 0.38, 0.31, 0.45, 0.20, 0.42)
        station_y = (-0.28, 0.28, -0.12, 0.12, -0.40, 0.40)
        for i in range(count):
            sx = boss.rect.left + int(w * station_x[i % len(station_x)])
            sy = boss.rect.centery + int(h * station_y[i % len(station_y)])
            target = math.atan2(py - sy, px - sx)
            angle = target + random.uniform(-0.10, 0.10)
            max_speed = min(8.6, 4.8 + boss.boss_level * 0.22) + random.uniform(-0.25, 0.35)
            turn_rate = min(2.4, 1.1 + boss.boss_level * 0.09)
            self.enemy_bullets.append(HomingMissile(
                (sx, sy), angle, color,
                max_speed=max_speed, turn_rate=turn_rate,
                delay=i * 120.0,
                hp=1 if self.map_index <= 1 else 2,
            ))
            # вспышку и дым ракета выпускает сама в момент схода с пилона
        self.add_shake(3)
        self.texts.append(FloatingText(
            (boss.rect.centerx, boss.rect.top + 12), "ПУСК РАКЕТ",
            color, 15, 900,
        ))

    def drop_boss_bombs(self, boss, count):
        px, py = self.player.rect.center
        w, h = boss.rect.size
        for i in range(count):
            bx = boss.rect.left + int(w * (0.14 + 0.72 * i / max(1, count - 1)))
            by = boss.rect.centery + int(h * 0.16)
            angle = math.atan2(py - by, px - bx) + random.uniform(-0.12, 0.12)
            self.spawn_enemy_shot(
                (bx, by), angle, 2.6 + self.level * 0.25,
                (255, 150, 70), radius=7, style="bomb", gravity=0.17,
            )
            self.add_particle(bx, by, random.uniform(-0.5, 0.5), 0.4,
                              220, (255, 220, 160), 8, kind="spark")

    def boss_attack(self):
        boss = self.boss
        if boss is None:
            return
        cfg = boss.config
        pos = boss.rect.midleft
        px, py = self.player.rect.center
        base = math.atan2(py - pos[1], px - pos[0])
        speed = min(9.5, 3.9 + boss.boss_level * 0.32)
        shot_color = cfg["shot"]
        radius = cfg["radius"]
        plan = []  # (угол, наведение, радиус)
        roll = random.random()

        # У ракетных машин каждый второй залп — настоящие ракеты.
        # Первый босс вообще без ракет, второй — с одной, дальше больше.
        missile_count = int(cfg.get("missiles", 0))
        if missile_count and self.map_index > 0 and boss.boss_level >= 2:
            boss.volley_toggle = not boss.volley_toggle
            if boss.volley_toggle:
                count = missile_count + (1 if boss.phase == 2 else 0)
                self.launch_boss_missiles(boss, min(6, count), shot_color)
                return

        pattern = boss.pattern
        if pattern == "mines" and roll < 0.34:
            # элитный босс прикрывается дрейфующими минами
            count = 2 if boss.phase == 2 else 1
            for i in range(count):
                y = clamp(boss.rect.centery + (i - (count - 1) / 2) * 96,
                          100, HEIGHT - 110)
                self.enemies.append(BossMine(
                    self.level, self.map_index,
                    pos=(boss.rect.left + 24, int(y)),
                ))
            self.texts.append(FloatingText(
                (boss.rect.centerx, boss.rect.top + 12), "МИННОЕ ПОЛЕ",
                (255, 150, 100), 15, 900,
            ))
            return

        if pattern == "drones" and roll < 0.30:
            # элитный босс выпускает эскорт
            count = 2 if boss.phase == 2 else 1
            for i in range(count):
                drone = ShieldDrone(self.level, self.map_index)
                self.place_enemy(drone, (
                    boss.rect.left - 40,
                    boss.rect.centery + (i - (count - 1) / 2) * 74,
                ))
            self.texts.append(FloatingText(
                (boss.rect.centerx, boss.rect.top + 12), "ЭСКОРТ",
                cfg["accent"], 15, 900,
            ))
            return

        if pattern == "storm":
            # «Шторм»: спиральный вихрь с усилением во второй фазе
            count = 16 if boss.phase == 2 else 10
            start = boss.angle_offset
            for i in range(count):
                plan.append((start + i * TAU / count, 0.0, radius))
            boss.angle_offset += 0.31
            for i in range(3):
                plan.append((base + (i - 1) * 0.09, 0.0, radius))
            speed -= 0.1

        elif pattern == "laser":
            # «Луч»: сверхскоростные иглы, почти без разлёта
            beams = 3 if boss.phase == 2 else 2
            for i in range(beams):
                plan.append((base + (i - (beams - 1) / 2) * 0.02,
                             0.0, max(3, radius - 3)))
            speed += 2.6

        elif pattern == "swarm":
            # «Рой»: ракеты с пилонов плюс круговой плазменный залп
            self.launch_boss_missiles(boss, 3 if boss.phase == 2 else 2,
                                      shot_color)
            count = 12 if boss.phase == 2 else 8
            start = boss.angle_offset
            for i in range(count):
                plan.append((start + i * TAU / count, 0.006,
                             max(3, radius - 2)))
            boss.angle_offset += 0.33
            speed -= 0.25

        elif pattern == "sweep":
            # «Веер»: широкая качающаяся очередь по всему экрану
            count = 12 if boss.phase == 2 else 8
            start = base - 1.0 + (boss.angle_offset % 2.0)
            for i in range(count):
                plan.append((start + i * 0.2, 0.0, radius))
            boss.angle_offset += 0.3
            speed += 0.5

        elif boss.kind == 0:
            # Ту-160: залпы стратегических ракет и пушечные очереди
            if boss.phase == 2 and roll < 0.36:
                count = 9
                for i in range(count):
                    plan.append((base + (i - (count - 1) / 2) * 0.18, 0.0, radius))
            elif roll < 0.72:
                for i in range(5):
                    plan.append((base + (i - 2) * 0.17, 0.0, radius))
            else:
                plan.append((base - 0.06, 0.0, radius))
                plan.append((base + 0.06, 0.0, radius))
            speed += 0.2

        elif boss.kind == 1:
            # B-2: веер «стелс» и спираль
            if boss.phase == 2 and roll < 0.42:
                count = 11
                start = base - 1.0 + boss.angle_offset * 0.2
                for i in range(count):
                    plan.append((start + i * 0.2, 0.0, radius))
                boss.angle_offset += 0.4
            elif roll < 0.78:
                for i in range(7):
                    plan.append((base + (i - 3) * 0.16, 0.0, radius))
            else:
                plan.append((base - 0.09, 0.0, radius))
                plan.append((base + 0.09, 0.0, radius))
            speed += 0.35

        elif boss.kind == 2:
            # AC-130: плотный шквал из бортовых орудий
            count = 11 if boss.phase == 2 else 8
            for i in range(count):
                jitter = random.uniform(-0.035, 0.035)
                plan.append((base + (i - (count - 1) / 2) * 0.055 + jitter,
                             0.0, radius + 1))
            pos = (boss.rect.left + 18, boss.rect.centery + 24)
            speed -= 0.2

        elif boss.kind == 3:
            # Су-57 «Хищник»: самонаводящиеся ракеты
            if boss.phase == 2 and roll < 0.42:
                count = 8
                for i in range(count):
                    plan.append((base + (i - (count - 1) / 2) * 0.2, 0.012, radius))
            elif roll < 0.78:
                for i in range(4):
                    plan.append((base + (i - 1.5) * 0.18, 0.02, radius))
            else:
                plan.append((base - 0.05, 0.028, radius))
                plan.append((base + 0.05, 0.028, radius))
            speed += 0.55

        elif boss.kind == 4:
            # B-1B «Копьё»: ковровые залпы
            if boss.phase == 2 and roll < 0.46:
                count = 10
                for i in range(count):
                    plan.append((base + (i - (count - 1) / 2) * 0.16, 0.0, radius))
            elif roll < 0.8:
                for i in range(6):
                    plan.append((base + (i - 2.5) * 0.137, 0.0, radius))
            else:
                plan.append((base - 0.05, 0.0, radius))
                plan.append((base + 0.05, 0.0, radius))
            speed += 0.3

        elif boss.kind == 5:
            # F-117 «Ночной ястреб»: скрытные очереди
            if boss.phase == 2 and roll < 0.5:
                count = 7
                for i in range(count):
                    plan.append((base + (i - 3) * 0.1, 0.008, radius))
            elif roll < 0.82:
                for i in range(3):
                    plan.append((base + (i - 1) * 0.07, 0.0, radius))
            else:
                plan.append((base - 0.12, 0.0, radius))
                plan.append((base + 0.12, 0.0, radius))
            speed += 0.25

        elif boss.kind == 6:
            # МИГ-31 «Ловчий»: снайперские скоростные пуски
            if boss.phase == 2 and roll < 0.45:
                count = 7
                for i in range(count):
                    plan.append((base + (i - 3) * 0.09, 0.012, radius))
            elif roll < 0.85:
                for i in range(3):
                    plan.append((base + (i - 1) * 0.055, 0.0, radius))
            else:
                plan.append((base - 0.03, 0.0, radius))
                plan.append((base + 0.03, 0.0, radius))
            speed += 0.85

        elif boss.kind == 7:
            # А-50 «Всевидящее око»: круговые волны
            pos = boss.rect.center
            if boss.phase == 2 and roll < 0.5:
                count = 14
                for i in range(count):
                    plan.append((i * TAU / count + boss.angle_offset, 0.0, radius - 1))
                boss.angle_offset += 0.26
            elif roll < 0.8:
                count = 9
                for i in range(count):
                    plan.append((i * TAU / count + boss.angle_offset, 0.0, radius))
                boss.angle_offset += 0.4
            else:
                for i in range(3):
                    plan.append((base + (i - 1) * 0.1, 0.0, radius))
            speed -= 0.4

        elif boss.kind == 8:
            # Ту-95МС: турельные очереди и спираль
            if boss.phase == 2 and roll < 0.5:
                count = 10
                for i in range(count):
                    plan.append((i * TAU / count + boss.angle_offset, 0.0, radius))
                boss.angle_offset += 0.22
            elif roll < 0.84:
                for i in range(5):
                    plan.append((base + (i - 2) * 0.14, 0.0, radius))
            else:
                plan.append((base - 0.05, 0.0, radius))
                plan.append((base + 0.05, 0.0, radius))
            speed -= 0.15

        elif boss.kind == 9:
            # B-52H: ковровая бомбардировка
            self.drop_boss_bombs(boss, 5 if boss.phase == 1 else 7)
            if boss.phase == 2 and roll < 0.42:
                count = 10
                for i in range(count):
                    plan.append((base + (i - (count - 1) / 2) * 0.15, 0.0, radius))
            else:
                for i in range(6):
                    plan.append((base + (i - 2.5) * 0.15, 0.0, radius))
            speed += 0.15

        elif boss.kind == 10:
            # F-16C «Гадюка»: быстрые снайперские очереди
            if boss.phase == 2 and roll < 0.5:
                count = 8
                for i in range(count):
                    plan.append((base + (i - 3.5) * 0.075, 0.0, radius))
            elif roll < 0.84:
                for i in range(3):
                    plan.append((base + (i - 1) * 0.05, 0.0, radius))
            else:
                plan.append((base - 0.02, 0.0, radius))
                plan.append((base + 0.02, 0.0, radius))
            speed += 1.05

        else:
            # Су-34 «Утёнок»: тяжёлые залпы и бомбы
            if boss.phase == 2 and roll < 0.45:
                count = 7
                for i in range(count):
                    plan.append((base + (i - 3) * 0.12, 0.0, radius + 1))
            elif roll < 0.8:
                for i in range(4):
                    plan.append((base + (i - 1.5) * 0.1, 0.0, radius + 1))
            else:
                self.drop_boss_bombs(boss, 3)
                for i in range(3):
                    plan.append((base + (i - 1) * 0.09, 0.0, radius))
            speed += 0.4

        # Первые два босса стреляют реже и не так плотно.
        ease = 0.55 if self.map_index == 0 else (0.76 if self.map_index == 1 else 1.0)
        limit = max(1, int(len(plan) * ease + 0.5))
        if len(plan) > limit:
            step = len(plan) / limit
            plan = [plan[int(i * step)] for i in range(limit)]
        speed *= 0.82 if self.map_index == 0 else (0.92 if self.map_index == 1 else 1.0)
        speed = min(12.5, speed)
        if self.map_index <= 1:
            plan = [(angle, homing * 0.55, radius)
                    for angle, homing, radius in plan]

        shot_style = cfg.get("shot_style", "orb")
        if shot_style == "bomb":
            shot_style = "shell"
        for angle, homing, shot_radius in plan:
            self.spawn_enemy_shot(
                pos, angle, speed, shot_color,
                radius=shot_radius, homing=homing, style=shot_style,
            )

    def enter_phase_two(self):
        if self.boss is None:
            return
        self.boss.set_phase(2)
        self.banner_text = "БОСС В ЯРОСТИ · ФАЗА 2"
        self.banner_timer = 1900
        self.set_flash((255, 120, 80), 90)
        self.add_shake(11)
        for shot in self.enemy_bullets:
            shot.dead = True
        self.invuln_timer = max(self.invuln_timer, 800)
        adds = 0 if self.map_index == 0 else (1 if self.map_index == 1 else 2)
        for _ in range(min(adds, 6 - len(self.enemies))):
            self.enemies.append(Fighter(self.level, self.map_index))

    def defeat_boss(self):
        boss = self.boss
        if boss is None:
            return
        center = boss.rect.center
        self.boss = None
        self.boss_state = "victory"
        self.victory_timer = 0.0
        self.bosses_killed += 1
        self.record_map_progress()
        self.add_score(500)
        self.texts.append(FloatingText((center[0], center[1] - 40), "+500", (255, 220, 100), 40, 1500))

        for _ in range(6):
            pos = (center[0] + random.randint(-110, 110),
                   center[1] + random.randint(-55, 55))
            self.spawn_explosion(pos, random.uniform(0.8, 1.6), shake=False)
        self.spawn_explosion(center, 2.4, shake=True)
        self.add_shake(22)
        self.set_flash((255, 255, 220), 170)

        for enemy in self.enemies:
            self.spawn_explosion(enemy.rect.center, 0.55, shake=False)
        self.enemies.clear()
        self.enemy_bullets.clear()
        self.player_bullets.clear()
        self.player_missiles.clear()

        # без заставки и паузы: сразу летим в следующий сектор
        self.advance_map()
        self.spawn_drop(pos=(WIDTH // 2 - 42, HEIGHT // 2 - 10))
        self.spawn_drop(pos=(WIDTH // 2 + 42, HEIGHT // 2 + 6))

    def advance_map(self):
        self.map_index += 1
        self.boss_state = "none"
        self.boss = None
        self.victory_timer = 0.0
        self.boss_progress_start = self.score
        self.boss_next_score = self.score + BOSS_RESPAWN_GAP
        self.sector_start_score = self.score

        self.enemies.clear()
        self.player_bullets.clear()
        self.player_missiles.clear()
        self.enemy_bullets.clear()
        self.drops.clear()

        self.player.rect.center = (110, HEIGHT // 2)
        self.lives = min(MAX_LIVES, self.lives + 1)
        self.shield_timer = max(self.shield_timer, 4000)
        self.invuln_timer = max(self.invuln_timer, 1300)
        self.enemy_timer = 900.0
        self.drop_timer = 4300.0
        self.altitude = 0.0
        self.altitude_stage = 0
        self.climbing = False
        self.camera_x = 0.0
        self.fly_forward = 0.0

        if get_theme(self.theme_index).get("clouds", True):
            self.clouds = [Cloud(self.theme_index, initial=True) for _ in range(6)]
        else:
            self.clouds = []
        threat = 1 + int(round(threat_skill(self.level, self.map_index) * 9))
        self.banner_text = (f"СЕКТОР {self.map_index + 1} · "
                            f"{get_theme(self.theme_index)['name']} · "
                            f"УГРОЗА {threat}/10")
        self.banner_timer = 2600

    # --------------------------------------------------------
    #  УРОН ИГРОКУ
    # --------------------------------------------------------

    def player_hit(self):
        if self.hit_cd > 0 or self.game_over:
            return False

        if self.player.spec.get("immortal"):
            # «ФЕНИКС» нельзя сбить: попадания только встряхивают машину
            self.hit_cd = 320
            self.invuln_timer = max(self.invuln_timer, 450)
            self.spawn_shield_burst(self.player.rect.center)
            self.add_shake(3)
            self.set_flash((255, 214, 110), 35)
            return True

        if self.shield_timer > 0:
            self.hit_cd = 430
            self.spawn_shield_burst(self.player.rect.center)
            return True

        if self.invuln_timer > 0:
            return False

        self.lives -= 1
        self.invuln_timer = 1600
        self.hit_cd = 250
        self.add_shake(14)
        self.set_flash((255, 70, 60), 105)
        self.spawn_explosion(self.player.rect.center, 1.0)
        self.texts.append(FloatingText(
            (self.player.rect.centerx, self.player.rect.centery - 34),
            "-1 ЖИЗНЬ", (255, 110, 100), 20, 900
        ))

        if self.lives <= 0:
            self.player_die()
        return True

    def player_die(self):
        if self.game_over or self.player.spec.get("immortal"):
            return
        self.game_over = True
        self.game_over_timer = 0.0
        self.invuln_timer = 0
        self.shield_timer = 0
        self.double_timer = 0
        self.rapid_timer = 0
        if self.wingman is not None:
            self.spawn_explosion(self.wingman.rect.center, 1.1, shake=True)
            self.wingman = None
        self.spawn_explosion(self.player.rect.center, 2.3, shake=True)
        self.add_shake(24)
        self.set_flash((255, 220, 180), 170)

        self.commit_run_stats()

    # --------------------------------------------------------
    #  БОНУСЫ
    # --------------------------------------------------------

    def collect_drop(self, drop):
        color = drop.color
        if drop.kind == "heart":
            if self.lives < MAX_LIVES:
                self.lives += 1
                text = "+1 ЖИЗНЬ"
            else:
                self.add_score(50)
                text = "+50 ОЧКОВ"
        elif drop.kind == "shield":
            self.shield_timer = max(self.shield_timer, 9000)
            text = "ЩИТ 9 СЕК"
            self.set_flash((90, 200, 255), 50)
        elif drop.kind == "double":
            self.double_timer = max(self.double_timer, 12000)
            text = "ДВОЙНОЙ ОГОНЬ 12 СЕК"
            self.set_flash((255, 200, 80), 50)
        elif drop.kind == "rapid":
            self.rapid_timer = max(self.rapid_timer, 10000)
            text = "СКОРОСТРЕЛ 10 СЕК"
            self.set_flash((110, 255, 190), 45)
        elif drop.kind == "bomb":
            text = "АВИАБОМБА!"
            self.bomb_strike()
        elif drop.kind == "wingman":
            if self.wingman is None:
                self.wingman = Wingman(PLANES[self.plane_index])
                text = "ВЕДОМЫЙ В СТРОЮ"
            else:
                self.wingman.upgrade()
                text = f"ВЕДОМЫЙ УР.{self.wingman.level}"
            self.set_flash((140, 205, 255), 45)
        elif drop.kind == "missile":
            need = max(0, self.missile_max - self.missile_ammo)
            if need:
                gain = min(2, need)
                self.missile_ammo += gain
                text = f"+{gain} РАКЕТЫ"
            else:
                self.add_score(150)
                text = "+150 ОЧКОВ"
            self.set_flash((255, 122, 220), 45)
        else:
            self.add_score(300)
            text = "+300 ОЧКОВ"

        self.texts.append(FloatingText(
            (drop.rect.centerx, drop.rect.centery - 12), text, color, 20, 1200
        ))
        for i in range(12):
            angle = TAU * i / 12
            self.add_particle(
                drop.rect.centerx, drop.rect.centery,
                math.cos(angle) * 2.0, math.sin(angle) * 2.0,
                420, color, 5, drag=0.94,
            )
        self.add_shake(2)

    def bomb_strike(self):
        self.set_flash((255, 232, 180), 120)
        self.add_shake(16)
        self.shockwaves.append(Shockwave(
            self.player.rect.center, max_radius=540, duration=820,
            color=(255, 198, 96), width=4, broken=True,
        ))
        for enemy in self.enemies:
            enemy.dead = True
            points = 25 if isinstance(enemy, Fighter) else 10
            self.add_score(points)
            self.spawn_explosion(enemy.rect.center, 0.55, shake=False)
        self.enemies.clear()

        for shot in self.enemy_bullets:
            self.add_particle(
                shot.rect.centerx, shot.rect.centery,
                random.uniform(-1.5, 1.5), random.uniform(-1.5, 1.5),
                random.randint(160, 320), (255, 220, 150), 8,
                kind="spark",
            )
        self.enemy_bullets.clear()

        if self.boss is not None and not self.boss.entering:
            self.boss.hit(18 + self.level * 6)
            if self.boss.hp <= 0:
                self.defeat_boss()

    # --------------------------------------------------------
    #  ОБНОВЛЕНИЕ
    # --------------------------------------------------------

    def shoot(self):
        if self.game_over:
            return
        spec = PLANES[self.plane_index]
        self.shoot_cd = spec["delay"] * (0.45 if self.rapid_timer > 0 else 1.0)

        shots = int(spec.get("shots", 1))
        damage = int(spec.get("damage", 1))
        is_double = self.double_timer > 0
        if is_double:
            shots *= 2
        if shots <= 1:
            offsets = (0,)
        elif shots == 2:
            offsets = (-7, 7)
        elif shots == 3:
            offsets = (-10, 0, 10)
        else:
            offsets = (-14, -5, 5, 14)
        gun = spec.get("gun", {})
        style = gun.get("style", "tracer")
        color = gun.get("color", (255, 240, 120))
        core = gun.get("core", (255, 255, 235))
        if is_double:
            color = lighten(color, 0.16)
            core = (255, 255, 255)
        speed = float(gun.get("speed", 15.0))

        for offset in offsets:
            pos = (self.player.rect.right - 2, self.player.rect.centery + offset)
            self.player_bullets.append(
                Bullet(pos, color, speed, damage, style=style, core=core)
            )
            self.add_particle(
                pos[0] + 10, pos[1], 0, 0,
                90, core, 14,
            )

        self.add_shake(0.7)

    # --------------------------------------------------------
    #  РАКЕТЫ ИГРОКА
    # --------------------------------------------------------

    def _missile_targets(self, count):
        candidates = [enemy for enemy in self.enemies
                      if not enemy.dead
                      and not getattr(enemy, "intangible", False)]
        if (self.boss is not None and not self.boss.dead
                and not self.boss.entering):
            candidates.append(self.boss)
        if not candidates:
            return []
        px, py = self.player.rect.center

        def distance(target):
            return ((target.rect.centerx - px) ** 2
                    + (target.rect.centery - py) ** 2)

        candidates.sort(key=distance)
        return candidates[:count]

    def fire_player_missiles(self):
        if self.game_over or self.missile_ammo <= 0 or self.missile_cd > 0:
            return
        spec = PLANES[self.plane_index]
        count = min(2, self.missile_ammo)
        targets = self._missile_targets(count)
        color = spec.get("accent", (255, 214, 100))
        damage = int(spec.get("missile_damage", 13 + spec.get("damage", 1) * 2))
        speed = 9.2 + self.level * 0.25

        for i in range(count):
            # ракеты сходят с пилонов под крылом
            offset = 7 if i % 2 == 0 else 12
            pos = (self.player.rect.centerx + 10 + i * 6,
                   self.player.rect.centery + offset)
            target = targets[i] if i < len(targets) else None
            missile = PlayerMissile(
                pos, target, color, damage=damage, speed=speed,
                turn_rate=4.2 + self.level * 0.18,
            )
            missile.angle = 0.04 if i % 2 == 0 else 0.12
            self.player_missiles.append(missile)
            self.missile_ammo -= 1
            self.add_particle(pos[0] - 6, pos[1], 0, 0, 190,
                              (255, 242, 190), 16, kind="fire")
            for _ in range(4):
                self.add_particle(
                    pos[0] - 8, pos[1],
                    -random.uniform(0.4, 1.3), random.uniform(-0.4, 0.4),
                    random.randint(320, 600),
                    random.choice(((120, 122, 134), (160, 162, 174))),
                    random.randint(6, 11), kind="smoke", gravity=-0.02,
                )

        self.missile_cd = 1150.0
        self.texts.append(FloatingText(
            (self.player.rect.centerx - 10, self.player.rect.centery - 34),
            "ПУСК РАКЕТ", color, 16, 800,
        ))
        self.add_shake(2.2)
        self.set_flash(color, 20)

    def update_player_trail(self, dt):
        """Живой след двигателя и инверсионные струи на высоте."""
        self.engine_timer -= dt
        if self.engine_timer <= 0:
            immortal = bool(self.player.spec.get("immortal"))
            x, y = self.player.local_point("nozzle")
            self.add_particle(
                x, y, -random.uniform(0.6, 1.6), random.uniform(-0.28, 0.28),
                random.randint(120, 220),
                (255, 226, 140) if immortal else (255, 168, 80),
                random.randint(4, 7), kind="fire",
            )
            if random.random() < 0.55:
                self.add_particle(
                    x - 6, y + random.uniform(-3, 3),
                    -random.uniform(0.5, 1.2), random.uniform(-0.2, 0.2),
                    random.randint(320, 560), (124, 126, 138),
                    random.randint(5, 9), kind="smoke", gravity=-0.012,
                )
            self.engine_timer = 44 if self.altitude < 0.5 else 28

        if self.altitude > 0.28:
            # инверсионный след: с законцовки крыла и за соплом
            for key in ("wingtip", "nozzle"):
                if random.random() < 0.55:
                    tx, ty = self.player.local_point(key)
                    self.add_particle(
                        tx - 4, ty,
                        -random.uniform(0.2, 0.55),
                        random.uniform(-0.12, 0.12),
                        random.randint(260, 430), (220, 238, 255),
                        random.randint(2, 4), kind="smoke",
                        gravity=-0.004,
                    )

        if self.climbing:
            # при наборе высоты из-под крыльев срываются завихрения
            wx, wy = self.player.local_point("wingtip")
            for dy in (-6, 0):
                if random.random() < 0.75:
                    self.add_particle(
                        wx + random.randint(-4, 4),
                        wy + dy,
                        -random.uniform(0.8, 1.8),
                        random.uniform(0.6, 1.6),
                        random.randint(220, 360), (235, 246, 255),
                        random.randint(2, 5), kind="smoke",
                        gravity=0.004,
                    )

    def draw_weather(self, screen):
        """Осадки, пыль, метеоры и сияние процедурных секторов."""
        theme = get_theme(self.theme_index)
        weather = theme.get("weather")
        if not weather:
            return
        fade = clamp(1.0 - self.altitude / 0.65, 0.0, 1.0)
        alpha = int(255 * fade)
        if alpha < 8:
            return
        layer = build_weather_layer(self.theme_index)
        if layer is None:
            return
        speed = {"rain": 2.4, "snow": 0.6, "dust": 1.1,
                 "aurora": 0.25, "meteors": 1.6}.get(weather, 0.8)
        scroll_x = -int((self.camera_x * 0.6 + self.anim_time * speed)
                        % (WIDTH * 2))
        scroll_y = int((self.anim_time * speed * 0.55) % HEIGHT)
        layer.set_alpha(alpha)
        for gx in (scroll_x, scroll_x + WIDTH * 2):
            for gy in (scroll_y - HEIGHT, scroll_y):
                screen.blit(layer, (gx, gy))
        layer.set_alpha(None)

    def update_altitude(self, dt, keys):
        """Высота набирается постепенно: держим вверх у кромки экрана.

        Нельзя «телепортироваться» в космос: подъём занимает время,
        а спуск начинается только у нижней кромки.
        """
        seconds = dt / 1000.0
        up = keys[pygame.K_UP] or keys[pygame.K_w]
        down = keys[pygame.K_DOWN] or keys[pygame.K_s]
        at_ceiling = self.player.rect.top <= 2
        at_floor = self.player.rect.bottom >= HEIGHT - 2

        self.climbing = False
        if up and at_ceiling and self.altitude < 1.0:
            if self.altitude < 0.45:
                rate = 0.080
            elif self.altitude < 0.66:
                rate = 0.065
            elif self.altitude < 0.84:
                rate = 0.050
            else:
                rate = 0.040
            self.altitude = min(1.0, self.altitude + rate * seconds)
            self.climbing = True
        elif down and at_floor and self.altitude > 0.0:
            self.altitude = max(0.0, self.altitude - 0.20 * seconds)

        # стадии неба
        stage = 0
        for index, threshold in enumerate((0.22, 0.45, 0.66, 0.84, 0.95), start=1):
            if self.altitude >= threshold:
                stage = index
        if stage > self.altitude_stage:
            names = {
                1: "НАБОР ВЫСОТЫ · АТМОСФЕРА",
                2: "СТРАТОСФЕРА · ВОЗДУХ РАЗРЕЖЕН",
                3: "ВЕРХНЯЯ АТМОСФЕРА · ТЕМНОТА",
                4: "ГРАНИЦА КОСМОСА",
                5: "КОСМОС · ОРБИТА",
            }
            self.banner_text = names.get(stage, "ВЫСОТА")
            self.banner_timer = 2100
            self.set_flash((130, 205, 255), 35 + stage * 8)
            self.add_shake(1.5 + stage * 0.4)
            if stage >= 4:
                # в космосе появляются космические бомбардировщики
                for _ in range(stage - 3):
                    if len(self.enemies) < 10:
                        self.enemies.append(SpaceBomber(self.level, self.map_index))
        self.altitude_stage = stage

    def draw_atmosphere(self, screen):
        altitude = self.altitude
        if altitude <= 0.015:
            return
        fade = clamp((altitude - 0.02) / 0.78, 0.0, 1.0)
        veil = get_atmo_gradient()
        veil.set_alpha(int(212 * fade ** 1.1))
        screen.blit(veil, (0, 0))

        star_alpha = int(240 * clamp((altitude - 0.32) / 0.48, 0.0, 1.0))
        if star_alpha > 0:
            stars = get_space_star_layer()
            stars.set_alpha(star_alpha)
            screen.blit(stars, (0, 0))

        if altitude > 0.78:
            limb = get_earth_limb()
            limb.set_alpha(int(255 * clamp((altitude - 0.78) / 0.18, 0.0, 1.0)))
            screen.blit(limb, (0, HEIGHT - limb.get_height()))

        if altitude > 0.72:
            streak = int(55 * clamp((altitude - 0.72) / 0.25, 0.0, 1.0))
            if streak > 0:
                for i in range(11):
                    y = (i * 61 + int(self.anim_time * 0.22)) % HEIGHT
                    x = (int(self.anim_time * 0.9) + i * 173) % (WIDTH + 320) - 160
                    pygame.draw.line(screen, (70, 120, 190),
                                     (x, y), (x + 42 + (i % 4) * 24, y), 1)

    def draw_scene(self, screen):
        """Прокручиваемая панорама земли. С высотой уходит вниз и тает."""
        alpha = int(255 * clamp(1.0 - self.altitude * 2.1, 0.0, 1.0))
        if alpha <= 3:
            return
        # живая многослойная карта (scenery.py): параллакс и анимация
        scenery = get_scenery(get_theme(self.theme_index), self.theme_index)
        scenery.draw(screen, self.camera_x, self.anim_time,
                     int(self.altitude * HEIGHT), alpha)

    def update(self, dt):
        # ---- победа над боссом: салют и переход ----
        if self.victory_timer > 0:
            self.victory_timer -= dt
            self.flash_alpha = max(0.0, self.flash_alpha - dt * 0.32)
            self.banner_timer = max(0.0, self.banner_timer - dt)
            if random.random() < 0.10:
                fire_pos = (random.randint(220, WIDTH - 220), random.randint(80, HEIGHT - 150))
                self.spawn_explosion(fire_pos, random.uniform(0.35, 0.65), shake=False)
            self.update_effects(dt)
            if self.victory_timer <= 0:
                self.advance_map()
            return

        # ---- таймеры ----
        self.shield_timer = max(0.0, self.shield_timer - dt)
        self.double_timer = max(0.0, self.double_timer - dt)
        self.rapid_timer = max(0.0, self.rapid_timer - dt)
        self.invuln_timer = max(0.0, self.invuln_timer - dt)
        self.hit_cd = max(0.0, self.hit_cd - dt)
        self.banner_timer = max(0.0, self.banner_timer - dt)
        self.flash_alpha = max(0.0, self.flash_alpha - dt * 0.32)
        self.shake *= 0.9 ** (dt / 16.67)
        if self.shake < 0.4:
            self.shake = 0.0

        self.missile_cd = max(0.0, self.missile_cd - dt)
        if self.missile_ammo < self.missile_max:
            self.missile_reload += dt
            if self.missile_reload >= self.missile_reload_time:
                self.missile_reload = 0.0
                self.missile_ammo += 1
        else:
            self.missile_reload = 0.0

        if self.combo_timer > 0:
            self.combo_timer -= dt
            if self.combo_timer <= 0:
                self.combo = 0
                self.combo_timer = 0.0

        # ---- босс: предупреждение и появление ----
        if self.boss_state == "none" and self.score >= self.boss_next_score:
            self.start_boss_warning()

        if self.boss_state == "warning":
            self.warning_timer -= dt
            if self.warning_timer <= 0:
                self.spawn_boss()

        # ---- спавн врагов, облаков и бонусов ----
        if self.boss_state == "none":
            self.enemy_timer -= dt
            if self.enemy_timer <= 0:
                self.spawn_enemy()
                self.enemy_timer = self.enemy_interval()

        self.cloud_timer -= dt
        if self.cloud_timer <= 0:
            self.spawn_cloud()
            self.cloud_timer = random.randint(900, 2100)

        if self.boss_state != "victory" and len(self.drops) < 4:
            self.drop_timer -= dt
            if self.drop_timer <= 0:
                self.spawn_drop()
                self.drop_timer = random.randint(4800, 7600)

        # ---- игрок ----
        keys = pygame.key.get_pressed()

        # карта живёт и движется: вперёд — быстрее, назад — медленнее
        forward = 0.0
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            forward += 1.0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            forward -= 0.7
        self.fly_forward += (forward - self.fly_forward) * min(1.0, dt / 180.0)
        cruise = (1.2 + self.fly_forward * 7.6) * (1.0 + self.altitude * 0.35)
        self.camera_x += cruise * (dt / 16.67)

        self.player.update(keys, dt)
        self.update_altitude(dt, keys)
        self.update_player_trail(dt)
        if self.wingman is not None:
            self.wingman.update(dt, self)
        self.shoot_cd -= dt
        if keys[pygame.K_SPACE] and self.shoot_cd <= 0:
            self.shoot()
        if (keys[pygame.K_x] or keys[pygame.K_f]) and self.missile_cd <= 0:
            self.fire_player_missiles()

        # ---- объекты ----
        for enemy in self.enemies:
            enemy.update(dt, self)
        for bullet in self.player_bullets:
            bullet.update(dt, self)
        for missile in self.player_missiles:
            missile.update(dt, self)
        for shot in self.enemy_bullets:
            shot.update(dt, self)
        for drop in self.drops:
            drop.update(dt)

        if self.boss is not None:
            wants_to_shoot = self.boss.update(
                dt, self.anim_time,
                self.player.rect.centery if self.player_alive() else None)
            if wants_to_shoot:
                self.boss_attack()

        # ---- столкновения ----
        self.handle_collisions()

        if self.boss is not None and self.boss.phase == 1 and self.boss.hp <= self.boss.max_hp * 0.5:
            self.enter_phase_two()

        # ---- эффекты и очистка ----
        self.update_effects(dt)

        self.enemies = [e for e in self.enemies if not e.dead]
        self.player_bullets = [b for b in self.player_bullets if not b.dead]
        self.player_missiles = [m for m in self.player_missiles if not m.dead]
        self.enemy_bullets = [b for b in self.enemy_bullets if not b.dead]
        self.drops = [d for d in self.drops if not d.dead]

    def update_effects(self, dt):
        for particle in self.particles:
            particle.update(dt)
        self.particles = [p for p in self.particles if not p.dead]

        for explosion in self.explosions:
            explosion.update(dt)
        self.explosions = [e for e in self.explosions if not e.dead]

        for wave in self.shockwaves:
            wave.update(dt)
        self.shockwaves = [w for w in self.shockwaves if not w.dead]

        for text in self.texts:
            text.update(dt)
        self.texts = [t for t in self.texts if not t.dead]

        alive_clouds = []
        cloud_drift = 0.5 + self.fly_forward * 2.2
        for cloud in self.clouds:
            if cloud.update(dt, drift=cloud_drift):
                alive_clouds.append(cloud)
        self.clouds = alive_clouds

    # --------------------------------------------------------
    #  СТОЛКНОВЕНИЯ
    # --------------------------------------------------------

    def damage_enemy(self, enemy, damage):
        """Наносит урон врагу, корректно обрабатывая HP и смерть."""
        if isinstance(enemy, (SpaceBomber, Asteroid, ShieldDrone,
                              StealthFighter, ShrinkingFighter, Kamikaze,
                              BossMine, Fighter)):
            destroyed = enemy.hit(damage)
        else:
            enemy.dead = True
            destroyed = True
        if destroyed:
            enemy.dead = True
            if hasattr(enemy, "on_death"):
                enemy.on_death(self)
        return destroyed

    def handle_collisions(self):
        if self.game_over:
            return

        player_box = self.player.hitbox()

        # пули игрока по обычным врагам
        for bullet in self.player_bullets:
            if bullet.dead:
                continue
            for enemy in self.enemies:
                if enemy.dead or getattr(enemy, "intangible", False):
                    continue
                if bullet.rect.colliderect(enemy.rect):
                    bullet.dead = True
                    destroyed = self.damage_enemy(enemy, bullet.damage)
                    if not destroyed:
                        self.add_particle(
                            bullet.rect.centerx, bullet.rect.centery, 0, 0,
                            130, (255, 240, 190), 10, kind="fire",
                        )
                        break
                    if isinstance(enemy, SpaceBomber):
                        base_points, blast, chance = 120, 1.35, 0.9
                    elif isinstance(enemy, Asteroid):
                        base_points, blast, chance = 30, 0.8, 0.10
                    elif isinstance(enemy, ShieldDrone):
                        base_points, blast, chance = 70, 0.9, 0.30
                    elif isinstance(enemy, StealthFighter):
                        base_points, blast, chance = 55, 0.8, 0.22
                    elif isinstance(enemy, ShrinkingFighter):
                        base_points, blast, chance = 85, 1.0, 0.30
                    elif isinstance(enemy, Kamikaze):
                        base_points, blast, chance = 45, 0.7, 0.16
                    elif isinstance(enemy, BossMine):
                        base_points, blast, chance = 15, 0.6, 0.05
                    elif isinstance(enemy, Fighter):
                        base_points = 25 + 15 * (enemy.max_hp - 1)
                        blast, chance = 0.55 + 0.08 * enemy.max_hp, 0.12
                    else:
                        base_points, blast, chance = 10, 0.55, 0.12
                    points = self.register_kill(base_points, enemy.rect.center)
                    self.spawn_explosion(enemy.rect.center, blast, shake=False)
                    self.texts.append(FloatingText(
                        enemy.rect.center, f"+{points}", (255, 225, 120), 17, 750
                    ))
                    if random.random() < chance:
                        self.spawn_drop(pos=enemy.rect.center)
                    break

        # ракеты игрока по обычным врагам
        for missile in self.player_missiles:
            if missile.dead:
                continue
            for enemy in self.enemies:
                if enemy.dead or getattr(enemy, "intangible", False):
                    continue
                if missile.rect.colliderect(enemy.rect):
                    missile.dead = True
                    destroyed = self.damage_enemy(enemy, missile.damage)
                    if not destroyed:
                        self.spawn_explosion(missile.rect.center, 0.45, shake=False)
                        break
                    if isinstance(enemy, SpaceBomber):
                        base_points, blast, chance = 150, 1.6, 0.95
                    elif isinstance(enemy, Asteroid):
                        base_points, blast, chance = 40, 0.9, 0.15
                    elif isinstance(enemy, ShieldDrone):
                        base_points, blast, chance = 90, 1.1, 0.34
                    elif isinstance(enemy, StealthFighter):
                        base_points, blast, chance = 75, 1.0, 0.26
                    elif isinstance(enemy, ShrinkingFighter):
                        base_points, blast, chance = 115, 1.2, 0.34
                    elif isinstance(enemy, Kamikaze):
                        base_points, blast, chance = 60, 0.9, 0.20
                    elif isinstance(enemy, BossMine):
                        base_points, blast, chance = 20, 0.7, 0.06
                    elif isinstance(enemy, Fighter):
                        base_points, blast, chance = 35, 0.9, 0.16
                    else:
                        base_points, blast, chance = 18, 0.9, 0.16
                    points = self.register_kill(base_points, enemy.rect.center)
                    self.spawn_explosion(enemy.rect.center, blast, shake=False)
                    self.texts.append(FloatingText(
                        enemy.rect.center, f"+{points}", (255, 225, 160), 19, 850
                    ))
                    if random.random() < chance:
                        self.spawn_drop(pos=enemy.rect.center)
                    break

        # пули игрока по ракетам — их можно сбить
        for bullet in self.player_bullets:
            if bullet.dead:
                continue
            for shot in self.enemy_bullets:
                if shot.dead or getattr(shot, "delay", 0) > 0:
                    continue
                if not getattr(shot, "shootable", False):
                    continue
                if bullet.rect.colliderect(shot.rect):
                    bullet.dead = True
                    hit_pos = shot.rect.center
                    destroyed = shot.hit(bullet.damage)
                    self.add_particle(
                        hit_pos[0], hit_pos[1], 0, 0, 160,
                        (255, 236, 190), 14, kind="fire",
                    )
                    for i in range(6):
                        angle = random.uniform(0, TAU)
                        self.add_particle(
                            hit_pos[0], hit_pos[1],
                            math.cos(angle) * random.uniform(1.0, 3.2),
                            math.sin(angle) * random.uniform(1.0, 3.2),
                            random.randint(150, 340), (255, 210, 140),
                            random.randint(2, 4), kind="spark",
                        )
                    if destroyed:
                        shot.dead = True
                        self.spawn_explosion(hit_pos, 0.5, shake=False)
                        points = self.register_kill(15, hit_pos)
                        self.texts.append(FloatingText(
                            hit_pos, f"+{points}", (255, 210, 140), 14, 650
                        ))
                    break

        # пули игрока по боссу — только по реальному силуэту
        if self.boss is not None:
            for bullet in self.player_bullets:
                if bullet.dead:
                    continue
                if self.boss.collides_rect(bullet.rect):
                    bullet.dead = True
                    hit_pos = bullet.rect.center
                    self.boss.hit(bullet.damage)
                    self.add_particle(
                        hit_pos[0], hit_pos[1],
                        random.uniform(-1, 1), random.uniform(-1, 0.4),
                        random.randint(120, 240), (255, 236, 180), 8,
                        kind="fire",
                    )
                    for i in range(6):
                        angle = random.uniform(0, TAU)
                        self.add_particle(
                            hit_pos[0], hit_pos[1],
                            math.cos(angle) * random.uniform(1.5, 4.0),
                            math.sin(angle) * random.uniform(1.5, 4.0),
                            random.randint(150, 380),
                            random.choice(((255, 240, 160), (255, 180, 80))),
                            random.randint(2, 4),
                            kind="spark",
                        )
                    if self.boss.hp <= 0:
                        self.defeat_boss()
                        return

        # ракеты игрока по боссу
        if self.boss is not None:
            for missile in self.player_missiles:
                if missile.dead:
                    continue
                if self.boss.collides_rect(missile.rect):
                    missile.dead = True
                    hit_pos = missile.rect.center
                    self.boss.hit(missile.damage)
                    self.spawn_explosion(hit_pos, 0.65, shake=False)
                    self.add_shake(2.5)
                    self.texts.append(FloatingText(
                        (hit_pos[0], hit_pos[1] - 18),
                        f"-{missile.damage} HP", (255, 190, 110), 17, 800,
                    ))
                    if self.boss.hp <= 0:
                        self.defeat_boss()
                        return

        # бонусы
        pickup_box = self.player.rect.inflate(16, 16)
        for drop in self.drops:
            if not drop.dead and pickup_box.colliderect(drop.rect):
                drop.dead = True
                self.collect_drop(drop)

        # вражеские снаряды по игроку
        for shot in self.enemy_bullets:
            if shot.dead or getattr(shot, "delay", 0) > 0:
                continue
            if shot.rect.colliderect(player_box):
                shot.dead = True
                self.player_hit()
                if self.game_over:
                    return

        # вражеские снаряды по ведомому
        if self.wingman is not None:
            for shot in self.enemy_bullets:
                if shot.dead or getattr(shot, "delay", 0) > 0:
                    continue
                if shot.rect.colliderect(self.wingman.rect):
                    shot.dead = True
                    self.spawn_explosion(shot.rect.center, 0.3, shake=False)
                    self.wingman.hit()
                    if self.wingman.dead:
                        center = self.wingman.rect.center
                        self.spawn_explosion(center, 0.95, shake=True)
                        self.texts.append(FloatingText(
                            (center[0], center[1] - 26), "ВЕДОМЫЙ СБИТ",
                            (150, 210, 255), 19, 1200
                        ))
                        self.wingman = None
                    break

        # корпус врага
        for enemy in self.enemies:
            if enemy.dead or getattr(enemy, "intangible", False):
                continue
            if enemy.rect.colliderect(player_box):
                if isinstance(enemy, SpaceBomber):
                    enemy.hit(999)
                    self.spawn_explosion(enemy.rect.center, 1.4, shake=False)
                elif isinstance(enemy, Asteroid):
                    enemy.hit(999)
                    self.spawn_explosion(enemy.rect.center, 0.85, shake=False)
                else:
                    enemy.dead = True
                    self.spawn_explosion(enemy.rect.center, 0.6, shake=False)
                if self.shield_timer > 0:
                    self.add_score(10)
                self.player_hit()
                if self.game_over:
                    return

        # корпус босса — точное пересечение силуэтов
        if self.boss is not None and self.boss.collides_rect(player_box):
            self.player_hit()
            self.player.rect.x = max(6, self.player.rect.x - 24)

    # --------------------------------------------------------
    #  ОТРИСОВКА
    # --------------------------------------------------------

    def draw(self):
        screen = self.screen
        screen.blit(build_sky(self.theme_index), (0, 0))

        if get_theme(self.theme_index)["stars"]:
            stars = _star_cache.get(self.theme_index)
            if stars is not None:
                offset = -int((self.camera_x * 0.15 + self.anim_time * 0.006) % 300)
                screen.blit(stars, (offset, 0))

        self.draw_atmosphere(screen)
        self.draw_scene(screen)
        self.draw_weather(screen)

        ox = oy = 0
        if self.shake > 0:
            ox = int(random.uniform(-self.shake, self.shake))
            oy = int(random.uniform(-self.shake, self.shake))

        cloud_alpha = int(255 * clamp(1.0 - self.altitude / 0.62, 0.0, 1.0))
        if cloud_alpha > 8:
            cloud_y = int(self.altitude * 300)
            for cloud in self.clouds:
                cloud.surf.set_alpha(cloud_alpha)
                screen.blit(cloud.surf, (cloud.rect.x + ox // 3,
                                         cloud.rect.y + cloud_y + oy // 3))

        for drop in self.drops:
            drop.draw(screen, ox, oy, self.anim_time)

        for enemy in self.enemies:
            enemy.draw(screen, ox, oy, self.anim_time)

        if self.boss is not None:
            self.boss.draw(screen, ox, oy, self.anim_time)

        # рамки захвата целей ракетами
        for missile in self.player_missiles:
            target = missile.target
            if target is None or missile.age > 1100:
                continue
            t_rect = target.rect.move(ox, oy).inflate(14, 14)
            pulse = int(self.anim_time / 120) % 2
            length = 10 if pulse else 7
            color = missile.color
            for cx, cy, sx, sy in (
                (t_rect.left, t_rect.top, 1, 1),
                (t_rect.right, t_rect.top, -1, 1),
                (t_rect.left, t_rect.bottom, 1, -1),
                (t_rect.right, t_rect.bottom, -1, -1),
            ):
                pygame.draw.line(screen, color, (cx, cy), (cx + length * sx, cy), 2)
                pygame.draw.line(screen, color, (cx, cy), (cx, cy + length * sy), 2)

        if self.wingman is not None and not self.game_over:
            self.wingman.draw(screen, ox, oy, self.anim_time)

        if not self.game_over:
            self.player.draw(
                screen, ox, oy, self.anim_time,
                shield=self.shield_timer > 0,
                double=self.double_timer > 0,
                invuln=self.invuln_timer > 0,
                immortal=bool(self.player.spec.get("immortal")),
            )

        for bullet in self.player_bullets:
            bullet.draw(screen, ox, oy, self.anim_time)

        for missile in self.player_missiles:
            missile.draw(screen, ox, oy, self.anim_time)

        for shot in self.enemy_bullets:
            shot.draw(screen, ox, oy, self.anim_time)

        for particle in self.particles:
            particle.draw(screen, ox, oy)

        for explosion in self.explosions:
            explosion.draw(screen, ox, oy)

        for wave in self.shockwaves:
            wave.draw(screen, ox, oy)

        for text in self.texts:
            text.draw(screen, ox, oy)

        screen.blit(get_vignette(), (0, 0))

        self.draw_hud(screen)

        if self.flash_alpha > 0:
            flash = pygame.Surface((WIDTH, HEIGHT))
            flash.fill(self.flash_color)
            flash.set_alpha(int(clamp(self.flash_alpha, 0, 190)))
            screen.blit(flash, (0, 0))

        if self.banner_timer > 0 and not self.game_over:
            alpha = 255 if self.banner_timer > 500 else int(255 * self.banner_timer / 500)
            banner = with_alpha(text_surf(self.banner_text, 27, (255, 226, 130), bold=True), alpha)
            banner_shadow = with_alpha(text_surf(self.banner_text, 27, (0, 0, 0), bold=True), alpha // 2)
            rect = banner.get_rect(center=(WIDTH // 2, 142))
            screen.blit(banner_shadow, rect.move(2, 2))
            screen.blit(banner, rect)

        if self.boss_state == "warning":
            self.draw_boss_warning(screen)

        if self.victory_timer > 0:
            self.draw_victory(screen)

        if self.game_over and self.game_over_timer > 450:
            self.draw_game_over(screen)

        if self.paused and not self.game_over:
            self.draw_pause(screen)

        pygame.display.flip()

    def draw_meter(self, screen, rect, ratio, color, back=(24, 32, 48)):
        ratio = clamp(ratio, 0.0, 1.0)
        pygame.draw.rect(screen, back, rect, border_radius=rect.h // 2)
        fill_w = int(rect.w * ratio)
        if fill_w > 2:
            fill_rect = pygame.Rect(rect.x, rect.y, max(2, fill_w), rect.h)
            pygame.draw.rect(screen, color, fill_rect, border_radius=rect.h // 2)
            highlight = pygame.Rect(fill_rect.x + 2, fill_rect.y + 2,
                                    max(0, fill_rect.w - 4), max(1, fill_rect.h // 3))
            if highlight.w > 0:
                pygame.draw.rect(screen, lighten(color, 0.4), highlight,
                                 border_radius=max(1, highlight.h // 2))
        pygame.draw.rect(screen, (150, 170, 200), rect, 1, border_radius=rect.h // 2)

    def draw_hud(self, screen):
        immortal = bool(self.player.spec.get("immortal"))
        # ---- жизни ----
        draw_panel(screen, pygame.Rect(18, 16, 224, 88),
                   fill=(40, 32, 10, 190) if immortal else (10, 20, 36, 205),
                   border=(255, 214, 110, 90) if immortal else (120, 165, 210, 70))
        draw_text(screen, "БЕССМЕРТНЫЙ" if immortal else "ЖИЗНИ", 16,
                  (255, 224, 130) if immortal else (185, 200, 220),
                  (36, 25), anchor="topleft", bold=immortal)
        if immortal:
            pulse = 0.7 + 0.3 * math.sin(self.anim_time * 0.006)
            draw_text(screen, "∞", 46, (255, 232, 150),
                      (60, 66), anchor="midleft", bold=True)
            draw_text(screen, "X-02S «ФЕНИКС»", 15, (255, 246, 200),
                      (110, 52), anchor="topleft", bold=True)
            draw_text(screen, "БРОНЯ: НЕУЯЗВИМ", 11,
                      (230, 210, 160), (110, 74), anchor="topleft")
            draw_glow(screen, (255, 210, 90), (224, 34),
                      int(30 + 12 * pulse))
        else:
            heart = pygame.transform.smoothscale(get_drop_icon("heart"), (30, 30))
            for i in range(MAX_LIVES):
                icon = heart if i < self.lives else with_alpha(heart, 45)
                screen.blit(icon, (38 + i * 38, 48))

        # ---- очки ----
        draw_panel(screen, pygame.Rect(WIDTH - 288, 16, 270, 88))
        draw_text(screen, "ОЧКИ", 15, (185, 200, 220), (WIDTH - 270, 25),
                  anchor="topleft")
        draw_text(screen, f"РЕКОРД {self.best_score}", 14, (255, 210, 110),
                  (WIDTH - 36, 26), anchor="topright")
        draw_text(screen, str(self.score), 34, (255, 250, 220),
                  (WIDTH - 36, 58), anchor="topright", bold=True, shadow=(40, 30, 0))

        # ---- комбо ----
        if self.combo >= 2:
            multiplier = 1.0 + min(3, self.combo // 5) * 0.5
            rect = pygame.Rect(WIDTH - 288, 112, 270, 38)
            draw_panel(screen, rect, fill=(52, 32, 10, 200),
                       border=(255, 200, 90, 120))
            draw_glow(screen, (255, 196, 80), (rect.x + 26, rect.centery), 26)
            draw_text(screen, f"СЕРИЯ x{self.combo}", 17, (255, 226, 140),
                      (rect.x + 42, rect.y + 7), anchor="topleft", bold=True)
            draw_text(screen, f"МНОЖИТЕЛЬ x{multiplier:g}", 14, (255, 246, 210),
                      (rect.right - 14, rect.y + 9), anchor="topright", bold=True)
            self.draw_meter(screen, pygame.Rect(rect.x + 42, rect.y + 27, rect.w - 56, 5),
                            self.combo_timer / 3000, (255, 190, 70), back=(50, 34, 12))

        # ---- прогресс до босса / полоска босса ----
        if self.boss is not None:
            panel_rect = pygame.Rect(WIDTH // 2 - 260, 14, 520, 76)
            draw_panel(screen, panel_rect)
            cfg = self.boss.config
            name = cfg["name"]
            name_size = 21
            name_surf = text_surf(name, name_size, cfg["accent"], bold=True)
            while name_surf.get_width() > 468 and name_size > 12:
                name_size -= 1
                name_surf = text_surf(name, name_size, cfg["accent"], bold=True)
            name_rect = name_surf.get_rect(topleft=(WIDTH // 2 - 236, 24))
            screen.blit(text_surf(name, name_size, (0, 0, 0), bold=True),
                        name_rect.move(1, 1))
            screen.blit(name_surf, name_rect)
            phase_text = "ФАЗА 2" if self.boss.phase == 2 else "ФАЗА 1"
            draw_text(screen, f"УР. {self.boss.boss_level} · "
                              f"{self.boss_tier_name()} · {phase_text}", 11,
                      (255, 190, 160), (WIDTH // 2 + 236, 45),
                      anchor="topright", bold=True)
            bar = pygame.Rect(WIDTH // 2 - 236, 59, 472, 14)
            self.draw_meter(screen, bar, self.boss.hp / max(1, self.boss.max_hp),
                            cfg["color"], back=(45, 25, 28))
            for i in range(1, 10):
                x = bar.x + int(bar.w * i / 10)
                pygame.draw.line(screen, (20, 15, 18), (x, bar.y + 2), (x, bar.bottom - 2), 1)
            draw_text(screen, f"{int(self.boss.hp)} / {self.boss.max_hp}", 11,
                      (255, 226, 200), (bar.right, bar.bottom + 1),
                      anchor="topright")
        elif self.boss_state in ("none", "warning"):
            panel_rect = pygame.Rect(WIDTH // 2 - 205, 16, 410, 48)
            draw_panel(screen, panel_rect)
            gap = max(1, self.boss_next_score - self.boss_progress_start)
            ratio = (self.score - self.boss_progress_start) / gap
            draw_text(screen, "ДО БОССА", 14, (185, 200, 220),
                      (panel_rect.x + 18, panel_rect.y + 9), anchor="topleft")
            draw_text(screen, f"{int(clamp(ratio, 0, 1) * 100)}%", 14, (255, 210, 120),
                      (panel_rect.right - 18, panel_rect.y + 9), anchor="topright")
            bar = pygame.Rect(panel_rect.x + 18, panel_rect.y + 29, panel_rect.w - 36, 9)
            self.draw_meter(screen, bar, ratio, (255, 150, 60), back=(40, 32, 26))

        # ---- таймеры бонусов ----
        y = 112
        if self.shield_timer > 0:
            draw_panel(screen, pygame.Rect(18, y, 224, 36), fill=(14, 42, 70, 190),
                       border=(90, 200, 255, 90))
            icon = pygame.transform.smoothscale(get_drop_icon("shield"), (24, 24))
            screen.blit(icon, (28, y + 6))
            draw_text(screen, "ЩИТ", 14, (150, 225, 255), (60, y + 7), anchor="topleft")
            draw_text(screen, f"{self.shield_timer / 1000:.1f} с", 13, (210, 245, 255),
                      (228, y + 8), anchor="topright")
            self.draw_meter(screen, pygame.Rect(60, y + 24, 168, 6),
                            self.shield_timer / 9000, (80, 200, 255), back=(15, 30, 50))
            y += 42
        if self.double_timer > 0:
            draw_panel(screen, pygame.Rect(18, y, 224, 36), fill=(64, 46, 12, 190),
                       border=(255, 210, 90, 100))
            icon = pygame.transform.smoothscale(get_drop_icon("double"), (24, 24))
            screen.blit(icon, (28, y + 6))
            draw_text(screen, "x2 ОГОНЬ", 14, (255, 216, 120), (60, y + 7), anchor="topleft")
            draw_text(screen, f"{self.double_timer / 1000:.1f} с", 13, (255, 240, 180),
                      (228, y + 8), anchor="topright")
            self.draw_meter(screen, pygame.Rect(60, y + 24, 168, 6),
                            self.double_timer / 12000, (255, 195, 60), back=(45, 32, 10))
            y += 42
        if self.rapid_timer > 0:
            draw_panel(screen, pygame.Rect(18, y, 224, 36), fill=(12, 54, 40, 190),
                       border=(120, 255, 190, 100))
            icon = pygame.transform.smoothscale(get_drop_icon("rapid"), (24, 24))
            screen.blit(icon, (28, y + 6))
            draw_text(screen, "СКОРОСТРЕЛ", 14, (150, 255, 205), (60, y + 7),
                      anchor="topleft")
            draw_text(screen, f"{self.rapid_timer / 1000:.1f} с", 13, (215, 255, 236),
                      (228, y + 8), anchor="topright")
            self.draw_meter(screen, pygame.Rect(60, y + 24, 168, 6),
                            self.rapid_timer / 10000, (110, 245, 180), back=(12, 40, 30))
            y += 42
        if self.wingman is not None:
            draw_panel(screen, pygame.Rect(18, y, 224, 36), fill=(14, 34, 62, 190),
                       border=(150, 210, 255, 100))
            icon = pygame.transform.smoothscale(get_drop_icon("wingman"), (24, 24))
            screen.blit(icon, (28, y + 6))
            draw_text(screen, f"ВЕДОМЫЙ УР.{self.wingman.level}", 14,
                      (185, 225, 255), (60, y + 7), anchor="topleft")
            draw_text(screen, f"{self.wingman.hp}/{self.wingman.max_hp}", 13,
                      (225, 245, 255), (228, y + 8), anchor="topright")
            self.draw_meter(screen, pygame.Rect(60, y + 24, 168, 6),
                            self.wingman.hp / max(1, self.wingman.max_hp),
                            (130, 200, 255), back=(14, 28, 46))

        # ---- ракеты ----
        rect = pygame.Rect(18, HEIGHT - 100, 300, 40)
        draw_panel(screen, rect, fill=(30, 12, 34, 185),
                   border=(255, 130, 220, 80))
        icon = pygame.transform.smoothscale(get_drop_icon("missile"), (30, 16))
        screen.blit(icon, (30, rect.y + 12))
        draw_text(screen, "РАКЕТЫ", 13, (225, 170, 220), (66, rect.y + 6),
                  anchor="topleft")
        draw_text(screen, f"{self.missile_ammo} / {self.missile_max}", 18,
                  (255, 190, 235), (rect.right - 14, rect.y + 4),
                  anchor="topright", bold=True)
        if self.missile_ammo < self.missile_max:
            ratio = self.missile_reload / max(1.0, self.missile_reload_time)
            self.draw_meter(screen, pygame.Rect(66, rect.y + 25, 168, 6),
                            ratio, (255, 122, 220), back=(44, 20, 44))
            draw_text(screen, "ПОПОЛНЕНИЕ", 9, (205, 160, 205),
                      (rect.right - 14, rect.y + 23), anchor="topright")
        else:
            draw_text(screen, "X — ПУСК · ГОТОВО", 11, (210, 255, 220),
                      (66, rect.y + 23), anchor="topleft")

        # ---- карта ----
        draw_panel(screen, pygame.Rect(18, HEIGHT - 54, 300, 38), fill=(8, 16, 30, 150))
        label = (f"СЕКТОР {self.map_index + 1} · "
                 f"{get_theme(self.theme_index)['name']}")
        size = 15
        surf = text_surf(label, size, (225, 235, 245))
        while surf.get_width() > 264 and size > 10:
            size -= 1
            surf = text_surf(label, size, (225, 235, 245))
        rect = surf.get_rect(midleft=(36, HEIGHT - 35))
        screen.blit(text_surf(label, size, (10, 20, 35)), rect.move(1, 1))
        screen.blit(surf, rect)

        # ---- высота ----
        height_m = int(self.altitude * 42000)
        if self.altitude < 0.22:
            stage = "ПОЛЁТ У ЗЕМЛИ"
            stage_color = (170, 220, 255)
        elif self.altitude < 0.45:
            stage = "АТМОСФЕРА"
            stage_color = (180, 230, 255)
        elif self.altitude < 0.66:
            stage = "СТРАТОСФЕРА"
            stage_color = (170, 218, 255)
        elif self.altitude < 0.84:
            stage = "ВЕРХНЯЯ АТМОСФЕРА"
            stage_color = (150, 205, 255)
        elif self.altitude < 0.95:
            stage = "ГРАНИЦА КОСМОСА"
            stage_color = (200, 225, 255)
        else:
            stage = "КОСМОС · ОРБИТА"
            stage_color = (225, 240, 255)

        if self.player.rect.centery <= 40 and self.altitude < 0.95:
            if self.climbing:
                stage = "↑ НАБОР ВЫСОТЫ"
                stage_color = (255, 232, 150)
            else:
                stage = "↑ ДЕРЖИ ДЛЯ ПОДЪЁМА"
                stage_color = (220, 235, 255)
        elif self.player.rect.centery >= HEIGHT - 44 and self.altitude > 0.02:
            stage = "↓ ДЕРЖИ ДЛЯ СПУСКА"
            stage_color = (255, 224, 160)
        alt_rect = pygame.Rect(WIDTH - 318, HEIGHT - 100, 300, 40)
        draw_panel(screen, alt_rect, fill=(8, 16, 34, 185),
                   border=(140, 200, 255, 75))
        draw_text(screen, f"ВЫСОТА {height_m:,} М".replace(",", " "), 13,
                  stage_color, (alt_rect.x + 14, alt_rect.y + 6), anchor="topleft")
        draw_text(screen, stage, 10, (150, 185, 220),
                  (alt_rect.right - 14, alt_rect.y + 8), anchor="topright")
        self.draw_meter(screen, pygame.Rect(alt_rect.x + 14, alt_rect.y + 24,
                                            alt_rect.w - 28, 7),
                        self.altitude, (120, 190, 255), back=(12, 26, 46))
        if self.altitude > 0.78:
            draw_glow(screen, (180, 225, 255),
                      (alt_rect.x + int((alt_rect.w - 28) * self.altitude) + 14,
                       alt_rect.y + 27), 14)

        if self.anim_time < 12000 and not self.game_over:
            hint = ("СТРЕЛКИ / WASD — ПОЛЁТ    ПРОБЕЛ — ОГОНЬ    "
                    "X — РАКЕТЫ    P — ПАУЗА")
            draw_text(screen, hint, 14, (230, 240, 255),
                      (WIDTH - 22, HEIGHT - 26), anchor="midright", shadow=(10, 20, 35))

    def draw_boss_warning(self, screen):
        band = pygame.Surface((WIDTH, 190), pygame.SRCALPHA)
        band.fill((20, 0, 0, 215))
        screen.blit(band, (0, 205))

        stripe_offset = int(self.anim_time / 16) % 44
        for x in range(-60, WIDTH + 60, 44):
            pygame.draw.polygon(screen, (245, 190, 55), [
                (x + stripe_offset, 205), (x + stripe_offset + 22, 205),
                (x + stripe_offset + 10, 215), (x + stripe_offset - 12, 215),
            ])
            pygame.draw.polygon(screen, (245, 190, 55), [
                (x + stripe_offset, 385), (x + stripe_offset + 22, 385),
                (x + stripe_offset + 10, 395), (x + stripe_offset - 12, 395),
            ])

        pulse = 0.65 + 0.35 * math.sin(self.anim_time * 0.012)
        cfg = get_boss_config(self.map_index)[1]
        draw_text(screen, f"ВНИМАНИЕ · {self.boss_tier_name()} БОСС · "
                          f"УР. {self.current_boss_level()}", 22,
                  (255, 220, 90), (WIDTH // 2, 245), bold=True)
        warning_text = f"БОСС: {cfg['name']}"
        warning_size = 54
        warning_surf = text_surf(warning_text, warning_size, (255, 70, 60), bold=True)
        while warning_surf.get_width() > 1040 and warning_size > 26:
            warning_size -= 2
            warning_surf = text_surf(warning_text, warning_size, (255, 70, 60), bold=True)
        warning = with_alpha(warning_surf, int(180 + 75 * pulse))
        rect = warning.get_rect(center=(WIDTH // 2, 300))
        screen.blit(warning, rect)
        draw_text(screen, cfg["subtitle"], 20, (255, 210, 190), (WIDTH // 2, 340))
        draw_text(screen, "ПРИГОТОВЬТЕСЬ", 18, (235, 225, 210), (WIDTH // 2, 372))
        left = int(WIDTH / 2 - 180)
        pygame.draw.rect(screen, (90, 30, 30), (left, 385, 360, 6), border_radius=3)
        progress = 1.0 - clamp(self.warning_timer / 2100, 0.0, 1.0)
        pygame.draw.rect(screen, (255, 100, 70),
                         (left, 385, int(360 * progress), 6), border_radius=3)

    def draw_victory(self, screen):
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((4, 12, 24, 80))
        screen.blit(veil, (0, 0))

        panel = pygame.Rect(WIDTH // 2 - 300, 210, 600, 190)
        draw_panel(screen, panel, fill=(10, 24, 38, 205), border=(255, 220, 120, 90), radius=20)
        draw_glow(screen, (255, 190, 70), (WIDTH // 2, 275), 180)
        draw_text(screen, "СЕКТОР ОЧИЩЕН", 52, (255, 228, 130),
                  (WIDTH // 2, 270), bold=True, shadow=(80, 40, 0))
        draw_text(screen, "+500 ОЧКОВ", 26, (255, 245, 200), (WIDTH // 2, 325), bold=True)
        draw_text(screen, f"ДАЛЬШЕ: СЕКТОР {self.map_index + 2} · "
                          f"{get_theme(self.map_index + 1)['name']}",
                  18, (200, 225, 245), (WIDTH // 2, 365))

    def draw_game_over(self, screen):
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((6, 4, 12, 160))
        screen.blit(veil, (0, 0))

        panel = pygame.Rect(WIDTH // 2 - 310, 175, 620, 260)
        draw_panel(screen, panel, fill=(14, 12, 24, 220), border=(255, 90, 80, 80), radius=20)
        draw_text(screen, "МИССИЯ ПРОВАЛЕНА", 50, (255, 86, 76),
                  (WIDTH // 2, 225), bold=True, shadow=(70, 0, 0))
        draw_text(screen, f"ОЧКИ: {self.score}", 26, (255, 245, 220),
                  (WIDTH // 2, 285), bold=True)
        draw_text(screen, f"РЕКОРД: {self.best_score}", 20, (255, 210, 110),
                  (WIDTH // 2, 318))
        draw_text(screen, f"ЛУЧШАЯ СЕРИЯ: {self.max_combo}   ·   "
                          f"УНИЧТОЖЕНО БОССОВ: {self.bosses_killed}", 15,
                  (180, 205, 230), (WIDTH // 2, 346))

        if int(self.anim_time / 450) % 2 == 0:
            draw_text(screen, "R — ЗАНОВО        ESC — В АНГАР", 22, (225, 235, 255),
                      (WIDTH // 2, 386))

    def draw_pause(self, screen):
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((5, 10, 22, 150))
        screen.blit(veil, (0, 0))
        draw_text(screen, "ПАУЗА", 68, (235, 245, 255),
                  (WIDTH // 2, HEIGHT // 2 - 20), bold=True, shadow=(10, 20, 40))
        draw_text(screen, "P — ПРОДОЛЖИТЬ        ESC — В АНГАР", 20, (180, 205, 230),
                  (WIDTH // 2, HEIGHT // 2 + 50))

    # --------------------------------------------------------
    #  ЗАПУСК ИГРЫ
    # --------------------------------------------------------

    async def run(self, max_frames=None):
        frames = 0
        result = "menu"
        running = True

        while running:
            await asyncio.sleep(0)
            dt = min(50.0, float(self.clock.tick(FPS)))
            self.anim_time += dt
            self.game_over_timer += dt if self.game_over else 0.0

            if not self.paused and not self.game_over:
                self.update(dt)
            elif self.game_over:
                self.banner_timer = max(0.0, self.banner_timer - dt)
                self.flash_alpha = max(0.0, self.flash_alpha - dt * 0.32)
                self.shake *= 0.9 ** (dt / 16.67)
                if self.shake < 0.4:
                    self.shake = 0.0
                self.update_effects(dt)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    result = "quit"
                    running = False
                    break
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        result = "menu"
                        running = False
                        break
                    if event.key == pygame.K_p and not self.game_over:
                        self.paused = not self.paused
                    if event.key == pygame.K_r and self.game_over:
                        result = "restart"
                        running = False
                        break

            if not running:
                break

            self.draw()

            frames += 1
            if max_frames is not None and frames >= max_frames:
                return "test"

        if result != "test":
            self.commit_run_stats()
        return result


# ============================================================
#  ГЛАВНОЕ МЕНЮ
# ============================================================

class MainMenu:
    def __init__(self, screen, save_data):
        self.screen = screen
        self.save_data = save_data
        self.plane_index = int(save_data.get("plane", 0)) % len(PLANES)
        self.difficulty = int(clamp(save_data.get("difficulty", 1), 1, 3))
        self.time = 0.0
        self.clock = pygame.time.Clock()

        self.start_rect = pygame.Rect(660, 200, 440, 64)
        self.prev_rect = pygame.Rect(82, 262, 44, 64)
        self.next_rect = pygame.Rect(534, 262, 44, 64)
        self.diff_rects = [pygame.Rect(660 + i * 146, 320, 136, 44) for i in range(3)]
        self.stats_rect = pygame.Rect(660, 482, 152, 40)
        self.exit_rect = pygame.Rect(930, 482, 170, 40)
        self.back_rect = pygame.Rect(WIDTH // 2 - 90, 474, 180, 44)
        self.show_stats = False

        self.previews = {}
        for i, spec in enumerate(PLANES):
            # в ангаре машина стоит на шасси, строго сбоку — как на профиле
            self.previews[i] = build_side_plane(spec, 380, gear=True)

        self.clouds = []
        base = get_cloud_base()
        for _ in range(9):
            width = random.randint(120, 300)
            height = max(30, int(base.get_height() * width / base.get_width()))
            img = pygame.transform.smoothscale(base, (width, height))
            img = with_alpha(img, random.randint(28, 70))
            self.clouds.append({
                "surf": img,
                "x": random.randint(-100, WIDTH),
                "y": random.randint(0, HEIGHT - 80),
                "speed": random.uniform(0.15, 0.55),
            })

    def save_settings(self):
        self.save_data["plane"] = self.plane_index
        self.save_data["difficulty"] = self.difficulty
        write_save(self.save_data)

    def cycle_plane(self, step):
        self.plane_index = (self.plane_index + step) % len(PLANES)

    def _button(self, surface, rect, label, base_color, hover_color, mouse, size=28):
        hovered = rect.collidepoint(mouse)
        color = hover_color if hovered else base_color

        shadow = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 105), shadow.get_rect(), border_radius=14)
        surface.blit(shadow, rect.move(0, 4))

        btn = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(btn, (*color, 242), btn.get_rect(), border_radius=14)
        pygame.draw.rect(btn, (*lighten(color, 0.35), 255), btn.get_rect(), 2, border_radius=14)
        gloss = pygame.Rect(4, 4, rect.w - 8, max(6, rect.h // 4))
        pygame.draw.rect(btn, (255, 255, 255, 30), gloss, border_radius=8)
        surface.blit(btn, rect.topleft)

        draw_text(surface, label, size, (255, 255, 255),
                  rect.center, bold=True, shadow=(0, 0, 0))
        return hovered

    def _pill(self, surface, rect, label, selected, mouse, color):
        hovered = rect.collidepoint(mouse)
        if selected:
            fill = color
            text_color = (10, 18, 26)
        else:
            fill = (22, 32, 50) if not hovered else (35, 52, 78)
            text_color = (185, 205, 225)

        surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(surf, (*fill, 225), surf.get_rect(), border_radius=12)
        border = (255, 255, 255) if selected else (90, 115, 145)
        pygame.draw.rect(surf, (*border, 160), surf.get_rect(), 1, border_radius=12)
        surface.blit(surf, rect.topleft)
        draw_text(surface, label, 17, text_color, rect.center, bold=selected)

    def _meter(self, surface, rect, ratio, color):
        ratio = clamp(ratio, 0.0, 1.0)
        pygame.draw.rect(surface, (14, 22, 36), rect, border_radius=rect.h // 2)
        fill_w = int(rect.w * ratio)
        if fill_w > 2:
            pygame.draw.rect(surface, color, (rect.x, rect.y, fill_w, rect.h),
                             border_radius=rect.h // 2)
            pygame.draw.rect(surface, lighten(color, 0.35),
                             (rect.x + 2, rect.y + 2, max(0, fill_w - 4), max(1, rect.h // 3)),
                             border_radius=3)
        pygame.draw.rect(surface, (120, 145, 175), rect, 1, border_radius=rect.h // 2)

    def draw(self):
        screen = self.screen
        mouse = pygame.mouse.get_pos()

        screen.blit(build_menu_background(), (0, 0))

        for cloud in self.clouds:
            screen.blit(cloud["surf"], (int(cloud["x"]), int(cloud["y"])))

        if self.show_stats:
            self.draw_stats()
            return

        draw_text(screen, "НЕБЕСНЫЙ ШТУРМ", 64, (238, 246, 255),
                  (WIDTH // 2, 55), bold=True, shadow=(8, 22, 48))

        line_color = (120, 190, 255)
        pygame.draw.line(screen, line_color, (WIDTH // 2 - 215, 102), (WIDTH // 2 - 60, 102), 1)
        pygame.draw.line(screen, line_color, (WIDTH // 2 + 60, 102), (WIDTH // 2 + 215, 102), 1)
        draw_text(screen, f"ОПАСНЫЙ ПОЛЁТ · ВЕРСИЯ 3.0 · {len(PLANES)} МАШИН · 16 ИСТРЕБИТЕЛЕЙ · ∞ СЕКТОРОВ", 17,
                  (175, 214, 250), (WIDTH // 2, 102), bold=True)

        # ---- ангар ----
        draw_panel(screen, pygame.Rect(60, 150, 520, 380),
                   fill=(8, 18, 34, 190), border=(110, 175, 240, 70), radius=18)
        draw_text(screen, "АНГАР", 20, (130, 200, 255), (86, 170), anchor="topleft", bold=True)
        draw_text(screen, f"МОДЕЛЬ {self.plane_index + 1} / {len(PLANES)}", 14,
                  (160, 185, 210), (554, 173), anchor="topright")

        self._button(screen, self.prev_rect, "", (25, 42, 64), (40, 70, 105), mouse, 20)
        self._button(screen, self.next_rect, "", (25, 42, 64), (40, 70, 105), mouse, 20)
        pygame.draw.polygon(screen, (225, 240, 255), [
            (self.prev_rect.centerx + 7, self.prev_rect.centery - 12),
            (self.prev_rect.centerx - 7, self.prev_rect.centery),
            (self.prev_rect.centerx + 7, self.prev_rect.centery + 12),
        ])
        pygame.draw.polygon(screen, (225, 240, 255), [
            (self.next_rect.centerx - 7, self.next_rect.centery - 12),
            (self.next_rect.centerx + 7, self.next_rect.centery),
            (self.next_rect.centerx - 7, self.next_rect.centery + 12),
        ])

        spec = PLANES[self.plane_index]
        preview, pmeta = self.previews[self.plane_index]
        ground_y = 336
        cx = 318
        cy = int(ground_y - pmeta["ground"])
        preview_rect = preview.get_rect(center=(cx, cy))
        # бетонная стоянка с разметкой
        apron = pygame.Rect(78, ground_y - 2, 484, 18)
        pygame.draw.rect(screen, (62, 66, 72), apron, border_radius=4)
        pygame.draw.line(screen, (92, 98, 106), apron.topleft, apron.topright, 2)
        for x in range(apron.x + 14, apron.right - 20, 46):
            pygame.draw.line(screen, (214, 196, 96), (x, apron.centery + 2),
                             (x + 22, apron.centery + 2), 2)
        # тень под машиной
        shadow = pygame.Surface((preview_rect.w, 16), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 110), shadow.get_rect())
        screen.blit(shadow, (preview_rect.x, ground_y - 6))
        screen.blit(preview, preview_rect)

        immortal = bool(spec.get("immortal"))
        if immortal:
            pulse = 0.6 + 0.4 * math.sin(self.time * 0.005)
            badge = pygame.Rect(86, 196, 176, 24)
            draw_panel(screen, badge, fill=(64, 46, 10, 210),
                       border=(255, 220, 120, int(140 + 80 * pulse)), radius=10)
            _star_shape(screen, (badge.x + 16, badge.centery), 6, (255, 226, 130))
            _star_shape(screen, (badge.right - 16, badge.centery), 6, (255, 226, 130))
            draw_text(screen, "БЕССМЕРТНЫЙ", 13, (255, 232, 150),
                      badge.center, bold=True)
        draw_text(screen, spec["name"], 34 if len(spec["name"]) <= 15 else 27,
                  (245, 250, 255), (320, 368), bold=True,
                  shadow=(10, 20, 40))
        draw_text(screen, spec["role"], 16, spec["accent"], (320, 400), bold=True)

        speed_ratio = (spec["speed"] - 5.5) / (8.4 - 5.5)
        rate_ratio = (240 - spec["delay"]) / (240 - 120)
        power_ratio = min(1.0, spec.get("shots", 1) * spec.get("damage", 1) / 2.0)
        missile_ratio = spec.get("missile_ammo", 6) / 10.0
        for label, ratio, y in (
            ("СКОРОСТЬ", speed_ratio, 424),
            ("СКОРОСТРЕЛЬНОСТЬ", rate_ratio, 446),
            ("ОГНЕВАЯ МОЩЬ", power_ratio, 468),
            ("РАКЕТНЫЙ ЗАЛП", missile_ratio, 490),
        ):
            draw_text(screen, label, 12, (175, 195, 215), (100, y - 1), anchor="topleft")
            self._meter(screen, pygame.Rect(230, y, 300, 10), ratio, spec["accent"])

        # ---- боевой вылет ----
        draw_panel(screen, pygame.Rect(620, 150, 520, 380),
                   fill=(8, 18, 34, 195), border=(240, 205, 110, 60), radius=18)
        draw_text(screen, "БОЕВОЙ ВЫЛЕТ", 20, (255, 215, 120), (660, 170), anchor="topleft", bold=True)
        draw_text(screen,
                  f"РЕКОРД {self.save_data.get('best_score', 0)} · "
                  f"ВСЕГО {self.save_data.get('total_score', 0)}",
                  14, (255, 215, 130), (1100, 174), anchor="topright")

        self._button(screen, self.start_rect, "В БОЙ", (0, 145, 90), (0, 185, 115), mouse, 30)
        draw_text(screen, "ENTER — СТАРТ", 13, (150, 190, 220), (880, 278),
                  anchor="midtop")

        draw_text(screen, "СЛОЖНОСТЬ", 14, (185, 205, 225), (660, 295), anchor="topleft")
        diff_colors = {1: (80, 220, 140), 2: (90, 180, 255), 3: (255, 100, 90)}
        for i, rect in enumerate(self.diff_rects):
            level = i + 1
            self._pill(screen, rect, DIFFICULTY_NAMES[level], self.difficulty == level,
                       mouse, diff_colors[level])

        draw_text(screen, "УПРАВЛЕНИЕ", 13, (140, 170, 200), (660, 386), anchor="topleft")
        draw_text(screen, "СТРЕЛКИ / WASD — ПОЛЁТ", 14, (205, 220, 238),
                  (660, 404), anchor="topleft")
        draw_text(screen, "ПРОБЕЛ — ОГОНЬ · X — РАКЕТЫ · P — ПАУЗА", 14,
                  (205, 220, 238), (660, 424), anchor="topleft")
        draw_text(screen, "ВВЕРХ У КРОМКИ — НАБОР ВЫСОТЫ ДО ОРБИТЫ", 12,
                  (150, 220, 255), (660, 444), anchor="topleft")
        draw_text(screen, "БОНУСЫ: ЖИЗНЬ · ЩИТ · x2 · СКОРОСТРЕЛ · БОМБА · ВЕДОМЫЙ", 11,
                  (140, 210, 200), (660, 465), anchor="topleft")

        self._button(screen, self.stats_rect, "СТАТИСТИКА", (30, 56, 94), (44, 80, 128), mouse, 17)
        self._button(screen, self.exit_rect, "ВЫХОД", (110, 38, 42), (150, 50, 56), mouse, 19)

        draw_text(screen, "← → МОДЕЛЬ  ·  1 2 3 СЛОЖНОСТЬ  ·  TAB СТАТИСТИКА", 13,
                  (150, 175, 205), (WIDTH // 2, 564))

    def draw_stats(self):
        screen = self.screen
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((3, 7, 16, 175))
        screen.blit(veil, (0, 0))

        panel = pygame.Rect(110, 62, WIDTH - 220, HEIGHT - 124)
        draw_panel(screen, panel, fill=(8, 16, 30, 235),
                   border=(120, 190, 255, 90), radius=20)
        draw_text(screen, "СТАТИСТИКА ПИЛОТА", 42, (238, 247, 255),
                  (WIDTH // 2, 100), bold=True, shadow=(8, 20, 40))
        draw_text(screen, "ЛИЧНЫЕ РЕКОРДЫ И ЗАРАБОТАННЫЕ ОЧКИ", 14,
                  (140, 190, 230), (WIDTH // 2, 130))

        data = self.save_data
        cards = (
            ("ВСЕГО ЗАРАБОТАНО", data.get("total_score", 0), (255, 214, 110)),
            ("ЛУЧШИЙ РЕЗУЛЬТАТ", data.get("best_score", 0), (120, 220, 160)),
            ("БОЕВЫХ ВЫЛЕТОВ", data.get("runs", 0), (120, 190, 255)),
            ("БОССОВ УНИЧТОЖЕНО", data.get("bosses", 0), (255, 130, 110)),
        )
        for i, (label, value, color) in enumerate(cards):
            rect = pygame.Rect(150 + i * 228, 152, 208, 62)
            draw_panel(screen, rect, fill=(13, 26, 46, 210),
                       border=(color[0], color[1], color[2], 70), radius=12)
            draw_text(screen, str(value), 26, color, (rect.centerx, rect.y + 22),
                      bold=True)
            draw_text(screen, label, 10, (155, 185, 215), (rect.centerx, rect.y + 47))

        draw_text(screen, "РЕКОРД ПО КАРТАМ", 16, (255, 215, 130),
                  (170, 236), anchor="topleft", bold=True)
        map_best = data.get("map_best", {})
        for i, theme in enumerate(THEMES):
            col = i // 5
            row = i % 5
            x = 170 + col * 460
            y = 266 + row * 40
            accent = mix_color(theme["top"], theme["bottom"], 0.55)
            pygame.draw.circle(screen, accent, (x + 7, y + 8), 6)
            pygame.draw.circle(screen, (240, 248, 255), (x + 7, y + 8), 6, 1)
            draw_text(screen, theme["name"], 15, (220, 232, 246),
                      (x + 22, y), anchor="topleft")
            best = int(map_best.get(theme["name"], 0))
            draw_text(screen, str(best), 15, (255, 224, 150),
                      (x + 400, y), anchor="topright", bold=best > 0)

        draw_text(screen, "ОЧКИ ЗА СЕКТОР · ЛУЧШИЙ РЕЗУЛЬТАТ", 11,
                  (120, 155, 190), (170, 470), anchor="topleft")

        mouse = pygame.mouse.get_pos()
        self._button(screen, self.back_rect, "НАЗАД", (30, 56, 94),
                     (44, 80, 128), mouse, 19)
        draw_text(screen, "ESC / TAB — ЗАКРЫТЬ", 12, (140, 170, 200),
                  (WIDTH // 2, 520), anchor="midtop")

    async def run(self):
        running = True
        result = None
        while running:
            await asyncio.sleep(0)
            dt = min(50.0, float(self.clock.tick(FPS)))
            self.time += dt
            mouse = pygame.mouse.get_pos()

            for cloud in self.clouds:
                cloud["x"] -= cloud["speed"] * dt / 16.67
                if cloud["x"] + cloud["surf"].get_width() < -20:
                    cloud["x"] = WIDTH + random.randint(20, 200)
                    cloud["y"] = random.randint(0, HEIGHT - 80)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.save_settings()
                    return None
                if event.type == pygame.KEYDOWN:
                    if self.show_stats:
                        if event.key in (pygame.K_ESCAPE, pygame.K_TAB):
                            self.show_stats = False
                        continue
                    if event.key == pygame.K_TAB:
                        self.show_stats = True
                        continue
                    if event.key == pygame.K_ESCAPE:
                        self.save_settings()
                        return None
                    if event.key in (pygame.K_LEFT, pygame.K_a):
                        self.cycle_plane(-1)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.cycle_plane(1)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                        self.save_settings()
                        return self.plane_index, self.difficulty
                    elif event.key in (pygame.K_1, pygame.K_KP1):
                        self.difficulty = 1
                    elif event.key in (pygame.K_2, pygame.K_KP2):
                        self.difficulty = 2
                    elif event.key in (pygame.K_3, pygame.K_KP3):
                        self.difficulty = 3

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.show_stats:
                        if self.back_rect.collidepoint(event.pos):
                            self.show_stats = False
                        continue
                    if self.start_rect.collidepoint(event.pos):
                        self.save_settings()
                        return self.plane_index, self.difficulty
                    if self.exit_rect.collidepoint(event.pos):
                        self.save_settings()
                        return None
                    if self.stats_rect.collidepoint(event.pos):
                        self.show_stats = True
                    if self.prev_rect.collidepoint(event.pos):
                        self.cycle_plane(-1)
                    if self.next_rect.collidepoint(event.pos):
                        self.cycle_plane(1)
                    for i, rect in enumerate(self.diff_rects):
                        if rect.collidepoint(event.pos):
                            self.difficulty = i + 1

            self.draw()
            pygame.display.flip()

        return result


# ============================================================
#  ЗАПУСК
# ============================================================

async def main():
    pygame.init()
    pygame.display.set_caption("НЕБЕСНЫЙ ШТУРМ — Опасный полёт")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))

    try:
        icon = load_image("jet.png")
        if icon is not None:
            pygame.display.set_icon(pygame.transform.smoothscale(icon, (32, 32)))
    except pygame.error:
        pass

    running = True
    while running:
        save_data = load_save()
        menu = MainMenu(screen, save_data)
        choice = await menu.run()
        if choice is None:
            break

        plane_index, difficulty = choice
        result = "menu"
        while True:
            await asyncio.sleep(0)
            game = Game(plane_index, difficulty, screen=screen, save_data=menu.save_data)
            result = await game.run()
            if result == "restart":
                continue
            break

        if result == "quit":
            running = False

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())





