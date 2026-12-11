"""BaekJoon #16478 원의 분할의 닮은 삼각형 도식(정적 SVG 1개)을 다시 만든다.

같은 폴더(`assets/img/posts/baekjoon-16478/`)에 만든다:
  similar-triangles-{light,dark}.svg   두 현의 끝점을 이으면 교점을 사이에 두고 닮은 삼각형이 생긴다.

입력은 지문의 예제 2(`9 8 13`)다. 예제 1(`5 5 5`)은 네 선분이 모두 같아 대응변이 구분되지 않는다.
네 번째 길이는 포스트의 풀이와 같은 식으로 계산하고, 네 끝점이 한 원 위에 있는지와
두 삼각형의 대응각이 같은지를 assert로 확인한다.
같은 크기의 각은 같은 개수의 호로 표시하고, 색은 IMAGE_STYLE.md 역할표대로 구하는 값=green이다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더
"""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    HEADER_H,
    MONO,
    ROW,
    caption,
    circle,
    emit,
    header,
    line,
    svg,
    text,
)

AB, BC, CD = 9, 8, 13
DA = AB * CD / BC
assert DA == 14.625  # 예제 2의 출력

RADIUS = 200  # 화면에서의 원 반지름
# 교점 P에서 각 선분이 뻗는 방향(도, y축이 위). 지문 그림처럼 ab-cd, bc-da가 한 직선이다.
ANGLES = {"ab": 155, "bc": 250, "cd": 335, "da": 70}
LENGTHS = {"ab": AB, "bc": BC, "cd": CD, "da": DA}


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def dist(a, b):
    return math.hypot(*sub(a, b))


def angle_at(v, a, b):
    """꼭짓점 v에서 a, b를 향하는 두 변 사이의 각."""
    p, q = sub(a, v), sub(b, v)
    cos = (p[0] * q[0] + p[1] * q[1]) / (math.hypot(*p) * math.hypot(*q))
    return math.acos(cos)


def circumcircle(a, b, c):
    d = 2 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
    sa, sb, sc = (p[0] ** 2 + p[1] ** 2 for p in (a, b, c))
    x = (sa * (b[1] - c[1]) + sb * (c[1] - a[1]) + sc * (a[1] - b[1])) / d
    y = (sa * (c[0] - b[0]) + sb * (a[0] - c[0]) + sc * (b[0] - a[0])) / d
    return (x, y), dist((x, y), a)


def layout():
    """교점과 네 끝점의 화면 좌표."""
    raw = {
        k: (
            LENGTHS[k] * math.cos(math.radians(ANGLES[k])),
            -LENGTHS[k] * math.sin(math.radians(ANGLES[k])),
        )
        for k in ANGLES
    }
    center, r = circumcircle(raw["ab"], raw["bc"], raw["cd"])
    assert math.isclose(dist(center, raw["da"]), r)  # 네 끝점이 한 원 위에 있다
    scale = RADIUS / r
    cx, cy = CANVAS_W / 2, HEADER_H + RADIUS + 14

    def to_screen(p):
        return (cx + (p[0] - center[0]) * scale, cy + (p[1] - center[1]) * scale)

    return to_screen((0, 0)), {k: to_screen(v) for k, v in raw.items()}, (cx, cy)


def arcs(c, v, a, b, count, radius=20):
    """각 avb 안에 호를 count개 그린다."""
    out = ""
    for i in range(count):
        r = radius + i * 5
        ends = [
            (
                v[0] + r * (p[0] - v[0]) / dist(p, v),
                v[1] + r * (p[1] - v[1]) / dist(p, v),
            )
            for p in (a, b)
        ]
        u, w = sub(ends[0], v), sub(ends[1], v)
        sweep = 1 if u[0] * w[1] - u[1] * w[0] > 0 else 0
        out += (
            f'<path d="M{ends[0][0]:.1f} {ends[0][1]:.1f} A{r} {r} 0 0 {sweep} '
            f'{ends[1][0]:.1f} {ends[1][1]:.1f}" fill="none" stroke="{c["ink"]}" '
            'stroke-width="1.8"/>'
        )
    return out


