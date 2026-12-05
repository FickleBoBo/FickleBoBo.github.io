"""BaekJoon #2022 사다리의 배치 도식(정적 SVG 2개)을 다시 만든다.

같은 폴더(`assets/img/posts/baekjoon-2022/`)에 만든다:
  ladders-{light,dark}.svg   두 건물, 엇갈린 사다리 x·y, 닿는 높이 h1·h2, 교차점 높이 h와 수선이 나눈 너비.

교차점의 높이 식이 나오는 배치(닮은 삼각형 두 쌍)를 한 장에 보이는 것이 목적이다.

입력 선택 이유: 지문 예제(`30 40 10`)다. 두 사다리 길이가 달라 h1과 h2가 구별된다.

너비는 포스트의 Python 코드 블록을 실제로 돌려 얻고, 교차점은 두 사다리를 직선으로 두고 계산한다.
계산한 높이가 c와 같고 본문의 식 1/h = 1/h1 + 1/h2를 만족하는지 assert로 대조한다.
색은 IMAGE_STYLE.md 역할표대로 사다리와 높이=ink(라벨로 구분), 교차점과 h=blue(지금 보는 대상), 결론=green이다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더
"""

import io
import math
import re
import sys
from contextlib import redirect_stdout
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
    circle,
    emit,
    header,
    line,
    rect,
    svg,
    text,
)

X, Y, C = 30, 40, 10
SCALE = 11  # 길이 1당 픽셀
WALL = 34  # 건물 폭


def post_solution_width():
    """포스트의 Python 코드 블록을 실제로 돌려 너비를 얻는다."""
    for d in ("_drafts", "_posts"):
        for path in (REPO / d).glob("*/*BaekJoon 2022 *.md"):
            code = re.search(r"```python\n(.*?)```", path.read_text(), re.DOTALL).group(
                1
            )
            stdin, buf = sys.stdin, io.StringIO()
            sys.stdin = io.StringIO(f"{X} {Y} {C}\n")
            try:
                with redirect_stdout(buf):
                    exec(code, {})
            finally:
                sys.stdin = stdin
            return float(buf.getvalue())
    raise FileNotFoundError("BaekJoon 2022 포스트가 없음")


def build_frame():
    w = post_solution_width()
    assert abs(w - 26.033) < 1e-3  # 지문 예제 출력
    h1, h2 = math.sqrt(X * X - w * w), math.sqrt(Y * Y - w * w)
    left = w * h1 / (h1 + h2)  # 왼쪽 벽에서 교차점까지의 거리
    h = h2 * left / w
    assert abs(h - h1 * (w - left) / w) < 1e-9  # 두 사다리 위의 같은 점
    assert abs(h - C) < 1e-2
    assert abs(1 / h - (1 / h1 + 1 / h2)) < 1e-12
    return dict(w=w, h1=h1, h2=h2, left=left, h=h)


def draw(c, f, solid_bg):
    w, h1, h2, left, h = (f[k] for k in ("w", "h1", "h2", "left", "h"))
    x0 = (CANVAS_W - w * SCALE) / 2
    x1 = x0 + w * SCALE
    ground = HEADER_H + h2 * SCALE + 20

    def pt(x, y):
        return x0 + x * SCALE, ground - y * SCALE

    out = header(c, f"x = {X}, y = {Y}, c = {C}")
    top = HEADER_H
    out += rect(x0 - WALL, top, WALL, ground - top, c["tint"], c["line"], rx=4)
    out += rect(x1, top, WALL, ground - top, c["tint"], c["line"], rx=4)
    out += line(x0 - WALL, ground, x1 + WALL, ground, c["ink"], 2.5)

    out += line(*pt(w, 0), *pt(0, h1), c["ink"], 3.5)
    out += line(*pt(0, 0), *pt(w, h2), c["ink"], 3.5)
    cx, cy = pt(left, h)
    out += f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{ground:.1f}" stroke="{c["blue"]}" stroke-width="2.5" stroke-dasharray="6 5"/>'
    out += circle(cx, cy, 6, c["blue"], c["blue"])
    out += text(
        cx + 10, (cy + ground) / 2 + 8, "h = c", c["blue"], 15, "start", weight=700
    )

    # 건물에 닿는 높이
    for x, hh, color, label in (
        (x0 - WALL - 14, h1, c["ink"], "h1"),
        (x1 + WALL + 14, h2, c["ink"], "h2"),
    ):
        yy = ground - hh * SCALE
        out += line(x, yy, x, ground, color, 2)
        out += line(x - 5, yy, x + 5, yy, color, 2)
        out += line(x - 5, ground, x + 5, ground, color, 2)
        anchor = "end" if x < CANVAS_W / 2 else "start"
        out += text(
            x - 10 if anchor == "end" else x + 10,
            (yy + ground) / 2,
            label,
            color,
            15,
            anchor,
            weight=700,
        )

    # 사다리 이름
    lx, ly = pt(w * 0.24, h1 * 0.76)
    out += text(lx + 8, ly - 12, "x", c["ink"], 18, weight=700)
    rx, ry = pt(w * 0.76, h2 * 0.76)
    out += text(rx - 12, ry - 8, "y", c["ink"], 18, weight=700)

    # 수선이 나눈 너비
    yy = ground + 18
    for a, b, label in ((x0, cx, "p"), (cx, x1, "q")):
        out += line(a + 2, yy, b - 2, yy, c["muted"], 1.5)
        out += line(a + 2, yy - 5, a + 2, yy + 5, c["muted"], 1.5)
        out += line(b - 2, yy - 5, b - 2, yy + 5, c["muted"], 1.5)
        out += text((a + b) / 2, yy + 16, label, c["text"], 15)
    out += text((x0 + x1) / 2, yy + 44, "w = p + q", c["text"], 15)

    base = yy + 44 + ROW
    out += caption(c, base, "닮은 삼각형: h / h2 = p / w,  h / h1 = q / w")
    out += caption(
        c, base + ROW, "두 비의 합이 1 → 1 / h = 1 / h1 + 1 / h2", c["green"], 700
    )
    return svg(CANVAS_W, int(base + ROW + FS_CAPTION + 10), out, c, solid_bg)


if __name__ == "__main__":
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent
    emit(out_dir, "ladders", draw, [build_frame()], gif=False)
