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
def svg(body, defs=""):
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