def length_label(x, y, name, value, color):
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="17" font-weight="700" '
        f'text-anchor="middle" font-family="{MONO}" dominant-baseline="central">'
        f'p<tspan font-size="12" dy="4">{name}</tspan>'
        f'<tspan dy="-4" dx="8">= {value:g}</tspan></text>'
    )


def draw(c, _, solid_bg):
    p, e, center = layout()
    # 삼각형 P-ab-bc와 P-da-cd가 닮음이다(ab↔da, bc↔cd).
    first = angle_at(e["ab"], p, e["bc"])
    second = angle_at(e["bc"], p, e["ab"])
    assert math.isclose(first, angle_at(e["da"], p, e["cd"]))
    assert math.isclose(second, angle_at(e["cd"], p, e["da"]))

    out = header(c, f"입력 {AB} {BC} {CD}")
    for a, b in (("ab", "bc"), ("da", "cd")):
        points = " ".join(f"{x:.1f},{y:.1f}" for x, y in (p, e[a], e[b]))
        out += f'<polygon points="{points}" fill="{c["tint"]}"/>'
    out += (
        f'<circle cx="{center[0]}" cy="{center[1]}" r="{RADIUS}" fill="none" '
        f'stroke="{c["line"]}" stroke-width="2"/>'
    )
    for a, b in (("ab", "bc"), ("da", "cd")):
        out += (
            f'<line x1="{e[a][0]:.1f}" y1="{e[a][1]:.1f}" x2="{e[b][0]:.1f}" '
            f'y2="{e[b][1]:.1f}" stroke="{c["muted"]}" stroke-width="1.8" '
            'stroke-dasharray="6 5"/>'
        )
    for k in ANGLES:
        color = c["green"] if k == "da" else c["ink"]
        out += line(*p, *e[k], color, 3.5 if k == "da" else 2.5)

    out += arcs(c, e["ab"], p, e["bc"], 1, 30)
    out += arcs(c, e["da"], p, e["cd"], 1, 30)
    out += arcs(c, e["bc"], p, e["ab"], 2, 22)
    out += arcs(c, e["cd"], p, e["da"], 2, 22)
    out += arcs(c, p, e["ab"], e["bc"], 3, 14)
    out += arcs(c, p, e["cd"], e["da"], 3, 14)
    out += circle(*p, 4, c["ink"], c["ink"])

    # 길이 라벨: 선분 위의 t 지점에서 수직으로 d만큼 띄운다(양수면 각도가 커지는 쪽).
    places = {"ab": (0.55, -29), "bc": (0.55, 52), "cd": (0.5, -26), "da": (0.55, 61)}
    for k, (t, d) in places.items():
        normal = math.radians(ANGLES[k] + 90)
        x = p[0] + (e[k][0] - p[0]) * t + d * math.cos(normal)
        y = p[1] + (e[k][1] - p[1]) * t - d * math.sin(normal)
        color = c["green"] if k == "da" else c["text"]
        out += length_label(x, y, k, LENGTHS[k], color)

    # 영역 이름
    for name, (a, b) in {
        "a": ("ab", "da"),
        "b": ("ab", "bc"),
        "c": ("bc", "cd"),
        "d": ("cd", "da"),
    }.items():
        ua, ub = (ANGLES[a], ANGLES[b])
        mid = math.radians((ua + ub) / 2 + (180 if abs(ua - ub) > 180 else 0))
        out += text(
            center[0] + (RADIUS + 18) * math.cos(mid),
            center[1] - (RADIUS + 18) * math.sin(mid),
            name,
            c["muted"],
            18,
            weight=700,
        )

    bottom = center[1] + RADIUS + 44
    out += caption(
        c, bottom, "같은 개수의 호는 같은 크기의 각이고, 두 삼각형은 닮음이다"
    )
    result = f"{AB} × {CD} = {BC} × {DA:g}"
    out += caption(c, bottom + ROW, result, c["green"], 700)
    return svg(CANVAS_W, int(bottom + ROW + 22), out, c, solid_bg)


if __name__ == "__main__":
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent
    emit(out_dir, "similar-triangles", draw, [None], gif=False)
