#!/usr/bin/env python3
"""
v11.3 파트너 일러스트 생성기 — 동물 3종 + 디즈니 6종 (중장비는 v113_heavy.py)
v111_art.py의 primitives를 그대로 재사용해 화풍을 100% 통일한다.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v113_heavy import *  # noqa: F401,F403
from v113_heavy import HEAVY, scallop, glow_burst, sparkle, beacon, bolt
from v113_heavy import INK, OUT, svg, lg, rg, path, circ, ell, rect, g, lin
from v113_heavy import eye, fang, star, jewel, crown, wing_fan
from v113_heavy import GOLD, GOLD_D, STEEL, STEEL_D, STEEL_L, WHITE, RED, RED_D
from v111_art import face_window, lightbar, hazard, track_assembly, mecha_shell, mecha_head, em_flame, em_star, em_drill

PINK, PINK_D, PINK_L = "#FF7BAC", "#C63A74", "#FFC2D9"
PURP, PURP_D, PURP_L = "#8B5CF6", "#5B2CC4", "#CDB4FF"
MANE, MANE_D, MANE_L = "#F6A81C", "#B56E00", "#FFD470"
FUR_LION, FUR_LION_D = "#F7C759", "#C08A1E"
CATW, CATW_D = "#FFF8FB", "#E7CBD8"
BLK = "#20212B"
MOUSE = "#20212B"
SHOE, SHOE_D = "#FFC300", "#B88600"
DUCK, DUCK_D = "#FFFDF6", "#D9D2C0"
BILL, BILL_D = "#FFA21F", "#C4630A"
NAVY, NAVY_D = "#1D3A6E", "#0C1E3E"
ORANGE = "#FF9423"

# =========================================================================
# 공통 큐트 몸통 (v2)
# =========================================================================
def chibi_body(cx, cy, w, h, fill, dark, belly=None, sw=11, arm=True, feet="paw"):
    """정면 큐트 몸통 + 배 + 팔 + 발 (팔은 작은 타원, 발은 두 개)"""
    o = ""
    hw, hh = w / 2.0, h / 2.0
    o += path(f"M {cx} {cy - hh} C {cx - hw * 0.9} {cy - hh} {cx - hw} {cy - hh * 0.1} "
             f"{cx - hw * 0.86} {cy + hh * 0.42} C {cx - hw * 0.7} {cy + hh * 0.92} {cx + hw * 0.7} {cy + hh * 0.92} "
             f"{cx + hw * 0.86} {cy + hh * 0.42} C {cx + hw} {cy - hh * 0.1} {cx + hw * 0.9} {cy - hh} {cx} {cy - hh} Z",
             fill, INK, sw)
    if belly:
        o += path(f"M {cx} {cy - hh * 0.5} C {cx - hw * 0.42} {cy - hh * 0.5} {cx - hw * 0.48} {cy + hh * 0.24} "
                 f"{cx - hw * 0.34} {cy + hh * 0.6} C {cx - hw * 0.18} {cy + hh * 0.84} {cx + hw * 0.18} {cy + hh * 0.84} "
                 f"{cx + hw * 0.34} {cy + hh * 0.6} C {cx + hw * 0.48} {cy + hh * 0.24} {cx + hw * 0.42} {cy - hh * 0.5} "
                 f"{cx} {cy - hh * 0.5} Z", belly, INK, max(5, sw - 3))
    if arm:
        for s2 in (-1, 1):
            ax = cx + s2 * hw * 0.84
            o += ell(ax, cy + hh * 0.02, 24, 36, fill, INK, sw - 3, rot=s2 * 16)
            o += ell(ax + s2 * 8, cy + hh * 0.36, 19, 15, dark, INK, sw - 4)
    if feet == "paw":
        o += ell(cx, cy + hh * 0.80, hw * 0.72, hh * 0.24, fill, INK, sw)
        for s2 in (-1, 1):
            o += ell(cx + s2 * hw * 0.30, cy + hh * 0.88, 27, 17, fill, INK, sw - 4)
            o += path(f"M {cx + s2 * hw * 0.30 - 10} {cy + hh * 0.90} L {cx + s2 * hw * 0.30 - 6} {cy + hh * 0.84}",
                      "none", dark, 4)
            o += path(f"M {cx + s2 * hw * 0.30 + 8} {cy + hh * 0.90} L {cx + s2 * hw * 0.30 + 4} {cy + hh * 0.84}",
                      "none", dark, 4)
    elif feet == "shoe":
        for s2 in (-1, 1):
            o += path(f"M {cx + s2 * hw * 0.40 - 36} {cy + hh * 0.66} Q {cx + s2 * hw * 0.40} {cy + hh * 0.56} "
                     f"{cx + s2 * hw * 0.40 + 36} {cy + hh * 0.66} L {cx + s2 * hw * 0.40 + 40} {cy + hh * 0.98} "
                     f"Q {cx + s2 * hw * 0.40} {cy + hh * 1.06} {cx + s2 * hw * 0.40 - 40} {cy + hh * 0.98} Z",
                     dark, INK, sw - 3)
            o += path(f"M {cx + s2 * hw * 0.40 - 26} {cy + hh * 0.76} L {cx + s2 * hw * 0.40 + 26} {cy + hh * 0.76}",
                      "none", "#FFFFFF", 5, 0.5)
    return o


def blush(x, y, rx=22, ry=13, op=0.55, color="#FF7BAC"):
    return ell(x, y, rx, ry, color, None, 0, 0, op)


def wing_angel(bx, by, s=1.0, flip=1, hue="white"):
    pal = {"white": ("#FFFFFF", "#EAF3FF", "#CFE0F8"), "pink": ("#FFFFFF", "#FFEEF6", "#FFC9DC")}[hue]
    o = ""
    for i, (ang, k) in enumerate(((0, 1.0), (-22, 0.84), (-44, 0.66))):
        col = pal[min(i, 2)]
        d = "M 0 0 C 26 -58 104 -92 168 -78 C 160 -34 116 6 44 20 C 22 24 6 12 0 0 Z"
        tr = f'transform="translate({bx} {by}) scale({flip * s * k:.3f} {s * k:.3f}) rotate({ang})"'
        o += path(d, col, INK if i == 0 else None, 8 if i == 0 else 0, extra=tr)
        o += path("M 18 -8 C 46 -44 96 -66 140 -64", "none", pal[2], 5, 0.9, extra=tr)
    return o


def halo(cx, cy, rx=66, ry=19, col="#FFD93B"):
    o = f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{INK}" stroke-width="14"/>\n'
    o += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{col}" stroke-width="8"/>\n'
    o += f'<ellipse cx="{cx}" cy="{cy - 3}" rx="{rx - 7}" ry="{ry - 4}" fill="none" stroke="#FFF6C8" stroke-width="3" opacity="0.9"/>\n'
    return o


def ribbon_bow(cx, cy, s=1.0, col="#FF5A98", dark="#C63A74"):
    o = path(f"M {cx} {cy} L {cx - 44 * s} {cy - 30 * s} Q {cx - 62 * s} {cy} {cx - 44 * s} {cy + 30 * s} Z", col, INK, 7)
    o += path(f"M {cx} {cy} L {cx + 44 * s} {cy - 30 * s} Q {cx + 62 * s} {cy} {cx + 44 * s} {cy + 30 * s} Z", col, INK, 7)
    o += path(f"M {cx - 6 * s} {cy} L {cx - 24 * s} {cy + 40 * s} L {cx - 8 * s} {cy + 36 * s} L {cx} {cy + 6 * s} Z", dark, INK, 6)
    o += path(f"M {cx + 6 * s} {cy} L {cx + 24 * s} {cy + 40 * s} L {cx + 8 * s} {cy + 36 * s} L {cx} {cy + 6 * s} Z", dark, INK, 6)
    o += path(f"M {cx - 40 * s} {cy - 24 * s} Q {cx - 30 * s} {cy} {cx - 38 * s} {cy + 22 * s}", "none", "#FFFFFF", 4, 0.6)
    o += circ(cx, cy, 13 * s, dark, INK, 6)
    return o


def rainbow_arc(cx, cy, r, w=13, op=1.0):
    cols = ["#FF3B30", "#FF9500", "#FFD60A", "#3ED46A", "#2FA8FF", "#5B5BF5", "#B061F5"]
    o = ""
    for i, c in enumerate(cols):
        rr = r - i * w
        o += path(f"M {cx - rr} {cy} A {rr} {rr} 0 0 1 {cx + rr} {cy}", "none", c, w, op)
    return o


def crescent(cx, cy, r, fill="#FFF3B8"):
    d = (f"M {cx + r * 0.50:.1f} {cy - r * 0.96:.1f} "
         f"C {cx - r * 0.66:.1f} {cy - r * 1.06:.1f} {cx - r * 1.10:.1f} {cy + r * 0.34:.1f} "
         f"{cx + r * 0.18:.1f} {cy + r * 0.98:.1f} "
         f"C {cx - r * 0.36:.1f} {cy + r * 0.42:.1f} {cx - r * 0.30:.1f} {cy - r * 0.34:.1f} "
         f"{cx + r * 0.50:.1f} {cy - r * 0.96:.1f} Z")
    return path(d, fill, INK, 8)


def star_wand(x0, y0, x1, y1, r=26):
    o = path(f"M {x0} {y0} L {x1} {y1}", "none", INK, 14)
    o += path(f"M {x0} {y0} L {x1} {y1}", "none", "#FFF6C8", 7)
    o += star(x1, y1, r, "#FFD93B", INK, 6)
    o += star(x1, y1, r * 0.5, "#FFF6C8", None, 0)
    return o


# =========================================================================
# 9. 사자 (lion)
# =========================================================================
def lion_face(r_head=88, fierce=0, eye_r=(31, 35), iris="#FFB01F", dy=0):
    o = circ(256, 196 + dy, r_head, FUR_LION, INK, 12)
    o += path(f"M 256 {210 + dy} C 204 {210 + dy} 186 {240 + dy} 194 {264 + dy} "
             f"C 202 {290 + dy} 226 {298 + dy} 256 {298 + dy} C 286 {298 + dy} 310 {290 + dy} 318 {264 + dy} "
             f"C 326 {240 + dy} 308 {210 + dy} 256 {210 + dy} Z", "#FFEFC4", INK, 8)
    o += path(f"M 256 {220 + dy} L 276 {234 + dy} L 262 {248 + dy} L 250 {248 + dy} L 236 {234 + dy} Z",
              "#8B4A2B", INK, 6)
    o += ell(247, 229 + dy, 6, 4, "#FFFFFF", None, 0, 0, 0.85)
    if fierce:
        o += path(f"M 206 {252 + dy} Q 256 {236 + dy} 306 {252 + dy} Q 302 {296 + dy} 256 {300 + dy} "
                 f"Q 210 {296 + dy} 206 {252 + dy} Z", "#6C1030", INK, 8)
        o += path(f"M 228 {288 + dy} Q 256 {304 + dy} 284 {288 + dy} Q 270 {300 + dy} 256 {300 + dy} "
                 f"Q 242 {300 + dy} 228 {288 + dy} Z", "#FF6287", None, 0)
        o += fang(222, 254 + dy, 15, 22, 1)
        o += fang(290, 254 + dy, 15, 22, 1)
        o += fang(252, 258 + dy, 11, 14, -1)
        o += fang(260, 258 + dy, 11, 14, -1)
    else:
        o += path(f"M 216 {256 + dy} Q 236 {276 + dy} 256 {258 + dy} Q 276 {276 + dy} 296 {256 + dy}",
                  "none", "#7A1030", 7)
        o += circ(256, 268 + dy, 8, "#FF7BAC", None, 0)
    o += eye(210, 194 + dy, eye_r[0], eye_r[1], look=3, fierce=fierce, iris=iris)
    o += eye(302, 194 + dy, eye_r[0], eye_r[1], look=3, fierce=fierce, iris=iris)
    if fierce:
        o += path(f"M 172 {152 + dy} L 244 {170 + dy} L 242 {188 + dy} L 170 {170 + dy} Z", MANE_D, INK, 5)
        o += path(f"M 340 {152 + dy} L 268 {170 + dy} L 270 {188 + dy} L 342 {170 + dy} Z", MANE_D, INK, 5)
    o += blush(166, 244 + dy, 24, 13, 0.5)
    o += blush(346, 244 + dy, 24, 13, 0.5)
    for s2 in (-1, 1):
        for k in range(3):
            o += circ(256 + s2 * (66 + k * 12), 244 + dy + k * 12, 4.5, "#C99A5E", None, 0, 0.95)
    return o


def lion_ears(r=28):
    o = ""
    for x in (158, 354):
        o += circ(x, 124, r, FUR_LION, INK, 10)
        o += circ(x, 126, r * 0.48, "#C98A2E", None, 0)
    return o


def lion_tail(cx, cy, s=1.0):
    o = path(f"M {cx} {cy} C {cx + 70 * s} {cy - 10 * s} {cx + 88 * s} {cy + 66 * s} {cx + 40 * s} {cy + 86 * s}",
             "none", INK, 26 * s)
    o += path(f"M {cx} {cy} C {cx + 70 * s} {cy - 10 * s} {cx + 88 * s} {cy + 66 * s} {cx + 40 * s} {cy + 86 * s}",
              "none", MANE, 15 * s)
    o += circ(cx + 34 * s, cy + 88 * s, 20 * s, MANE, INK, 7)
    return o


def lion_baby():
    d = ""
    d += lion_tail(320, 392, 0.82)
    d += path(scallop(256, 194, 112, 12, 1.2), MANE_L, INK, 12)
    d += path(scallop(256, 194, 99, 12, 1.14), MANE, None, 0)
    d += lion_ears(27)
    d += chibi_body(256, 372, 168, 172, FUR_LION, FUR_LION_D, belly="#FFEFC4")
    d += lion_face(86, 0, (30, 34))
    return svg(d)

def lion_mid():
    d = ""
    d += lion_tail(330, 386, 1.0)
    d += path(scallop(256, 186, 130, 15, 1.18), MANE_D, INK, 12)
    d += path(scallop(256, 186, 117, 14, 1.14), MANE, None, 0)
    d += path(scallop(256, 186, 100, 13, 1.1), MANE_L, None, 0, 0.5)
    d += lion_ears(31)
    d += chibi_body(256, 380, 176, 176, FUR_LION, FUR_LION_D, belly="#FFEFC4")
    d += lion_face(88, 1, (33, 37))
    for s2 in (-1, 1):
        for k in range(3):
            x = 256 + s2 * (46 + k * 16)
            d += path(f"M {x} 448 L {x + 6} 466 L {x + 12} 448 Z", "#FFFDF6", INK, 4)
        d += path(f"M {256 + s2 * 86} 322 C {256 + s2 * 126} 332 {256 + s2 * 132} 380 {256 + s2 * 102} 396",
                  "none", MANE_D, 9, 0.45)
    return svg(d)

def lion_king():
    defs = rg("lionGlow", [(0, "#FFF3B8", 0.9), (0.55, "#FFC93C", 0.32), (1, "#FFC93C", 0)])
    d = ""
    d += circ(256, 260, 250, "url(#lionGlow)")
    d += glow_burst(256, 260, 132, 248, "#FFD75E", 18, 9, 0.3)
    d += path("M 200 330 C 136 372 106 438 114 500 C 158 476 192 448 214 404 Z", "#D91E36", INK, 11)
    d += path("M 312 330 C 376 372 406 438 398 500 C 354 476 320 448 298 404 Z", "#D91E36", INK, 11)
    d += path("M 200 330 C 150 378 128 436 132 494 C 152 462 170 432 184 394 Z", "#FF4A5E", None, 0, 0.5)
    d += path("M 312 330 C 362 378 384 436 380 494 C 360 462 342 432 328 394 Z", "#FF4A5E", None, 0, 0.5)
    d += lion_tail(330, 388, 1.0)
    d += path(scallop(256, 182, 146, 17, 1.20), MANE_D, INK, 12)
    d += path(scallop(256, 182, 131, 16, 1.16), MANE, None, 0)
    d += path(scallop(256, 182, 112, 14, 1.1), "#FFD470", None, 0)
    d += lion_ears(32)
    d += chibi_body(256, 378, 204, 190, MANE, MANE_D, belly=None)
    d += path("M 256 322 C 202 322 182 366 186 410 C 190 452 218 472 256 472 C 294 472 322 452 326 410 "
             "C 330 366 310 322 256 322 Z", GOLD, INK, 11)
    d += path("M 256 322 C 216 322 194 350 187 384 C 196 352 214 332 246 326 Z", "#FFF0A8", None, 0, 0.9)
    d += path("M 256 358 L 286 400 L 256 440 L 226 400 Z", "#FF2E63", INK, 7)
    d += path("M 256 372 L 273 400 L 256 426 L 239 400 Z", "#FFB3C8", None, 0)
    d += path("M 192 430 Q 256 458 320 430", "none", GOLD_D, 9)
    d += lion_face(88, 1, (33, 37))
    d += crown(256, 66, 134, 88)
    for s2 in (-1, 1):
        d += path(f"M {256 + s2 * 56} 362 L {256 + s2 * 108} 362 L {256 + s2 * 104} 392 L {256 + s2 * 60} 392 Z",
                  GOLD_D, INK, 8)
        for k in range(3):
            x = 256 + s2 * (46 + k * 16)
            d += path(f"M {x} 452 L {x + 6} 470 L {x + 12} 452 Z", "#FFFDF6", INK, 4)
    d += sparkle(84, 210, 20)
    d += sparkle(432, 232, 16)
    d += sparkle(112, 404, 12)
    return svg(d, defs)

def cat_ears(x1=186, x2=326, y=112, col=CATW, inner="#FFB6CE", s=1.0):
    o = ""
    o += path(f"M {x1 - 44 * s} {y + 62 * s} L {x1 - 8 * s} {y - 30 * s} Q {x1 + 2 * s} {y - 48 * s} {x1 + 14 * s} {y - 28 * s} "
             f"L {x1 + 48 * s} {y + 62 * s} Z", col, INK, 10)
    o += path(f"M {x1 - 22 * s} {y + 46 * s} L {x1 + 2 * s} {y - 14 * s} L {x1 + 22 * s} {y + 46 * s} Z", inner, None, 0)
    o += path(f"M {x2 + 44 * s} {y + 62 * s} L {x2 + 8 * s} {y - 30 * s} Q {x2 - 2 * s} {y - 48 * s} {x2 - 14 * s} {y - 28 * s} "
             f"L {x2 - 48 * s} {y + 62 * s} Z", col, INK, 10)
    o += path(f"M {x2 + 22 * s} {y + 46 * s} L {x2 - 2 * s} {y - 14 * s} L {x2 - 22 * s} {y + 46 * s} Z", inner, None, 0)
    return o


def cat_face(iris="#3EC9FF", dy=0, fierce=0, r=88, col=CATW, long_lash=False):
    o = circ(256, 202 + dy, r, col, INK, 12)
    o += eye(212, 202 + dy, 32, 37, look=3, iris=iris, fierce=fierce)
    o += eye(300, 202 + dy, 32, 37, look=3, iris=iris, fierce=fierce)
    if long_lash:
        for x in (180, 268):
            o += path(f"M {x} {176 + dy} L {x - 18} {160 + dy}", "none", INK, 5)
            o += path(f"M {x + 6} {186 + dy} L {x - 14} {176 + dy}", "none", INK, 5)
    o += path(f"M 256 {228 + dy} L 269 {240 + dy} L 256 {250 + dy} L 243 {240 + dy} Z", "#FF7BAC", INK, 5)
    o += path(f"M 228 {256 + dy} Q 242 {270 + dy} 256 {258 + dy} Q 270 {270 + dy} 284 {256 + dy}",
              "none", "#7A1030", 6)
    o += blush(170, 240 + dy, 23, 12, 0.55)
    o += blush(342, 240 + dy, 23, 12, 0.55)
    for s2 in (-1, 1):
        for k in range(3):
            o += path(f"M {256 + s2 * 58} {232 + dy + k * 11} L {256 + s2 * 104} {224 + dy + k * 13}",
                      "none", INK, 4, 0.7)
    return o


def cat_tail(cx, cy, col=CATW, s=1.0):
    o = path(f"M {cx} {cy} C {cx + 74 * s} {cy - 4 * s} {cx + 92 * s} {cy + 62 * s} {cx + 44 * s} {cy + 84 * s}",
             "none", INK, 24 * s)
    o += path(f"M {cx} {cy} C {cx + 74 * s} {cy - 4 * s} {cx + 92 * s} {cy + 62 * s} {cx + 44 * s} {cy + 84 * s}",
              "none", col, 14 * s)
    return o


def cat_baby():
    d = ""
    d += cat_tail(320, 396, CATW, 0.82)
    d += chibi_body(256, 372, 172, 176, CATW, "#FFDCE8", belly="#FFFDF6")
    d += cat_ears()
    d += cat_face()
    d += path("M 200 288 Q 256 316 312 288", "none", "#FF5A98", 14)
    d += path("M 200 288 Q 256 316 312 288", "none", INK, 5, 0.22)
    d += circ(256, 308, 18, GOLD, INK, 6)
    d += path("M 246 308 Q 256 316 266 308", "none", GOLD_D, 4)
    d += circ(256, 321, 5, GOLD_D, INK, 2)
    return svg(d)

def cat_mid():
    d = ""
    d += cat_tail(326, 392, CATW, 0.86)
    d += chibi_body(256, 374, 180, 182, CATW, "#FFDCE8", belly="#FFFDF6")
    d += cat_ears()
    d += cat_face()
    d += path("M 170 132 Q 178 40 256 36 Q 334 40 342 132 Q 256 116 170 132 Z", "#F2374C", INK, 11)
    for x, y in ((202, 92), (240, 74), (282, 76), (318, 94), (218, 118), (298, 118)):
        d += ell(x, y, 4.5, 7, "#FFE9A8", None, 0)
        d += ell(x - 1, y - 1, 2, 3, "#FFFFFF", None, 0, 0, 0.7)
    d += path("M 256 38 L 256 22", "none", "#2E7A10", 9)
    for ang in (-42, 0, 42):
        a = math.radians(ang - 90)
        d += ell(256 + 36 * math.cos(a), 30 + 34 * math.sin(a), 19, 10, "#3EA82B", INK, 5, rot=ang + 18)
    d += path("M 174 132 Q 256 150 338 132 Q 334 160 256 166 Q 178 160 174 132 Z", "#FF6B7E", INK, 8)
    d += path("M 96 336 Q 124 328 136 352 Q 146 378 122 390 Q 96 394 86 370 Q 80 344 96 336 Z",
              "#F2374C", INK, 7)
    for x, y in ((104, 350), (118, 348), (112, 366), (128, 362)):
        d += ell(x, y, 3, 4, "#FFE9A8", None, 0)
    d += path("M 94 334 L 78 300", "none", "#3EA82B", 9)
    d += path("M 104 332 L 110 294", "none", "#3EA82B", 9)
    d += path("M 114 336 L 134 306", "none", "#3EA82B", 9)
    d += ell(78, 296, 12, 16, "#57C42E", INK, 5, rot=-30)
    d += ell(110, 290, 12, 16, "#57C42E", INK, 5)
    d += ell(136, 302, 12, 16, "#57C42E", INK, 5, rot=30)
    d += path("M 206 348 Q 256 338 306 348 L 316 434 Q 256 452 196 434 Z", "#FFFFFF", INK, 8)
    d += path("M 212 360 Q 256 352 300 360", "none", "#FFB6CE", 6)
    d += circ(256, 400, 10, "#FFB6CE", INK, 4)
    return svg(d)

def cat_fairy_stage():
    defs = rg("catGlow", [(0, "#FFF3B8", 0.85), (0.55, "#FFC2D9", 0.32), (1, "#FFC2D9", 0)])
    d = ""
    d += circ(256, 250, 250, "url(#catGlow)")
    d += glow_burst(256, 250, 132, 246, "#FFE9A8", 16, 8, 0.28)
    d += wing_angel(186, 344, 0.98, -1, "pink")
    d += wing_angel(326, 344, 0.98, 1, "pink")
    d += cat_tail(326, 392, CATW, 0.86)
    # 드레스
    d += path("M 256 296 C 210 296 192 344 186 428 Q 256 466 326 428 C 320 344 302 296 256 296 Z", "#FFC2D9", INK, 11)
    d += path("M 256 312 C 226 312 210 348 206 412 Q 256 434 306 412 C 302 348 286 312 256 312 Z", "#FFFFFF", None, 0)
    d += path("M 186 428 Q 256 466 326 428 L 328 442 Q 256 480 184 442 Z", "#FF5A98", INK, 8)
    for s2 in (-1, 1):
        d += ell(256 + s2 * 80, 372, 21, 29, CATW, INK, 9)
        d += ell(256 + s2 * 36, 452, 26, 16, CATW, INK, 8)
    d += cat_ears(184, 328, 108, CATW, "#FFB6CE", 1.02)
    d += cat_face("#5BD3FF", 0, 0, 88, CATW, long_lash=True)
    d += halo(256, 64, 66, 18)
    d += ribbon_bow(340, 126, 0.78)
    d += path("M 208 130 L 222 94 L 240 126 L 256 86 L 272 126 L 290 94 L 304 130 Q 256 146 208 130 Z",
              GOLD, INK, 8)
    d += jewel(256, 128, 12, "#FF2E63")
    d += star_wand(322, 396, 396, 236, 30)
    d += sparkle(412, 210, 16)
    d += sparkle(88, 232, 18)
    d += sparkle(146, 424, 12)
    return svg(d, defs)


# =========================================================================
# 11. 솜사탕토끼 (bunny_angel)
# =========================================================================
def bunny_ears(x1=222, x2=290, y=186, col=WHITE, inner="#FFC2D9", s=1.0, tilt=0.0):
    o = ""
    for x, ang in ((x1, -9 + tilt), (x2, 9 - tilt)):
        o += f'<g transform="translate({x} {y}) rotate({ang})">\n'
        o += ell(0, -74 * s, 32 * s, 76 * s, col, INK, 11)
        o += ell(0, -74 * s, 17 * s, 56 * s, inner, None, 0)
        o += ell(-6 * s, -104 * s, 8 * s, 14 * s, "#FFFFFF", None, 0, 0, 0.7)
        o += "</g>\n"
    return o


def bunny_face(dy=0, r=88, col=WHITE, iris="#FF9EC7"):
    o = circ(256, 210 + dy, r, col, INK, 12)
    o += eye(212, 212 + dy, 32, 37, look=2, iris=iris)
    o += eye(300, 212 + dy, 32, 37, look=2, iris=iris)
    o += path(f"M 256 {238 + dy} L 269 {250 + dy} L 256 {260 + dy} L 243 {250 + dy} Z", "#FF7BAC", INK, 5)
    o += rect(238, 266 + dy, 36, 24, 6, "#FFFFFF", INK, 5)
    o += path(f"M 256 {268 + dy} L 256 {288 + dy}", "none", INK, 3)
    o += path(f"M 220 {266 + dy} Q 238 {282 + dy} 250 {268 + dy}", "none", "#7A1030", 6)
    o += path(f"M 292 {266 + dy} Q 274 {282 + dy} 262 {268 + dy}", "none", "#7A1030", 6)
    o += blush(168, 246 + dy, 25, 13, 0.6)
    o += blush(344, 246 + dy, 25, 13, 0.6)
    return o


def bunny_baby():
    d = ""
    d += ell(330, 400, 26, 26, "#FFFFFF", INK, 8)
    d += chibi_body(256, 372, 168, 172, WHITE, "#E8E2F2", belly="#FFFDF6")
    d += bunny_ears()
    d += bunny_face()
    return svg(d)


def bunny_mid():
    d = ""
    d += ell(336, 396, 24, 24, "#FFFFFF", INK, 8)
    d += chibi_body(256, 372, 176, 180, WHITE, "#E8E2F2", belly="#FFFDF6")
    d += bunny_ears(226, 286, 186, WHITE, "#FFC2D9", 1.02, 4)
    d += bunny_face()
    d += ribbon_bow(324, 120, 0.82)
    # 당근
    d += g(
        path("M 84 330 Q 116 322 128 348 Q 138 374 112 386 Q 84 390 74 364 Q 68 338 84 330 Z", "#FF9423", INK, 8)
        + path("M 92 340 Q 112 334 122 352", "none", "#FFC169", 6, 0.9)
        + path("M 96 384 Q 108 388 116 380", "none", "#D05E06", 4, 0.7)
        + path("M 80 328 L 62 292", "none", "#3EA82B", 9)
        + path("M 90 326 L 96 286", "none", "#3EA82B", 9)
        + path("M 100 330 L 122 298", "none", "#3EA82B", 9)
        + ell(62, 288, 12, 16, "#57C42E", INK, 5, rot=-30)
        + ell(96, 282, 12, 16, "#57C42E", INK, 5)
        + ell(124, 294, 12, 16, "#57C42E", INK, 5, rot=30)
    )
    # 멜빵
    d += path("M 214 322 L 234 414", "none", "#FF7BAC", 13)
    d += path("M 298 322 L 278 414", "none", "#FF7BAC", 13)
    d += rect(224, 400, 64, 30, 9, "#FF7BAC", INK, 7)
    d += circ(240, 415, 5, "#FFFFFF", None, 0)
    d += circ(272, 415, 5, "#FFFFFF", None, 0)
    return svg(d)


def bunny_angel_stage():
    defs = rg("bunGlow", [(0, "#FFF3B8", 0.85), (0.55, "#CDE7FF", 0.3), (1, "#CDE7FF", 0)])
    d = ""
    d += circ(256, 250, 250, "url(#bunGlow)")
    d += glow_burst(256, 250, 134, 246, "#FFE9A8", 18, 8, 0.26)
    d += rainbow_arc(256, 396, 252, 13, 0.5)
    d += crescent(92, 168, 46)
    d += crescent(424, 148, 32)
    d += wing_angel(184, 340, 0.96, -1, "pink")
    d += wing_angel(328, 340, 0.96, 1, "pink")
    # 드레스
    d += path("M 256 294 C 208 294 190 344 184 432 Q 256 472 328 432 C 322 344 304 294 256 294 Z", "#FFFFFF", INK, 11)
    d += path("M 256 312 C 224 312 208 350 204 414 Q 256 436 308 414 C 304 350 288 312 256 312 Z", "#FFEEF6", None, 0)
    d += path("M 184 432 Q 256 472 328 432 L 330 446 Q 256 486 182 446 Z", "#FFC2D9", INK, 8)
    for s2 in (-1, 1):
        d += ell(256 + s2 * 82, 366, 21, 29, WHITE, INK, 9)
        d += ell(256 + s2 * 36, 456, 26, 16, WHITE, INK, 8)
    d += bunny_ears(226, 286, 180, WHITE, "#FFC2D9", 1.02, 4)
    d += bunny_face(0, 88, WHITE, "#FF9EC7")
    d += path("M 206 128 L 220 92 L 238 124 L 256 82 L 274 124 L 292 92 L 306 128 Q 256 144 206 128 Z",
              GOLD, INK, 8)
    d += jewel(256, 124, 13, "#FF2E63")
    d += ribbon_bow(124, 296, 0.72)
    d += star_wand(330, 398, 402, 246, 30)
    d += sparkle(416, 218, 16)
    d += sparkle(104, 400, 14)
    d += sparkle(452, 336, 11)
    return svg(d, defs)




# =========================================================================
# 12. 디즈니 캐릭터 6종 — 미키 · 미니 · 도널드 · 데이지 · 구피 · 플루토
# =========================================================================
def _mouse_head(ears=54, r=86, cy=198, ex=44, bow=None, lashes=False):
    """미키/미니 공용 머리 — 검은 머리 + 둥근 귀 + 흰 얼굴"""
    o = ""
    o += circ(256 - 92, cy - 80, ears, MOUSE, INK, 11)
    o += circ(256 + 92, cy - 80, ears, MOUSE, INK, 11)
    o += circ(256 - 100, cy - 94, ears * 0.40, "#3A3B4C", None, 0.55)
    o += circ(256 + 100, cy - 94, ears * 0.40, "#3A3B4C", None, 0.55)
    o += circ(256, cy, r, MOUSE, INK, 12)
    o += path(f"M 256 {cy - 40} C 236 {cy - 40} 222 {cy - 24} 220 {cy + 6} "
             f"C 216 {cy + 56} 232 {cy + 92} 256 {cy + 92} C 280 {cy + 92} 296 {cy + 56} 292 {cy + 6} "
             f"C 290 {cy - 24} 276 {cy - 40} 256 {cy - 40} Z", "#FFFDF6", INK, 8)
    o += ell(256 - ex, cy + 6, 21, 29, "#100E2C", INK, 5)
    o += ell(256 + ex, cy + 6, 21, 29, "#100E2C", INK, 5)
    o += ell(256 - ex - 5, cy - 4, 7, 9, "#FFFFFF", None, 0)
    o += ell(256 + ex - 5, cy - 4, 7, 9, "#FFFFFF", None, 0)
    if lashes:
        for s2 in (-1, 1):
            x = 256 + s2 * ex
            o += path(f"M {x - s2 * 16} {cy - 20} L {x - s2 * 32} {cy - 32}", "none", INK, 5)
            o += path(f"M {x - s2 * 4} {cy - 24} L {x - s2 * 18} {cy - 40}", "none", INK, 5)
    o += ell(256, cy + 46, 22, 16, "#100E2C", INK, 4)
    o += ell(249, cy + 41, 6, 4, "#FFFFFF", None, 0.7)
    o += path(f"M 256 {cy + 60} Q 256 {cy + 76} 232 {cy + 80} Q 245 {cy + 90} 256 {cy + 78} "
             f"Q 267 {cy + 90} 280 {cy + 80} Q 256 {cy + 76} 256 {cy + 60} Z", "#6C1030", INK, 6)
    o += path(f"M 242 {cy + 82} Q 256 {cy + 92} 270 {cy + 82} Q 256 {cy + 90} 242 {cy + 82} Z",
              "#FF6287", None, 0)
    o += blush(256 - r * 0.70, cy + 54, 19, 10, 0.4)
    o += blush(256 + r * 0.70, cy + 54, 19, 10, 0.4)
    if bow:
        o += bow
    return o


def _gloves(x, y, s=1.0, flip=1):
    o = ell(x, y, 21 * s, 19 * s, "#FFFDF6", INK, 8)
    for k in range(3):
        o += ell(x + flip * s * (-3 + k * 8), y - 15 * s, 6 * s, 7 * s, "#FFFDF6", INK, 4)
    o += ell(x + flip * 5 * s, y + 6 * s, 8 * s, 5 * s, "#E8E2F2", None, 0)
    return o


def _shoe(x, y, s=1.0, flip=1, col=SHOE):
    o = path(f"M {x - 42 * s} {y} Q {x} {y - 36 * s} {x + 42 * s} {y - 4 * s} "
             f"Q {x + 48 * s} {y + 22 * s} {x + 10 * s} {y + 26 * s} L {x - 38 * s} {y + 26 * s} Z",
             col, INK, 9)
    o += path(f"M {x - 26 * s} {y + 6 * s} Q {x} {y - 12 * s} {x + 26 * s} {y + 2 * s}", "none", "#FFFFFF", 5, 0.5)
    return o


def _mouse_body(shorts="#F03A3A", shorts_l="#FF8E8E", dots=False, bow_tie=None, waist=430):
    """검은 몸 + 빨간 바지 + 팔/장갑 + 노란 신발"""
    o = ""
    # 몸통
    o += ell(256, 372, 76, 80, MOUSE, INK, 12)
    # 팔
    for s2 in (-1, 1):
        o += path(f"M {256 + s2 * 62} 344 Q {256 + s2 * 118} 352 {256 + s2 * 126} 392",
                  "none", INK, 30)
        o += path(f"M {256 + s2 * 62} 344 Q {256 + s2 * 118} 352 {256 + s2 * 126} 392",
                  "none", MOUSE, 22)
    # 바지
    o += path(f"M 180 {388} Q 256 {368} 332 {388} L 340 {waist} Q 256 {waist + 18} 172 {waist} Z",
              shorts, INK, 10)
    o += path(f"M 190 396 Q 256 380 322 396", "none", shorts_l, 6, 0.8)
    if dots:
        for x, y in ((206, 404), (256, 396), (306, 404), (226, 424), (286, 424)):
            o += circ(x, y, 6, "#FFFFFF", None, 0.92)
    else:
        o += circ(232, 404, 9, "#FFD93B", INK, 4)
        o += circ(280, 404, 9, "#FFD93B", INK, 4)
    # 다리
    for s2 in (-1, 1):
        o += path(f"M {256 + s2 * 38} {waist} L {256 + s2 * 40} {waist + 22}", "none", INK, 26)
        o += path(f"M {256 + s2 * 38} {waist} L {256 + s2 * 40} {waist + 22}", "none", MOUSE, 18)
    if bow_tie:
        o += bow_tie
    return o


def _duck_body(shirt=NAVY, shirt_l="#3A5C96", collar="#FFFFFF", bow=None, belt=None, feet="#FFA21F"):
    """흰 오리 몸 + 세일러 셔츠 + 날개 + 물갈퀴 발"""
    o = ""
    o += path("M 256 292 C 200 292 176 336 174 392 C 172 442 200 470 256 470 "
             "C 312 470 340 442 338 392 C 336 336 312 292 256 292 Z", DUCK, INK, 12)
    # 셔츠
    o += path("M 200 330 Q 256 356 312 330 L 322 424 Q 256 446 190 424 Z", shirt, INK, 9)
    o += path("M 210 340 Q 256 362 302 340", "none", shirt_l, 7, 0.9)
    # 깃 (V자 흰색)
    o += path("M 256 356 L 226 322 Q 240 344 256 350 Q 272 344 286 322 Z", collar, INK, 6)
    if bow:
        o += bow
    if belt:
        o += belt
    # 날개
    for s2 in (-1, 1):
        o += ell(256 + s2 * 96, 372, 26, 44, DUCK, INK, 9, rot=s2 * 16)
        o += path(f"M {256 + s2 * 104} 350 Q {256 + s2 * 112} 372 {256 + s2 * 100} 394",
                  "none", "#E8E0CC", 5, 0.9)
    # 물갈퀴 발
    for s2 in (-1, 1):
        fx = 256 + s2 * 52
        o += path(f"M {fx - 34} 460 Q {fx} 442 {fx + 34} 460 L {fx + 30} 478 L {fx + 12} 468 "
                 f"L {fx + 2} 482 L {fx - 10} 468 L {fx - 30} 478 Z", feet, INK, 7)
    return o


def _sorcerer_hat(cx, cy, s=1.0):
    o = path(f"M {cx + 6 * s} {cy - 168 * s} C {cx - 20 * s} {cy - 112 * s} {cx - 40 * s} {cy - 52 * s} "
             f"{cx - 46 * s} {cy - 6 * s} L {cx + 54 * s} {cy - 6 * s} "
             f"C {cx + 48 * s} {cy - 52 * s} {cx + 32 * s} {cy - 112 * s} {cx + 6 * s} {cy - 168 * s} Z",
             "#3B5BE0", INK, 11)
    o += path(f"M {cx - 4 * s} {cy - 150 * s} C {cx - 26 * s} {cy - 100 * s} {cx - 34 * s} {cy - 50 * s} "
             f"{cx - 38 * s} {cy - 14 * s} L {cx - 14 * s} {cy - 14 * s} "
             f"C {cx - 14 * s} {cy - 56 * s} {cx - 4 * s} {cy - 104 * s} {cx + 6 * s} {cy - 148 * s} Z",
             "#6E8BFF", None, 0)
    o += f'<ellipse cx="{cx + 4 * s}" cy="{cy + 10 * s}" rx="{92 * s}" ry="{26 * s}" fill="#2A44B8" stroke="{INK}" stroke-width="10"/>\n'
    for x, y, r in ((cx - 32, cy - 44, 10), (cx + 20, cy - 84, 12), (cx - 6, cy - 122, 8), (cx + 36, cy - 26, 7)):
        o += star(x, y, r, "#FFD93B", INK, 4)
    o += crescent(cx + 24, cy - 52, 15)
    return o


def mickey_baby():
    d = ""
    d += _mouse_body(waist=424)
    d += _shoe(150, 462, 0.98, -1)
    d += _shoe(364, 462, 0.98, 1)
    d += _gloves(122, 400, 0.9, -1)
    d += _gloves(392, 400, 0.9, 1)
    d += _mouse_head(ears=60, r=84, cy=196)
    return svg(d)


def mickey_classic():
    d = ""
    d += _mouse_body(waist=430)
    d += _shoe(146, 466, 1.06, -1)
    d += _shoe(368, 466, 1.06, 1)
    d += _gloves(114, 400, 1.0, -1)
    d += _gloves(400, 400, 1.0, 1)
    d += _mouse_head(ears=54, r=86, cy=194)
    return svg(d)


def mickey_king():
    defs = rg("mickGlow", [(0, "#DCE4FF", 0.9), (0.55, "#8B5CF6", 0.28), (1, "#8B5CF6", 0)])
    d = ""
    d += circ(256, 260, 250, "url(#mickGlow)")
    d += glow_burst(256, 260, 130, 246, "#C9D6FF", 16, 8, 0.28)
    d += path("M 256 304 C 194 304 166 366 158 476 L 354 476 C 346 366 318 304 256 304 Z", "#F03A3A", INK, 11)
    d += path("M 256 320 C 206 320 182 372 174 466 L 200 466 C 206 384 224 334 256 324 Z", "#FF6B6B", None, 0)
    d += path("M 256 320 L 256 476", "none", "#C41E1E", 6, 0.7)
    for x, y, r in ((206, 362, 11), (306, 374, 11), (222, 426, 9), (296, 438, 9), (256, 400, 13)):
        d += star(x, y, r, "#FFD93B", INK, 4)
    d += _shoe(148, 470, 1.02, -1)
    d += _shoe(366, 470, 1.02, 1)
    d += path("M 176 340 Q 132 356 126 396", "none", INK, 30)
    d += path("M 176 340 Q 132 356 126 396", "none", "#F03A3A", 22)
    d += path("M 336 340 Q 380 356 386 396", "none", INK, 30)
    d += path("M 336 340 Q 380 356 386 396", "none", "#F03A3A", 22)
    d += _gloves(124, 408, 0.9, -1)
    d += _gloves(388, 408, 0.9, 1)
    d += _mouse_head(ears=54, r=86, cy=200)
    d += _sorcerer_hat(256, 158, 1.0)
    d += star_wand(392, 436, 452, 306, 24)
    d += sparkle(466, 288, 14)
    d += sparkle(96, 300, 16)
    return svg(d, defs)


def minnie_baby():
    d = ""
    d += _mouse_body(shorts="#FF5A98", shorts_l="#FFC2D9", dots=True, waist=424)
    d += _shoe(152, 462, 0.94, -1)
    d += _shoe(362, 462, 0.94, 1)
    d += _gloves(124, 400, 0.86, -1)
    d += _gloves(390, 400, 0.86, 1)
    d += _mouse_head(ears=60, r=82, cy=198, lashes=True, bow=ribbon_bow(256, 100, 0.84, "#FF5A98", "#C63A74"))
    return svg(d)


def minnie_classic():
    d = ""
    d += _mouse_body(shorts="#F03A3A", shorts_l="#FF8E8E", dots=True, waist=430)
    d += _shoe(150, 464, 1.0, -1)
    d += _shoe(364, 464, 1.0, 1)
    d += _gloves(112, 398, 0.96, -1)
    d += _gloves(400, 398, 0.96, 1)
    d += _mouse_head(ears=54, r=86, cy=194, lashes=True,
                     bow=ribbon_bow(302, 112, 0.9, "#FF5A98", "#C63A74"))
    d += path("M 234 292 Q 256 306 278 292", "none", "#FFD93B", 6)
    d += circ(256, 302, 7, "#FF5A98", INK, 3)
    return svg(d)


def minnie_princess():
    defs = rg("minGlow", [(0, "#FFE9F4", 0.9), (0.55, "#FF7BAC", 0.3), (1, "#FF7BAC", 0)])
    d = ""
    d += circ(256, 260, 250, "url(#minGlow)")
    d += glow_burst(256, 260, 132, 246, "#FFD9EA", 16, 8, 0.3)
    d += path("M 256 300 C 190 300 158 366 150 478 L 362 478 C 354 366 322 300 256 300 Z", "#FFC2D9", INK, 11)
    d += path("M 256 316 C 208 316 180 372 172 470 L 202 470 C 208 384 224 332 256 322 Z", "#FFFFFF", None, 0.85)
    d += path("M 150 478 Q 256 500 362 478 L 364 490 Q 256 512 148 490 Z", "#FF5A98", INK, 8)
    d += _shoe(150, 474, 0.98, -1)
    d += _shoe(362, 474, 0.98, 1)
    d += path("M 176 342 Q 134 358 128 398", "none", INK, 30)
    d += path("M 176 342 Q 134 358 128 398", "none", "#FFC2D9", 22)
    d += path("M 336 342 Q 378 358 384 398", "none", INK, 30)
    d += path("M 336 342 Q 378 358 384 398", "none", "#FFC2D9", 22)
    d += _gloves(126, 410, 0.86, -1)
    d += _mouse_head(ears=54, r=84, cy=196, lashes=True,
                     bow=ribbon_bow(304, 116, 0.8, "#FF5A98", "#C63A74"))
    d += path("M 208 116 L 222 82 L 240 112 L 256 74 L 272 112 L 290 82 L 304 116 Q 256 132 208 116 Z",
              GOLD, INK, 8)
    d += jewel(256, 112, 12, "#FF2E63")
    d += star_wand(372, 424, 436, 304, 24)
    d += sparkle(452, 288, 14)
    d += sparkle(88, 320, 16)
    return svg(d, defs)


def _duck_head(bill="#FFA21F", hat="sailor", lashes=False, bow=None, r=86, cy=200, angry=False):
    o = ""
    o += circ(256, cy, r, DUCK, INK, 12)
    o += path(f"M 256 {cy - r * 0.92} C 222 {cy - r * 0.92} 200 {cy - r * 0.5} 198 {cy - r * 0.1} "
             f"C 214 {cy - r * 0.45} 234 {cy - r * 0.7} 256 {cy - r * 0.7} "
             f"C 278 {cy - r * 0.7} 298 {cy - r * 0.45} 314 {cy - r * 0.1} "
             f"C 312 {cy - r * 0.5} 290 {cy - r * 0.92} 256 {cy - r * 0.92} Z", "#FFFFFF", None, 0.55)
    o += ell(256 - 44, cy - 8, 20, 29, "#100E2C", INK, 5)
    o += ell(256 + 44, cy - 8, 20, 29, "#100E2C", INK, 5)
    o += ell(256 - 50, cy - 18, 7, 9, "#FFFFFF", None, 0)
    o += ell(256 + 38, cy - 18, 7, 9, "#FFFFFF", None, 0)
    if lashes:
        for s2 in (-1, 1):
            x = 256 + s2 * 44
            o += path(f"M {x - s2 * 16} {cy - 32} L {x - s2 * 32} {cy - 42}", "none", INK, 5)
            o += path(f"M {x - s2 * 4} {cy - 36} L {x - s2 * 18} {cy - 52}", "none", INK, 5)
    # 부리 (넓고 납작)
    o += path(f"M 256 {cy + 16} C 208 {cy + 12} 186 {cy + 40} 196 {cy + 62} "
             f"C 208 {cy + 86} 240 {cy + 92} 256 {cy + 92} C 272 {cy + 92} 304 {cy + 86} 316 {cy + 62} "
             f"C 326 {cy + 40} 304 {cy + 12} 256 {cy + 16} Z", bill, INK, 9)
    o += path(f"M 200 {cy + 46} Q 256 {cy + 60} 312 {cy + 46}", "none", "#C4630A", 7)
    o += ell(232, cy + 28, 13, 6, "#FFD08A", None, 0.75)
    if angry:
        o += path(f"M {256 - 70} {cy - 40} L {256 - 24} {cy - 28} L {256 - 26} {cy - 12} L {256 - 72} {cy - 24} Z",
                  "#100E2C", INK, 4)
        o += path(f"M {256 + 70} {cy - 40} L {256 + 24} {cy - 28} L {256 + 26} {cy - 12} L {256 + 72} {cy - 24} Z",
                  "#100E2C", INK, 4)
    if hat == "sailor":
        o += path(f"M 256 {cy - r - 46} C 206 {cy - r - 46} 186 {cy - r - 6} 186 {cy - r + 16} "
                 f"L 326 {cy - r + 16} C 326 {cy - r - 6} 306 {cy - r - 46} 256 {cy - r - 46} Z",
                 "#FFFDF6", INK, 9)
        o += path(f"M 186 {cy - r + 12} Q 256 {cy - r + 36} 326 {cy - r + 12} "
                 f"Q 306 {cy - r + 46} 256 {cy - r + 46} Q 206 {cy - r + 46} 186 {cy - r + 12} Z",
                 "#2A2E3A", INK, 7)
        o += path(f"M 256 {cy - r - 34} L 256 {cy - r - 8}", "none", NAVY, 7)
        o += path(f"M 238 {cy - r - 30} Q 256 {cy - r - 22} 274 {cy - r - 30}", "none", NAVY, 6)
        o += circ(256, cy - r - 12, 8, NAVY, INK, 3)
    if bow:
        o += bow
    return o


def donald_baby():
    d = ""
    d += _duck_body(shirt=NAVY, feet="#FFA21F")
    d += _duck_head(r=82, cy=206)
    return svg(d)


def donald_classic():
    d = ""
    d += _duck_body(shirt=NAVY, shirt_l="#3A5C96", belt=rect(190, 418, 132, 20, 7, "#2A2E3A", INK, 6),
                    bow=path("M 226 336 L 256 356 L 286 336 L 280 360 L 256 372 L 232 360 Z", "#F03A3A", INK, 6))
    d += _duck_head(r=86, cy=198, angry=True)
    return svg(d)


def donald_captain():
    defs = rg("donGlow", [(0, "#DCE9FF", 0.9), (0.55, "#2F6BD8", 0.3), (1, "#2F6BD8", 0)])
    d = ""
    d += circ(256, 260, 250, "url(#donGlow)")
    d += glow_burst(256, 260, 132, 246, "#BFD8FF", 16, 8, 0.28)
    d += path("M 200 300 C 150 350 128 430 136 500 C 176 474 208 444 228 402 Z", "#F03A3A", INK, 11)
    d += path("M 312 300 C 362 350 384 430 376 500 C 336 474 304 444 284 402 Z", "#F03A3A", INK, 11)
    d += path("M 256 302 C 196 302 172 358 168 470 L 344 470 C 340 358 316 302 256 302 Z", NAVY, INK, 11)
    d += path("M 256 302 L 256 470", "none", GOLD, 10)
    d += path("M 200 326 L 176 470", "none", GOLD, 8)
    d += path("M 312 326 L 336 470", "none", GOLD, 8)
    d += path("M 186 402 Q 256 428 326 402", "none", GOLD_D, 10)
    d += rect(186, 424, 140, 26, 8, "#2A2E3A", INK, 7)
    d += rect(238, 418, 36, 38, 9, GOLD, INK, 6)
    d += path("M 256 418 L 256 386", "none", GOLD, 8)
    for s2 in (-1, 1):
        d += ell(256 + s2 * 98, 366, 26, 42, NAVY, INK, 9, rot=s2 * 16)
    d += _duck_head(r=86, cy=198, angry=True)
    # 캡틴 모자
    d += ell(256, 132, 104, 26, "#FFFDF6", INK, 9)
    d += path("M 176 128 Q 180 46 256 40 Q 332 46 336 128 Z", "#FFFDF6", INK, 10)
    d += path("M 176 132 Q 256 152 336 132 Q 316 166 256 168 Q 196 166 176 132 Z", "#2A2E3A", INK, 7)
    d += path("M 176 128 Q 256 110 336 128 Q 256 146 176 128 Z", GOLD, INK, 6)
    d += circ(256, 96, 13, GOLD, INK, 5)
    d += path("M 246 96 L 266 96", "none", NAVY, 5)
    # 닻 방패
    d += path("M 372 316 C 406 308 434 316 448 334 C 450 374 430 406 404 424 C 378 406 362 374 366 334 Z",
              NAVY, INK, 10)
    d += path("M 380 324 C 408 318 430 324 440 338 C 442 370 426 396 404 412 C 382 396 370 370 374 340 Z",
              "#3A5C96", None, 0)
    d += path("M 404 344 L 404 388", "none", GOLD, 8)
    d += path("M 386 356 L 422 356", "none", GOLD, 7)
    d += path("M 386 376 Q 404 396 422 376", "none", GOLD, 6)
    return svg(d, defs)


def daisy_baby():
    d = ""
    d += _duck_body(shirt="#C9A7FF", shirt_l="#E6D4FF", feet="#B061F5")
    d += _duck_head(r=82, cy=206, hat=None, lashes=True,
                    bow=ribbon_bow(256, 116, 0.78, "#B061F5", "#7C3AD4"))
    return svg(d)


def daisy_classic():
    d = ""
    d += _duck_body(shirt="#B061F5", shirt_l="#E6D4FF", feet="#B061F5",
                    bow=path("M 226 336 L 256 356 L 286 336 L 280 360 L 256 372 L 232 360 Z", "#FFFFFF", INK, 6))
    d += circ(140, 396, 9, "#FFD93B", INK, 3)
    d += circ(372, 396, 9, "#FFD93B", INK, 3)
    d += _duck_head(r=86, cy=198, hat=None, lashes=True,
                    bow=ribbon_bow(296, 112, 0.86, "#B061F5", "#7C3AD4"))
    return svg(d)


def daisy_star():
    defs = rg("daisyGlow", [(0, "#F3E9FF", 0.9), (0.55, "#9B5CFF", 0.3), (1, "#9B5CFF", 0)])
    d = ""
    d += circ(256, 260, 250, "url(#daisyGlow)")
    d += glow_burst(256, 260, 132, 248, "#E6D4FF", 18, 8, 0.3)
    d += path("M 120 0 L 200 300 L 90 300 Z", "#E6D4FF", None, 0.26)
    d += path("M 392 0 L 312 300 L 422 300 Z", "#E6D4FF", None, 0.26)
    d += path("M 256 300 C 190 300 160 366 152 476 L 360 476 C 352 366 322 300 256 300 Z", "#7C3AD4", INK, 11)
    d += path("M 256 316 C 208 316 182 372 174 466 L 204 466 C 210 384 226 332 256 322 Z", "#B061F5", None, 0)
    d += path("M 152 476 Q 256 498 360 476 L 362 488 Q 256 510 150 488 Z", "#FFD93B", INK, 8)
    for x, y, r in ((206, 380, 12), (300, 390, 12), (230, 440, 9), (286, 448, 9)):
        d += star(x, y, r, "#FFD93B", INK, 4)
    for s2 in (-1, 1):
        d += ell(256 + s2 * 100, 366, 26, 42, "#7C3AD4", INK, 9, rot=s2 * 16)
        d += circ(256 + s2 * 116, 400, 9, "#FFD93B", INK, 3)
    d += _duck_head(r=86, cy=198, hat=None, lashes=True,
                    bow=ribbon_bow(298, 114, 0.84, "#FF5A98", "#C63A74"))
    d += path("M 206 116 L 222 80 L 240 112 L 256 74 L 272 112 L 290 80 L 306 116 Q 256 132 206 116 Z",
              GOLD, INK, 8)
    d += jewel(256, 112, 12, "#FF2E63")
    d += star_wand(384, 424, 448, 310, 24)
    d += sparkle(464, 292, 14)
    d += sparkle(84, 320, 16)
    return svg(d, defs)


def _goofy_head(r=88, cy=200, hat="tall", teeth=True, mask=False):
    o = ""
    for s2 in (-1, 1):
        o += ell(256 + s2 * 94, cy + 44, 30, 56, "#8C6239", INK, 9, rot=s2 * 18)
        o += ell(256 + s2 * 98, cy + 48, 16, 34, "#C79A6B", None, 0)
    o += circ(256, cy, r, "#B07B47", INK, 12)
    o += ell(256, cy + 32, 64, 46, "#E8C79B", INK, 8)
    o += ell(256, cy + 12, 46, 24, "#E8C79B", None, 0)
    o += ell(256 - 40, cy - 16, 18, 25, "#100E2C", INK, 5)
    o += ell(256 + 40, cy - 16, 18, 25, "#100E2C", INK, 5)
    o += ell(256 - 46, cy - 24, 6, 8, "#FFFFFF", None, 0)
    o += ell(256 + 34, cy - 24, 6, 8, "#FFFFFF", None, 0)
    if mask:
        o += path(f"M {256 - 88} {cy - 28} Q 256 {cy - 62} {256 + 88} {cy - 28} "
                 f"Q 256 {cy - 2} {256 - 88} {cy - 28} Z", "#5B2CC4", INK, 7)
        o += ell(256 - 40, cy - 16, 18, 25, "#100E2C", INK, 5)
        o += ell(256 + 40, cy - 16, 18, 25, "#100E2C", INK, 5)
    o += ell(256, cy + 6, 27, 19, "#100E2C", INK, 4)
    o += ell(248, cy, 7, 5, "#FFFFFF", None, 0.75)
    o += path(f"M 256 {cy + 24} Q 256 {cy + 44} 226 {cy + 48} Q 240 {cy + 60} 256 {cy + 48} "
             f"Q 272 {cy + 60} 286 {cy + 48} Q 256 {cy + 44} 256 {cy + 24} Z", "#6C1030", INK, 6)
    if teeth:
        o += rect(244, cy + 48, 24, 20, 4, "#FFFFFF", INK, 4)
        o += path(f"M 256 {cy + 49} L 256 {cy + 66}", "none", INK, 3)
    if hat == "tall":
        o += ell(256, cy - 72, 76, 18, "#2E3B2E", INK, 7)
        o += path(f"M 198 {cy - 76} Q 202 {cy - 182} 256 {cy - 186} Q 310 {cy - 182} 314 {cy - 76} Z",
                  "#3E5C3E", INK, 9)
        o += path(f"M 202 {cy - 94} Q 256 {cy - 82} 310 {cy - 94} L 310 {cy - 76} "
                  f"Q 256 {cy - 64} 202 {cy - 76} Z", "#FFB01F", INK, 5)
    return o


def goofy_baby():
    d = ""
    d += chibi_body(256, 388, 150, 138, "#B07B47", "#8C6239", belly="#E8C79B")
    d += ell(158, 464, 36, 21, "#2A2E3A", INK, 8)
    d += ell(354, 464, 36, 21, "#2A2E3A", INK, 8)
    d += _goofy_head(r=80, cy=206, hat=None)
    d += ell(256, 134, 64, 14, "#2E3B2E", INK, 6)
    d += path("M 208 136 Q 212 58 256 54 Q 300 58 304 136 Z", "#3E5C3E", INK, 8)
    d += path("M 212 116 Q 256 104 300 116 L 300 132 Q 256 120 212 132 Z", "#FFB01F", INK, 5)
    return svg(d)


def goofy_classic():
    d = ""
    d += chibi_body(256, 378, 160, 154, "#B07B47", "#8C6239", belly=None)
    d += path("M 196 334 Q 256 358 316 334 L 322 424 Q 256 446 192 424 Z", "#FF9A2E", INK, 9)
    d += path("M 204 344 L 204 418 L 230 422 L 230 350 Z", "#2A2E3A", INK, 7)
    d += path("M 308 344 L 308 418 L 282 422 L 282 350 Z", "#2A2E3A", INK, 7)
    d += ell(126, 356, 24, 34, "#B07B47", INK, 9, rot=-18)
    d += _gloves(110, 394, 0.9, -1)
    d += ell(152, 462, 42, 23, "#2A2E3A", INK, 8)
    d += ell(360, 462, 42, 23, "#2A2E3A", INK, 8)
    d += _goofy_head(r=86, cy=196, hat="tall")
    return svg(d)


def goofy_super():
    defs = rg("goofGlow", [(0, "#FFF3B8", 0.9), (0.55, "#FF6B00", 0.3), (1, "#FF6B00", 0)])
    d = ""
    d += circ(256, 260, 250, "url(#goofGlow)")
    d += glow_burst(256, 260, 132, 246, "#FFD9A8", 16, 8, 0.3)
    d += path("M 200 320 C 146 364 120 440 128 502 C 168 478 200 448 220 406 Z", "#F03A3A", INK, 11)
    d += path("M 312 320 C 366 364 392 440 384 502 C 344 478 312 448 292 406 Z", "#F03A3A", INK, 11)
    d += chibi_body(256, 378, 172, 160, "#2F6BD8", "#1B49A0", belly=None)
    d += path("M 256 336 L 288 380 L 256 424 L 224 380 Z", "#FFD93B", INK, 7)
    d += path("M 256 350 L 272 380 L 256 408 L 240 380 Z", "#FFF0A8", None, 0)
    d += rect(220, 404, 72, 20, 8, "#FFD93B", INK, 6)
    d += ell(120, 352, 24, 34, "#2F6BD8", INK, 9, rot=-18)
    d += ell(392, 352, 24, 34, "#2F6BD8", INK, 9, rot=18)
    d += _gloves(106, 390, 0.94, -1)
    d += _gloves(406, 390, 0.94, 1)
    d += ell(154, 462, 42, 23, "#F03A3A", INK, 8)
    d += ell(358, 462, 42, 23, "#F03A3A", INK, 8)
    d += _goofy_head(r=86, cy=196, hat=None, mask=True)
    for s2 in (-1, 1):
        d += path(f"M {256 + s2 * 96} 138 L {256 + s2 * 152} 110 L {256 + s2 * 136} 162 Z",
                  "#FFD93B", INK, 7)
    d += star(256, 96, 22, "#FFD93B", INK, 6)
    d += sparkle(118, 232, 18)
    d += sparkle(402, 240, 14)
    return svg(d, defs)


def _pluto_head(r=88, cy=200, col="#F2A93B", col_d="#C4801E", collar=True, tongue=True, crown_on=False):
    o = ""
    for s2 in (-1, 1):
        o += ell(256 + s2 * 92, cy + 22, 34, 62, col_d, INK, 9, rot=s2 * 14)
    o += circ(256, cy, r, col, INK, 12)
    o += ell(256, cy + 38, 68, 44, "#FBE0B4", INK, 8)
    o += ell(256, cy + 14, 48, 24, "#FBE0B4", None, 0)
    o += ell(256 - 40, cy - 12, 18, 24, "#100E2C", INK, 5)
    o += ell(256 + 40, cy - 12, 18, 24, "#100E2C", INK, 5)
    o += ell(256 - 46, cy - 20, 6, 8, "#FFFFFF", None, 0)
    o += ell(256 + 34, cy - 20, 6, 8, "#FFFFFF", None, 0)
    o += ell(256, cy + 10, 28, 20, "#100E2C", INK, 4)
    o += ell(247, cy + 3, 8, 5, "#FFFFFF", None, 0.75)
    o += path(f"M 256 {cy + 30} Q 256 {cy + 46} 232 {cy + 50} Q 244 {cy + 62} 256 {cy + 50} "
             f"Q 268 {cy + 62} 280 {cy + 50} Q 256 {cy + 46} 256 {cy + 30} Z", "#6C1030", INK, 6)
    if tongue:
        o += path(f"M 236 {cy + 60} Q 256 {cy + 58} 276 {cy + 60} Q 268 {cy + 90} 256 {cy + 94} "
                 f"Q 244 {cy + 90} 236 {cy + 60} Z", "#FF6F8E", INK, 6)
    if collar:
        o += path(f"M 190 {cy + r * 0.92} Q 256 {cy + r * 1.16} 322 {cy + r * 0.92} L 320 {cy + r * 1.02} "
                 f"Q 256 {cy + r * 1.26} 192 {cy + r * 1.02} Z", "#F03A3A", INK, 7)
        o += circ(256, cy + r * 1.12, 11, GOLD, INK, 4)
    if crown_on:
        o += crown(256, cy - r - 4, 108, 70)
    return o


def pluto_baby():
    d = ""
    d += chibi_body(256, 392, 150, 136, "#F2A93B", "#C4801E", belly="#FBE0B4")
    d += _pluto_head(r=80, cy=206)
    return svg(d)


def pluto_classic():
    d = ""
    d += chibi_body(256, 378, 168, 158, "#F2A93B", "#C4801E", belly="#FBE0B4")
    d += _pluto_head(r=86, cy=198)
    return svg(d)


def pluto_golden():
    defs = rg("plutoGlow", [(0, "#FFF6C8", 0.95), (0.55, "#FFC93C", 0.34), (1, "#FFC93C", 0)])
    d = ""
    d += circ(256, 260, 250, "url(#plutoGlow)")
    d += glow_burst(256, 260, 134, 248, "#FFD75E", 18, 9, 0.32)
    d += chibi_body(256, 378, 172, 160, "#FFC93C", "#C48100", belly="#FFF0A8")
    d += _pluto_head(r=86, cy=198, col="#FFC93C", col_d="#C48100", crown_on=True)
    d += sparkle(92, 226, 20)
    d += sparkle(420, 244, 16)
    d += sparkle(118, 420, 13)
    d += sparkle(398, 430, 12)
    return svg(d, defs)


CHARACTERS = {
    "mickey": [mickey_baby, mickey_classic, mickey_king],
    "minnie": [minnie_baby, minnie_classic, minnie_princess],
    "donald": [donald_baby, donald_classic, donald_captain],
    "daisy": [daisy_baby, daisy_classic, daisy_star],
    "goofy": [goofy_baby, goofy_classic, goofy_super],
    "pluto": [pluto_baby, pluto_classic, pluto_golden],
}


ANIMALS = {
    "lion": [lion_baby, lion_mid, lion_king],
    "cat_fairy": [cat_baby, cat_mid, cat_fairy_stage],
    "bunny_angel": [bunny_baby, bunny_mid, bunny_angel_stage],
}



if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    files = {}
    for fam, fns in {**HEAVY, **ANIMALS, **CHARACTERS}.items():
        for i, fn in enumerate(fns, start=1):
            files[f"{fam}_{i}"] = fn()
    for k, v in files.items():
        with open(os.path.join(OUT, k + ".svg"), "w", encoding="utf-8") as f:
            f.write(v)
    print("wrote", len(files))
