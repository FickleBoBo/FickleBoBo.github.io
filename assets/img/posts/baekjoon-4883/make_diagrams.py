"""BaekJoon #4883 삼각 그래프 포스트의 간선 도식(정적 SVG 라이트·다크)을 다시 만든다.

같은 폴더(`assets/img/posts/baekjoon-4883/`)의 도식을 만든다:
  in-edges-{light,dark}.svg   지문 예제의 첫 두 행(13 7 5 / 7 13 6). 둘째 행의 왼쪽·가운데·오른쪽
                              정점에 들어오는 간선과 그 정점의 최소 비용을 계산 순서대로 세 칸에 보인다.

간선 배치를 설명하는 데는 두 행이면 충분해 예제 앞부분만 썼다. 최소 비용은 손으로 적지 않고 간선
목록으로 계산하며, 예제 전체의 답(22)과 같은지 assert로 확인한다. 색은 IMAGE_STYLE.md 역할표대로
지금 계산하는 정점=blue, 들어오는 간선과 출발 정점=orange, 이번에 안 쓰는 간선=dim.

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
    ROW,
    caption,
    circle,
    emit,
    header,
    legend,
    line,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
R_NODE = 24
XS = (100, 280, 460)  # 왼쪽·가운데·오른쪽 열의 중심 x
NAMES = ("왼쪽", "가운데", "오른쪽")
EXAMPLE = [[13, 7, 5], [7, 13, 6], [14, 3, 12], [15, 6, 16]]
INF = math.inf
PANEL_TOP, PANEL_H = 40, 212


def in_edges(i, j):
    """정점 (i, j)에 들어오는 간선의 출발 정점. 같은 행은 왼쪽 이웃, 윗행은 인접한 열이다."""
    same = [(i, j - 1)] if j > 0 else []
    above = [(i - 1, k) for k in (j - 1, j, j + 1) if i > 0 and 0 <= k < 3]
    return same + above


def min_costs(grid):
    """시작 정점(첫 행 가운데)에서 각 정점까지의 최소 비용."""
    d = [[INF] * 3 for _ in grid]
    for i, row in enumerate(grid):
        for j, v in enumerate(row):
            if (i, j) == (0, 1):
                d[i][j] = v
            else:
                d[i][j] = min((d[a][b] for a, b in in_edges(i, j)), default=INF) + v
    return d


D = min_costs(EXAMPLE)
assert D[-1][1] == 22  # 지문 예제 출력 "1. 22"
assert D[:2] == min_costs(EXAMPLE[:2])  # 두 행만 떼어 계산해도 같다
assert [len(in_edges(1, j)) for j in range(3)] == [2, 4, 3]


def fmt(v):
    return "∞" if v == INF else str(v)


def head(ex, ey, ux, uy, color, size=9):
    bx, by = ex - ux * size, ey - uy * size
    nx, ny = -uy, ux
    return (
        f'<path d="M{ex:.1f} {ey:.1f} L{bx + nx * size * 0.5:.1f} {by + ny * size * 0.5:.1f} '
        f'L{bx - nx * size * 0.5:.1f} {by - ny * size * 0.5:.1f} z" fill="{color}"/>'
    )


def arrow(p, q, color, sw):
    (x1, y1), (x2, y2) = p, q
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    sx, sy = x1 + ux * (R_NODE + 2), y1 + uy * (R_NODE + 2)
    ex, ey = x2 - ux * (R_NODE + 3), y2 - uy * (R_NODE + 3)
    # 선은 화살촉 밑변에서 끝내 굵은 선이 촉 끝을 뭉개지 않게 한다
    return line(sx, sy, ex - ux * 7, ey - uy * 7, color, sw) + head(
        ex, ey, ux, uy, color
    )


def panel(c, target, y0):
    """둘째 행 target열을 계산하는 칸 하나."""
    ys = (y0 + 62, y0 + 148)

    def pos(v):
        return XS[v[1]], ys[v[0]]

    sources = in_edges(1, target)
    values = ", ".join(fmt(D[a][b]) for a, b in sources)
    cost = EXAMPLE[1][target]
    out = text(
        16,
        y0 + 8,
        f"{NAMES[target]}: min({values}) + {cost} = {D[1][target]}",
        c["text"],
        15,
        anchor="start",
        mono=False,
        weight=700,
    )

    edges = [
        ((a, b), (i, j)) for i in (0, 1) for j in range(3) for a, b in in_edges(i, j)
    ]
    used = [(s, (1, target)) for s in sources]
    for s, t in edges:
        if (s, t) not in used:
            out += arrow(pos(s), pos(t), c["dim"], 1.5)
    for s, t in used:
        out += arrow(pos(s), pos(t), c["orange"], 3)

    for i in (0, 1):
        for j in range(3):
            x, y = pos((i, j))
            known = i == 0 or j <= target
            if (i, j) == (1, target):
                fill, stroke, sw = c["blue_t"], c["blue"], 3.5
            elif (i, j) in sources:
                fill, stroke, sw = c["orange_t"], c["orange"], 3
            elif known:
                fill, stroke, sw = c["tint"], c["ink"], 2.5
            else:
                fill, stroke, sw = c["cell"], c["dim"], 2.5
            out += circle(x, y, R_NODE, fill, stroke, sw)
            out += text(
                x, y, EXAMPLE[i][j], c["text"] if known else c["muted"], 15, weight=700
            )
            if known:
                ly = y - 35 if i == 0 else y + 37
                out += text(x, ly, f"최소 {fmt(D[i][j])}", c["muted"], 13, mono=False)
    return out


def draw(c, _frame, solid_bg):
    body = header(c, "예제의 첫 두 행: 13 7 5 / 7 13 6 (원 안은 정점 비용)")
    for target in range(3):
        y0 = PANEL_TOP + target * PANEL_H
        body += line(16, y0 + 2 - 8, CANVAS_W - 16, y0 + 2 - 8, c["dim"], 1)
        body += panel(c, target, y0 + 8)
    y_legend = PANEL_TOP + 3 * PANEL_H + 12
    body += legend(
        c,
        [
            (c["blue_t"], c["blue"], 3, "지금 계산하는 정점"),
            (c["orange_t"], c["orange"], 3, "들어오는 정점과 간선"),
        ],
        y_legend,
        cols=2,
        col_w=220,
    )
    y_end = y_legend + ROW
    body += caption(
        c,
        y_end,
        "왼쪽부터 계산하면 출발 정점의 값이 먼저 정해진다",
        color=c["green"],
        weight=700,
    )
    return svg(CANVAS_W, y_end + 20, body, c, solid_bg)


if __name__ == "__main__":
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    emit(out_dir, "in-edges", draw, [None], gif=False)
    print(
        "둘째 행 최소 비용",
        D[1],
        "/ 들어오는 간선 수",
        [len(in_edges(1, j)) for j in range(3)],
    )
    print("예제 답", D[-1][1])
