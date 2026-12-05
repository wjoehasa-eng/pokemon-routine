#!/usr/bin/env python3
"""
v11.1 파트너 일러스트 생성기
- 굵은 진한 외곽선(#1e1b4b) + 고채도 원색 + 셀 셰이딩 하이라이트 그림체
- 5종 × 3단계 = 15장의 순수 SVG (외부 이미지 0)
"""
import math
import os

INK = "#1e1b4b"

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "partners")


# ---------------------------------------------------------------- primitives
def svg(body, defs="", zoom=None):
    if zoom and zoom != 1.0:
        body = f'<g transform="translate(256 288) scale({zoom}) translate(-256 -288)">\n{body}</g>\n'
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">\n'
        f"<defs>{defs}</defs>\n{body}\n</svg>\n"
    )


def lg(gid, stops, x1=0, y1=0, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def rg(gid, stops, cx=0.5, cy=0.5, r=0.5):
    s = ""
    for st in stops:
        o, c = st[0], st[1]
        a = st[2] if len(st) > 2 else None
        s += f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a is not None else "") + "/>"
    return f'<radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'


def path(d, fill="none", stroke=None, sw=0, op=None, extra=""):
    s = f'<path d="{d}" fill="{fill}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"'
    if op is not None:
        s += f' opacity="{op}"'
    if extra:
        s += " " + extra
    return s + "/>\n"


def circ(cx, cy, r, fill="none", stroke=None, sw=0, op=None):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}"'
    if op is not None:
        s += f' opacity="{op}"'
    return s + "/>\n"


def ell(cx, cy, rx, ry, fill="none", stroke=None, sw=0, rot=None, op=None):
    t = f' transform="rotate({rot} {cx} {cy})"' if rot is not None else ""
    s = f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}"'
    if op is not None:
        s += f' opacity="{op}"'
    return s + t + "/>\n"


def rect(x, y, w, h, rx=0, fill="none", stroke=None, sw=0, rot=None, op=None):
    t = f' transform="rotate({rot} {x + w / 2} {y + h / 2})"' if rot is not None else ""
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"'
    if op is not None:
        s += f' opacity="{op}"'
    return s + t + "/>\n"


def g(body, **attrs):
    a = " ".join(f'{k.rstrip("_").replace("_", "-")}="{v}"' for k, v in attrs.items() if v is not None)
    return f"<g {a}>\n{body}</g>\n"


def lin(x1, y1, x2, y2, color, w=8, op=None):
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"'
    if op is not None:
        s += f' opacity="{op}"'
    return s + "/>\n"


# ---------------------------------------------------------------- parts
def eye(cx, cy, rx, ry, iris="#FFB01F", iris_dark="#B85F06", look=0, fierce=0, sparkle=True):
    """큰 만화 눈: 흰자 + 색 홍채 + 큰 동공 + 2개 하이라이트"""
    o = ell(cx, cy, rx, ry, "#FFFDF6", INK, 7)
    ix = cx + look
    o += ell(ix, cy + ry * 0.12, rx * 0.62, ry * 0.70, iris, INK, 5)
    o += path(
        f"M {ix - rx * 0.58:.1f} {cy + ry * 0.16:.1f} A {rx * 0.60:.1f} {ry * 0.68:.1f} 0 0 0 {ix + rx * 0.58:.1f} {cy + ry * 0.16:.1f} Z",
        iris_dark, None, 0, 0.5,
    )
    o += ell(ix, cy + ry * 0.20, rx * 0.30, ry * 0.38, "#100E2C")
    if sparkle:
        o += ell(ix - rx * 0.26, cy - ry * 0.24, rx * 0.20, ry * 0.22, "#FFFFFF")
        o += circ(ix + rx * 0.26, cy + ry * 0.42, rx * 0.10, "#FFFFFF", None, 0, 0.9)
    if fierce:
        o += path(
            f"M {cx - rx * 1.12:.1f} {cy - ry * 0.72:.1f} L {cx + rx * 0.92:.1f} {cy - ry * 1.12:.1f} "
            f"L {cx + rx * 1.08:.1f} {cy - ry * 0.70:.1f} Z",
            "#3A2C6B", None, 0,
        )
    return g(o)


def fang(x, y, w=15, h=24, flip=1):
    return path(f"M {x - w / 2} {y} L {x + w / 2} {y} L {x} {y + h * flip} Z", "#FFFDF6", INK, 3)


def flame_wing(cx, cy, s=1.0, flip=1, hue="fire"):
    """불꽃 날개 — 부채꼴로 뻗은 4장의 불꽃 깃 (겹겹이 밝아지는 3레이어)"""
    if hue == "fire":
        outer, mid, core = "#FF3B1F", "#FF8A1E", "#FFD84A"
    elif hue == "ice":
        outer, mid, core = "#1667C8", "#35B9FF", "#DFFAFF"
    else:
        outer, mid, core = "#5B21C8", "#9B5CFF", "#E6D4FF"
    blades = [(-26, 1.00), (2, 0.96), (30, 0.84), (58, 0.68)]
    d = ""
    base = "M -20 4 C -34 -46 -30 -104 -4 -156 C 6 -108 22 -64 26 -16 C 18 2 -6 12 -20 4 Z"
    for layer, (col, st, sw) in enumerate([(outer, INK, 10), (mid, None, 0), (core, None, 0)]):
        k = [1.0, 0.74, 0.44][layer]
        dy = [0, 6, 14][layer]
        for ang, bs in blades:
            d += (
                f'<path d="{base}" fill="{col}"'
                + (f' stroke="{st}" stroke-width="{sw}" stroke-linejoin="round"' if st else "")
                + f' transform="translate({cx} {cy + dy}) scale({flip * s * bs * k:.3f} {s * bs * k:.3f}) rotate({ang})"'
                + "/>\n"
            )
    return d


