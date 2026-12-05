"""BaekJoon #14956 Philosopher's Walk의 사분면 배치 도식(정적 SVG 2개)을 다시 만든다.

같은 폴더(`assets/img/posts/baekjoon-14956/`)에 만든다:
  quadrants-{light,dark}.svg   절반 크기 곡선(2×2)과, 그것을 네 사분면에 옮긴 4×4 곡선, m = 10의 위치.

왼쪽 아래와 오른쪽 아래에서 곡선을 어떻게 옮기는지(입구·출구의 방향)를 한 장에 보이는 것이 목적이다.

입력 선택 이유: 지문 예제(`4 10`)다. 사분면 한 변이 2라 네 사분면의 방향 차이가 가장 작은 크기에서 보인다.

곡선은 본문의 옮기기 규칙으로 만들고, 모든 m에서 포스트의 Python 코드 블록 출력과 같은지, 이웃한
칸끼리 이어지고 (1, 1)에서 (n, 1)로 끝나는지 assert로 대조한다.
색은 IMAGE_STYLE.md 역할표대로 곡선=ink, 목표 칸=green(확정·정답), 목표 사분면=blue(지금 보는 대상)이다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더
"""

import io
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
    emit,
    header,
    line,
    rect,
    svg,
    text,
)

N, M = 4, 10
BIG, SMALL = 76, 52  # 4×4 칸, 2×2 칸의 한 변


def curve(n):
    """한 변 n인 곡선이 지나는 좌표를 순서대로 만든다."""
    if n == 1:
        return [(1, 1)]
    p, h = curve(n // 2), n // 2
    return (
        [(y, x) for x, y in p]
        + [(x, y + h) for x, y in p]
        + [(x + h, y + h) for x, y in p]
        + [(2 * h - y + 1, h - x + 1) for x, y in p]
    )


def post_solution(m):
    for d in ("_drafts", "_posts"):
        for path in (REPO / d).glob("*/*BaekJoon 14956 *.md"):
            code = re.search(r"```python\n(.*?)```", path.read_text(), re.DOTALL).group(
                1
            )
            stdin, buf = sys.stdin, io.StringIO()
            sys.stdin = io.StringIO(f"{N} {m}\n")
            try:
                with redirect_stdout(buf):
                    exec(code, {})
            finally:
                sys.stdin = stdin
            return tuple(map(int, buf.getvalue().split()))
    raise FileNotFoundError("BaekJoon 14956 포스트가 없음")


def build_frame():
    full = curve(N)
    for m, p in enumerate(full, 1):
        assert post_solution(m) == p
    assert full[0] == (1, 1) and full[-1] == (N, 1)
    assert all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 for a, b in zip(full, full[1:]))
    assert full[M - 1] == (3, 4)  # 지문 예제 출력
    return dict(full=full, half=curve(N // 2))


def grid(c, pts, x0, y0, size, n, number=True, target=None, blue=()):
    """좌표 목록을 칸(번호 = 방문 순서)과 이어진 선으로 그린다. (1, 1)이 왼쪽 아래."""

    def center(p):
        return x0 + (p[0] - 0.5) * size, y0 + (n - p[1] + 0.5) * size

    out = ""
    for k, p in enumerate(pts, 1):
        cx, cy = center(p)
        fill, stroke, sw = c["cell"], c["line"], 1
        if k in blue:
            fill = c["blue_t"]
        if k == target:
            fill, stroke, sw = c["green_t"], c["green"], 3
        out += rect(
            cx - size / 2 + 2,
            cy - size / 2 + 2,
            size - 4,
            size - 4,
            fill,
            stroke,
            sw,
            rx=6,
        )
    for a, b in zip(pts, pts[1:]):
        out += line(*center(a), *center(b), c["ink"], 2)
    for k, p in enumerate(pts, 1):
        cx, cy = center(p)
        if number:
            out += rect(cx - 12, cy - 10, 24, 20, c["bg"], c["ink"], 1, rx=6)
            out += text(
                cx,
                cy,
                k,
                c["green"] if k == target else c["text"],
                14,
                weight=700 if k == target else 500,
            )
    return out


def draw(c, f, solid_bg):
    out = header(c, f"n = {N}, m = {M}")
    sx = (CANVAS_W - 2 * SMALL) / 2
    out += text(CANVAS_W / 2, HEADER_H, "절반 크기 곡선", c["text"], 15, mono=False)
    out += grid(c, f["half"], sx, HEADER_H + 14, SMALL, 2)
    mid = HEADER_H + 14 + SMALL * 1.5
    out += text(sx - 12, mid, "입구", c["muted"], 13, "end", mono=False)
    out += text(sx + 2 * SMALL + 12, mid, "출구", c["muted"], 13, "start", mono=False)

    top = HEADER_H + 14 + 2 * SMALL + 28
    x0 = (CANVAS_W - N * BIG) / 2
    area = (N // 2) ** 2
    q = (M - 1) // area
    blue = set(range(q * area + 1, (q + 1) * area + 1))
    out += grid(c, f["full"], x0, top, BIG, N, target=M, blue=blue)
    midx, midy = x0 + N * BIG / 2, top + N * BIG / 2
    out += line(midx, top, midx, top + N * BIG, c["ink"], 3.5)
    out += line(x0, midy, x0 + N * BIG, midy, c["ink"], 3.5)

    upper, lower = top + BIG, top + 3 * BIG
    left, right = x0 - 30, x0 + N * BIG + 10
    for x, y, anchor, a, b in (
        (left, upper, "end", "② 평행이동", ""),
        (right, upper, "start", "③ 평행이동", ""),
        (left, lower, "end", "① x, y", "맞바꾸기"),
        (right, lower, "start", "④ 대각선", "뒤집기"),
    ):
        # 목표 사분면의 이름은 칸과 같은 blue로 써서 색의 뜻을 바로 읽게 한다
        color = c["blue"] if a.startswith("③") else c["text"]
        out += text(
            x, y - (10 if b else 0), a, color, 14, anchor, mono=False, weight=700
        )
        if b:
            out += text(x, y + 10, b, color, 14, anchor, mono=False)

    # 좌표축: (1, 1)이 왼쪽 아래, x는 오른쪽, y는 위
    for k in range(1, N + 1):
        out += text(x0 + (k - 0.5) * BIG, top + N * BIG + 12, k, c["muted"], 13)
        out += text(x0 - 12, top + (N - k + 0.5) * BIG, k, c["muted"], 13)
    out += text(x0 + N * BIG + 14, top + N * BIG + 12, "x", c["muted"], 14, weight=700)
    out += text(x0 - 12, top - 10, "y", c["muted"], 14, weight=700)

    base = top + N * BIG + 26 + ROW
    out += caption(
        c,
        base,
        f"m − 1 = {M - 1}를 {area}로 나눈 몫 {q}, 나머지 {(M - 1) % area} → ③번 사분면의 {(M - 1) % area + 1}번째",
    )
    x, y = f["full"][M - 1]
    out += caption(c, base + ROW, f"답: ({x}, {y})", c["green"], 700)
    return svg(CANVAS_W, int(base + ROW + FS_CAPTION + 10), out, c, solid_bg)


if __name__ == "__main__":
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent
    emit(out_dir, "quadrants", draw, [build_frame()], gif=False)
