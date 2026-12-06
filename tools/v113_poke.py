#!/usr/bin/env python3
"""
v11.3 파트너 일러스트 — 포켓몬 13종 × 3단계 = 39장
티라노·포크레인과 동일한 굵은 외곽선 + 고채도 셀 셰이딩 화풍.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v113_heavy import *  # noqa: F401,F403
from v113_heavy import (INK, OUT, svg, lg, rg, path, circ, ell, rect, g, lin,
                        eye, fang, star, jewel, crown, wing_fan, sparkle, glow_burst,
                        GOLD, GOLD_D, STEEL, STEEL_D, WHITE, RED, RED_D, em_flame)
from v113_art17 import chibi_body as _chibi_body, wing_angel, scallop


def chibi_body(cx, cy, w, h, fill, dark, belly=None, sw=11, arm=True, feet="paw"):
    """포켓몬용: 머리와 몸통 사이 틈을 없애기 위해 몸통을 위로 30px 늘린다"""
    return _chibi_body(cx, cy - 15, w, h + 30, fill, dark, belly, sw, arm, feet)


def aura(d, gid, inner="#FFF3B8", mid="#FFC93C", s=250):
    d += circ(256, 250, s, f"url(#{gid})")
    d += glow_burst(256, 250, 132, 246, mid, 16, 8, 0.28)
    return d


def claws(x, y, n=3, col="#FFFDF6", w=14, h=18, gap=13):
    o = ""
    for k in range(n):
        xx = x + (k - (n - 1) / 2.0) * gap
        o += path(f"M {xx} {y} L {xx + 5} {y + h} L {xx + 10} {y} Z", col, INK, 4)
    return o


def flame_tail(x, y, s=1.0, body="#FF8A3C", body_d="#D9601A"):
    o = path(f"M {x} {y} C {x + 50 * s} {y - 20 * s} {x + 70 * s} {y + 40 * s} {x + 50 * s} {y + 62 * s}",
             "none", INK, 26 * s)
    o += path(f"M {x} {y} C {x + 50 * s} {y - 20 * s} {x + 70 * s} {y + 40 * s} {x + 50 * s} {y + 62 * s}",
              "none", body, 16 * s)
    o += path(f"M {x} {y} C {x + 40 * s} {y - 12 * s} {x + 56 * s} {y + 30 * s} {x + 44 * s} {y + 48 * s}",
              "none", body_d, 7 * s, 0.7)
    o += em_flame(x + 50 * s, y + 70 * s, 0.9 * s)
    return o


def lightning_tail(x, y, s=1.0):
    d = (f"M {x} {y} L {x + 40 * s} {y - 30 * s} L {x + 26 * s} {y - 26 * s} L {x + 66 * s} {y - 78 * s} "
         f"L {x + 50 * s} {y - 60 * s} L {x + 84 * s} {y - 96 * s}")
    o = path(d, "none", INK, 26 * s)
    o += path(d, "none", "#FFD93B", 16 * s)
    o += path(d, "none", "#FFF6C8", 6 * s, 0.8)
    return o


# =========================================================================
# 1. 파이리 계열
# =========================================================================
def charmander_1():
    d = ""
    d += flame_tail(330, 392, 0.9)
    d += chibi_body(256, 378, 156, 150, "#FF8A3C", "#D9601A", belly="#FFE0B8")
    # 머리
    d += circ(256, 186, 88, "#FF8A3C", INK, 12)
    d += ell(256, 208, 62, 44, "#FFE0B8", None, 0)
    d += eye(214, 186, 32, 36, look=3, iris="#FFB01F")
    d += eye(298, 186, 32, 36, look=3, iris="#FFB01F")
    d += path("M 232 232 Q 256 250 280 232", "none", "#8B3A0F", 6)
    d += ell(212, 218, 4, 5, "#8B3A0F", None, 0)
    d += ell(300, 218, 4, 5, "#8B3A0F", None, 0)
    d += path("M 196 120 L 208 96 L 220 120 Z", "#FF8A3C", INK, 6)
    d += path("M 316 120 L 304 96 L 292 120 Z", "#FF9423", INK, 6)
    return svg(d)


def charmander_2():
    d = ""
    d += flame_tail(330, 384, 1.05, "#F2701F", "#B84A0C")
    d += chibi_body(256, 372, 172, 164, "#F2701F", "#B84A0C", belly="#FFD9A8")
    for s2 in (-1, 1):
        d += claws(256 + s2 * 50, 440, 4)
    d += circ(256, 182, 92, "#F2701F", INK, 12)
    d += ell(256, 208, 66, 46, "#FFD9A8", None, 0)
    d += eye(212, 180, 33, 37, look=3, fierce=1, iris="#FFB01F")
    d += eye(300, 180, 33, 37, look=3, fierce=1, iris="#FFB01F")
    d += path("M 222 230 Q 256 252 290 230 Q 284 244 256 246 Q 228 244 222 230 Z", "#6C1030", INK, 6)
    d += fang(234, 232, 12, 14, 1)
    d += fang(278, 232, 12, 14, 1)
    # 뿔
    d += path("M 256 92 L 268 52 L 280 94 Z", "#FFD9A8", INK, 7)
    d += path("M 186 116 L 178 78 L 204 108 Z", "#FFD9A8", INK, 6)
    d += path("M 326 116 L 334 78 L 308 108 Z", "#FFD9A8", INK, 6)
    return svg(d)


def charmander_3():
    defs = rg("charGlow", [(0, "#FFF0C8", 0.92), (0.55, "#FF7A1E", 0.32), (1, "#FF7A1E", 0)])
    d = aura("", "charGlow")
    # 날개 (청록 비막)
    for s2 in (-1, 1):
        d += path(f"M {256 + s2 * 70} 320 C {256 + s2 * 150} 246 {256 + s2 * 214} 214 {256 + s2 * 232} 258 "
                 f"C {256 + s2 * 190} 268 {256 + s2 * 168} 310 {256 + s2 * 152} 356 "
                 f"C {256 + s2 * 120} 350 {256 + s2 * 96} 344 {256 + s2 * 70} 320 Z",
                 "#2EC5B6", INK, 11)
        d += path(f"M {256 + s2 * 96} 318 C {256 + s2 * 150} 268 {256 + s2 * 190} 250 {256 + s2 * 210} 262 "
                 f"C {256 + s2 * 176} 274 {256 + s2 * 146} 306 {256 + s2 * 128} 340 Z",
                 "#8FF3E6", None, 0)
    d += flame_tail(330, 372, 1.2, "#F2701F", "#B84A0C")
    d += chibi_body(256, 366, 180, 172, "#F2701F", "#B84A0C", belly="#FFD9A8")
    d += circ(256, 176, 94, "#F2701F", INK, 12)
    d += ell(256, 204, 68, 46, "#FFD9A8", None, 0)
    d += eye(210, 174, 34, 38, look=3, fierce=1, iris="#FFB01F")
    d += eye(302, 174, 34, 38, look=3, fierce=1, iris="#FFB01F")
    d += path("M 216 224 Q 256 252 296 224 Q 290 246 256 248 Q 222 246 216 224 Z", "#6C1030", INK, 7)
    d += fang(230, 226, 14, 18, 1)
    d += fang(282, 226, 14, 18, 1)
    for x, y, s2 in ((256, 84, 1), (188, 106, -1), (324, 106, 1)):
        d += path(f"M {x} {y} L {x + s2 * 10} {y - 46} L {x + s2 * 24} {y + 2} Z", "#FFD9A8", INK, 7)
    for s2 in (-1, 1):
        d += claws(256 + s2 * 52, 430, 4, "#FFFDF6")
    d += sparkle(96, 214, 18)
    d += sparkle(414, 240, 15)
    return svg(d, defs)


# =========================================================================
# 2. 피카츄 계열
# =========================================================================
def _pika_ears(tips="#2A2E3A", col="#FFD93B", s=1.0):
    o = ""
    for s2 in (-1, 1):
        o += path(f"M {256 + s2 * 34} 132 C {256 + s2 * 40} 82 {256 + s2 * 66} 40 {256 + s2 * 96} 22 "
                 f"C {256 + s2 * 104} 60 {256 + s2 * 92} 112 {256 + s2 * 66} 144 Z", col, INK, 10)
        o += path(f"M {256 + s2 * 82} 40 C {256 + s2 * 92} 32 {256 + s2 * 98} 26 {256 + s2 * 96} 22 "
                 f"C {256 + s2 * 88} 40 {256 + s2 * 80} 62 {256 + s2 * 74} 86 "
                 f"C {256 + s2 * 80} 70 {256 + s2 * 84} 54 {256 + s2 * 82} 40 Z", tips, None, 0)
    return o


def pikachu_1():
    d = ""
    d += lightning_tail(330, 430, 0.86)
    d += chibi_body(256, 386, 136, 130, "#FFD93B", "#E0A800", belly=None)
    d += circ(256, 210, 84, "#FFD93B", INK, 12)
    d += _pika_ears(col="#FFD93B", s=0.96)
    d += eye(220, 208, 30, 34, look=3, iris="#100E2C")
    d += eye(292, 208, 30, 34, look=3, iris="#100E2C")
    d += ell(202, 240, 18, 12, "#FF3B4E", None, 0.85)
    d += ell(310, 240, 18, 12, "#FF3B4E", None, 0.85)
    d += path("M 240 240 Q 256 254 272 240", "none", "#8B3A0F", 5)
    return svg(d)


def pikachu_2():
    d = ""
    d += lightning_tail(328, 420, 1.0)
    d += chibi_body(256, 378, 152, 146, "#FFD93B", "#E0A800", belly=None)
    d += circ(256, 202, 88, "#FFD93B", INK, 12)
    d += _pika_ears()
    d += eye(216, 198, 31, 35, look=3, iris="#100E2C")
    d += eye(296, 198, 31, 35, look=3, iris="#100E2C")
    d += ell(196, 232, 21, 14, "#FF3B4E", None, 0.9)
    d += ell(316, 232, 21, 14, "#FF3B4E", None, 0.9)
    d += path("M 230 236 Q 256 256 282 236", "none", "#8B3A0F", 6)
    d += path("M 256 244 Q 250 258 256 268 Q 262 258 256 244 Z", "#FF6F8E", INK, 4)
    d += path("M 214 330 L 226 330 L 220 344 Z", "#E0A800", INK, 3)
    d += path("M 288 330 L 298 330 L 293 344 Z", "#E0A800", INK, 3)
    return svg(d)


def pikachu_3():
    defs = rg("raiGlow", [(0, "#FFF6C8", 0.92), (0.55, "#FFC300", 0.32), (1, "#FFC300", 0)])
    d = aura("", "raiGlow", mid="#FFD84A")
    d += lightning_tail(330, 408, 1.25)
    d += chibi_body(256, 372, 168, 158, "#F7A93B", "#C97A10", belly="#FFE0B8")
    d += circ(256, 196, 90, "#F7A93B", INK, 12)
    for s2 in (-1, 1):
        d += path(f"M {256 + s2 * 30} 126 C {256 + s2 * 20} 66 {256 + s2 * 54} 24 {256 + s2 * 92} 12 "
                 f"C {256 + s2 * 92} 54 {256 + s2 * 76} 106 {256 + s2 * 60} 140 Z", "#F7A93B", INK, 10)
        d += path(f"M {256 + s2 * 86} 26 C {256 + s2 * 74} 52 {256 + s2 * 66} 80 {256 + s2 * 62} 106 "
                 f"C {256 + s2 * 74} 84 {256 + s2 * 82} 54 {256 + s2 * 86} 26 Z", "#2A2E3A", None, 0)
    d += eye(214, 192, 31, 35, look=3, fierce=1, iris="#100E2C")
    d += eye(298, 192, 31, 35, look=3, fierce=1, iris="#100E2C")
    d += ell(192, 228, 22, 15, "#FF3B4E", None, 0.9)
    d += ell(320, 228, 22, 15, "#FF3B4E", None, 0.9)
    d += path("M 226 232 Q 256 256 286 232 Q 280 244 256 246 Q 232 244 226 232 Z", "#6C1030", INK, 6)
    d += fang(238, 234, 11, 13, 1)
    d += fang(274, 234, 11, 13, 1)
    for s2 in (-1, 1):
        d += path(f"M {256 + s2 * 56} 330 L {256 + s2 * 96} 300", "none", GOLD, 10)
    d += sparkle(96, 214, 18)
    d += sparkle(418, 236, 15)
    return svg(d, defs)


# =========================================================================
# 3. 이브이 계열
# =========================================================================
def _eevee_ears(col="#C98A4B", inner="#F1C79A", s=1.0):
    o = ""
    for s2 in (-1, 1):
        o += ell(256 + s2 * 82, 108, 40, 66, col, INK, 10, rot=s2 * 16)
        o += ell(256 + s2 * 84, 112, 20, 44, inner, None, 0, s2 * 16)
    return o


def eevee_1():
    d = ""
    d += ell(340, 404, 30, 30, "#C98A4B", INK, 8)
    d += chibi_body(256, 380, 156, 148, "#C98A4B", "#8E5A22", belly="#F1C79A")
    d += circ(256, 196, 88, "#C98A4B", INK, 12)
    d += _eevee_ears()
    # 목도리 털
    d += path(scallop(256, 284, 76, 9, 1.16), "#F7E0C0", INK, 8)
    d += eye(216, 196, 31, 35, look=3, iris="#8B5E2A")
    d += eye(296, 196, 31, 35, look=3, iris="#8B5E2A")
    d += ell(256, 224, 15, 11, "#3A2A18", INK, 4)
    d += path("M 236 238 Q 256 252 276 238", "none", "#5B3A1C", 5)
    return svg(d)


def eevee_2():
    d = ""
    d += path("M 300 420 C 356 428 396 404 408 356 C 366 344 336 360 316 396 Z", "#5FB6E0", INK, 10)
    d += path("M 396 358 L 442 322 L 452 356 L 410 386 Z", "#8FD8F2", INK, 9)
    d += chibi_body(256, 380, 156, 148, "#7AC7E8", "#3F8FB8", belly="#E8F7FF")
    d += circ(256, 196, 88, "#7AC7E8", INK, 12)
    for s2 in (-1, 1):
        d += ell(256 + s2 * 84, 118, 36, 62, "#7AC7E8", INK, 10, rot=s2 * 20)
        d += ell(256 + s2 * 86, 122, 18, 42, "#E8F7FF", None, 0, s2 * 20)
    d += path(scallop(256, 276, 84, 10, 1.2), "#E8F7FF", INK, 8)
    d += path(scallop(256, 276, 70, 9, 1.14), "#FFFFFF", None, 0)
    d += eye(214, 194, 32, 36, look=3, iris="#2F7BA8")
    d += eye(298, 194, 32, 36, look=3, iris="#2F7BA8")
    d += ell(256, 222, 15, 11, "#1B4C6B", INK, 4)
    d += path("M 236 236 Q 256 250 276 236", "none", "#1B4C6B", 5)
    d += sparkle(120, 300, 12)
    return svg(d)


def eevee_3():
    defs = rg("sylGlow", [(0, "#FFF0F8", 0.92), (0.55, "#FF9EC7", 0.32), (1, "#FF9EC7", 0)])
    d = aura("", "sylGlow", mid="#FFB6D5")
    d += wing_angel(196, 350, 0.86, -1, "pink")
    d += wing_angel(316, 350, 0.86, 1, "pink")
    d += chibi_body(256, 378, 158, 150, "#FFE9F2", "#E7A8C4", belly="#FFFFFF")
    d += path(scallop(256, 300, 82, 10, 1.14), "#FFFFFF", INK, 7)
    d += circ(256, 194, 88, "#FFE9F2", INK, 12)
    for s2 in (-1, 1):
        d += ell(256 + s2 * 82, 104, 34, 62, "#FFE9F2", INK, 10, rot=s2 * 22)
        d += ell(256 + s2 * 84, 108, 17, 42, "#FFC2D9", None, 0, s2 * 22)
    d += eye(214, 192, 32, 36, look=3, iris="#E15C9B")
    d += eye(298, 192, 32, 36, look=3, iris="#E15C9B")
    d += ell(256, 220, 15, 11, "#C63A74", INK, 4)
    d += path("M 236 234 Q 256 248 276 234", "none", "#C63A74", 5)
    d += ribbon_bow_local(196, 300, 0.7)
    d += ribbon_bow_local(316, 300, -0.7)
    d += sparkle(96, 230, 18)
    d += sparkle(414, 250, 14)
    return svg(d, defs)


def ribbon_bow_local(cx, cy, s=0.7, col="#FF7BAC", dark="#C63A74"):
    o = path(f"M {cx} {cy} L {cx - 40 * s} {cy - 26 * s} Q {cx - 58 * s} {cy} {cx - 40 * s} {cy + 26 * s} Z",
             col, INK, 7)
    o += path(f"M {cx} {cy} L {cx + 40 * s} {cy - 26 * s} Q {cx + 58 * s} {cy} {cx + 40 * s} {cy + 26 * s} Z",
              col, INK, 7)
    o += circ(cx, cy, 12 * s, dark, INK, 5)
    return o


# =========================================================================
# 4. 꼬부기 계열
# =========================================================================
def _shell(cx, cy, w, h, col="#C08A4E", col_d="#7C4A1E", rim="#F6E2B8"):
    o = ell(cx, cy, w * 0.52, h * 0.5, rim, INK, 10)
    o += ell(cx, cy, w * 0.40, h * 0.38, col, INK, 7)
    for ang in (0, 60, 120, 180, 240, 300):
        a = math.radians(ang)
        o += path(f"M {cx:.1f} {cy:.1f} L {cx + w * 0.38 * math.cos(a):.1f} {cy + h * 0.36 * math.sin(a):.1f}",
                  "none", col_d, 5, 0.75)
    o += ell(cx, cy, w * 0.12, h * 0.10, col_d, INK, 4)
    return o


def squirtle_1():
    d = ""
    d += path("M 316 424 C 356 430 372 400 358 384 C 344 396 334 404 320 406 Z", "#7BC8E8", INK, 9)
    d += chibi_body(256, 382, 152, 144, "#7BC8E8", "#3F8FB8", belly="#F6E2B8")
    d += _shell(256, 372, 118, 108)
    d += circ(256, 196, 88, "#7BC8E8", INK, 12)
    d += eye(216, 196, 32, 36, look=3, iris="#8B3A0F")
    d += eye(296, 196, 32, 36, look=3, iris="#8B3A0F")
    d += path("M 226 232 Q 256 254 286 232", "none", "#1B4C6B", 6)
    d += path("M 226 232 Q 256 254 286 232 Q 256 244 226 232 Z", "#FFB3C8", None, 0)
    d += ell(196, 228, 18, 11, "#4FB0D8", None, 0.6)
    d += ell(316, 228, 18, 11, "#4FB0D8", None, 0.6)
    return svg(d)


def squirtle_2():
    d = ""
    d += path("M 320 408 C 372 420 392 380 372 358 C 356 378 344 392 324 396 Z", "#5FA8CC", INK, 9)
    d += chibi_body(256, 380, 164, 152, "#5FA8CC", "#2F7396", belly="#F6E2B8")
    d += _shell(256, 368, 132, 118, "#A96A32", "#6E3F16")
    # 귀(털)
    for s2 in (-1, 1):
        d += path(scallop(256 + s2 * 84, 168, 34, 7, 1.2), "#FFFFFF", INK, 8)
    d += circ(256, 192, 90, "#5FA8CC", INK, 12)
    d += eye(214, 192, 32, 36, look=3, fierce=1, iris="#8B3A0F")
    d += eye(298, 192, 32, 36, look=3, fierce=1, iris="#8B3A0F")
    d += path("M 224 228 Q 256 252 288 228 Q 282 244 256 246 Q 230 244 224 228 Z", "#6C1030", INK, 6)
    d += fang(236, 230, 11, 13, 1)
    d += fang(276, 230, 11, 13, 1)
    # 꼬리 털
    d += path(scallop(330, 424, 34, 8, 1.2), "#FFFFFF", INK, 8)
    return svg(d)


def squirtle_3():
    defs = rg("blaGlow", [(0, "#E0F6FF", 0.9), (0.55, "#35B9FF", 0.3), (1, "#35B9FF", 0)])
    d = aura("", "blaGlow", mid="#8FD8F2")
    d += chibi_body(256, 372, 186, 172, "#4E9BBF", "#2A6280", belly="#F6E2B8")
    d += _shell(256, 362, 156, 136, "#A96A32", "#6E3F16")
    # 등 대포 2문
    for s2 in (-1, 1):
        d += rect(256 + s2 * 54 - 16, 282, 32, 62, 10, "#8C9BB0", INK, 9)
        d += rect(256 + s2 * 54 - 18, 274, 36, 18, 8, "#4A5062", INK, 8)
        d += path(f"M {256 + s2 * 54} 268 L {256 + s2 * 54} 240", "none", "#9CE4FF", 12, 0.8)
    d += circ(256, 186, 92, "#4E9BBF", INK, 12)
    d += path("M 256 100 Q 246 76 256 64 Q 266 76 256 100 Z", "#F6E2B8", INK, 6)
    d += eye(212, 186, 33, 37, look=3, fierce=1, iris="#FFB01F")
    d += eye(300, 186, 33, 37, look=3, fierce=1, iris="#FFB01F")
    d += path("M 220 224 Q 256 250 292 224 Q 286 242 256 244 Q 226 242 220 224 Z", "#6C1030", INK, 7)
    d += fang(232, 226, 13, 16, 1)
    d += fang(280, 226, 13, 16, 1)
    d += sparkle(96, 232, 16)
    d += sparkle(416, 260, 13)
    return svg(d, defs)


# =========================================================================
# 5. 토게피 계열
# =========================================================================
def _toge_spikes(cx, cy, r=88, col1="#F03A3A", col2="#2F6BD8"):
    o = ""
    for ang, col in ((-140, col1), (-100, col2), (-60, col1), (-160, col2), (-40, col2)):
        a = math.radians(ang)
        x1, y1 = cx + r * math.cos(a), cy + r * math.sin(a)
        x2, y2 = cx + (r - 4) * math.cos(math.radians(ang - 12)), cy + (r - 4) * math.sin(math.radians(ang - 12))
        x3, y3 = cx + (r + 34) * math.cos(a), cy + (r + 34) * math.sin(a)
        o += path(f"M {x1:.1f} {y1:.1f} L {x3:.1f} {y3:.1f} L {x2:.1f} {y2:.1f} Z", col, INK, 6)
    return o


def togepi_1():
    d = ""
    d += chibi_body(256, 400, 120, 108, "#FFF6E0", "#E8D6A8", belly=None)
    d += ell(256, 216, 100, 104, "#FFF6E0", INK, 12)
    d += _toge_spikes(256, 216, 98)
    d += eye(220, 212, 28, 32, look=3, iris="#F03A3A")
    d += eye(292, 212, 28, 32, look=3, iris="#F03A3A")
    d += path("M 234 244 Q 256 262 278 244", "none", "#8B3A0F", 6)
    d += ell(196, 240, 16, 10, "#FFB3C8", None, 0.6)
    d += ell(316, 240, 16, 10, "#FFB3C8", None, 0.6)
    return svg(d)


def togepi_2():
    d = ""
    d += wing_angel(196, 340, 0.86, -1, "white")
    d += wing_angel(316, 340, 0.86, 1, "white")
    d += chibi_body(256, 384, 130, 122, "#FFF6E0", "#E8D6A8", belly=None)
    d += ell(256, 200, 94, 98, "#FFF6E0", INK, 12)
    d += _toge_spikes(256, 200, 92)
    d += eye(220, 198, 28, 32, look=3, iris="#2F6BD8")
    d += eye(292, 198, 28, 32, look=3, iris="#2F6BD8")
    d += path("M 234 230 Q 256 248 278 230", "none", "#8B3A0F", 6)
    d += path("M 256 236 Q 250 252 256 262 Q 262 252 256 236 Z", "#FF6F8E", INK, 4)
    return svg(d)


def togepi_3():
    defs = rg("togGlow", [(0, "#FFFFFF", 0.95), (0.55, "#FFE9A8", 0.34), (1, "#FFE9A8", 0)])
    d = aura("", "togGlow", mid="#FFE9A8")
    d += wing_angel(186, 336, 1.0, -1, "white")
    d += wing_angel(326, 336, 1.0, 1, "white")
    d += chibi_body(256, 378, 138, 128, "#FFF6E0", "#E8D6A8", belly=None)
    d += ell(256, 196, 94, 98, "#FFF6E0", INK, 12)
    d += _toge_spikes(256, 196, 92)
    d += eye(218, 194, 29, 33, look=3, iris="#F03A3A")
    d += eye(294, 194, 29, 33, look=3, iris="#F03A3A")
    d += path("M 230 228 Q 256 250 282 228 Q 276 242 256 244 Q 236 242 230 228 Z", "#6C1030", INK, 6)
    d += crown(256, 108, 96, 62)
    d += sparkle(96, 216, 18)
    d += sparkle(418, 240, 14)
    return svg(d, defs)


# =========================================================================
# 6. 이상해씨 계열
# =========================================================================
def _bulb(cx, cy, r=46, col="#57C42E", col_d="#2C7C17"):
    o = circ(cx, cy, r, col, INK, 9)
    o += path(f"M {cx - r * 0.5:.1f} {cy - r * 0.4:.1f} Q {cx:.1f} {cy - r * 0.9:.1f} {cx + r * 0.5:.1f} {cy - r * 0.4:.1f}",
             "none", "#A2EA6E", 7, 0.9)
    o += path(f"M {cx} {cy - r * 0.7:.1f} L {cx} {cy + r * 0.6:.1f}", "none", col_d, 5, 0.8)
    return o


def bulbasaur_1():
    d = ""
    d += _bulb(334, 132, 46)
    d += chibi_body(256, 384, 164, 132, "#7BD3C0", "#3F8C7C", belly="#9BE8D8")
    d += circ(256, 202, 86, "#7BD3C0", INK, 12)
    d += eye(216, 202, 31, 35, look=3, iris="#F03A3A")
    d += eye(296, 202, 31, 35, look=3, iris="#F03A3A")
    d += path("M 226 238 Q 256 256 286 238", "none", "#2F6B5C", 6)
    d += path("M 196 128 L 176 84 L 212 112 Z", "#7BD3C0", INK, 7)
    d += path("M 316 128 L 336 84 L 300 112 Z", "#7BD3C0", INK, 7)
    d += ell(198, 236, 17, 10, "#4FB0A0", None, 0.6)
    d += ell(314, 236, 17, 10, "#4FB0A0", None, 0.6)
    return svg(d)


def bulbasaur_2():
    d = ""
    d += _bulb(340, 128, 58, "#4FB322", "#2C7309")
    d += path("M 340 84 C 312 62 302 34 308 10 C 334 26 344 54 340 84 Z", "#F58AC0", INK, 8)
    d += path("M 340 84 C 368 62 378 34 372 10 C 346 26 336 54 340 84 Z", "#FFB3D9", INK, 8)
    d += chibi_body(256, 384, 176, 140, "#6EC9B4", "#3F8C7C", belly="#9BE8D8")
    d += circ(256, 200, 88, "#6EC9B4", INK, 12)
    d += eye(214, 198, 32, 36, look=3, fierce=1, iris="#F03A3A")
    d += eye(298, 198, 32, 36, look=3, fierce=1, iris="#F03A3A")
    d += path("M 224 236 Q 256 258 288 236 Q 282 250 256 252 Q 230 250 224 236 Z", "#6C1030", INK, 6)
    d += fang(236, 238, 11, 13, 1)
    d += fang(276, 238, 11, 13, 1)
    d += path("M 190 124 L 168 78 L 208 108 Z", "#6EC9B4", INK, 7)
    d += path("M 322 124 L 344 78 L 304 108 Z", "#6EC9B4", INK, 7)
    return svg(d)


def bulbasaur_3():
    defs = rg("venGlow", [(0, "#F0FFE0", 0.9), (0.55, "#7FD44A", 0.3), (1, "#7FD44A", 0)])
    d = aura("", "venGlow", mid="#A2EA6E")
    # 거대 꽃
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        px = 348 + 78 * math.cos(a)
        py = 118 + 52 * math.sin(a)
        d += ell(px, py, 36, 26, "#F58AC0", INK, 8, rot=ang)
    d += circ(348, 118, 46, "#FFD93B", INK, 9)
    d += circ(348, 118, 26, "#FF9423", INK, 6)
    d += chibi_body(256, 400, 190, 148, "#4FB322", "#2C7309", belly="#7BD3C0")
    d += circ(256, 206, 90, "#4FB322", INK, 12)
    d += eye(212, 204, 33, 37, look=3, fierce=1, iris="#F03A3A")
    d += eye(300, 204, 33, 37, look=3, fierce=1, iris="#F03A3A")
    d += path("M 220 242 Q 256 266 292 242 Q 286 258 256 260 Q 226 258 220 242 Z", "#6C1030", INK, 7)
    d += fang(232, 244, 13, 16, 1)
    d += fang(280, 244, 13, 16, 1)
    d += path("M 186 128 L 160 76 L 204 112 Z", "#4FB322", INK, 7)
    d += path("M 326 128 L 352 76 L 308 112 Z", "#4FB322", INK, 7)
    d += sparkle(96, 230, 16)
    d += sparkle(420, 262, 13)
    return svg(d, defs)


# =========================================================================
# 7. 개구마르 계열
# =========================================================================
def greninja_1():
    d = ""
    d += chibi_body(256, 386, 142, 132, "#8FD8F2", "#4F9EC0", belly="#D8F2FF")
    for x, y, r in ((188, 300, 22), (232, 286, 26), (276, 292, 22), (316, 306, 18)):
        d += circ(x, y, r, "#FFFFFF", INK, 6, 0.92)
    d += circ(256, 200, 88, "#8FD8F2", INK, 12)
    d += ell(206, 152, 42, 40, "#8FD8F2", INK, 9)
    d += ell(306, 152, 42, 40, "#8FD8F2", INK, 9)
    d += eye(212, 190, 33, 37, look=3, iris="#FFD93B")
    d += eye(300, 190, 33, 37, look=3, iris="#FFD93B")
    d += path("M 226 230 Q 256 252 286 230", "none", "#2F6B80", 6)
    return svg(d)


def greninja_2():
    d = ""
    d += chibi_body(256, 384, 156, 146, "#4FA8D8", "#2A6E94", belly="#B8E8FF")
    d += path("M 190 316 Q 256 348 322 316 Q 312 344 256 352 Q 200 344 190 316 Z", "#FFFFFF", INK, 8)
    d += circ(256, 196, 90, "#4FA8D8", INK, 12)
    d += ell(200, 146, 40, 38, "#4FA8D8", INK, 9)
    d += ell(312, 146, 40, 38, "#4FA8D8", INK, 9)
    d += eye(208, 186, 34, 38, look=3, fierce=1, iris="#FFD93B")
    d += eye(304, 186, 34, 38, look=3, fierce=1, iris="#FFD93B")
    d += path("M 224 228 Q 256 254 288 228 Q 282 244 256 246 Q 230 244 224 228 Z", "#6C1030", INK, 6)
    d += path("M 256 108 L 246 78 L 266 78 Z", "#B8E8FF", INK, 5)
    return svg(d)


def greninja_3():
    defs = rg("grenGlow", [(0, "#D8F2FF", 0.9), (0.55, "#2F8FD8", 0.3), (1, "#2F8FD8", 0)])
    d = aura("", "grenGlow", mid="#7AC7E8")
    # 마름모 수리검
    d += path("M 74 236 L 116 194 L 158 236 L 116 278 Z", "#8C9BB0", INK, 9)
    d += path("M 116 214 L 138 236 L 116 258 L 94 236 Z", "#E8F4FF", None, 0)
    d += chibi_body(256, 380, 164, 152, "#3E86B8", "#1F5478", belly="#B8E8FF")
    # 스카프
    d += path("M 190 306 Q 256 340 322 306 Q 314 336 256 344 Q 198 336 190 306 Z", "#FF7BAC", INK, 8)
    d += path("M 300 330 C 348 344 366 386 350 424 C 330 400 314 384 296 372 Z", "#FF7BAC", INK, 8)
    d += circ(256, 192, 92, "#3E86B8", INK, 12)
    d += ell(196, 138, 40, 38, "#3E86B8", INK, 9)
    d += ell(316, 138, 40, 38, "#3E86B8", INK, 9)
    d += eye(204, 182, 35, 39, look=3, fierce=1, iris="#FFD93B")
    d += eye(308, 182, 35, 39, look=3, fierce=1, iris="#FFD93B")
    d += path("M 220 226 Q 256 256 292 226 Q 286 244 256 246 Q 226 244 220 226 Z", "#6C1030", INK, 7)
    d += fang(232, 228, 12, 14, 1)
    d += fang(280, 228, 12, 14, 1)
    d += path("M 256 100 L 244 68 L 268 68 Z", "#B8E8FF", INK, 5)
    d += sparkle(398, 210, 15)
    d += sparkle(110, 330, 13)
    return svg(d, defs)


# =========================================================================
# 8. 리오르 계열
# =========================================================================
def lucario_1():
    d = ""
    d += chibi_body(256, 386, 140, 130, "#4F7FD8", "#2A4F9B", belly="#F6E2B8")
    d += circ(256, 202, 86, "#4F7FD8", INK, 12)
    d += path("M 256 120 Q 226 92 218 118 Q 240 128 256 138 Z", "#4F7FD8", INK, 7)
    d += path("M 256 120 Q 286 92 294 118 Q 272 128 256 138 Z", "#4F7FD8", INK, 7)
    d += path("M 186 214 Q 256 186 326 214 Q 256 232 186 214 Z", "#2A2E3A", INK, 6)
    d += eye(222, 206, 28, 32, look=3, iris="#E84A5F")
    d += eye(290, 206, 28, 32, look=3, iris="#E84A5F")
    d += path("M 240 240 Q 256 252 272 240", "none", "#1B3A6B", 5)
    return svg(d)


def lucario_2():
    d = ""
    d += chibi_body(256, 380, 156, 148, "#4F7FD8", "#2A4F9B", belly="#F6E2B8")
    d += circ(256, 196, 90, "#4F7FD8", INK, 12)
    d += path("M 256 106 Q 220 74 212 104 Q 236 118 256 130 Z", "#4F7FD8", INK, 7)
    d += path("M 256 106 Q 292 74 300 104 Q 276 118 256 130 Z", "#4F7FD8", INK, 7)
    d += path("M 176 214 Q 256 176 336 214 Q 256 246 176 214 Z", "#2A2E3A", INK, 6)
    d += eye(220, 202, 29, 33, look=3, iris="#E84A5F")
    d += eye(292, 202, 29, 33, look=3, iris="#E84A5F")
    d += path("M 238 238 Q 256 252 274 238", "none", "#1B3A6B", 5)
    # 팔 스파이크
    for s2 in (-1, 1):
        d += path(f"M {256 + s2 * 96} 340 L {256 + s2 * 124} 314 L {256 + s2 * 110} 356 Z", "#F6E2B8", INK, 6)
    d += sparkle(120, 300, 12)
    return svg(d)


def lucario_3():
    defs = rg("lucGlow", [(0, "#E0F0FF", 0.95), (0.55, "#4F7FD8", 0.32), (1, "#4F7FD8", 0)])
    d = aura("", "lucGlow", mid="#8FB8FF")
    d += chibi_body(256, 378, 168, 158, "#3E66C0", "#1F3A80", belly="#F6E2B8")
    d += circ(256, 192, 92, "#3E66C0", INK, 12)
    for s2 in (-1, 1):
        d += path(f"M {256 + s2 * 26} 108 C {256 + s2 * 10} 62 {256 + s2 * 36} 30 {256 + s2 * 70} 22 "
                 f"C {256 + s2 * 66} 62 {256 + s2 * 52} 96 {256 + s2 * 40} 120 Z", "#3E66C0", INK, 9)
    d += path("M 172 210 Q 256 172 340 210 Q 256 244 172 210 Z", "#20212B", INK, 6)
    d += eye(218, 200, 30, 34, look=3, fierce=1, iris="#FF3B4E")
    d += eye(294, 200, 30, 34, look=3, fierce=1, iris="#FF3B4E")
    d += path("M 234 236 Q 256 254 278 236 Q 272 248 256 250 Q 240 248 234 236 Z", "#6C1030", INK, 6)
    d += fang(244, 238, 10, 12, 1)
    for s2 in (-1, 1):
        d += path(f"M {256 + s2 * 98} 336 L {256 + s2 * 132} 306 L {256 + s2 * 116} 356 Z", "#F6E2B8", INK, 6)
    d += path("M 256 336 L 256 420", "none", "#8FB8FF", 8, 0.8)
    d += sparkle(96, 226, 18)
    d += sparkle(420, 250, 15)
    return svg(d, defs)


# =========================================================================
# 9. 먹고자 계열
# =========================================================================
def snorlax_1():
    d = ""
    d += chibi_body(256, 392, 160, 132, "#4FB0A0", "#2F7A6E", belly="#F6E2B8")
    d += circ(256, 208, 90, "#4FB0A0", INK, 12)
    d += eye(216, 208, 27, 30, look=3, iris="#8B3A0F")
    d += eye(296, 208, 27, 30, look=3, iris="#8B3A0F")
    d += path("M 216 244 Q 256 274 296 244 Q 290 264 256 266 Q 222 264 216 244 Z", "#6C1030", INK, 7)
    d += fang(232, 246, 12, 14, 1)
    d += fang(280, 246, 12, 14, 1)
    d += ell(196, 132, 42, 36, "#4FB0A0", INK, 9)
    d += ell(316, 132, 42, 36, "#4FB0A0", INK, 9)
    return svg(d)


def snorlax_2():
    d = ""
    d += chibi_body(256, 372, 210, 186, "#3E9E8C", "#256B5E", belly="#F6E2B8")
    d += circ(256, 190, 96, "#3E9E8C", INK, 12)
    d += eye(212, 190, 28, 24, look=3, iris="#8B3A0F")
    d += eye(300, 190, 28, 24, look=3, iris="#8B3A0F")
    d += path("M 214 232 Q 256 262 298 232 Q 290 254 256 256 Q 222 254 214 232 Z", "#6C1030", INK, 7)
    d += fang(230, 234, 13, 16, 1)
    d += fang(282, 234, 13, 16, 1)
    d += ell(190, 116, 46, 38, "#3E9E8C", INK, 9)
    d += ell(322, 116, 46, 38, "#3E9E8C", INK, 9)
    for s2 in (-1, 1):
        d += claws(256 + s2 * 62, 430, 3, "#FFFDF6")
    return svg(d)


def snorlax_3():
    defs = rg("snoGlow", [(0, "#E0FFF6", 0.9), (0.55, "#3E9E8C", 0.32), (1, "#3E9E8C", 0)])
    d = aura("", "snoGlow", mid="#7FD4C0")
    d += chibi_body(256, 368, 226, 200, "#2F8A78", "#1B5A4E", belly="#F6E2B8")
    # 배 위 작은 나무
    d += rect(246, 350, 20, 46, 6, "#8E5A22", INK, 7)
    d += path(scallop(256, 336, 46, 8, 1.2), "#4FB322", INK, 8)
    d += circ(256, 190, 98, "#2F8A78", INK, 12)
    d += eye(210, 190, 29, 25, look=3, iris="#FFB01F")
    d += eye(302, 190, 29, 25, look=3, iris="#FFB01F")
    d += path("M 212 234 Q 256 266 300 234 Q 292 258 256 260 Q 220 258 212 234 Z", "#6C1030", INK, 7)
    d += fang(228, 236, 14, 18, 1)
    d += fang(284, 236, 14, 18, 1)
    d += ell(186, 112, 48, 40, "#2F8A78", INK, 9)
    d += ell(326, 112, 48, 40, "#2F8A78", INK, 9)
    d += crown(256, 74, 120, 76)
    d += sparkle(88, 220, 18)
    d += sparkle(424, 246, 14)
    return svg(d, defs)


# =========================================================================
# 10. 고오스 계열
# =========================================================================
def gengar_1():
    d = ""
    d += path("M 120 300 Q 256 250 392 300 Q 340 330 256 330 Q 172 330 120 300 Z", "#7A4FD8", INK, 8, 0.55)
    d += circ(256, 250, 92, "#7A4FD8", INK, 12)
    d += circ(256, 250, 76, "#9B6BFF", None, 0)
    d += eye(222, 244, 26, 30, look=3, iris="#FFFFFF", sparkle=False)
    d += eye(290, 244, 26, 30, look=3, iris="#FFFFFF", sparkle=False)
    d += ell(232, 274, 26, 18, "#6C1030", INK, 5)
    d += fang(232, 258, 12, 22, 1)
    d += fang(268, 258, 12, 22, 1)
    return svg(d)


def gengar_2():
    d = ""
    for ang in (-150, -110, -70, -30):
        a = math.radians(ang)
        d += path(f"M {256 + 84 * math.cos(a):.1f} {228 + 84 * math.sin(a):.1f} "
                 f"L {256 + 132 * math.cos(a):.1f} {228 + 132 * math.sin(a):.1f} "
                 f"L {256 + 84 * math.cos(math.radians(ang + 12)):.1f} {228 + 84 * math.sin(math.radians(ang + 12)):.1f} Z",
                 "#6B3FC0", INK, 8)
    d += path("M 120 340 Q 256 280 392 340 Q 350 380 256 380 Q 162 380 120 340 Z", "#6B3FC0", INK, 8, 0.5)
    d += circ(256, 236, 98, "#6B3FC0", INK, 12)
    d += eye(216, 226, 30, 34, look=3, iris="#FFFFFF", sparkle=False)
    d += eye(296, 226, 30, 34, look=3, iris="#FFFFFF", sparkle=False)
    d += path("M 196 264 Q 256 316 316 264 Q 306 300 256 304 Q 206 300 196 264 Z", "#2A1030", INK, 7)
    d += fang(216, 268, 14, 22, 1)
    d += fang(296, 268, 14, 22, 1)
    d += fang(252, 272, 12, 18, 1)
    return svg(d)


def gengar_3():
    defs = rg("genGlow", [(0, "#E8DCFF", 0.9), (0.55, "#8B5CF6", 0.34), (1, "#8B5CF6", 0)])
    d = aura("", "genGlow", mid="#B061F5")
    d += chibi_body(256, 386, 186, 168, "#6B3FC0", "#3F2080", belly=None)
    for s2 in (-1, 1):
        d += path(f"M {256 + s2 * 88} 344 L {256 + s2 * 132} 306 L {256 + s2 * 120} 360 Z", "#6B3FC0", INK, 8)
    d += circ(256, 196, 96, "#6B3FC0", INK, 12)
    for ang in (-150, -120, -90, -60, -30):
        a = math.radians(ang)
        d += path(f"M {256 + 94 * math.cos(a):.1f} {196 + 94 * math.sin(a):.1f} "
                 f"L {256 + 136 * math.cos(a):.1f} {196 + 136 * math.sin(a):.1f} "
                 f"L {256 + 94 * math.cos(math.radians(ang + 14)):.1f} {196 + 94 * math.sin(math.radians(ang + 14)):.1f} Z",
                 "#6B3FC0", INK, 8)
    d += eye(214, 184, 30, 34, look=3, fierce=1, iris="#FF3B4E")
    d += eye(298, 184, 30, 34, look=3, fierce=1, iris="#FF3B4E")
    d += path("M 190 224 Q 256 288 322 224 Q 310 272 256 278 Q 202 272 190 224 Z", "#2A1030", INK, 8)
    d += fang(212, 230, 16, 26, 1)
    d += fang(300, 230, 16, 26, 1)
    d += fang(250, 236, 13, 20, 1)
    d += sparkle(90, 236, 16)
    d += sparkle(422, 262, 13)
    return svg(d, defs)


# =========================================================================
# 11. 뮤 계열
# =========================================================================
def mewtwo_1():
    d = ""
    d += path("M 320 400 C 380 396 404 356 392 320", "none", INK, 12)
    d += path("M 320 400 C 380 396 404 356 392 320", "none", "#FFB6D5", 7)
    d += chibi_body(256, 386, 138, 128, "#FFB6D5", "#D98AAF", belly="#FFE9F2")
    d += circ(256, 202, 88, "#FFB6D5", INK, 12)
    d += ell(186, 144, 40, 52, "#FFB6D5", INK, 9, rot=-24)
    d += ell(326, 144, 40, 52, "#FFB6D5", INK, 9, rot=24)
    d += eye(216, 200, 32, 36, look=3, iris="#2F6BD8")
    d += eye(296, 200, 32, 36, look=3, iris="#2F6BD8")
    d += path("M 240 234 Q 256 246 272 234", "none", "#8B3A6B", 5)
    return svg(d)


def mewtwo_2():
    d = ""
    d += path("M 324 402 C 392 404 418 356 402 314", "none", INK, 13)
    d += path("M 324 402 C 392 404 418 356 402 314", "none", "#C9B8F0", 7)
    d += chibi_body(256, 380, 152, 146, "#C9B8F0", "#8E7AC0", belly="#E8E0FF")
    d += circ(256, 194, 90, "#C9B8F0", INK, 12)
    d += path("M 256 106 Q 236 78 248 66 Q 262 78 256 106 Z", "#8E7AC0", INK, 6)
    d += eye(216, 192, 32, 36, look=3, iris="#8B2FB0")
    d += eye(296, 192, 32, 36, look=3, iris="#8B2FB0")
    d += path("M 216 226 Q 256 214 296 226 Q 256 238 216 226 Z", "#8E7AC0", INK, 5)
    d += path("M 256 236 L 256 252", "none", "#8E7AC0", 6)
    d += path("M 196 300 L 176 306 L 196 312", "none", "#8E7AC0", 8)
    d += path("M 316 300 L 336 306 L 316 312", "none", "#8E7AC0", 8)
    return svg(d)


def mewtwo_3():
    defs = rg("mewGlow", [(0, "#F3E9FF", 0.95), (0.55, "#9B5CFF", 0.34), (1, "#9B5CFF", 0)])
    d = aura("", "mewGlow", mid="#C9A7FF")
    d += path("M 320 400 C 400 404 430 348 408 300", "none", INK, 14)
    d += path("M 320 400 C 400 404 430 348 408 300", "none", "#B49EF0", 8)
    d += chibi_body(256, 376, 162, 156, "#B49EF0", "#7E64B8", belly="#EDE6FF")
    d += circ(256, 188, 94, "#B49EF0", INK, 12)
    for s2 in (-1, 1):
        d += path(f"M {256 + s2 * 80} 110 L {256 + s2 * 116} 44 L {256 + s2 * 40} 96 Z", "#B49EF0", INK, 8)
    d += eye(212, 184, 33, 37, look=3, fierce=1, iris="#B02FD0")
    d += eye(300, 184, 33, 37, look=3, fierce=1, iris="#B02FD0")
    d += path("M 216 224 Q 256 210 296 224 Q 256 238 216 224 Z", "#7E64B8", INK, 6)
    d += path("M 256 240 L 256 258", "none", "#7E64B8", 7)
    d += path("M 190 300 L 166 306 L 190 314", "none", "#7E64B8", 9)
    d += path("M 322 300 L 346 306 L 322 314", "none", "#7E64B8", 9)
    d += gem_orb(256, 320)
    d += sparkle(90, 232, 18)
    d += sparkle(424, 258, 14)
    return svg(d, defs)


def gem_orb(cx, cy):
    o = circ(cx, cy, 26, "#7A4FD8", INK, 7)
    o += circ(cx - 6, cy - 8, 8, "#C9A7FF", None, 0.9)
    return o


# =========================================================================
# 12. 뜨아거 계열
# =========================================================================
def _croc_head(cx=256, cy=196, r=88, col="#F03A3A", col_l="#FF6B6B", tooth=True):
    o = circ(cx, cy, r, col, INK, 12)
    o += ell(cx, cy + 30, r * 0.72, 44, "#FFF6E0", INK, 8)
    o += ell(cx, cy + 12, r * 0.44, 20, "#FFF6E0", None, 0)
    o += eye(cx - 42, cy - 12, 30, 34, look=3, iris="#FFB01F")
    o += eye(cx + 42, cy - 12, 30, 34, look=3, iris="#FFB01F")
    o += ell(cx - 18, cy + 22, 7, 6, "#8B3A0F", None, 0)
    o += ell(cx + 18, cy + 22, 7, 6, "#8B3A0F", None, 0)
    o += path(f"M {cx - 44} {cy + 44} Q {cx} {cy + 62} {cx + 44} {cy + 44}", "none", "#8B3A0F", 6)
    if tooth:
        o += path(f"M {cx - 34} {cy + 46} L {cx - 22} {cy + 58} L {cx - 10} {cy + 46} Z", "#FFFFFF", INK, 4)
        o += path(f"M {cx + 10} {cy + 46} L {cx + 22} {cy + 58} L {cx + 34} {cy + 46} Z", "#FFFFFF", INK, 4)
    o += ell(cx - 66, cy + 24, 18, 11, col_l, None, 0.7)
    o += ell(cx + 66, cy + 24, 18, 11, col_l, None, 0.7)
    return o


def fuecoco_1():
    d = ""
    d += chibi_body(256, 390, 150, 136, "#F03A3A", "#B01F1F", belly="#FFF6E0")
    d += em_flame(256, 108, 0.9)
    d += _croc_head(r=84, cy=204)
    return svg(d)


def fuecoco_2():
    d = ""
    d += chibi_body(256, 384, 164, 150, "#E02F2F", "#A01616", belly="#FFF6E0")
    # 해골 불꽃 모자
    d += em_flame(256, 92, 1.1)
    d += path("M 208 98 Q 256 74 304 98 Q 292 128 256 132 Q 220 128 208 98 Z", "#FFF6E0", INK, 9)
    d += ell(236, 102, 12, 14, "#2A1030", None, 0)
    d += ell(276, 102, 12, 14, "#2A1030", None, 0)
    d += path("M 244 118 L 268 118 L 264 128 L 248 128 Z", "#2A1030", None, 0)
    d += _croc_head(r=88, cy=206)
    return svg(d)


def fuecoco_3():
    defs = rg("fueGlow", [(0, "#FFE0D8", 0.92), (0.55, "#F03A3A", 0.32), (1, "#F03A3A", 0)])
    d = aura("", "fueGlow", mid="#FF8A6B")
    d += chibi_body(256, 372, 186, 170, "#C42424", "#7E1010", belly="#FFF6E0")
    # 등 위 불꽃 왕관
    d += em_flame(256, 88, 1.4)
    d += path("M 200 96 Q 256 68 312 96 Q 298 130 256 136 Q 214 130 200 96 Z", "#FFF6E0", INK, 10)
    d += ell(230, 100, 13, 15, "#2A1030", None, 0)
    d += ell(282, 100, 13, 15, "#2A1030", None, 0)
    d += path("M 238 118 L 274 118 L 270 130 L 242 130 Z", "#2A1030", None, 0)
    d += _croc_head(r=92, cy=212, col="#C42424", col_l="#FF6B6B")
    for s2 in (-1, 1):
        d += claws(256 + s2 * 64, 426, 3, "#FFFDF6")
    d += sparkle(96, 224, 16)
    d += sparkle(420, 252, 13)
    return svg(d, defs)


# =========================================================================
# 13. 나오하 계열
# =========================================================================
def _leaf_tuft(cx, cy, s=1.0, col="#57C42E"):
    o = path(f"M {cx} {cy + 20 * s} C {cx - 30 * s} {cy - 6 * s} {cx - 20 * s} {cy - 40 * s} {cx + 4 * s} {cy - 36 * s} "
             f"C {cx + 28 * s} {cy - 32 * s} {cx + 26 * s} {cy + 4 * s} {cx} {cy + 20 * s} Z", col, INK, 7)
    o += path(f"M {cx} {cy + 14 * s} L {cx + 4 * s} {cy - 28 * s}", "none", "#2C7309", 4)
    return o


def sprigatito_1():
    d = ""
    d += path("M 320 408 C 366 416 386 384 372 358 C 356 372 344 386 322 392 Z", "#57C42E", INK, 8)
    d += chibi_body(256, 384, 148, 136, "#7BD86E", "#3F9B3A", belly="#E0F7C8")
    d += circ(256, 198, 86, "#7BD86E", INK, 12)
    d += path("M 196 132 L 176 88 L 216 118 Z", "#7BD86E", INK, 7)
    d += path("M 316 132 L 336 88 L 296 118 Z", "#7BD86E", INK, 7)
    d += _leaf_tuft(256, 112, 1.0)
    d += eye(216, 196, 31, 35, look=3, iris="#57C42E")
    d += eye(296, 196, 31, 35, look=3, iris="#57C42E")
    d += path("M 226 232 Q 256 252 286 232", "none", "#2C5B1C", 6)
    d += ell(196, 230, 17, 10, "#3FAE2A", None, 0.5)
    d += ell(316, 230, 17, 10, "#3FAE2A", None, 0.5)
    return svg(d)


def sprigatito_2():
    d = ""
    d += path("M 318 404 C 372 414 394 376 376 348 C 358 366 344 382 320 388 Z", "#4FB322", INK, 8)
    d += chibi_body(256, 382, 158, 146, "#6BCB5A", "#378A32", belly="#E0F7C8")
    d += circ(256, 194, 88, "#6BCB5A", INK, 12)
    d += path("M 196 128 L 172 82 L 214 114 Z", "#6BCB5A", INK, 7)
    d += path("M 316 128 L 340 82 L 298 114 Z", "#6BCB5A", INK, 7)
    d += _leaf_tuft(256, 108, 1.1)
    # 어깨 꽃봉오리
    d += circ(318, 308, 26, "#F58AC0", INK, 7)
    d += circ(318, 308, 13, "#FFD93B", INK, 5)
    d += path("M 318 334 L 318 356", "none", "#2C7309", 6)
    d += eye(214, 192, 32, 36, look=3, iris="#57C42E")
    d += eye(298, 192, 32, 36, look=3, iris="#57C42E")
    d += path("M 224 228 Q 256 250 288 228 Q 282 242 256 244 Q 230 242 224 228 Z", "#2C1030", INK, 6)
    d += fang(236, 230, 11, 13, 1)
    d += fang(276, 230, 11, 13, 1)
    return svg(d)


def sprigatito_3():
    defs = rg("sprGlow", [(0, "#F0FFE8", 0.92), (0.55, "#57C42E", 0.32), (1, "#57C42E", 0)])
    d = aura("", "sprGlow", mid="#A2EA6E")
    # 망토
    d += path("M 196 320 C 140 366 118 440 126 502 C 168 476 200 446 220 404 Z", "#2C7309", INK, 11)
    d += path("M 316 320 C 372 366 394 440 386 502 C 344 476 312 446 292 404 Z", "#2C7309", INK, 11)
    d += chibi_body(256, 378, 168, 158, "#4FB322", "#2C7309", belly="#C8F0A8")
    d += circ(256, 190, 90, "#4FB322", INK, 12)
    # 가면
    d += path("M 180 176 Q 256 148 332 176 Q 320 200 256 206 Q 192 200 180 176 Z", "#20212B", INK, 7)
    d += eye(216, 186, 30, 34, look=3, fierce=1, iris="#57E02E")
    d += eye(296, 186, 30, 34, look=3, fierce=1, iris="#57E02E")
    d += path("M 224 224 Q 256 246 288 224 Q 282 238 256 240 Q 230 238 224 224 Z", "#2C1030", INK, 6)
    d += fang(236, 226, 12, 14, 1)
    d += fang(276, 226, 12, 14, 1)
    d += path("M 196 128 L 168 78 L 216 112 Z", "#4FB322", INK, 7)
    d += path("M 316 128 L 344 78 L 296 112 Z", "#4FB322", INK, 7)
    d += _leaf_tuft(256, 104, 1.15, "#4FB322")
    # 어깨 꽃
    for ang in range(0, 360, 60):
        a = math.radians(ang)
        d += ell(330 + 24 * math.cos(a), 316 + 24 * math.sin(a), 16, 12, "#F58AC0", INK, 5, rot=ang)
    d += circ(330, 316, 12, "#FFD93B", INK, 5)
    d += sparkle(96, 230, 18)
    d += sparkle(422, 258, 14)
    return svg(d, defs)


POKE = {
    "charmander": [charmander_1, charmander_2, charmander_3],
    "pikachu": [pikachu_1, pikachu_2, pikachu_3],
    "eevee": [eevee_1, eevee_2, eevee_3],
    "squirtle": [squirtle_1, squirtle_2, squirtle_3],
    "togepi": [togepi_1, togepi_2, togepi_3],
    "bulbasaur": [bulbasaur_1, bulbasaur_2, bulbasaur_3],
    "greninja": [greninja_1, greninja_2, greninja_3],
    "lucario": [lucario_1, lucario_2, lucario_3],
    "snorlax": [snorlax_1, snorlax_2, snorlax_3],
    "gengar": [gengar_1, gengar_2, gengar_3],
    "mewtwo": [mewtwo_1, mewtwo_2, mewtwo_3],
    "fuecoco": [fuecoco_1, fuecoco_2, fuecoco_3],
    "sprigatito": [sprigatito_1, sprigatito_2, sprigatito_3],
}


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    n = 0
    for fam, fns in POKE.items():
        for i, fn in enumerate(fns, start=1):
            with open(os.path.join(OUT, f"{fam}_{i}.svg"), "w", encoding="utf-8") as f:
                f.write(fn())
            n += 1
    print("wrote", n)