def star(cx, cy, r, fill="#FFC93C", stroke=INK, sw=6, points=5, inner=0.45, rot=-90):
    pts = []
    for i in range(points * 2):
        ang = math.radians(rot + i * 180.0 / points)
        rr = r if i % 2 == 0 else r * inner
        pts.append(f"{cx + rr * math.cos(ang):.1f},{cy + rr * math.sin(ang):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>\n'


def jewel(cx, cy, r, color="#FF3D6E", light="#FFF2F6", sw=5):
    o = path(f"M {cx} {cy - r} L {cx + r * 0.8} {cy} L {cx} {cy + r} L {cx - r * 0.8} {cy} Z", color, INK, sw)
    o += path(
        f"M {cx} {cy - r * 0.66} L {cx + r * 0.4} {cy - r * 0.06} L {cx} {cy + r * 0.34} L {cx - r * 0.4} {cy - r * 0.06} Z",
        light, None, 0, 0.9,
    )
    return o


def crown(cx, cy, w=110, h=74, gold="#FFC93C", gold_dark="#C98A0C"):
    half = w / 2
    d = (
        f"M {cx - half} {cy + h * 0.55} L {cx - half} {cy - h * 0.30} "
        f"L {cx - half * 0.55} {cy + h * 0.10} L {cx - half * 0.26} {cy - h * 0.62} "
        f"L {cx} {cy + h * 0.02} L {cx + half * 0.26} {cy - h * 0.68} "
        f"L {cx + half * 0.55} {cy + h * 0.08} L {cx + half} {cy - h * 0.30} "
        f"L {cx + half} {cy + h * 0.55} Z"
    )
    o = path(d, gold, INK, 8)
    o += path(
        f"M {cx - half} {cy + h * 0.55} L {cx + half} {cy + h * 0.55} L {cx + half} {cy + h * 0.86} "
        f"L {cx - half} {cy + h * 0.86} Z", gold_dark, INK, 7,
    )
    o += path(f"M {cx - half * 0.7} {cy + h * 0.62} L {cx + half * 0.7} {cy + h * 0.62}", "none", "#FFE9A8", 5, 0.7)
    o += jewel(cx, cy + h * 0.40, 13)
    o += circ(cx - half * 0.62, cy + h * 0.38, 6, "#4FC3FF", INK, 3)
    o += circ(cx + half * 0.62, cy + h * 0.38, 6, "#4FC3FF", INK, 3)
    o += circ(cx - half, cy - h * 0.34, 8, gold, INK, 4)
    o += circ(cx + half, cy - h * 0.34, 8, gold, INK, 4)
    o += circ(cx - half * 0.26, cy - h * 0.68, 7, gold, INK, 4)
    o += circ(cx + half * 0.26, cy - h * 0.74, 7, gold, INK, 4)
    return g(o)



def flame_blade(bx, by, tx, ty, w, col, stroke=None, sw=0):
    L = math.hypot(tx - bx, ty - by)
    ang = math.degrees(math.atan2(ty - by, tx - bx))
    d = (
        f"M 0 0 C {L * 0.18:.1f} {-w:.1f} {L * 0.70:.1f} {-w * 0.62:.1f} {L:.1f} 0 "
        f"C {L * 0.70:.1f} {w * 0.62:.1f} {L * 0.18:.1f} {w:.1f} 0 0 Z"
    )
    return path(d, col, stroke, sw, extra=f'transform="translate({bx} {by}) rotate({ang:.1f})"')


def wing_fan(bx, by, tips, hue="fire", w=34):
    """밑동에서 여러 갈래로 뻗는 불꽃/결정 날개"""
    pals = {
        "fire": ["#FF3B1F", "#FF8A1E", "#FFD84A", "#FFF6C8"],
        "ice": ["#1667C8", "#35B9FF", "#B9F0FF", "#FFFFFF"],
        "bolt": ["#1B3BB8", "#3D7BFF", "#A8CFFF", "#FFFFFF"],
        "gold": ["#B87400", "#FFB020", "#FFD766", "#FFF6D0"],
    }
    outer, mid, light, core = pals[hue]
    o = ""
    for tx, ty in tips:
        o += flame_blade(bx, by, tx, ty, w, outer, INK, 9)
        o += flame_blade(bx, by, bx + (tx - bx) * 0.86, by + (ty - by) * 0.86, w * 0.66, mid)
        o += flame_blade(bx, by, bx + (tx - bx) * 0.62, by + (ty - by) * 0.62, w * 0.40, light)
        o += flame_blade(bx, by, bx + (tx - bx) * 0.40, by + (ty - by) * 0.40, w * 0.20, core)
    return o


# =========================================================================
# 공룡(티라노) 계열
# =========================================================================
GREEN = "#57C42E"
GREEN_D = "#2C7C17"
GREEN_L = "#86DE52"
GREEN_XL = "#B4F281"
CREAM = "#FFF3C7"
CREAM_D = "#E4C783"
GOLD = "#FFC93C"
GOLD_D = "#C98A0C"
STEEL = "#D9E2EE"
STEEL_D = "#93A2B8"
STEEL_L = "#F7FBFF"


def dino_head(fierce=False, dy=0, crown_on=False, zoom=1.0):
    """정면 꼬마 티라노 머리 — 넓은 주둥이 + 큰 눈 + 작은 등 가시"""
    o = ""
    # 등 가시 (머리 뒤)
    for x, y, s in ((352, 78, 15), (376, 116, 13)):
        o += path(f"M {x} {y} L {x + s * 1.5} {y - s * 1.8} L {x + s * 2.2} {y + s * 0.2} Z", GREEN_D, INK, 5)
    # 머리 본체
    o += path(
        "M 256 36 C 160 36 100 96 98 168 C 96 214 112 250 146 272 "
        "C 176 292 212 300 256 300 C 300 300 336 292 366 272 "
        "C 400 250 416 214 414 168 C 412 96 352 36 256 36 Z",
        GREEN, INK, 13,
    )
    # 이마 하이라이트
    o += path("M 158 96 C 176 72 204 58 234 54 C 208 66 186 82 176 110 Z", "#FFFFFF", None, 0, 0.18)
    o += path("M 356 258 C 392 240 406 208 408 174 C 416 220 392 262 356 274 Z", GREEN_D, None, 0, 0.28)
    # 주둥이 (밝은 초록 + 굵은 테두리)
    o += path(
        "M 146 196 C 146 182 158 174 176 174 L 336 174 C 354 174 366 182 366 196 "
        "L 366 252 C 366 284 320 300 256 300 C 192 300 146 284 146 252 Z",
        GREEN_XL, INK, 9,
    )
    o += path(
        "M 146 196 C 146 182 158 174 176 174 L 336 174 C 354 174 366 182 366 196 "
        "L 366 204 C 340 190 306 184 256 184 C 206 184 172 190 146 204 Z",
        "#CDF7A2", None, 0, 0.8,
    )
    # 콧구멍
    o += ell(214, 202, 11, 7, "#2E7317", INK, 4)
    o += ell(298, 202, 11, 7, "#2E7317", INK, 4)
    # 입 (넓은 미소)
    if fierce:
        o += path("M 182 226 Q 256 262 330 226 Q 322 288 256 294 Q 190 288 182 226 Z", "#6C1030", INK, 8)
        o += path("M 206 272 Q 256 300 306 272 Q 292 292 256 294 Q 220 292 206 272 Z", "#FF6287", None, 0)
        o += fang(198, 232, 16, 26, 1)
        o += fang(314, 232, 16, 26, 1)
        o += fang(240, 238, 12, 16, -1)
        o += fang(272, 238, 12, 16, -1)
    else:
        o += path("M 190 230 Q 256 268 322 230 Q 314 288 256 292 Q 198 288 190 230 Z", "#6C1030", INK, 8)
        o += path("M 210 272 Q 256 296 302 272 Q 288 290 256 292 Q 224 290 210 272 Z", "#FF6287", None, 0)
        o += fang(204, 236, 15, 22, 1)
        o += fang(308, 236, 15, 22, 1)
    # 볼터치
    o += ell(136, 208, 22, 14, "#FF6F8E", None, 0, 0.28)
    o += ell(376, 208, 22, 14, "#FF6F8E", None, 0, 0.28)
    # 눈
    o += eye(196, 138, 36, 42, look=4, fierce=fierce, iris="#FFB01F")
    o += eye(316, 138, 36, 42, look=4, fierce=fierce, iris="#FFB01F")
    # 눈썹 능선
    if fierce:
        o += path("M 152 100 L 240 118 L 238 132 L 150 114 Z", GREEN_D, INK, 5)
        o += path("M 360 100 L 272 118 L 274 132 L 362 114 Z", GREEN_D, INK, 5)
    else:
        o += path("M 156 104 Q 196 80 236 104 Q 196 94 156 104 Z", GREEN_D, INK, 4)
        o += path("M 356 104 Q 316 80 276 104 Q 316 94 356 104 Z", GREEN_D, INK, 4)
    if crown_on:
        o += crown(256, 26, 130, 86)
    if zoom != 1.0:
        o = g(o, transform=f"translate(256 168) scale({zoom}) translate(-256 -168)")
    return g(o, transform=f"translate(0 {dy})") if dy else o


def dino_body(dy=0):
    """정면 꼬마 몸통 — 오른쪽으로 살랑이는 꼬리"""
    o = ""
    # 꼬리
    o += path("M 326 368 C 384 386 442 374 484 342 C 494 334 502 346 494 354 C 466 404 400 430 332 418 Z", GREEN, INK, 11)
    o += path("M 350 392 C 402 398 444 382 474 356", "none", GREEN_D, 8, 0.35)
    for x, y, s2 in ((398, 376, 12), (434, 366, 11), (464, 354, 9)):
        o += path(f"M {x} {y} L {x + s2 * 0.6} {y - s2 * 1.6} L {x + s2 * 1.7} {y - s2 * 0.1} Z", GREEN_D, INK, 4)
    # 다리
    o += path("M 176 408 C 162 436 166 464 182 474 C 202 486 240 480 246 458 C 252 438 240 418 234 404 Z", GREEN, INK, 11)
    o += path("M 336 408 C 350 436 346 464 330 474 C 310 486 272 480 266 458 C 260 438 272 418 278 404 Z", GREEN, INK, 11)
    o += path("M 184 424 C 178 446 182 464 190 472", "none", GREEN_D, 7, 0.4)
    o += path("M 328 424 C 334 446 330 464 322 472", "none", GREEN_D, 7, 0.4)
    for x in (188, 214):
        o += ell(x, 476, 10, 12, "#FFFBEA", INK, 4)
    for x in (298, 324):
        o += ell(x, 476, 10, 12, "#FFFBEA", INK, 4)
    # 몸통
    o += path("M 256 250 C 176 250 148 318 152 372 C 156 420 196 444 256 444 C 316 444 356 420 360 372 C 364 318 336 250 256 250 Z", GREEN, INK, 12)
    # 배
    o += path("M 256 292 C 218 292 198 344 202 392 C 206 424 226 440 256 440 C 286 440 306 424 310 392 C 314 344 294 292 256 292 Z", CREAM, INK, 8)
    o += path("M 342 312 C 354 348 352 402 336 430", "none", GREEN_D, 9, 0.28)
    # 팔
    o += path("M 172 300 C 140 314 122 346 132 372 C 142 396 174 398 188 378 C 202 358 192 320 184 300 Z", GREEN, INK, 10)
    o += path("M 340 300 C 372 314 390 346 380 372 C 370 396 338 398 324 378 C 310 358 320 320 328 300 Z", GREEN, INK, 10)
    for x, y in ((128, 374), (144, 386)):
        o += ell(x, y, 8, 10, "#FFFBEA", INK, 4)
    for x, y in ((384, 374), (368, 386)):
        o += ell(x, y, 8, 10, "#FFFBEA", INK, 4)
    return g(o, transform=f"translate(0 {dy})") if dy else o


def tyranno_baby():
    return svg(dino_body() + dino_head())


def tyranno_fighter():
    d = dino_body()
    # 흉갑
    d += path("M 256 258 C 198 258 176 306 180 352 C 184 398 214 420 256 420 C 298 420 328 398 332 352 C 336 306 314 258 256 258 Z", STEEL, INK, 10)
    d += path("M 256 258 C 212 258 188 288 182 326 C 190 300 210 278 244 268 Z", STEEL_L, None, 0, 0.85)
    d += path("M 256 306 L 286 348 L 256 390 L 226 348 Z", GOLD, INK, 7)
    d += path("M 256 320 L 272 348 L 256 376 L 240 348 Z", "#FFF0A8", None, 0)
    d += path("M 186 372 Q 256 400 326 372", "none", GOLD_D, 8)
    d += rect(180, 400, 152, 24, 10, GOLD_D, INK, 8)
    d += rect(232, 396, 48, 32, 8, GOLD, INK, 7)
    d += circ(256, 412, 7, "#FF3D6E", INK, 3)
    # 어깨 가시 갑옷
    for s2 in (-1, 1):
        cx = 256 + s2 * 100
        d += path(
            f"M {cx - s2 * 34} 258 C {cx - s2 * 78} 252 {cx - s2 * 98} 290 {cx - s2 * 80} 322 "
            f"C {cx - s2 * 56} 348 {cx - s2 * 4} 334 {cx + s2 * 12} 302 Z", STEEL, INK, 11)
        d += path(
            f"M {cx - s2 * 40} 272 C {cx - s2 * 70} 274 {cx - s2 * 82} 296 {cx - s2 * 68} 314 "
            f"C {cx - s2 * 50} 330 {cx - s2 * 16} 320 {cx - s2 * 6} 298 Z", STEEL_L, None, 0, 0.6)
        d += path(f"M {cx - s2 * 28} 274 L {cx - s2 * 84} 226 L {cx - s2 * 62} 288 Z", STEEL_L, INK, 8)
        d += path(f"M {cx + s2 * 4} 278 L {cx - s2 * 42} 230 L {cx - s2 * 36} 292 Z", STEEL, INK, 8)
        d += circ(cx - s2 * 40, 302, 10, GOLD, INK, 5)
    # 건틀릿
    d += path("M 172 316 C 142 330 128 360 138 384 C 148 404 180 404 192 384 C 204 364 194 330 186 316 Z", STEEL, INK, 11)
    d += path("M 340 316 C 370 330 384 360 374 384 C 364 404 332 404 320 384 C 308 364 318 330 326 316 Z", STEEL, INK, 11)
    d += path("M 132 372 C 148 366 166 370 178 380 C 176 396 164 404 150 402 C 136 400 128 388 132 372 Z", STEEL_D, INK, 7)
    d += path("M 380 372 C 364 366 346 370 334 380 C 336 396 348 404 362 402 C 376 400 384 388 380 372 Z", STEEL_D, INK, 7)
    # 머리
    d += dino_head(fierce=True, dy=18, zoom=0.94)
    for x, y, tx, ty, bx in ((256, 58, 256, 14, 288), (214, 68, 196, 26, 244), (298, 68, 316, 26, 268)):
        d += path(f"M {x} {y} L {tx} {ty} L {bx} {y + 6} Z", GOLD, INK, 7)
    # 방패 (왼쪽 어깨 앞)
    d += path("M 62 292 C 106 278 150 282 180 302 C 184 368 160 424 122 454 C 84 424 58 368 64 302 Z", STEEL, INK, 12)
    d += path("M 78 302 C 110 290 142 292 162 306 C 164 358 146 406 120 432 C 94 406 70 358 78 306 Z", STEEL_D, INK, 7)
    d += star(120, 342, 46, GOLD, INK, 7)
    d += star(120, 342, 23, "#FFF3B8", None, 0)
    d += circ(120, 298, 8, "#FF3D6E", INK, 4)
    d += circ(92, 342, 6, STEEL_L, INK, 4)
    d += circ(148, 342, 6, STEEL_L, INK, 4)
    return svg(d)


def tyranno_king():
    defs = rg("kingGlow", [(0, "#FFF3B8", 0.9), (0.55, "#FFC93C", 0.30), (1, "#FFC93C", 0)])
    d = ""
    d += circ(256, 260, 250, "url(#kingGlow)")
    for i in range(16):
        a = math.radians(i * 22.5 + 8)
        d += lin(
            round(256 + 140 * math.cos(a), 1), round(260 + 140 * math.sin(a), 1),
            round(256 + 252 * math.cos(a), 1), round(260 + 252 * math.sin(a), 1),
            "#FFD75E", 9, 0.28,
        )
    # 망토
    d += path("M 206 300 C 146 342 118 412 126 488 C 166 462 196 434 216 396 Z", "#D91E36", INK, 11)
    d += path("M 346 300 C 402 344 424 414 418 488 C 382 462 356 434 338 396 Z", "#D91E36", INK, 11)
    d += path("M 206 300 C 158 346 136 408 138 470 C 158 442 176 414 188 380 Z", "#FF4A5E", None, 0, 0.5)
    d += path("M 346 300 C 392 348 410 408 408 468 C 388 440 374 414 358 380 Z", "#FF4A5E", None, 0, 0.5)
    # 불꽃 날개
    d += wing_fan(212, 352, [(14, 206), (60, 112), (132, 46), (4, 306)], w=66)
    d += wing_fan(300, 352, [(498, 206), (452, 112), (380, 46), (508, 306)], w=66)
    d += dino_body(dy=28)
    # 황금 흉갑
    d += path("M 256 286 C 198 286 176 332 180 378 C 184 424 214 446 256 446 C 298 446 328 424 332 378 C 336 332 314 286 256 286 Z", GOLD, INK, 10)
    d += path("M 256 286 C 214 286 190 314 183 350 C 192 322 212 298 246 290 Z", "#FFF0A8", None, 0, 0.9)
    d += path("M 256 330 L 288 372 L 256 412 L 224 372 Z", "#FF2E63", INK, 7)
    d += path("M 256 344 L 274 372 L 256 400 L 238 372 Z", "#FFB3C8", None, 0)
    d += path("M 188 396 Q 256 424 324 396", "none", GOLD_D, 9)
    d += path("M 186 412 Q 256 440 326 412", "none", "#FFF0A8", 7)
    # 어깨
    for s2 in (-1, 1):
        cx = 256 + s2 * 102
        d += path(
            f"M {cx - s2 * 32} 284 C {cx - s2 * 78} 278 {cx - s2 * 98} 316 {cx - s2 * 80} 348 "
            f"C {cx - s2 * 56} 374 {cx - s2 * 4} 358 {cx + s2 * 12} 328 Z", GOLD, INK, 11)
        d += path(
            f"M {cx - s2 * 38} 298 C {cx - s2 * 70} 300 {cx - s2 * 82} 320 {cx - s2 * 68} 338 "
            f"C {cx - s2 * 50} 352 {cx - s2 * 18} 342 {cx - s2 * 8} 322 Z", "#FFF0A8", None, 0, 0.7)
        d += path(f"M {cx - s2 * 26} 300 L {cx - s2 * 86} 248 L {cx - s2 * 62} 316 Z", "#FFE066", INK, 8)
        d += path(f"M {cx + s2 * 4} 304 L {cx - s2 * 42} 254 L {cx - s2 * 36} 322 Z", GOLD, INK, 8)
        d += jewel(cx - s2 * 40, 328, 11, "#FF2E63")
    # 머리 + 왕관
    d += dino_head(dy=44, zoom=0.86)
    d += crown(256, 74, 126, 86)
    # 앞팔 + 대검
    d += path("M 340 344 C 370 356 382 384 372 406 C 362 426 334 426 322 410 C 310 392 318 360 328 344 Z", GOLD, INK, 10)
    d += g(
        path("M 386 416 L 418 200 L 442 184 L 450 210 L 418 422 Z", "#EAF4FF", INK, 10)
        + path("M 398 414 L 422 214 L 436 204 L 432 230 L 410 418 Z", "#FFFFFF", None, 0, 0.85)
        + path("M 378 412 L 446 434", "none", GOLD_D, 18)
        + path("M 378 412 L 446 434", "none", GOLD, 10)
        + rect(402, 422, 24, 44, 8, GOLD_D, INK, 8)
        + jewel(414, 442, 12, "#FF2E63")
    )
    # 보석 방패
    d += path("M 56 312 C 100 298 144 302 174 322 C 178 388 154 442 116 472 C 78 442 50 388 56 322 Z", GOLD, INK, 12)
    d += path("M 72 322 C 104 310 136 312 156 326 C 158 378 140 424 116 450 C 90 424 64 378 72 326 Z", "#FFF0A8", INK, 7)
    d += path("M 116 342 L 152 382 L 116 440 L 80 382 Z", "#3EC9FF", INK, 7)
    d += path("M 116 356 L 136 382 L 116 418 L 96 382 Z", "#DFF8FF", None, 0, 0.9)
    d += circ(116, 318, 8, "#FF3D6E", INK, 4)
    return svg(d, defs)



    for k, v in files.items():
        with open(os.path.join(OUT, k + ".svg"), "w", encoding="utf-8") as f:
            f.write(v)
    print("wrote", len(files))


# =========================================================================
# 차량 공용 파츠
# =========================================================================
def wheel(cx, cy, r=40, rim="#E7C33C", rim_d="#A87400", tire="#2A2E3A"):
    o = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{tire}" stroke="{INK}" stroke-width="10"/>\n'
    o += f'<circle cx="{cx}" cy="{cy}" r="{r * 0.60:.1f}" fill="{rim}" stroke="{INK}" stroke-width="7"/>\n'
    o += f'<circle cx="{cx}" cy="{cy}" r="{r * 0.28:.1f}" fill="{rim_d}" stroke="{INK}" stroke-width="5"/>\n'
    for k in range(5):
        a = math.radians(k * 72)
        o += circ(round(cx + r * 0.43 * math.cos(a), 1), round(cy + r * 0.43 * math.sin(a), 1), r * 0.07, "#FFFFFF", None, 0, 0.65)
    o += path(f"M {cx - r * 0.52:.1f} {cy - r * 0.52:.1f} A {r * 0.74:.1f} {r * 0.74:.1f} 0 0 1 {cx - r * 0.10:.1f} {cy - r * 0.72:.1f}", "none", "#FFFFFF", 6, 0.45)
    return o


def face_window(x, y, w, h, mood="happy", rim="#2C6FA8", glass="#9CE4FF", glass_d="#4FA8DC"):
    """앞유리 얼굴 — 큰 눈 + 미소"""
    o = rect(x, y, w, h, min(w, h) * 0.22, glass, INK, 9)
    o += path(f"M {x + 6} {y + 10} Q {x + w * 0.5} {y + 4} {x + w - 6} {y + 10} L {x + w - 6} {y + h * 0.30} Q {x + w * 0.5} {y + h * 0.22} {x + 6} {y + h * 0.34} Z", glass_d, None, 0, 0.55)
    o += path(f"M {x + 10} {y + h - 8} L {x + w * 0.32} {y + h - 8}", "none", "#FFFFFF", 7, 0.6)
    cx1 = x + w * 0.30
    cx2 = x + w * 0.70
    cy = y + h * 0.46
    r = min(w * 0.20, h * 0.30)
    if mood == "fierce":
        o += eye(cx1, cy, r, r * 1.12, look=r * 0.10, fierce=1)
        o += eye(cx2, cy, r, r * 1.12, look=r * 0.10, fierce=1)
        o += path(f"M {x + w * 0.36} {y + h * 0.80} Q {x + w * 0.5} {y + h * 0.90} {x + w * 0.64} {y + h * 0.80} Z", "#7A1030", INK, 4)
    else:
        o += eye(cx1, cy, r, r * 1.12, look=r * 0.12)
        o += eye(cx2, cy, r, r * 1.12, look=r * 0.12)
        o += path(f"M {x + w * 0.36} {y + h * 0.78} Q {x + w * 0.5} {y + h * 1.02} {x + w * 0.64} {y + h * 0.78} Q {x + w * 0.5} {y + h * 0.88} {x + w * 0.36} {y + h * 0.78} Z", "#7A1030", INK, 4)
    return o


def lightbar(x, y, w=90, h=22):
    o = rect(x, y, w, h, 8, "#E8EEF7", INK, 6)
    o += rect(x + 6, y + 4, w * 0.44, h - 8, 5, "#FF3B4E", None, 0)
    o += rect(x + w * 0.52, y + 4, w * 0.42, h - 8, 5, "#2F7BFF", None, 0)
    return o


def hazard(x, y, w, h, color1="#FFC93C", color2="#2A2E3A", stripes=6):
    """경고 스트라이프 띠"""
    o = rect(x, y, w, h, 4, color1, INK, 5)
    step = w / stripes
    for i in range(stripes):
        if i % 2 == 0:
            o += path(f"M {x + i * step + 4} {y + h - 3} L {x + i * step + step * 0.7} {y + 3} L {x + (i + 1) * step + step * 0.1} {y + 3} L {x + i * step + 4 + step * 0.4} {y + h - 3} Z", color2, None, 0)
    return o


# =========================================================================
# 2. 포크레인 / 굴착기 계열
# =========================================================================
ORANGE = "#FF9423"
ORANGE_D = "#D05E06"
ORANGE_L = "#FFC169"
BLUE_GLASS = "#9CE4FF"
TRACK = "#2A2E3A"
TRACK_L = "#4A5062"


def track_assembly(x, y, w, h, wheels=4):
    o = rect(x, y, w, h, h / 2, TRACK, INK, 11)
    o += rect(x + 10, y + 12, w - 20, h - 26, (h - 26) / 2, TRACK_L, None, 0, 0.0)
    o += rect(x + 12, y + 10, w - 24, h * 0.30, 10, "#454B5C", None, 0, 0.9)
    step = (w - 60) / max(1, wheels - 1)
    for i in range(wheels):
        o += circ(x + 30 + i * step, y + h * 0.56, h * 0.18, "#7A8497", INK, 5)
    for i in range(int(w / 26)):
        o += path(f"M {x + 14 + i * 26} {y + h - 4} L {x + 22 + i * 26} {y + h - 12}", "none", "#5A6072", 4, 0.7)
    return o


def mecha_shell(c_main, c_dark, c_light, trim, emblem, wing_hue="fire", cape="#D91E36", leg_extra=""):
    """3단계 로봇 공용 몸체 — 다리·몸통·어깨·양팔 (머리와 무기는 각자)"""
    d = ""
    # 날개
    d += wing_fan(202, 352, [(6, 178), (58, 84), (128, 18), (0, 286)], w=48, hue=wing_hue)
    d += wing_fan(310, 352, [(506, 178), (454, 84), (384, 18), (512, 286)], w=48, hue=wing_hue)
    # 망토
    d += path("M 196 250 C 138 300 112 380 120 470 C 158 444 188 414 208 376 Z", cape, INK, 11)
    d += path("M 316 250 C 374 300 400 380 392 470 C 354 444 324 414 304 376 Z", cape, INK, 11)
    d += path("M 196 250 C 150 302 128 376 132 448 C 152 418 170 388 184 350 Z", "#FFFFFF", None, 0, 0.20)
    d += path("M 316 250 C 362 302 384 376 380 448 C 360 418 342 388 328 350 Z", "#FFFFFF", None, 0, 0.20)
    # 다리
    for s in (-1, 1):
        cx = 256 + s * 52
        d += path(f"M {cx - s * 40} 316 L {cx + s * 40} 316 L {cx + s * 36} 392 L {cx - s * 36} 392 Z", c_main, INK, 11)
        d += path(f"M {cx - s * 40} 330 L {cx + s * 40} 330 L {cx + s * 38} 352 L {cx - s * 38} 352 Z", c_dark, INK, 6)
        d += path(f"M {cx - s * 34} 390 L {cx + s * 34} 390 L {cx + s * 30} 452 L {cx - s * 30} 452 Z", c_main, INK, 11)
        d += path(f"M {cx - s * 34} 400 L {cx + s * 34} 400 L {cx + s * 33} 418 L {cx - s * 33} 418 Z", trim, INK, 5)
        d += jewel(cx, 436, 13, "#FF2E63")
        d += path(f"M {cx - s * 50} 448 Q {cx} 432 {cx + s * 50} 448 L {cx + s * 50} 470 Q {cx} 486 {cx - s * 50} 470 Z", trim, INK, 10)
        d += path(f"M {cx - s * 44} 456 Q {cx} 444 {cx + s * 44} 456", "none", "#FFFFFF", 6, 0.35)
    d += leg_extra
    # 몸통
    d += path("M 256 196 C 208 196 186 226 182 272 C 178 316 196 350 232 356 L 280 356 C 316 350 334 316 330 272 C 326 226 304 196 256 196 Z", c_main, INK, 12)
    d += path("M 256 208 C 218 208 200 234 196 272 C 192 306 206 334 232 342 L 280 342 C 306 334 320 306 316 272 C 312 234 294 208 256 208 Z", c_dark, INK, 7)
    d += path("M 256 212 C 224 212 206 236 200 268 C 208 244 226 226 250 218 Z", c_light, None, 0, 0.8)
    # 가슴 엠블럼
    d += path("M 256 240 L 292 286 L 256 336 L 220 286 Z", trim, INK, 7)
    d += emblem
    d += path("M 196 336 Q 256 364 316 336", "none", trim, 7, 0.9)
    # 어깨 갑옷
    for s in (-1, 1):
        cx = 256 + s * 108
        d += path(
            f"M {cx - s * 34} 206 C {cx - s * 84} 198 {cx - s * 106} 240 {cx - s * 84} 278 "
            f"C {cx - s * 58} 310 {cx - s * 4} 292 {cx + s * 14} 256 Z", c_main, INK, 11)
        d += path(
            f"M {cx - s * 40} 222 C {cx - s * 76} 226 {cx - s * 88} 250 {cx - s * 72} 270 "
            f"C {cx - s * 52} 288 {cx - s * 16} 276 {cx - s * 6} 254 Z", c_light, None, 0, 0.65)
        d += path(f"M {cx - s * 28} 224 L {cx - s * 92} 168 L {cx - s * 66} 238 Z", trim, INK, 8)
        d += path(f"M {cx + s * 6} 228 L {cx - s * 44} 174 L {cx - s * 38} 242 Z", c_main, INK, 8)
        d += jewel(cx - s * 44, 252, 12, "#FF2E63")
    # 팔
    for s in (-1, 1):
        cx = 256 + s * 130
        d += path(f"M {cx - s * 30} 286 L {cx + s * 26} 286 L {cx + s * 22} 344 L {cx - s * 26} 344 Z", c_main, INK, 10)
        d += path(f"M {cx - s * 34} 340 L {cx + s * 24} 340 L {cx + s * 20} 398 L {cx - s * 30} 398 Z", c_dark, INK, 10)
        d += path(f"M {cx - s * 32} 352 L {cx + s * 22} 352 L {cx + s * 20} 368 L {cx - s * 30} 368 Z", trim, INK, 5)
    return d


# ---------------------------------------------------------------- 엠블럼
def em_drill(cx=256, cy=290, s=1.0):
    o = path(f"M {cx} {cy - 26 * s} L {cx + 22 * s} {cy} L {cx} {cy + 26 * s} L {cx - 22 * s} {cy} Z", "#EAF4FF", INK, 5)
    o += path(f"M {cx} {cy - 16 * s} L {cx + 12 * s} {cy} L {cx} {cy + 16 * s} L {cx - 12 * s} {cy} Z", "#9AA8BD", None, 0)
    return o


def em_crystal(cx=256, cy=290, s=1.0):
    o = path(f"M {cx} {cy - 30 * s} L {cx + 22 * s} {cy - 2 * s} L {cx} {cy + 30 * s} L {cx - 22 * s} {cy - 2 * s} Z", "#3EC9FF", INK, 5)
    o += path(f"M {cx} {cy - 20 * s} L {cx + 10 * s} {cy - 2 * s} L {cx} {cy + 14 * s} L {cx - 10 * s} {cy - 2 * s} Z", "#DFF8FF", None, 0)
    return o


def em_flame(cx=256, cy=292, s=1.0):
    o = ""
    o += path(f"M {cx} {cy - 32 * s} C {cx + 16 * s} {cy - 12 * s} {cx + 24 * s} {cy + 2 * s} {cx + 14 * s} {cy + 18 * s} "
              f"C {cx + 6 * s} {cy + 30 * s} {cx - 8 * s} {cy + 30 * s} {cx - 14 * s} {cy + 18 * s} "
              f"C {cx - 24 * s} {cy + 2 * s} {cx - 14 * s} {cy - 12 * s} {cx} {cy - 32 * s} Z", "#FF3B1F", INK, 5)
    o += path(f"M {cx} {cy - 12 * s} C {cx + 8 * s} {cy} {cx + 10 * s} {cy + 8 * s} {cx + 4 * s} {cy + 18 * s} "
              f"C {cx} {cy + 24 * s} {cx - 6 * s} {cy + 22 * s} {cx - 8 * s} {cy + 14 * s} "
              f"C {cx - 10 * s} {cy + 4 * s} {cx - 4 * s} {cy - 2 * s} {cx} {cy - 12 * s} Z", "#FFD84A", None, 0)
    return o


def em_star(cx=256, cy=292, s=1.0):
    return star(cx, cy, 28 * s, GOLD, INK, 5) + star(cx, cy, 14 * s, "#FFF3B8", None, 0)


def mecha_head(c_main, c_light, trim, mood="happy", crown_on=True, crest=None):
    o = ""
    _o0 = True
    o += path("M 256 70 C 212 70 192 92 192 124 L 192 178 C 192 200 212 212 256 212 C 300 212 320 200 320 178 L 320 124 C 320 92 300 70 256 70 Z", c_main, INK, 12)
    o += path("M 218 84 C 232 76 248 72 262 72 C 240 78 226 86 218 100 Z", c_light, None, 0, 0.8)
    o += face_window(212, 100, 88, 80, mood=mood)
    o += path("M 192 136 L 168 128 L 168 168 L 192 176 Z", trim, INK, 7)
    o += path("M 320 136 L 344 128 L 344 168 L 320 176 Z", trim, INK, 7)
    if crown_on:
        o += crown(256, 78, 120, 78)
    if crest == "flame":
        o += em_flame(186, 96, 0.5)
        o += em_flame(326, 96, 0.5)
    return g(o, transform="translate(256 142) scale(1.12) translate(-256 -142)")


# =========================================================================
# 2. 포크레인 / 굴착기 계열
# =========================================================================
def excavator_baby():
    d = ""
    # 붐 + 암
    d += path("M 176 350 L 120 226 L 86 240 L 142 366 Z", ORANGE, INK, 10)
    d += path("M 118 234 L 62 292 L 88 316 L 134 258 Z", ORANGE, INK, 10)
    d += circ(118, 232, 16, ORANGE_L, INK, 6)
    # 버킷
    d += path("M 66 288 Q 34 306 38 344 L 92 348 Q 98 310 78 290 Z", "#C9D6E8", INK, 8)
    for i, (x, y) in enumerate(((44, 344), (60, 348), (78, 348))):
        d += path(f"M {x} {y} L {x + 6} {y + 14} L {x + 13} {y} Z", "#8C9BB0", INK, 4)
    # 궤도
    d += track_assembly(114, 390, 252, 80, 4)
    # 차체
    d += path("M 150 302 L 348 302 Q 364 304 364 322 L 364 384 Q 364 398 346 398 L 166 398 Q 150 398 150 384 Z", ORANGE, INK, 11)
    d += rect(310, 306, 50, 90, 8, ORANGE_D, INK, 6)
    d += hazard(160, 366, 148, 24)
    d += circ(178, 320, 7, "#FFE066", INK, 4)
    d += circ(206, 320, 7, "#FFE066", INK, 4)
    # 캡
    d += path("M 232 302 L 232 208 Q 232 188 254 188 L 336 188 Q 354 188 354 208 L 354 302 Z", ORANGE, INK, 11)
    d += face_window(244, 204, 96, 88)
    # 배기관
    d += rect(342, 258, 16, 34, 5, "#4A5062", INK, 5)
    d += rect(338, 250, 24, 12, 4, "#8C9BB0", INK, 4)
    return svg(d)


def excavator_mid():
    d = ""
    # 붐 (강화)
    d += path("M 200 356 L 138 234 L 100 250 L 160 374 Z", ORANGE_D, INK, 11)
    d += path("M 138 240 L 92 300 L 118 328 L 158 262 Z", ORANGE_D, INK, 10)
    d += circ(138, 240, 18, "#8C9BB0", INK, 6)
    d += circ(104, 300, 15, "#8C9BB0", INK, 5)
    # 드릴 (왼쪽으로 뻗은 나선 원뿔)
    d += path("M 128 266 L 128 330 L 66 316 L 26 298 L 66 280 Z", "#C9D6E8", INK, 10)
    d += path("M 128 274 L 70 288 L 70 306 L 128 322 Z", "#EAF4FF", None, 0, 0.55)
    for i in range(4):
        t = i / 4.0
        x = 118 - i * 24
        d += path(f"M {x} {270 + i * 6} L {x - 14} {320 - i * 6}", "none", "#7D8CA3", 6, 0.9)
    d += path("M 26 298 L 44 292 L 44 304 Z", "#8C9BB0", INK, 5)
    # 궤도
    d += track_assembly(96, 388, 320, 82, 5)
    # 차체
    d += path("M 130 288 L 372 288 Q 392 292 392 312 L 392 382 Q 392 398 372 398 L 150 398 Q 130 398 130 382 Z", ORANGE, INK, 11)
    d += rect(330, 292, 58, 96, 8, ORANGE_D, INK, 6)
    d += hazard(142, 364, 176, 26)
    d += rect(140, 300, 60, 12, 4, "#FFE066", INK, 4)
    # 옆 방패 원판
    d += circ(352, 320, 58, "#3A4457", INK, 10)
    d += circ(352, 320, 42, ORANGE, INK, 6)
    d += circ(352, 320, 20, "#FFE066", INK, 5)
    d += circ(352, 320, 8, "#3A4457", INK, 4)
    # 캡
    d += path("M 224 288 L 224 180 Q 224 158 248 158 L 344 158 Q 366 158 366 180 L 366 288 Z", ORANGE, INK, 11)
    d += face_window(238, 176, 104, 94, mood="fierce")
    d += rect(214, 262, 22, 26, 6, "#8C9BB0", INK, 5)
    # 배기 스택
    d += rect(356, 214, 15, 56, 5, "#4A5062", INK, 5)
    d += rect(348, 204, 31, 14, 4, "#8C9BB0", INK, 4)
    return svg(d)


def excavator_king():
    d = ""
    d += mecha_shell(ORANGE, ORANGE_D, ORANGE_L, GOLD, em_drill(), wing_hue="fire", cape="#D91E36")
    # 머리
    d += mecha_head(ORANGE, ORANGE_L, GOLD)
    # 왼팔 드릴
    d += path("M 118 300 L 66 286 C 46 282 44 306 62 314 L 112 330 Z", "#C9D6E8", INK, 9)
    for i in range(4):
        x = 70 + i * 13
        d += path(f"M {x} {292 + i * 4} L {x + 7} {308 + i * 4}", "none", "#7D8CA3", 5, 0.9)
    d += path("M 66 286 C 48 284 42 300 54 308 C 56 296 60 292 68 292 Z", "#EAF4FF", INK, 6)
    # 오른팔 버킷 주먹
    d += path("M 356 372 Q 392 372 400 400 L 398 428 L 352 428 Q 340 400 356 372 Z", "#C9D6E8", INK, 9)
    for x in (362, 380, 396):
        d += path(f"M {x} 428 L {x + 4} 444 L {x + 10} 428 Z", "#8C9BB0", INK, 4)
    # 어깨 위 드릴 액세서리
    d += path("M 380 190 L 418 150 L 430 174 L 396 210 Z", "#EAF4FF", INK, 7)
    return svg(d)





# =========================================================================
# 차량 공용 파츠
# =========================================================================
def wheel(cx, cy, r=40, rim="#E7C33C", rim_d="#A87400", tire="#2A2E3A"):
    o = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{tire}" stroke="{INK}" stroke-width="10"/>\n'
    o += f'<circle cx="{cx}" cy="{cy}" r="{r * 0.60:.1f}" fill="{rim}" stroke="{INK}" stroke-width="7"/>\n'
    o += f'<circle cx="{cx}" cy="{cy}" r="{r * 0.28:.1f}" fill="{rim_d}" stroke="{INK}" stroke-width="5"/>\n'
    for k in range(5):
        a = math.radians(k * 72)
        o += circ(round(cx + r * 0.43 * math.cos(a), 1), round(cy + r * 0.43 * math.sin(a), 1), r * 0.07, "#FFFFFF", None, 0, 0.65)
    o += path(f"M {cx - r * 0.52:.1f} {cy - r * 0.52:.1f} A {r * 0.74:.1f} {r * 0.74:.1f} 0 0 1 {cx - r * 0.10:.1f} {cy - r * 0.72:.1f}", "none", "#FFFFFF", 6, 0.45)
    return o


def face_window(x, y, w, h, mood="happy", rim="#2C6FA8", glass="#9CE4FF", glass_d="#4FA8DC"):
    """앞유리 얼굴 — 큰 눈 + 미소"""
    o = rect(x, y, w, h, min(w, h) * 0.22, glass, INK, 9)
    o += path(f"M {x + 6} {y + 10} Q {x + w * 0.5} {y + 4} {x + w - 6} {y + 10} L {x + w - 6} {y + h * 0.30} Q {x + w * 0.5} {y + h * 0.22} {x + 6} {y + h * 0.34} Z", glass_d, None, 0, 0.55)
    o += path(f"M {x + 10} {y + h - 8} L {x + w * 0.32} {y + h - 8}", "none", "#FFFFFF", 7, 0.6)
    cx1 = x + w * 0.30
    cx2 = x + w * 0.70
    cy = y + h * 0.46
    r = min(w * 0.20, h * 0.30)
    if mood == "fierce":
        o += eye(cx1, cy, r, r * 1.12, look=r * 0.10, fierce=1)
        o += eye(cx2, cy, r, r * 1.12, look=r * 0.10, fierce=1)
        o += path(f"M {x + w * 0.36} {y + h * 0.80} Q {x + w * 0.5} {y + h * 0.90} {x + w * 0.64} {y + h * 0.80} Z", "#7A1030", INK, 4)
    else:
        o += eye(cx1, cy, r, r * 1.12, look=r * 0.12)
        o += eye(cx2, cy, r, r * 1.12, look=r * 0.12)
        o += path(f"M {x + w * 0.36} {y + h * 0.78} Q {x + w * 0.5} {y + h * 1.02} {x + w * 0.64} {y + h * 0.78} Q {x + w * 0.5} {y + h * 0.88} {x + w * 0.36} {y + h * 0.78} Z", "#7A1030", INK, 4)
    return o


def lightbar(x, y, w=90, h=22):
    o = rect(x, y, w, h, 8, "#E8EEF7", INK, 6)
    o += rect(x + 6, y + 4, w * 0.44, h - 8, 5, "#FF3B4E", None, 0)
    o += rect(x + w * 0.52, y + 4, w * 0.42, h - 8, 5, "#2F7BFF", None, 0)
    return o


def hazard(x, y, w, h, color1="#FFC93C", color2="#2A2E3A", stripes=6):
    """경고 스트라이프 띠"""
    o = rect(x, y, w, h, 4, color1, INK, 5)
    step = w / stripes
    for i in range(stripes):
        if i % 2 == 0:
            o += path(f"M {x + i * step + 4} {y + h - 3} L {x + i * step + step * 0.7} {y + 3} L {x + (i + 1) * step + step * 0.1} {y + 3} L {x + i * step + 4 + step * 0.4} {y + h - 3} Z", color2, None, 0)
    return o


# =========================================================================
# 2. 포크레인 / 굴착기 계열
# =========================================================================
ORANGE = "#FF9423"
ORANGE_D = "#D05E06"
ORANGE_L = "#FFC169"
BLUE_GLASS = "#9CE4FF"
TRACK = "#2A2E3A"
TRACK_L = "#4A5062"


def track_assembly(x, y, w, h, wheels=4):
    o = rect(x, y, w, h, h / 2, TRACK, INK, 11)
    o += rect(x + 10, y + 12, w - 20, h - 26, (h - 26) / 2, TRACK_L, None, 0, 0.0)
    o += rect(x + 12, y + 10, w - 24, h * 0.30, 10, "#454B5C", None, 0, 0.9)
    step = (w - 60) / max(1, wheels - 1)
    for i in range(wheels):
        o += circ(x + 30 + i * step, y + h * 0.56, h * 0.18, "#7A8497", INK, 5)
    for i in range(int(w / 26)):
        o += path(f"M {x + 14 + i * 26} {y + h - 4} L {x + 22 + i * 26} {y + h - 12}", "none", "#5A6072", 4, 0.7)
    return o


def mecha_shell(c_main, c_dark, c_light, trim, emblem, wing_hue="fire", cape="#D91E36", leg_extra=""):
    """3단계 로봇 공용 몸체 — 다리·몸통·어깨·양팔 (머리와 무기는 각자)"""
    d = ""
    # 날개
    d += wing_fan(202, 352, [(6, 178), (58, 84), (128, 18), (0, 286)], w=48, hue=wing_hue)
    d += wing_fan(310, 352, [(506, 178), (454, 84), (384, 18), (512, 286)], w=48, hue=wing_hue)
    # 망토
    d += path("M 196 250 C 138 300 112 380 120 470 C 158 444 188 414 208 376 Z", cape, INK, 11)
    d += path("M 316 250 C 374 300 400 380 392 470 C 354 444 324 414 304 376 Z", cape, INK, 11)
    d += path("M 196 250 C 150 302 128 376 132 448 C 152 418 170 388 184 350 Z", "#FFFFFF", None, 0, 0.20)
    d += path("M 316 250 C 362 302 384 376 380 448 C 360 418 342 388 328 350 Z", "#FFFFFF", None, 0, 0.20)
    # 다리
    for s in (-1, 1):
        cx = 256 + s * 52
        d += path(f"M {cx - s * 40} 316 L {cx + s * 40} 316 L {cx + s * 36} 392 L {cx - s * 36} 392 Z", c_main, INK, 11)
        d += path(f"M {cx - s * 40} 330 L {cx + s * 40} 330 L {cx + s * 38} 352 L {cx - s * 38} 352 Z", c_dark, INK, 6)
        d += path(f"M {cx - s * 34} 390 L {cx + s * 34} 390 L {cx + s * 30} 452 L {cx - s * 30} 452 Z", c_main, INK, 11)
        d += path(f"M {cx - s * 34} 400 L {cx + s * 34} 400 L {cx + s * 33} 418 L {cx - s * 33} 418 Z", trim, INK, 5)
        d += jewel(cx, 436, 13, "#FF2E63")
        d += path(f"M {cx - s * 50} 448 Q {cx} 432 {cx + s * 50} 448 L {cx + s * 50} 470 Q {cx} 486 {cx - s * 50} 470 Z", trim, INK, 10)
        d += path(f"M {cx - s * 44} 456 Q {cx} 444 {cx + s * 44} 456", "none", "#FFFFFF", 6, 0.35)
    d += leg_extra
    # 몸통
    d += path("M 256 196 C 208 196 186 226 182 272 C 178 316 196 350 232 356 L 280 356 C 316 350 334 316 330 272 C 326 226 304 196 256 196 Z", c_main, INK, 12)
    d += path("M 256 208 C 218 208 200 234 196 272 C 192 306 206 334 232 342 L 280 342 C 306 334 320 306 316 272 C 312 234 294 208 256 208 Z", c_dark, INK, 7)
    d += path("M 256 212 C 224 212 206 236 200 268 C 208 244 226 226 250 218 Z", c_light, None, 0, 0.8)
    # 가슴 엠블럼
    d += path("M 256 240 L 292 286 L 256 336 L 220 286 Z", trim, INK, 7)
    d += emblem
    d += path("M 196 336 Q 256 364 316 336", "none", trim, 7, 0.9)
    # 어깨 갑옷
    for s in (-1, 1):
        cx = 256 + s * 108
        d += path(
            f"M {cx - s * 34} 206 C {cx - s * 84} 198 {cx - s * 106} 240 {cx - s * 84} 278 "
            f"C {cx - s * 58} 310 {cx - s * 4} 292 {cx + s * 14} 256 Z", c_main, INK, 11)
        d += path(
            f"M {cx - s * 40} 222 C {cx - s * 76} 226 {cx - s * 88} 250 {cx - s * 72} 270 "
            f"C {cx - s * 52} 288 {cx - s * 16} 276 {cx - s * 6} 254 Z", c_light, None, 0, 0.65)
        d += path(f"M {cx - s * 28} 224 L {cx - s * 92} 168 L {cx - s * 66} 238 Z", trim, INK, 8)
        d += path(f"M {cx + s * 6} 228 L {cx - s * 44} 174 L {cx - s * 38} 242 Z", c_main, INK, 8)
        d += jewel(cx - s * 44, 252, 12, "#FF2E63")
    # 팔
    for s in (-1, 1):
        cx = 256 + s * 130
        d += path(f"M {cx - s * 30} 286 L {cx + s * 26} 286 L {cx + s * 22} 344 L {cx - s * 26} 344 Z", c_main, INK, 10)
        d += path(f"M {cx - s * 34} 340 L {cx + s * 24} 340 L {cx + s * 20} 398 L {cx - s * 30} 398 Z", c_dark, INK, 10)
        d += path(f"M {cx - s * 32} 352 L {cx + s * 22} 352 L {cx + s * 20} 368 L {cx - s * 30} 368 Z", trim, INK, 5)
    return d


# ---------------------------------------------------------------- 엠블럼
def em_drill(cx=256, cy=290, s=1.0):
    o = path(f"M {cx} {cy - 26 * s} L {cx + 22 * s} {cy} L {cx} {cy + 26 * s} L {cx - 22 * s} {cy} Z", "#EAF4FF", INK, 5)
    o += path(f"M {cx} {cy - 16 * s} L {cx + 12 * s} {cy} L {cx} {cy + 16 * s} L {cx - 12 * s} {cy} Z", "#9AA8BD", None, 0)
    return o


def em_crystal(cx=256, cy=290, s=1.0):
    o = path(f"M {cx} {cy - 30 * s} L {cx + 22 * s} {cy - 2 * s} L {cx} {cy + 30 * s} L {cx - 22 * s} {cy - 2 * s} Z", "#3EC9FF", INK, 5)
    o += path(f"M {cx} {cy - 20 * s} L {cx + 10 * s} {cy - 2 * s} L {cx} {cy + 14 * s} L {cx - 10 * s} {cy - 2 * s} Z", "#DFF8FF", None, 0)
    return o


def em_flame(cx=256, cy=292, s=1.0):
    o = ""
    o += path(f"M {cx} {cy - 32 * s} C {cx + 16 * s} {cy - 12 * s} {cx + 24 * s} {cy + 2 * s} {cx + 14 * s} {cy + 18 * s} "
              f"C {cx + 6 * s} {cy + 30 * s} {cx - 8 * s} {cy + 30 * s} {cx - 14 * s} {cy + 18 * s} "
              f"C {cx - 24 * s} {cy + 2 * s} {cx - 14 * s} {cy - 12 * s} {cx} {cy - 32 * s} Z", "#FF3B1F", INK, 5)
    o += path(f"M {cx} {cy - 12 * s} C {cx + 8 * s} {cy} {cx + 10 * s} {cy + 8 * s} {cx + 4 * s} {cy + 18 * s} "
              f"C {cx} {cy + 24 * s} {cx - 6 * s} {cy + 22 * s} {cx - 8 * s} {cy + 14 * s} "
              f"C {cx - 10 * s} {cy + 4 * s} {cx - 4 * s} {cy - 2 * s} {cx} {cy - 12 * s} Z", "#FFD84A", None, 0)
    return o


def em_star(cx=256, cy=292, s=1.0):
    return star(cx, cy, 28 * s, GOLD, INK, 5) + star(cx, cy, 14 * s, "#FFF3B8", None, 0)


def mecha_head(c_main, c_light, trim, mood="happy", crown_on=True, crest=None):
    o = ""
    _o0 = True
    o += path("M 256 70 C 212 70 192 92 192 124 L 192 178 C 192 200 212 212 256 212 C 300 212 320 200 320 178 L 320 124 C 320 92 300 70 256 70 Z", c_main, INK, 12)
    o += path("M 218 84 C 232 76 248 72 262 72 C 240 78 226 86 218 100 Z", c_light, None, 0, 0.8)
    o += face_window(212, 100, 88, 80, mood=mood)
    o += path("M 192 136 L 168 128 L 168 168 L 192 176 Z", trim, INK, 7)
    o += path("M 320 136 L 344 128 L 344 168 L 320 176 Z", trim, INK, 7)
    if crown_on:
        o += crown(256, 78, 120, 78)
    if crest == "flame":
        o += em_flame(186, 96, 0.5)
        o += em_flame(326, 96, 0.5)
    return g(o, transform="translate(256 142) scale(1.12) translate(-256 -142)")


# =========================================================================
# 2. 포크레인 / 굴착기 계열
# =========================================================================
def excavator_baby():
    d = ""
    # 붐 + 암
    d += path("M 176 350 L 120 226 L 86 240 L 142 366 Z", ORANGE, INK, 10)
    d += path("M 118 234 L 62 292 L 88 316 L 134 258 Z", ORANGE, INK, 10)
    d += circ(118, 232, 16, ORANGE_L, INK, 6)
    # 버킷
    d += path("M 66 288 Q 34 306 38 344 L 92 348 Q 98 310 78 290 Z", "#C9D6E8", INK, 8)
    for i, (x, y) in enumerate(((44, 344), (60, 348), (78, 348))):
        d += path(f"M {x} {y} L {x + 6} {y + 14} L {x + 13} {y} Z", "#8C9BB0", INK, 4)
    # 궤도
    d += track_assembly(114, 390, 252, 80, 4)
    # 차체
    d += path("M 150 302 L 348 302 Q 364 304 364 322 L 364 384 Q 364 398 346 398 L 166 398 Q 150 398 150 384 Z", ORANGE, INK, 11)
    d += rect(310, 306, 50, 90, 8, ORANGE_D, INK, 6)
    d += hazard(160, 366, 148, 24)
    d += circ(178, 320, 7, "#FFE066", INK, 4)
    d += circ(206, 320, 7, "#FFE066", INK, 4)
    # 캡
    d += path("M 232 302 L 232 208 Q 232 188 254 188 L 336 188 Q 354 188 354 208 L 354 302 Z", ORANGE, INK, 11)
    d += face_window(244, 204, 96, 88)
    # 배기관
    d += rect(342, 258, 16, 34, 5, "#4A5062", INK, 5)
    d += rect(338, 250, 24, 12, 4, "#8C9BB0", INK, 4)
    return svg(d)


def excavator_mid():
    d = ""
    # 붐 (강화)
    d += path("M 200 356 L 138 234 L 100 250 L 160 374 Z", ORANGE_D, INK, 11)
    d += path("M 138 240 L 92 300 L 118 328 L 158 262 Z", ORANGE_D, INK, 10)
    d += circ(138, 240, 18, "#8C9BB0", INK, 6)
    d += circ(104, 300, 15, "#8C9BB0", INK, 5)
    # 드릴 (왼쪽으로 뻗은 나선 원뿔)
    d += path("M 128 266 L 128 330 L 66 316 L 26 298 L 66 280 Z", "#C9D6E8", INK, 10)
    d += path("M 128 274 L 70 288 L 70 306 L 128 322 Z", "#EAF4FF", None, 0, 0.55)
    for i in range(4):
        t = i / 4.0
        x = 118 - i * 24
        d += path(f"M {x} {270 + i * 6} L {x - 14} {320 - i * 6}", "none", "#7D8CA3", 6, 0.9)
    d += path("M 26 298 L 44 292 L 44 304 Z", "#8C9BB0", INK, 5)
    # 궤도
    d += track_assembly(96, 388, 320, 82, 5)
    # 차체
    d += path("M 130 288 L 372 288 Q 392 292 392 312 L 392 382 Q 392 398 372 398 L 150 398 Q 130 398 130 382 Z", ORANGE, INK, 11)
    d += rect(330, 292, 58, 96, 8, ORANGE_D, INK, 6)
    d += hazard(142, 364, 176, 26)
    d += rect(140, 300, 60, 12, 4, "#FFE066", INK, 4)
    # 옆 방패 원판
    d += circ(352, 320, 58, "#3A4457", INK, 10)
    d += circ(352, 320, 42, ORANGE, INK, 6)
    d += circ(352, 320, 20, "#FFE066", INK, 5)
    d += circ(352, 320, 8, "#3A4457", INK, 4)
    # 캡
    d += path("M 224 288 L 224 180 Q 224 158 248 158 L 344 158 Q 366 158 366 180 L 366 288 Z", ORANGE, INK, 11)
    d += face_window(238, 176, 104, 94, mood="fierce")
    d += rect(214, 262, 22, 26, 6, "#8C9BB0", INK, 5)
    # 배기 스택
    d += rect(356, 214, 15, 56, 5, "#4A5062", INK, 5)
    d += rect(348, 204, 31, 14, 4, "#8C9BB0", INK, 4)
    return svg(d)


def excavator_king():
    d = ""
    d += mecha_shell(ORANGE, ORANGE_D, ORANGE_L, GOLD, em_drill(), wing_hue="fire", cape="#D91E36")
    # 머리
    d += mecha_head(ORANGE, ORANGE_L, GOLD)
    # 왼팔 드릴
    d += path("M 118 300 L 66 286 C 46 282 44 306 62 314 L 112 330 Z", "#C9D6E8", INK, 9)
    for i in range(4):
        x = 70 + i * 13
        d += path(f"M {x} {292 + i * 4} L {x + 7} {308 + i * 4}", "none", "#7D8CA3", 5, 0.9)
    d += path("M 66 286 C 48 284 42 300 54 308 C 56 296 60 292 68 292 Z", "#EAF4FF", INK, 6)
    # 오른팔 버킷 주먹
    d += path("M 356 372 Q 392 372 400 400 L 398 428 L 352 428 Q 340 400 356 372 Z", "#C9D6E8", INK, 9)
    for x in (362, 380, 396):
        d += path(f"M {x} 428 L {x + 4} 444 L {x + 10} 428 Z", "#8C9BB0", INK, 4)
    # 어깨 위 드릴 액세서리
    d += path("M 380 190 L 418 150 L 430 174 L 396 210 Z", "#EAF4FF", INK, 7)
    return svg(d)





YELLOW = "#FFD93B"
YELLOW_D = "#C79A00"
BLUE = "#2C6BFF"
BLUE_D = "#123FA8"
RED = "#F03A3A"
RED_D = "#A31212"
NAVY = "#1D3A6E"
NAVY_D = "#0C1E3E"


def dump_baby():
    d = ""
    d += wheel(172, 434, 46)
    d += wheel(360, 434, 46)
    d += rect(110, 382, 340, 46, 14, "#3A4457", INK, 10)
    # 덤프 베드
    d += path("M 244 232 L 430 232 Q 448 232 448 252 L 448 372 Q 448 386 430 386 L 244 386 Z", BLUE, INK, 11)
    d += rect(236, 222, 216, 22, 8, "#5E93FF", INK, 8)
    for x in (292, 350, 408):
        d += path(f"M {x} 250 L {x} 380", "none", BLUE_D, 6, 0.7)
    d += hazard(250, 360, 190, 22)
    # 캡
    d += path("M 128 250 L 246 250 L 246 386 L 128 386 Q 112 386 112 370 L 112 266 Q 112 250 128 250 Z", YELLOW, INK, 11)
    d += path("M 128 250 L 246 250 L 246 272 L 112 272 Z", "#FFE985", INK, 6)
    d += face_window(122, 262, 112, 92)
    d += rect(120, 362, 96, 24, 7, "#C9D6E8", INK, 6)
    d += circ(134, 350, 10, "#FFF6C8", INK, 5)
    d += circ(204, 350, 10, "#FFF6C8", INK, 5)
    d += rect(96, 300, 18, 26, 6, "#C9D6E8", INK, 5)
    return svg(d, zoom=1.12)


def dump_mid():
    d = ""
    d += wheel(150, 440, 46)
    d += wheel(236, 440, 46)
    d += wheel(352, 440, 46)
    d += wheel(420, 440, 40, rim="#FFD84A", rim_d="#A87400")
    d += rect(96, 384, 356, 48, 14, "#3A4457", INK, 10)
    # 크리스탈 화물
    for cx, cy, r in ((262, 224, 30), (308, 206, 34), (356, 220, 28), (400, 212, 24)):
        d += path(f"M {cx} {cy - r} L {cx + r * 0.7} {cy} L {cx} {cy + r * 0.85} L {cx - r * 0.7} {cy} Z", "#5FD8FF", INK, 7)
        d += path(f"M {cx} {cy - r * 0.7} L {cx + r * 0.35} {cy} L {cx} {cy + r * 0.4} L {cx - r * 0.35} {cy} Z", "#DFF8FF", None, 0, 0.9)
    # 베드
    d += path("M 236 244 L 442 244 Q 460 244 460 264 L 460 374 Q 460 388 442 388 L 236 388 Z", BLUE, INK, 11)
    d += rect(228, 236, 228, 22, 8, "#5E93FF", INK, 8)
    for x in (284, 344, 404):
        d += path(f"M {x} 262 L {x} 382", "none", BLUE_D, 6, 0.7)
    d += hazard(242, 362, 200, 22)
    d += rect(452, 268, 16, 96, 6, GOLD, INK, 5)
    # 캡
    d += path("M 110 236 L 232 236 L 232 388 L 110 388 Q 94 388 94 372 L 94 252 Q 94 236 110 236 Z", YELLOW, INK, 11)
    d += face_window(104, 248, 120, 100, mood="fierce")
    d += rect(104, 360, 108, 26, 7, "#C9D6E8", INK, 6)
    for x in (120, 196):
        d += circ(x, 348, 11, "#FFF6C8", INK, 5)
    d += rect(84, 288, 16, 40, 6, "#C9D6E8", INK, 5)
    # 배기 스택
    d += rect(214, 176, 16, 62, 6, "#8C9BB0", INK, 5)
    d += rect(206, 166, 32, 14, 5, GOLD, INK, 4)
    d += rect(246, 182, 14, 56, 5, "#8C9BB0", INK, 5)
    return svg(d, zoom=1.12)


def dump_king():
    d = mecha_shell(BLUE, BLUE_D, "#6FA0FF", GOLD, em_crystal(), wing_hue="ice", cape="#123FA8")
    d += mecha_head(BLUE, "#6FA0FF", GOLD)
    # 크리스탈 해머
    d += path("M 96 300 L 60 268 L 44 292 L 80 326 Z", "#D9E2EE", INK, 8)
    d += path("M 60 268 L 62 214 L 106 230 L 100 282 Z", "#5FD8FF", INK, 9)
    d += path("M 68 220 L 68 272 L 92 278 L 94 232 Z", "#DFF8FF", None, 0, 0.85)
    # 어깨 크리스탈
    d += path("M 372 196 L 400 150 L 422 186 L 398 228 Z", "#5FD8FF", INK, 8)
    d += path("M 382 190 L 400 162 L 412 186 L 396 214 Z", "#DFF8FF", None, 0, 0.9)
    return svg(d)


def fire_baby():
    d = ""
    d += wheel(170, 436, 44)
    d += wheel(356, 436, 44)
    d += rect(108, 384, 336, 44, 14, "#3A4457", INK, 10)
    # 사다리
    d += g(
        rect(196, 176, 24, 12, 4, "#C9D6E8", INK, 5)
        + rect(196, 176, 210, 12, 5, "#C9D6E8", INK, 5, rot=-8)
        + rect(196, 214, 210, 12, 5, "#C9D6E8", INK, 5, rot=-8)
        + "".join(path(f"M {212 + i * 26} 182 L {232 + i * 26} 218", "none", "#8C9BB0", 5) for i in range(7))
    )
    # 소방 본체
    d += path("M 232 240 L 428 240 Q 444 240 444 258 L 444 384 Q 444 396 428 396 L 232 396 Z", RED, INK, 11)
    d += rect(232, 300, 212, 30, 6, "#FFF3E6", INK, 6)
    d += rect(348, 336, 74, 56, 8, "#E8EEF7", INK, 6)
    d += path("M 356 388 L 356 344 L 412 344 L 412 388", "none", "#8C9BB0", 5)
    d += circ(300, 356, 26, "#C9D6E8", INK, 8)
    d += circ(300, 356, 13, "#8C9BB0", INK, 5)
    # 캡
    d += path("M 124 252 L 232 252 L 232 396 L 124 396 Q 108 396 108 380 L 108 268 Q 108 252 124 252 Z", RED, INK, 11)
    d += face_window(118, 268, 116, 96)
    d += rect(118, 374, 100, 22, 6, "#C9D6E8", INK, 6)
    d += circ(132, 360, 10, "#FFF6C8", INK, 5)
    d += circ(206, 360, 10, "#FFF6C8", INK, 5)
    # 사이렌
    d += lightbar(140, 226, 92, 24)
    return svg(d, zoom=1.12)


def fire_mid():
    d = ""
    d += wheel(140, 442, 44)
    d += wheel(222, 442, 44)
    d += wheel(338, 442, 44)
    d += wheel(408, 442, 38, rim="#E8EEF7", rim_d="#8C9BB0")
    d += rect(92, 386, 356, 46, 14, "#3A4457", INK, 10)
    # 긴 사다리 + 물대포
    d += g(
        rect(196, 168, 250, 13, 5, "#C9D6E8", INK, 5, rot=-5)
        + rect(196, 204, 250, 13, 5, "#C9D6E8", INK, 5, rot=-5)
        + "".join(path(f"M {214 + i * 28} 176 L {228 + i * 28} 210", "none", "#8C9BB0", 5) for i in range(8))
    )
    d += rect(206, 222, 40, 24, 6, "#8C9BB0", INK, 6)
    d += path("M 214 214 L 214 176 L 238 176 L 238 214 Z", "#E8EEF7", INK, 6)
    # 물대포 (지붕 위)
    d += path("M 300 214 L 300 240 L 340 232 L 340 220 Z", "#E8EEF7", INK, 7)
    d += circ(344, 228, 11, "#8C9BB0", INK, 6)
    # 본체
    d += path("M 224 246 L 434 246 Q 452 246 452 266 L 452 386 Q 452 400 434 400 L 224 400 Z", RED, INK, 11)
    d += rect(224, 296, 228, 32, 6, "#FFF3E6", INK, 6)
    d += rect(336, 340, 92, 56, 8, "#E8EEF7", INK, 6)
    d += path("M 346 392 L 346 352 L 420 352 L 420 392", "none", "#8C9BB0", 5)
    d += path("M 288 340 L 312 372 L 288 404 L 264 372 Z", GOLD, INK, 7)
    d += em_flame(288, 372, 0.8)
    # 캡
    d += path("M 108 240 L 224 240 L 224 400 L 108 400 Q 90 400 90 382 L 90 258 Q 90 240 108 240 Z", RED, INK, 11)
    d += face_window(100, 256, 124, 104, mood="fierce")
    d += rect(100, 378, 108, 24, 7, "#C9D6E8", INK, 6)
    d += lightbar(112, 212, 104, 26)
    return svg(d, zoom=1.12)


def fire_king():
    d = mecha_shell(RED, RED_D, "#FF8080", GOLD, em_flame(), wing_hue="fire", cape="#FFF3E6")
    d += mecha_head(RED, "#FF9090", GOLD)
    # 소방 호스 캐논 (왼팔)
    d += path("M 116 306 L 62 292 L 62 320 L 114 334 Z", "#E8EEF7", INK, 9)
    d += circ(56, 306, 16, "#8C9BB0", INK, 6)
    d += path("M 40 300 L 44 312 L 30 314 L 26 302 Z", "#FFF3E6", INK, 5)
    # 오른팔 방패
    d += path("M 372 330 C 404 322 428 330 440 346 C 442 384 424 414 400 430 C 376 414 362 384 366 346 Z", "#E8EEF7", INK, 10)
    d += em_flame(402, 378, 1.05)
    d += lightbar(214, 176, 84, 20)
    return svg(d)


def police_baby():
    d = ""
    d += wheel(168, 442, 40, rim="#C9D6E8", rim_d="#5A6072")
    d += wheel(352, 442, 40, rim="#C9D6E8", rim_d="#5A6072")
    # 차체(세단)
    d += path("M 108 356 Q 108 330 138 322 L 176 268 Q 190 250 216 250 L 322 250 Q 350 250 366 272 L 404 322 Q 434 330 434 358 L 434 404 Q 434 418 416 418 L 126 418 Q 108 418 108 404 Z", NAVY, INK, 12)
    # 유리 얼굴
    d += face_window(156, 262, 190, 76)
    # 앞유리/보닛
    d += path("M 108 356 Q 108 336 128 330 L 166 330 L 166 360 Z", NAVY_D, INK, 6)
    d += rect(112, 368, 60, 20, 6, "#3A4457", INK, 5)
    d += circ(124, 398, 12, "#FFF6C8", INK, 5)
    d += circ(414, 398, 12, "#FFF6C8", INK, 5)
    # 문 별 데칼
    d += star(330, 372, 26, GOLD, INK, 5)
    d += star(330, 372, 12, "#FFF3B8", None, 0)
    # 사이렌
    d += lightbar(228, 232, 92, 22)
    return svg(d, zoom=1.12)


def police_mid():
    d = ""
    d += wheel(146, 448, 42, rim="#C9D6E8", rim_d="#5A6072")
    d += wheel(230, 448, 42, rim="#C9D6E8", rim_d="#5A6072")
    d += wheel(354, 448, 38, rim="#C9D6E8", rim_d="#5A6072")
    # 차체(인터셉터)
    d += path("M 92 352 Q 92 324 126 316 L 172 262 Q 188 244 214 244 L 332 244 Q 362 244 380 268 L 420 318 Q 452 326 452 356 L 452 408 Q 452 422 434 422 L 110 422 Q 92 422 92 408 Z", NAVY, INK, 12)
    d += path("M 92 344 Q 92 330 112 326 L 126 316 L 196 316 L 150 352 Z", NAVY_D, INK, 6)
    d += face_window(168, 256, 186, 72, mood="fierce")
    # 스포일러 (트렁크에 붙임)
    d += path("M 372 296 L 380 272 L 446 272 L 452 292 L 386 306 Z", NAVY_D, INK, 7)
    d += path("M 380 272 L 384 262 L 442 262 L 446 272 Z", GOLD, INK, 5)
    # 범퍼 가드
    d += rect(88, 360, 26, 62, 10, "#3A4457", INK, 6)
    for y in (372, 392, 412):
        d += path(f"M 90 {y} L 112 {y}", "none", "#6E7A90", 5)
    d += circ(140, 398, 12, "#FFF6C8", INK, 5)
    d += circ(430, 398, 12, "#FFF6C8", INK, 5)
    # 제트 분사 (뒤 범퍼에 붙임)
    d += rect(430, 372, 22, 34, 8, "#3A4457", INK, 6)
    d += path("M 452 378 L 494 392 L 452 406 Z", "#FFD84A", INK, 6)
    d += path("M 452 388 L 480 396 L 452 402 Z", "#FFF6C8", None, 0)
    # 골드 트림 + 별
    d += path("M 126 356 L 440 356", "none", GOLD, 7, 0.9)
    d += star(300, 388, 26, GOLD, INK, 5)
    d += star(300, 388, 12, "#FFF3B8", None, 0)
    d += lightbar(216, 226, 108, 24)
    return svg(d, zoom=1.12)


def police_king():
    d = mecha_shell(NAVY, NAVY_D, "#4D6FA8", GOLD, em_star(), wing_hue="bolt", cape="#123FA8")
    d += mecha_head(NAVY, "#4D6FA8", GOLD, mood="fierce")
    # 배턴
    d += g(
        path("M 120 340 L 60 176", "none", INK, 22)
        + path("M 120 340 L 60 176", "none", "#E8EEF7", 12)
        + path("M 116 336 L 64 190", "none", "#FFFFFF", 5, 0.9)
        + circ(60, 176, 14, GOLD, INK, 6)
        + rect(108, 336, 26, 30, 8, "#3A4457", INK, 6)
    )
    # 방패
    d += path("M 372 322 C 406 314 434 322 448 340 C 450 380 430 412 404 430 C 378 412 362 380 366 340 Z", NAVY, INK, 10)
    d += path("M 380 330 C 408 324 430 330 440 344 C 442 376 426 402 404 418 C 382 402 370 376 374 346 Z", "#3A5C96", None, 0)
    d += star(404, 372, 30, GOLD, INK, 5)
    d += star(404, 372, 15, "#FFF3B8", None, 0)
    d += lightbar(212, 180, 88, 20)
    return svg(d)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    files = {
        "tyranno_1": tyranno_baby(),
        "tyranno_2": tyranno_fighter(),
        "tyranno_3": tyranno_king(),
        "excavator_1": excavator_baby(),
        "excavator_2": excavator_mid(),
        "excavator_3": excavator_king(),
        "dumptruck_1": dump_baby(),
        "dumptruck_2": dump_mid(),
        "dumptruck_3": dump_king(),
        "firetruck_1": fire_baby(),
        "firetruck_2": fire_mid(),
        "firetruck_3": fire_king(),
        "police_1": police_baby(),
        "police_2": police_mid(),
        "police_3": police_king(),
    }
    for k, v in files.items():
        with open(os.path.join(OUT, k + ".svg"), "w", encoding="utf-8") as f:
            f.write(v)
    print("wrote", len(files))
