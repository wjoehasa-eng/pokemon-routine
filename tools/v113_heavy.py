#!/usr/bin/env python3
"""
v11.3 파트너 일러스트 생성기 — 중장비 8종 파트 + 공용 프리미티브
v111_art.py의 primitives/파츠를 그대로 재사용해 화풍을 100% 통일한다.
  굵은 진한 외곽선(#1e1b4b) + 고채도 원색 + 셀 셰이딩 하이라이트
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v111_art import (  # noqa: E402
    INK, OUT, svg, lg, rg, path, circ, ell, rect, g, lin,
    eye, fang, star, jewel, crown, wing_fan, flame_wing, flame_blade,
    wheel, face_window, lightbar, hazard, track_assembly,
    mecha_shell, mecha_head,
    em_drill, em_crystal, em_flame, em_star,
    GOLD, GOLD_D, STEEL, STEEL_D, STEEL_L, CREAM,
)

# ---------------------------------------------------------------- 팔레트
TEAL, TEAL_D, TEAL_L = "#22BFB0", "#0E8B80", "#8FF3E6"
YEL, YEL_D, YEL_L = "#FFD23F", "#C08A00", "#FFE89A"
BDOZ, BDOZ_D, BDOZ_L = "#FFC300", "#B88600", "#FFE27A"
GRN, GRN_D, GRN_L = "#4FB322", "#2C7309", "#A2EA6E"
RLO, RLO_D, RLO_L = "#5A7499", "#33496B", "#A9C1DD"
FORK, FORK_D, FORK_L = "#FF8A1E", "#BF4C05", "#FFC08A"
LOAD, LOAD_D, LOAD_L = "#F26522", "#A93A05", "#FFA57A"
RED, RED_D, RED_L = "#F03A3A", "#A31212", "#FF8E8E"
WHITE, WHITE_D = "#FBFDFF", "#C9D6E8"


# ---------------------------------------------------------------- helpers
def scallop(cx, cy, r, bumps=12, bump=1.30, phase=-90):
    pts = []
    for i in range(bumps + 1):
        a = math.radians(phase + i * 360.0 / bumps)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f} "
    for i in range(bumps):
        a = math.radians(phase + (i + 0.5) * 360.0 / bumps)
        cxx = cx + r * bump * math.cos(a)
        cyy = cy + r * bump * math.sin(a)
        d += f"Q {cxx:.1f} {cyy:.1f} {pts[i + 1][0]:.1f} {pts[i + 1][1]:.1f} "
    return d + "Z"


def glow_burst(cx, cy, r_in=140, r_out=252, color="#FFD75E", n=16, w=9, op=0.28):
    o = ""
    for i in range(n):
        a = math.radians(i * (360.0 / n) + 8)
        o += lin(round(cx + r_in * math.cos(a), 1), round(cy + r_in * math.sin(a), 1),
                 round(cx + r_out * math.cos(a), 1), round(cy + r_out * math.sin(a), 1),
                 color, w, op)
    return o


def sparkle(x, y, r, color="#FFF6C8", stroke=None):
    return path(f"M {x} {y - r} L {x + r * 0.26} {y - r * 0.26} L {x + r} {y} "
                f"L {x + r * 0.26} {y + r * 0.26} L {x} {y + r} "
                f"L {x - r * 0.26} {y + r * 0.26} L {x - r} {y} "
                f"L {x - r * 0.26} {y - r * 0.26} Z", color, stroke, 3 if stroke else 0)


def beacon(x, y, s=1.0, color="#FF3B4E"):
    o = rect(x - 20 * s, y + 8 * s, 40 * s, 13 * s, 5, "#3A4457", INK, 5)
    o += path(f"M {x - 13 * s} {y + 10 * s} Q {x} {y - 24 * s} {x + 13 * s} {y + 10 * s} Z", color, INK, 6)
    o += path(f"M {x - 5 * s} {y + 4 * s} Q {x - 3 * s} {y - 12 * s} {x + 1 * s} {y - 8 * s}", "none", "#FFFFFF", 4 * s, 0.8)
    return o


def bolt(cx, cy, s=1.0, fill="#FFD93B"):
    d = (f"M {cx + 6 * s} {cy - 34 * s} L {cx - 22 * s} {cy + 4 * s} L {cx - 2 * s} {cy + 4 * s} "
         f"L {cx - 10 * s} {cy + 34 * s} L {cx + 24 * s} {cy - 8 * s} L {cx + 2 * s} {cy - 8 * s} Z")
    return path(d, fill, INK, 5)


def em_swirl(cx=256, cy=290, s=1.0):
    o = path(f"M {cx} {cy - 30 * s} A {28 * s} {28 * s} 0 1 1 {cx - 6 * s} {cy + 26 * s} "
             f"A {16 * s} {16 * s} 0 1 0 {cx + 4 * s} {cy - 12 * s}", "none", "#FFFFFF", 9 * s)
    o += circ(cx, cy - 2 * s, 6 * s, "#FFFFFF")
    return o


def em_bolt(cx=256, cy=290, s=1.0):
    return bolt(cx, cy, s * 0.9)


def em_leaf(cx=256, cy=290, s=1.0):
    o = path(f"M {cx} {cy + 26 * s} C {cx - 30 * s} {cy + 2 * s} {cx - 22 * s} {cy - 30 * s} {cx + 4 * s} {cy - 30 * s} "
             f"C {cx + 30 * s} {cy - 30 * s} {cx + 30 * s} {cy + 6 * s} {cx} {cy + 26 * s} Z", "#EAFBD8", INK, 5)
    o += path(f"M {cx} {cy + 20 * s} L {cx + 4 * s} {cy - 22 * s}", "none", GRN_D, 5)
    o += path(f"M {cx + 2 * s} {cy - 4 * s} L {cx + 18 * s} {cy - 12 * s}", "none", GRN_D, 4)
    return o


def em_cross(cx=256, cy=290, s=1.0):
    o = rect(cx - 10 * s, cy - 30 * s, 20 * s, 60 * s, 5, "#FFFFFF")
    o += rect(cx - 30 * s, cy - 10 * s, 60 * s, 20 * s, 5, "#FFFFFF")
    return o


def haz_small(x, y, w):
    o = rect(x, y, w, 14, 4, "#FFC93C", INK, 4)
    step = w / 5.0
    for i in range(5):
        if i % 2 == 0:
            o += path(f"M {x + i * step + 3} {y + 11} L {x + i * step + step * 0.75} {y + 3} "
                      f"L {x + (i + 1) * step - 1} {y + 3} L {x + i * step + step * 0.42} {y + 11} Z", "#2A2E3A", None, 0)
    return o


# =========================================================================
# 1. 레미콘 (mixer)
# =========================================================================
def _drum(cx, cy, rx, ry, rot, cream="#FFF6E0", stripe="#FF6B4A", band="#C9D6E8", sw=11):
    o = f'<g transform="translate({cx} {cy}) rotate({rot})">\n'
    o += ell(0, 0, rx, ry, cream, INK, sw)
    o += path(f"M {-rx * 0.92:.1f} 0 Q {-rx * 0.3:.1f} {-ry * 0.95:.1f} {rx * 0.35:.1f} {-ry * 0.55:.1f} "
             f"Q {rx * 0.8:.1f} {-ry * 0.2:.1f} {rx * 0.92:.1f} 0", "none", stripe, ry * 0.26)
    o += path(f"M {-rx * 0.92:.1f} {ry * 0.18:.1f} Q {-rx * 0.2:.1f} {-ry * 0.3:.1f} {rx * 0.55:.1f} {ry * 0.05:.1f} "
             f"Q {rx * 0.85:.1f} {ry * 0.2:.1f} {rx * 0.92:.1f} {ry * 0.3:.1f}", "none", stripe, ry * 0.26)
    o += ell(-rx * 0.55, -ry * 0.42, rx * 0.26, ry * 0.22, "#FFFFFF", None, 0, 0, 0.55)
    o += ell(rx * 0.72, 0, rx * 0.20, ry * 0.86, band, INK, 8)
    o += ell(-rx * 0.92, 0, rx * 0.14, ry * 0.30, band, INK, 7)
    o += "</g>\n"
    return o


def mixer_baby():
    d = ""
    d += wheel(158, 442, 46)
    d += wheel(356, 442, 46)
    d += rect(98, 390, 352, 44, 14, "#3A4457", INK, 10)
    d += _drum(346, 282, 106, 80, -12)
    d += ell(438, 300, 20, 40, TEAL_D, INK, 8, rot=-12)
    d += ell(438, 300, 10, 26, "#0A5F58", INK, 5, rot=-12)
    d += path("M 246 356 L 292 396 L 316 376 L 262 336 Z", STEEL_D, INK, 8)
    d += path("M 420 336 L 480 352 L 474 378 L 414 360 Z", STEEL, INK, 8)
    d += path("M 428 344 L 472 356", "none", STEEL_D, 5)
    d += path("M 268 214 L 344 200 L 330 236 L 288 244 Z", STEEL, INK, 9)
    d += path("M 280 220 L 332 210 L 326 228 L 292 234 Z", "#4A5062", None, 0)
    d += path("M 100 388 L 100 262 Q 100 242 120 242 L 240 242 L 240 388 Z", TEAL, INK, 11)
    d += path("M 100 262 Q 100 242 120 242 L 240 242 L 240 270 L 100 270 Z", TEAL_L, INK, 6)
    d += face_window(112, 274, 116, 88)
    d += rect(106, 374, 108, 16, 6, "#C9D6E8", INK, 5)
    d += haz_small(112, 354, 96)
    d += rect(88, 330, 16, 40, 6, "#C9D6E8", INK, 5)
    d += beacon(206, 224, 0.8)
    return svg(d)


def mixer_mid():
    d = ""
    d += wheel(140, 444, 46)
    d += wheel(238, 444, 42)
    d += wheel(374, 444, 46)
    d += rect(92, 392, 356, 46, 14, "#3A4457", INK, 10)
    d += path("M 250 250 Q 250 218 292 214 L 400 214 Q 440 216 448 250 L 448 350 Q 440 384 400 386 "
              "L 292 386 Q 250 382 250 350 Z", "#EFEFEF", INK, 11)
    d += path("M 262 240 Q 268 226 300 224 L 392 224 Q 424 228 430 248 L 430 276 Q 396 258 356 258 "
              "Q 300 258 262 278 Z", "#FFFFFF", None, 0, 0.8)
    for yy in (268, 316, 364):
        d += path(f"M 256 {yy} Q 330 {yy - 34} 404 {yy} Q 424 {yy + 6} 432 {yy + 18}", "none", "#FF6B4A", 17)
    for xx in (300, 372):
        d += path(f"M {xx} 216 L {xx - 8} 384", "none", STEEL_D, 10)
        d += path(f"M {xx} 216 L {xx - 8} 384", "none", STEEL, 5)
    d += path("M 466 250 A 66 66 0 0 1 452 344", "none", INK, 10)
    d += path("M 466 250 A 66 66 0 0 1 452 344", "none", "#FFD84A", 5)
    d += path("M 462 340 L 468 356 L 448 352 Z", "#FFD84A", INK, 5)
    d += sparkle(478, 232, 16)
    d += sparkle(492, 300, 11)
    d += path("M 250 372 L 210 400 L 190 380 L 240 350 Z", STEEL_D, INK, 8)
    d += path("M 360 386 L 392 414 L 414 396 L 380 368 Z", STEEL, INK, 8)
    d += path("M 92 390 L 92 254 Q 92 234 112 234 L 232 234 L 232 390 Z", TEAL, INK, 11)
    d += face_window(102, 250, 116, 100, mood="fierce")
    d += rect(100, 362, 104, 20, 6, "#C9D6E8", INK, 6)
    d += rect(80, 292, 16, 44, 6, "#C9D6E8", INK, 5)
    d += haz_small(104, 338, 92)
    d += rect(236, 196, 18, 44, 6, "#8C9BB0", INK, 5)
    d += rect(228, 186, 34, 14, 5, TEAL_D, INK, 4)
    d += beacon(150, 214, 0.95)
    return svg(d)


def mixer_king():
    d = mecha_shell(TEAL, TEAL_D, TEAL_L, GOLD, em_swirl(), wing_hue="ice", cape="#0E8B80")
    d += mecha_head(TEAL, TEAL_L, GOLD)
    d += _drum(398, 352, 62, 46, -16, band=GOLD, sw=9)
    d += path("M 360 330 L 330 314 L 322 340 L 356 358 Z", STEEL_D, INK, 8)
    d += path("M 56 316 C 100 302 142 306 172 326 C 176 390 152 442 114 470 C 76 442 50 390 56 326 Z", TEAL, INK, 12)
    d += path("M 72 326 C 104 314 134 316 154 330 C 156 382 138 426 114 450 C 88 426 64 382 72 330 Z", "#CFF9F4", INK, 7)
    d += hazard(78, 360, 74, 34, stripes=4)
    d += jewel(114, 342, 16, "#FF3D6E")
    return svg(d)


# =========================================================================
# 2. 크레인 (crane)
# =========================================================================
def _hook(x, y, s=1.0):
    o = rect(x - 5 * s, y - 46 * s, 10 * s, 46 * s, 4, "#8C9BB0", INK, 5)
    d = (f"M {x - 20 * s} {y} Q {x - 20 * s} {y + 34 * s} {x} {y + 34 * s} "
         f"Q {x + 20 * s} {y + 34 * s} {x + 18 * s} {y + 12 * s}")
    o += path(d, "none", INK, 20 * s)
    o += path(d, "none", STEEL, 12 * s)
    o += path(f"M {x - 12 * s} {y + 1 * s} Q {x - 10 * s} {y + 20 * s} {x + 2 * s} {y + 22 * s}", "none", "#FFFFFF", 4 * s, 0.8)
    return o


def crane_baby():
    d = ""
    d += wheel(168, 438, 48)
    d += wheel(352, 438, 48)
    d += rect(118, 386, 336, 36, 12, "#3A4457", INK, 10)
    d += path("M 292 330 L 330 322 L 470 152 L 444 140 Z", YEL, INK, 10)
    d += path("M 320 322 L 452 156", "none", YEL_D, 6, 0.4)
    d += rect(454, 128, 30, 22, 6, STEEL_D, INK, 6)
    d += _hook(462, 196, 0.86)
    d += path("M 470 148 L 462 152", "none", "#3A4457", 5)
    d += path("M 116 386 L 116 300 Q 116 280 138 280 L 300 280 Q 322 280 322 302 L 322 386 Z", YEL, INK, 11)
    d += path("M 116 300 Q 116 280 138 280 L 300 280 Q 322 280 322 302 L 322 312 L 116 312 Z", YEL_L, INK, 6)
    d += face_window(130, 302, 126, 74)
    d += haz_small(134, 358, 120)
    d += rect(298, 292, 20, 30, 5, "#4A5062", INK, 5)
    d += rect(106, 340, 14, 44, 6, STEEL_D, INK, 5)
    d += beacon(146, 262, 0.8)
    return svg(d)


def crane_mid():
    d = ""
    d += wheel(124, 448, 44)
    d += wheel(210, 448, 40)
    d += wheel(352, 448, 44)
    d += rect(84, 396, 360, 46, 14, "#3A4457", INK, 10)
    d += path("M 120 400 L 70 430 L 84 452 L 136 420 Z", STEEL_D, INK, 8)
    d += rect(58, 440, 40, 16, 6, "#3A4457", INK, 6)
    d += path("M 412 400 L 458 430 L 446 452 L 396 420 Z", STEEL_D, INK, 8)
    d += rect(436, 440, 40, 16, 6, "#3A4457", INK, 6)
    d += path("M 236 336 L 288 330 L 420 132 L 386 120 Z", YEL_D, INK, 10)
    d += path("M 300 320 L 400 172 L 428 186 L 330 328 Z", YEL, INK, 8)
    d += path("M 360 250 L 436 148 L 458 158 L 384 262 Z", YEL_L, INK, 7)
    d += path("M 330 322 L 452 168", "none", "#FFFFFF", 5, 0.5)
    d += rect(452, 132, 34, 26, 6, STEEL_D, INK, 6)
    d += circ(470, 145, 9, STEEL, INK, 4)
    d += path("M 470 156 L 470 250", "none", "#3A4457", 6)
    d += _hook(470, 300, 1.0)
    d += rect(432, 336, 78, 30, 8, STEEL, INK, 7)
    d += hazard(436, 344, 70, 14, stripes=5)
    d += path("M 84 394 L 84 292 Q 84 270 108 270 L 306 270 Q 330 270 330 296 L 330 394 Z", YEL, INK, 11)
    d += face_window(98, 288, 132, 88, mood="fierce")
    d += rect(96, 364, 120, 20, 6, "#C9D6E8", INK, 6)
    d += haz_small(230, 366, 88)
    d += rect(306, 282, 20, 40, 6, "#4A5062", INK, 5)
    d += rect(78, 330, 26, 62, 8, "#3A4457", INK, 7)
    d += rect(214, 246, 62, 26, 8, STEEL_D, INK, 7)
    d += beacon(160, 250, 1.0)
    d += sparkle(486, 240, 14)
    return svg(d)


def crane_king():
    d = mecha_shell(YEL, YEL_D, YEL_L, GOLD, em_star(), wing_hue="gold", cape="#C08A00")
    d += mecha_head(YEL, YEL_L, GOLD)
    d += path("M 372 316 L 410 300 L 500 138 L 462 122 Z", YEL_D, INK, 10)
    d += path("M 386 308 L 470 148 L 490 156 L 404 320 Z", YEL, INK, 6)
    d += hazard(400, 288, 62, 16, stripes=4)
    d += circ(488, 142, 16, STEEL, INK, 7)
    d += circ(488, 142, 6, "#4A5062", INK, 4)
    d += path("M 488 156 L 488 226", "none", "#3A4457", 6)
    d += _hook(488, 268, 0.86)
    d += path("M 424 138 L 470 130 L 476 152 L 428 160 Z", STEEL_D, INK, 7)
    d += path("M 56 314 C 100 300 144 304 174 324 C 178 388 154 440 116 468 C 78 440 50 388 56 324 Z", YEL, INK, 12)
    d += path("M 72 324 C 104 312 136 314 156 328 C 158 380 140 424 116 448 C 90 424 64 380 72 328 Z", YEL_L, INK, 7)
    d += _hook(116, 372, 0.72)
    d += path("M 330 200 L 356 172 L 374 194 L 350 222 Z", STEEL, INK, 7)
    d += circ(362, 186, 11, GOLD, INK, 5)
    return svg(d)


# =========================================================================
# 3. 트랙터 (tractor)
# =========================================================================
def tractor_baby():
    d = ""
    d += rect(142, 388, 250, 44, 12, GRN_D, INK, 10)
    d += path("M 128 388 L 128 338 Q 128 320 148 320 L 292 320 L 292 388 Z", GRN, INK, 11)
    d += path("M 128 338 Q 128 320 148 320 L 292 320 L 292 342 L 128 342 Z", GRN_L, INK, 6)
    d += rect(146, 352, 58, 24, 7, GRN_D, INK, 6)
    for y in (358, 366):
        d += path(f"M 152 {y} L 198 {y}", "none", GRN_L, 4, 0.7)
    d += circ(232, 350, 10, "#FFF6C8", INK, 5)
    d += path("M 230 320 L 230 230 Q 230 210 252 210 L 338 210 Q 360 210 360 232 L 360 320 Z", GRN, INK, 11)
    d += path("M 230 230 Q 230 210 252 210 L 338 210 Q 360 210 360 232 L 360 244 L 230 244 Z", GRN_L, INK, 6)
    d += face_window(242, 226, 104, 82)
    d += path("M 230 300 L 360 300", "none", GRN_D, 6, 0.45)
    d += rect(368, 226, 16, 90, 5, "#8C9BB0", INK, 5)
    d += rect(360, 214, 32, 14, 5, "#4A5062", INK, 4)
    d += rect(110, 392, 34, 40, 8, STEEL_D, INK, 7)
    d += wheel(396, 392, 74)
    d += wheel(152, 456, 42)
    d += beacon(252, 194, 0.62)
    return svg(d, zoom=1.06)


def tractor_mid():
    d = ""
    d += wheel(372, 402, 92, rim="#FFC93C", rim_d="#A87400")
    d += wheel(140, 436, 62, rim="#FFC93C", rim_d="#A87400")
    d += rect(120, 380, 260, 40, 12, "#3A4457", INK, 10)
    d += path("M 126 384 L 126 300 Q 126 278 150 278 L 300 278 Q 324 278 324 302 L 324 384 Z", GRN, INK, 11)
    d += path("M 214 278 L 220 196 Q 222 182 238 182 L 300 182 Q 316 182 318 198 L 322 278", "none", INK, 16)
    d += path("M 214 278 L 220 196 Q 222 182 238 182 L 300 182 Q 316 182 318 198 L 322 278", "none", STEEL, 8)
    d += face_window(226, 200, 80, 66, mood="fierce")
    d += rect(214, 260, 108, 22, 7, STEEL_D, INK, 6)
    for x in (136, 176, 236, 276):
        d += rect(x, 288, 30, 14, 5, "#FFF6C8", INK, 5)
    d += hazard(134, 340, 176, 22, stripes=6)
    d += rect(300, 232, 16, 50, 5, "#8C9BB0", INK, 5)
    d += em_flame(308, 214, 0.6)
    d += path("M 42 330 L 84 322 L 106 322 L 106 430 L 56 430 Q 42 430 42 414 Z", STEEL, INK, 10)
    d += path("M 54 340 L 94 334 L 94 418 L 56 418 Q 54 418 54 410 Z", "#EAF2FB", None, 0, 0.85)
    d += path("M 46 356 L 100 356", "none", STEEL_D, 5)
    for x in (48, 66, 84, 102):
        d += path(f"M {x - 4} 430 L {x} 450 L {x + 8} 430 Z", "#8C9BB0", INK, 4)
    d += path("M 106 348 L 156 352 L 156 384 L 106 378 Z", STEEL_D, INK, 8)
    for x in (322, 352):
        d += rect(x, 366, 26, 16, 4, "#3A4457", INK, 4)
    d += beacon(206, 168, 0.9, "#2F7BFF")
    return svg(d, zoom=1.02)


def tractor_king():
    d = mecha_shell(GRN, GRN_D, GRN_L, GOLD, em_leaf(), wing_hue="fire", cape="#2C7309")
    d += mecha_head(GRN, GRN_L, GOLD)
    d += wheel(104, 386, 62, rim=GOLD, rim_d=GOLD_D)
    d += path("M 148 336 L 122 358 L 138 372 L 162 350 Z", STEEL_D, INK, 7)
    d += g(
        path("M 400 372 L 436 340 L 466 372 L 430 404 Z", STEEL_D, INK, 8)
        + path("M 436 344 L 494 176 L 512 190 L 456 358 Z", STEEL, INK, 9)
        + path("M 444 336 L 498 192", "none", "#FFFFFF", 6, 0.85)
        + path("M 462 262 L 492 236", "none", GOLD, 7)
    )
    return svg(d)


# =========================================================================
# 4. 불도저 (bulldozer)
# =========================================================================
def bulldozer_baby():
    d = ""
    d += track_assembly(126, 390, 292, 84, 4)
    d += path("M 150 388 L 150 316 Q 150 296 172 296 L 356 296 Q 378 296 378 318 L 378 388 Z", BDOZ, INK, 11)
    d += path("M 150 316 Q 150 296 172 296 L 356 296 Q 378 296 378 318 L 378 328 L 150 328 Z", BDOZ_L, INK, 6)
    d += hazard(162, 350, 120, 20, stripes=5)
    d += path("M 244 296 L 244 224 Q 244 204 266 204 L 348 204 Q 370 204 370 226 L 370 296 Z", BDOZ, INK, 11)
    d += path("M 244 224 Q 244 204 266 204 L 348 204 Q 370 204 370 226 L 370 236 L 244 236 Z", BDOZ_L, INK, 6)
    d += face_window(254, 218, 104, 70)
    d += rect(382, 232, 16, 62, 5, "#4A5062", INK, 5)
    d += rect(374, 220, 32, 14, 5, "#8C9BB0", INK, 4)
    d += path("M 44 286 L 92 276 L 132 276 L 132 428 L 58 428 Q 44 428 44 412 Z", STEEL, INK, 11)
    d += path("M 58 296 L 96 288 L 120 288 L 120 416 L 58 416 Q 58 416 58 408 Z", "#EAF2FB", None, 0, 0.9)
    d += path("M 48 318 L 126 310", "none", STEEL_D, 6)
    d += path("M 48 396 L 126 396", "none", STEEL_D, 6)
    d += path("M 132 330 L 176 322 L 178 356 L 132 364 Z", STEEL_D, INK, 8)
    d += beacon(272, 188, 0.66)
    return svg(d, zoom=1.04)


def bulldozer_mid():
    d = ""
    d += track_assembly(72, 384, 372, 92, 5)
    d += path("M 112 382 L 112 276 Q 112 254 138 254 L 356 254 Q 382 254 382 280 L 382 382 Z", BDOZ, INK, 11)
    d += path("M 250 254 L 256 174 Q 258 158 276 158 L 348 158 Q 366 158 368 176 L 372 254", "none", INK, 16)
    d += path("M 250 254 L 256 174 Q 258 158 276 158 L 348 158 Q 366 158 368 176 L 372 254", "none", STEEL, 8)
    d += face_window(266, 178, 84, 66, mood="fierce")
    d += rect(252, 238, 116, 24, 7, STEEL_D, INK, 6)
    d += path("M 34 276 L 78 268 L 152 268 L 152 428 L 52 428 Q 34 428 34 410 Z", STEEL, INK, 11)
    d += path("M 48 288 L 84 280 L 140 280 L 140 414 L 52 414 Q 48 414 48 406 Z", "#E4EDF8", None, 0, 0.85)
    for y in (306, 342, 376):
        d += path(f"M 42 {y} L 146 {y}", "none", STEEL_D, 7)
        d += path(f"M 44 {y + 6} L 144 {y + 6}", "none", "#FFFFFF", 4, 0.6)
    d += hazard(40, 284, 108, 18, stripes=4)
    for x in (40, 64, 88, 112, 138, 152):
        d += path(f"M {x - 6} 428 L {x} 450 L {x + 10} 428 Z", "#8C9BB0", INK, 4)
    d += path("M 152 306 L 208 300 L 208 334 L 152 340 Z", STEEL_D, INK, 8)
    d += path("M 382 340 L 438 366 L 452 350 L 392 320 Z", STEEL_D, INK, 8)
    d += path("M 440 362 L 462 400 L 476 392 L 456 352 Z", STEEL, INK, 7)
    d += sparkle(470, 330, 16)
    d += sparkle(496, 366, 10)
    d += hazard(120, 348, 228, 24, stripes=7)
    d += beacon(196, 234, 1.0)
    d += rect(376, 296, 14, 40, 5, "#4A5062", INK, 5)
    return svg(d, zoom=1.02)


def bulldozer_king():
    d = mecha_shell(BDOZ, BDOZ_D, BDOZ_L, GOLD, em_bolt(), wing_hue="fire", cape="#B88600")
    d += mecha_head(BDOZ, BDOZ_L, GOLD)
    d += path("M 30 288 L 70 280 L 146 280 L 146 434 L 46 434 Q 30 434 30 416 Z", STEEL, INK, 11)
    d += path("M 44 300 L 76 292 L 134 292 L 134 420 L 46 420 Q 44 420 44 412 Z", "#EAF2FB", None, 0, 0.85)
    for y in (318, 352, 386):
        d += path(f"M 38 {y} L 140 {y}", "none", STEEL_D, 7)
    d += hazard(36, 296, 106, 16, stripes=4)
    for x in (36, 60, 84, 108, 132, 146):
        d += path(f"M {x - 6} 434 L {x} 456 L {x + 10} 434 Z", "#8C9BB0", INK, 4)
    d += path("M 386 348 L 428 336 L 436 372 L 394 384 Z", STEEL_D, INK, 8)
    d += path("M 428 322 L 486 302 L 496 338 L 438 358 Z", "#3A4457", INK, 9)
    d += circ(486, 320, 22, STEEL, INK, 8)
    d += circ(486, 320, 10, "#FFD84A", INK, 5)
    d += path("M 498 300 L 512 292 L 512 318 L 500 322 Z", "#FFD84A", INK, 4)
    d += em_flame(350, 186, 0.9)
    return svg(d)


# =========================================================================
# 5. 로드롤러 (roller)
# =========================================================================
def _drum_roller(cx, cy, r, bands="#C9D6E8", shade="#8C9BB0"):
    o = circ(cx, cy, r, "#DCE7F2", INK, 11)
    o += circ(cx, cy, r * 0.82, "#EFF5FC", None, 0)
    o += path(f"M {cx - r * 0.72:.1f} {cy - r * 0.6:.1f} A {r * 0.9:.1f} {r * 0.9:.1f} 0 0 1 {cx - r * 0.2:.1f} {cy - r * 0.86:.1f}",
             "none", "#FFFFFF", 7, 0.75)
    o += circ(cx, cy, r * 0.30, shade, INK, 7)
    o += circ(cx, cy, r * 0.12, "#4A5062", INK, 4)
    for k in range(6):
        a = math.radians(k * 60)
        o += lin(cx + r * 0.18 * math.cos(a), cy + r * 0.18 * math.sin(a),
                 cx + r * 0.26 * math.cos(a), cy + r * 0.26 * math.sin(a), "#4A5062", 4)
    return o


def roller_baby():
    d = ""
    d += wheel(376, 442, 40)
    d += wheel(438, 442, 32)
    d += _drum_roller(150, 384, 88, bands="#B9C8DA", shade="#5A7499")
    d += path("M 146 306 L 210 306 L 222 384 L 134 384 Z", "#3A4457", INK, 8)
    d += path("M 158 318 L 200 318 L 208 372 L 148 372 Z", STEEL, INK, 6)
    d += path("M 204 378 L 204 284 Q 204 262 230 262 L 404 262 Q 428 262 428 286 L 428 378 Z", RLO, INK, 11)
    d += path("M 204 284 Q 204 262 230 262 L 404 262 Q 428 262 428 286 L 428 296 L 204 296 Z", RLO_L, INK, 6)
    d += face_window(216, 302, 122, 70)
    d += rect(212, 376, 66, 14, 5, "#C9D6E8", INK, 5)
    d += rect(300, 256, 112, 18, 7, "#E2EAF4", INK, 6)
    d += hazard(320, 340, 92, 22, stripes=4)
    d += path("M 204 330 L 428 330", "none", RLO_D, 7, 0.45)
    d += beacon(250, 240, 0.8, "#FFB01F")
    return svg(d, zoom=1.04)


def roller_mid():
    d = ""
    d += wheel(376, 436, 48)
    d += wheel(446, 436, 40)
    d += wheel(310, 448, 40)
    d += _drum_roller(160, 386, 96)
    for i, rr in enumerate((104, 120, 136)):
        d += path(f"M {160 - rr} {430} A {rr} {rr} 0 0 1 {160 - rr * 0.55:.0f} {430 - rr * 0.82:.0f}",
                 "none", "#7FB4F5", 7, 0.55 - i * 0.12)
    d += sparkle(120, 300, 16, "#BFE4FF")
    d += path("M 196 300 L 268 300 L 286 392 L 176 392 Z", STEEL_D, INK, 10)
    d += path("M 208 312 L 260 312 L 272 380 L 194 380 Z", STEEL, INK, 6)
    d += path("M 240 384 L 240 276 Q 240 254 266 254 L 416 254 Q 440 254 440 280 L 440 384 Z", RLO, INK, 11)
    d += face_window(252, 288, 122, 74, mood="fierce")
    d += rect(248, 366, 74, 20, 6, "#C9D6E8", INK, 6)
    d += path("M 300 254 L 304 196 Q 306 182 322 182 L 400 182 Q 416 182 418 196 L 424 254", "none", INK, 15)
    d += path("M 300 254 L 304 196 Q 306 182 322 182 L 400 182 Q 416 182 418 196 L 424 254", "none", STEEL, 7)
    d += rect(300, 238, 124, 22, 7, STEEL_D, INK, 6)
    d += hazard(268, 338, 156, 22, stripes=6)
    d += beacon(340, 160, 0.9, "#FFB01F")
    d += rect(430, 250, 18, 34, 5, "#4A5062", INK, 5)
    return svg(d, zoom=1.0)


def roller_king():
    d = mecha_shell(RLO, RLO_D, RLO_L, GOLD, em_bolt(), wing_hue="bolt", cape="#33496B")
    d += mecha_head(RLO, RLO_L, GOLD)
    d += _drum_roller(430, 356, 58)
    d += path("M 392 330 L 356 314 L 348 340 L 384 356 Z", STEEL_D, INK, 8)
    for rr in (70, 84):
        d += path(f"M {430 - rr} 356 A {rr} {rr} 0 0 1 {430 - rr * 0.4:.0f} {356 - rr * 0.92:.0f}", "none", "#BFE4FF", 6, 0.6)
    d += path("M 56 312 C 100 298 144 302 174 322 C 178 388 154 442 116 470 C 78 442 50 388 56 322 Z", RLO, INK, 12)
    d += path("M 72 322 C 104 310 136 312 156 326 C 158 378 140 424 116 450 C 90 424 64 378 72 326 Z", RLO_L, INK, 7)
    d += hazard(80, 356, 74, 34, stripes=4)
    d += bolt(116, 312, 0.7)
    d += rect(322, 168, 66, 22, 9, STEEL, INK, 6)
    d += circ(330, 179, 11, "#8C9BB0", INK, 4)
    d += circ(380, 179, 11, "#8C9BB0", INK, 4)
    return svg(d)


# =========================================================================
# 6. 지게차 (forklift)
# =========================================================================
def forklift_baby():
    d = ""
    d += wheel(180, 450, 42)
    d += wheel(360, 450, 42)
    d += rect(140, 236, 16, 176, 5, "#3A4457", INK, 6)
    d += rect(166, 236, 14, 176, 5, "#3A4457", INK, 6)
    d += path("M 140 248 L 166 248", "none", "#8C9BB0", 7)
    d += rect(56, 392, 96, 14, 5, "#4A5062", INK, 6)
    d += path("M 56 400 L 56 412 L 152 412 L 152 400 Z", "#4A5062", INK, 5)
    d += rect(58, 318, 82, 74, 6, "#E8B26A", INK, 8)
    d += path("M 68 318 L 80 392", "none", "#B87C36", 5)
    d += path("M 58 348 L 140 348", "none", "#B87C36", 5)
    d += path("M 152 440 L 152 316 Q 152 296 174 296 L 352 296 Q 374 296 374 320 L 374 440 Z", FORK, INK, 11)
    d += path("M 208 296 L 216 222 Q 218 206 236 206 L 330 206 Q 348 206 350 224 L 356 296 Z", FORK, INK, 11)
    d += path("M 208 296 L 216 222 Q 218 206 236 206 L 330 206 Q 348 206 350 224 L 356 240 L 214 240 Z", FORK_L, INK, 6)
    d += face_window(224, 216, 96, 66)
    d += rect(170, 320, 60, 74, 10, FORK_D, INK, 7)
    d += hazard(272, 360, 88, 20, stripes=4)
    d += rect(346, 402, 32, 26, 7, "#3A4457", INK, 6)
    d += beacon(268, 188, 0.8)
    return svg(d, zoom=1.02)


def forklift_mid():
    d = ""
    d += wheel(168, 452, 46)
    d += wheel(278, 452, 40)
    d += wheel(392, 452, 46)
    d += rect(96, 166, 18, 250, 5, "#3A4457", INK, 6)
    d += rect(126, 166, 16, 250, 5, "#3A4457", INK, 6)
    d += path("M 96 176 L 126 176", "none", "#8C9BB0", 7)
    d += path("M 96 300 L 126 300", "none", "#8C9BB0", 7)
    d += rect(36, 402, 100, 14, 5, "#4A5062", INK, 6)
    for cx, cy, w, h, col in ((38, 332, 46, 68, "#E8B26A"), (86, 332, 46, 68, "#D99A4E"),
                              (38, 264, 46, 66, "#D99A4E"), (86, 264, 46, 66, "#E8B26A")):
        d += rect(cx, cy, w, h, 5, col, INK, 7)
        d += path(f"M {cx + 6} {cy + 8} L {cx + w - 6} {cy + h - 8}", "none", "#B87C36", 4, 0.7)
    d += rect(38, 232, 94, 12, 5, GOLD, INK, 5)
    d += path("M 150 442 L 150 300 Q 150 278 176 278 L 372 278 Q 398 278 398 304 L 398 442 Z", FORK, INK, 11)
    d += path("M 196 278 L 204 196 Q 206 178 226 178 L 344 178 Q 364 178 366 198 L 372 278 Z", FORK, INK, 11)
    d += face_window(212, 190, 112, 76, mood="fierce")
    d += rect(172, 306, 66, 90, 10, FORK_D, INK, 7)
    d += rect(172, 320, 66, 12, 4, FORK_L, INK, 4)
    d += hazard(280, 354, 104, 24, stripes=5)
    d += rect(360, 372, 44, 66, 10, "#3A4457", INK, 8)
    for y in (386, 404, 422):
        d += path(f"M 366 {y} L 398 {y}", "none", "#6E7A90", 5)
    d += sparkle(64, 214, 18)
    d += sparkle(28, 262, 11)
    d += bolt(150, 236, 0.7)
    d += beacon(300, 158, 0.95)
    return svg(d, zoom=1.0)


def forklift_king():
    d = mecha_shell(FORK, FORK_D, FORK_L, GOLD, em_drill(), wing_hue="gold", cape="#BF4C05")
    d += mecha_head(FORK, FORK_L, GOLD)
    d += path("M 396 330 L 434 320 L 440 386 L 402 396 Z", "#4A5062", INK, 8)
    d += path("M 436 322 L 500 306 L 504 322 L 440 340 Z", STEEL, INK, 7)
    d += path("M 436 350 L 500 354 L 498 370 L 436 366 Z", STEEL, INK, 7)
    d += path("M 436 378 L 498 396 L 492 410 L 434 394 Z", STEEL, INK, 7)
    d += hazard(398, 322, 38, 12, stripes=2)
    d += path("M 52 314 C 96 300 140 304 170 324 C 174 388 150 440 112 468 C 74 440 46 388 52 324 Z", GOLD, INK, 12)
    d += path("M 68 324 C 100 312 132 314 152 328 C 154 380 136 424 112 448 C 86 424 60 380 68 328 Z", "#FFE9A8", INK, 7)
    d += em_star(112, 380, 1.15)
    return svg(d)


# =========================================================================
# 7. 휠로더 (loader)
# =========================================================================
def loader_baby():
    d = ""
    d += wheel(188, 436, 58)
    d += wheel(360, 436, 58)
    d += path("M 72 326 Q 44 384 52 430 L 160 430 Q 164 380 152 326 Z", STEEL, INK, 10)
    d += ell(96, 330, 26, 20, "#8C9BB0", INK, 6)
    d += ell(130, 326, 28, 22, "#A6B3C6", INK, 6)
    d += ell(114, 302, 18, 14, "#B4C0D2", INK, 5)
    d += path("M 64 348 Q 54 390 58 414 L 150 414 Q 154 386 146 348 Z", "#EAF2FB", None, 0, 0.55)
    d += path("M 58 348 L 154 348", "none", STEEL_D, 8)
    for x in (62, 80, 98, 116, 134, 154):
        d += path(f"M {x} 430 L {x + 4} 446 L {x + 12} 430 Z", "#8C9BB0", INK, 4)
    d += path("M 152 344 L 200 330 L 204 368 L 154 380 Z", STEEL_D, INK, 8)
    d += path("M 166 420 L 166 316 Q 166 296 190 296 L 356 296 Q 380 296 380 320 L 380 420 Z", LOAD, INK, 11)
    d += path("M 232 296 L 240 222 Q 242 206 260 206 L 330 206 Q 348 206 350 224 L 356 296 Z", LOAD, INK, 11)
    d += path("M 232 296 L 240 222 Q 242 206 260 206 L 330 206 Q 348 206 350 224 L 356 240 L 238 240 Z", LOAD_L, INK, 6)
    d += face_window(246, 216, 84, 66)
    d += rect(184, 320, 56, 78, 10, LOAD_D, INK, 7)
    d += hazard(256, 356, 90, 20, stripes=4)
    d += beacon(290, 188, 0.76)
    return svg(d, zoom=1.02)


def loader_mid():
    d = ""
    d += wheel(196, 436, 68)
    d += wheel(390, 436, 68)
    d += path("M 54 322 Q 74 284 100 318 Z", "#8C9BB0", INK, 6)
    d += path("M 92 316 Q 118 270 146 314 Z", "#A6B3C6", INK, 6)
    d += path("M 120 324 Q 140 292 158 322 Z", "#8C9BB0", INK, 6)
    d += path("M 40 318 Q 18 384 24 432 L 168 432 Q 172 378 158 318 Z", STEEL, INK, 11)
    d += path("M 56 336 Q 38 386 42 416 L 150 416 Q 152 382 144 336 Z", "#E9F1FA", None, 0, 0.55)
    d += path("M 40 330 L 158 330", "none", STEEL_D, 9)
    for y in (352, 380):
        d += path(f"M 46 {y} L 156 {y}", "none", STEEL_D, 5, 0.6)
    for x in (34, 56, 78, 100, 122, 144, 166):
        d += path(f"M {x} 432 L {x + 4} 452 L {x + 14} 432 Z", "#8C9BB0", INK, 4)
    d += path("M 156 336 L 214 314 L 222 356 L 162 376 Z", STEEL_D, INK, 9)
    d += circ(212, 336, 16, "#8C9BB0", INK, 6)
    d += path("M 176 424 L 176 288 Q 176 266 204 266 L 388 266 Q 412 266 412 292 L 412 424 Z", LOAD, INK, 11)
    d += path("M 262 266 L 268 186 Q 270 170 288 170 L 372 170 Q 390 170 392 186 L 398 266", "none", INK, 16)
    d += path("M 262 266 L 268 186 Q 270 170 288 170 L 372 170 Q 390 170 392 186 L 398 266", "none", STEEL, 8)
    d += face_window(278, 192, 88, 66, mood="fierce")
    d += rect(264, 250, 120, 22, 7, STEEL_D, INK, 6)
    d += rect(190, 292, 60, 92, 10, LOAD_D, INK, 7)
    d += hazard(276, 350, 110, 24, stripes=5)
    d += rect(378, 300, 20, 40, 6, "#4A5062", INK, 5)
    d += beacon(312, 152, 0.95)
    d += sparkle(20, 300, 16)
    return svg(d, zoom=0.98)


def loader_king():
    d = mecha_shell(LOAD, LOAD_D, LOAD_L, GOLD, em_drill(), wing_hue="fire", cape="#A93A05")
    d += mecha_head(LOAD, LOAD_L, GOLD)
    d += path("M 36 300 Q 14 366 20 420 L 156 420 Q 162 358 148 300 Z", STEEL, INK, 11)
    d += path("M 52 312 Q 36 366 38 406 L 138 406 Q 140 358 132 312 Z", "#E9F1FA", None, 0, 0.9)
    for y in (336, 364, 392):
        d += path(f"M 42 {y} L 142 {y}", "none", STEEL_D, 6)
    for x in (30, 52, 74, 96, 118, 150):
        d += path(f"M {x} 420 L {x + 4} 440 L {x + 14} 420 Z", "#8C9BB0", INK, 4)
    d += path("M 386 352 L 430 338 L 440 376 L 396 390 Z", STEEL_D, INK, 8)
    d += path("M 428 282 L 478 258 L 506 292 L 510 342 L 456 362 L 428 320 Z", "#8C9BB0", INK, 9)
    d += path("M 438 290 L 474 270 L 492 292 L 462 314 Z", "#B4C0D2", None, 0)
    d += path("M 444 330 L 498 312", "none", "#6E7A90", 5)
    d += sparkle(500, 268, 14)
    d += path("M 318 170 L 356 158 L 372 186 L 334 198 Z", "#A6B3C6", INK, 7)
    d += path("M 330 172 L 352 164 L 362 180 L 338 188 Z", "#CBD5E0", None, 0)
    return svg(d)


# =========================================================================
# 8. 구급차 (ambulance)
# =========================================================================
def _cross_badge(cx, cy, s=1.0):
    o = circ(cx, cy, 26 * s, "#FFFFFF", INK, 6)
    o += rect(cx - 6 * s, cy - 16 * s, 12 * s, 32 * s, 3, RED, INK, 4)
    o += rect(cx - 16 * s, cy - 6 * s, 32 * s, 12 * s, 3, RED, INK, 4)
    return o


def ambulance_baby():
    d = ""
    d += wheel(176, 444, 42)
    d += wheel(360, 444, 42)
    d += rect(120, 396, 328, 40, 12, "#3A4457", INK, 10)
    d += path("M 250 252 L 432 252 Q 448 252 448 270 L 448 400 L 250 400 Z", WHITE, INK, 11)
    d += rect(250, 294, 198, 30, 5, RED, INK, 6)
    d += _cross_badge(350, 360, 1.0)
    d += rect(268, 268, 60, 22, 5, "#9CE4FF", INK, 5)
    d += lightbar(268, 234, 96, 22)
    d += path("M 124 396 L 124 286 Q 124 266 146 266 L 250 266 L 250 396 Z", WHITE, INK, 11)
    d += face_window(136, 282, 102, 80)
    d += rect(130, 378, 96, 16, 5, "#C9D6E8", INK, 5)
    d += path("M 124 356 L 250 356", "none", RED, 9)
    return svg(d, zoom=1.04)


def ambulance_mid():
    d = ""
    d += wheel(162, 450, 44)
    d += wheel(250, 450, 40)
    d += wheel(388, 450, 44)
    d += rect(96, 398, 356, 44, 12, "#3A4457", INK, 10)
    d += path("M 232 224 L 440 224 Q 458 224 458 244 L 458 402 L 232 402 Z", WHITE, INK, 11)
    d += path("M 232 224 L 440 224 Q 458 224 458 244 L 458 262 L 232 262 Z", "#E8F4FF", INK, 6)
    d += rect(232, 296, 226, 34, 5, RED, INK, 6)
    d += rect(232, 330, 226, 8, 0, "#FF8E8E", None, 0)
    d += _cross_badge(360, 370, 1.1)
    d += rect(248, 268, 74, 22, 5, "#9CE4FF", INK, 5)
    d += rect(344, 268, 74, 22, 5, "#9CE4FF", INK, 5)
    d += lightbar(258, 204, 108, 24)
    d += rect(380, 192, 40, 30, 7, "#E8EEF7", INK, 6)
    d += circ(400, 207, 10, "#2F7BFF", INK, 4)
    d += path("M 420 200 L 448 186 L 456 202 L 428 216 Z", "#C9D6E8", INK, 6)
    d += path("M 96 396 L 96 264 Q 96 242 122 242 L 232 242 L 232 396 Z", WHITE, INK, 11)
    d += face_window(108, 264, 116, 88, mood="fierce")
    d += rect(102, 372, 108, 18, 6, "#C9D6E8", INK, 6)
    d += path("M 96 352 L 232 352", "none", RED, 10)
    d += path("M 96 340 L 232 340", "none", "#FF8E8E", 5, 0.8)
    d += path("M 118 214 L 90 186", "none", "#FFD84A", 7, 0.8)
    d += path("M 156 206 L 150 172", "none", "#FFD84A", 7, 0.8)
    d += path("M 194 214 L 222 186", "none", "#FFD84A", 7, 0.8)
    d += beacon(160, 226, 0.9)
    return svg(d, zoom=1.0)


def ambulance_king():
    d = mecha_shell(WHITE, "#C9D6E8", "#FFFFFF", RED, em_cross(), wing_hue="ice", cape="#F03A3A")
    d += mecha_head(WHITE, "#FFFFFF", RED)
    d += path("M 420 350 L 446 344 L 450 374 L 424 380 Z", STEEL_D, INK, 7)
    d += rect(438, 292, 74, 104, 14, WHITE, INK, 10)
    d += rect(448, 302, 54, 84, 8, "#E8F4FF", None, 0)
    d += path("M 452 354 L 463 354 L 469 332 L 477 378 L 485 342 L 491 354 L 500 354", "none", RED, 6)
    d += path("M 456 312 L 494 312", "none", "#C9D6E8", 5)
    d += rect(454, 384, 42, 7, 3, RED, None, 0)
    d += path("M 54 312 C 98 298 142 302 172 322 C 176 386 152 438 114 466 C 76 438 48 386 54 322 Z", WHITE, INK, 12)
    d += path("M 70 322 C 102 310 134 312 154 326 C 156 378 138 422 114 446 C 88 422 62 378 70 326 Z", "#EAF4FF", INK, 7)
    d += rect(102, 344, 24, 62, 5, RED, INK, 5)
    d += rect(84, 362, 60, 24, 5, RED, INK, 5)
    d += lightbar(324, 156, 64, 18)
    d += path("M 96 268 L 84 244", "none", "#FFD84A", 6, 0.85)
    d += path("M 416 268 L 428 244", "none", "#FFD84A", 6, 0.85)
    return svg(d)


HEAVY = {
    "mixer": [mixer_baby, mixer_mid, mixer_king],
    "crane": [crane_baby, crane_mid, crane_king],
    "tractor": [tractor_baby, tractor_mid, tractor_king],
    "bulldozer": [bulldozer_baby, bulldozer_mid, bulldozer_king],
    "roller": [roller_baby, roller_mid, roller_king],
    "forklift": [forklift_baby, forklift_mid, forklift_king],
    "loader": [loader_baby, loader_mid, loader_king],
    "ambulance": [ambulance_baby, ambulance_mid, ambulance_king],
}
