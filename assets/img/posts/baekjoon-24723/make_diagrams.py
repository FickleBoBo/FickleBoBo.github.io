"""BaekJoon #24723 녹색거탑의 갈림길 도식(정적 SVG 2개)을 다시 만든다.

같은 폴더(`assets/img/posts/baekjoon-24723/`)에 만든다:
  paths-{light,dark}.svg   3층 탑의 윗면 배치, 아래층(마지막은 바닥)으로 갈라지는 두 갈래, 칸까지의 경로 수.

어느 블록에서든 선택지가 둘이라는 배치를 지문 그림 없이도 보이게 하는 것이 목적이다.

입력 선택 이유: N = 3. 가운데 칸에서 두 경로가 합쳐지는 가장 작은 높이다.

경로 수는 한 층씩 두 갈래로 나눠 계산하고, 바닥의 합이 모든 좌우 선택을 나열한 개수와 같으며 포스트의
Python 코드 블록 출력과 같은지 assert로 대조한다.
색은 IMAGE_STYLE.md 역할표대로 블록=tint(기본), 바닥=cell(옅은 채움), 합계=green(확정·정답)이다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더
"""

import io
import math
import re
import sys
from contextlib import redirect_stdout
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    FS_CAPTION,
    HEADER_H,
    ROW,
    caption,
    emit,
    header,
    rect,
    svg,
    text,
)

N = 3
DX, DY = 62, 78  # 이웃 칸 중심 간격의 절반(가로), 층 간격
HW, HH = 46, 24  # 마름모 윗면의 반폭·반높이
SUPERSCRIPT = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def post_solution():
    for d in ("_drafts", "_posts"):
        for path in (REPO / d).glob("*/*BaekJoon 24723 *.md"):
            code = re.search(r"```python\n(.*?)```", path.read_text(), re.DOTALL).group(
                1
            )
            stdin, buf = sys.stdin, io.StringIO()
            sys.stdin = io.StringIO(f"{N}\n")
            try:
                with redirect_stdout(buf):
                    exec(code, {})
            finally:
                sys.stdin = stdin
            return int(buf.getvalue())
    raise FileNotFoundError("BaekJoon 24723 포스트가 없음")


def build_frame():
    rows = [[1]]
    for _ in range(N):
        prev = rows[-1]
        row = [0] * (len(prev) + 1)
        for i, v in enumerate(prev):
            row[i] += v
            row[i + 1] += v
        rows.append(row)
    total = sum(rows[-1])
    assert total == len(list(product("LR", repeat=N))) == 2**N == post_solution()
    return dict(rows=rows, total=total)


def center(i, j):
    return CANVAS_W / 2 + (2 * j - i) * DX, HEADER_H + HH + i * DY


def arrow(a, b, color):
    (x1, y1), (x2, y2) = a, b
    length = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / length, (y2 - y1) / length
    sx, sy = x1 + ux * 28, y1 + uy * 28
    ex, ey = x2 - ux * 28, y2 - uy * 28
    bx, by = ex - ux * 9, ey - uy * 9
    return (
        f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'
        f'<path d="M{ex:.1f} {ey:.1f} L{bx - uy * 5:.1f} {by + ux * 5:.1f} L{bx + uy * 5:.1f} {by - ux * 5:.1f} Z" fill="{color}"/>'
    )


def draw(c, f, solid_bg):
    rows = f["rows"]
    out = header(c, f"N = {N}")
    floor_y = center(N, 0)[1]
    out += rect(40, floor_y - 30, CANVAS_W - 80, 60, c["cell"], c["line"], rx=8)
    out += text(CANVAS_W - 52, floor_y - 16, "바닥", c["text"], 13, "end", mono=False)
    for i in range(N):
        for j in range(len(rows[i])):
            for k in (j, j + 1):
                out += arrow(center(i, j), center(i + 1, k), c["ink"])
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            x, y = center(i, j)
            if i < N:
                out += f'<path d="M{x} {y - HH} L{x + HW} {y} L{x} {y + HH} L{x - HW} {y} Z" fill="{c["tint"]}" stroke="{c["line"]}" stroke-width="1.5"/>'
            out += text(x, y, v, c["text"], 22, weight=700)

    base = floor_y + 30 + ROW
    out += caption(c, base, "칸의 수 = 정상에서 그 칸까지의 경로 수 (파스칼의 삼각형)")
    sums = " + ".join(map(str, rows[-1]))
    out += caption(
        c,
        base + ROW,
        f"{sums} = {f['total']} = 2{str(N).translate(SUPERSCRIPT)}",
        c["green"],
        700,
    )
    return svg(CANVAS_W, int(base + ROW + FS_CAPTION + 10), out, c, solid_bg)


if __name__ == "__main__":
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent
    emit(out_dir, "paths", draw, [build_frame()], gif=False)
