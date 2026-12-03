"""BaekJoon #1193 분수찾기의 지그재그 순서 도식(정적 SVG 2개)을 다시 만든다.

같은 폴더(`assets/img/posts/baekjoon-1193/`)에 만든다:
  zigzag-{light,dark}.svg   분수 표의 1~4번째 대각선과 지그재그 진행 방향, `X = 9`가 놓인 대각선과 답.

아이디어에서 글로 따라가기 어려운 부분(짝수·홀수 번째 대각선에서 분자가 커지고 작아지는 방향이 뒤바뀌는
배치)을 한 장에 보이는 것이 목적이다. 열 위의 `d = n` 라벨은 그 열의 첫 행에서 시작하는 대각선을 가리킨다.

입력 선택 이유: 지문 예제(`9` → `3/2`)다. 4번째 대각선까지 나와 홀수·짝수 방향이 두 번씩 보이고,
9는 대각선의 끝이 아니라 중간(k = 3)이라 순번 k가 드러난다.

값은 손으로 적지 않는다. 대각선을 번갈아 훑어 순서를 만들고, 지문 예제 10개와 아이디어의 식, 포스트의
Python 코드 블록을 실제로 돌린 결과가 모두 같은지 assert로 대조한다.
색은 IMAGE_STYLE.md 역할표대로 지나간 대각선=tint(처리 끝), X가 있는 대각선=blue(지금 보는 대상),
답=green(확정·정답), 아직 가지 않은 진행=dim이다.

크기·글자·제목/범례/결론 위치는 `diagram.py` 공용 틀(IMAGE_STYLE.md)을 따른다.
칸 간격만 8에서 20으로 넓혔다. 칸 사이에 진행 화살표가 보여야 하기 때문이다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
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
    CELL_H,
    CELL_W,
    FS_CELL,
    HEADER_H,
    LEGEND_ROW,
    ROW,
    caption,
    emit,
    header,
    legend,
    rect,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
X = 9
D = 4  # 그리는 대각선 수
GAP = 20  # 화살표가 보이도록 넓힌 칸 간격
X0 = (CANVAS_W - (D * CELL_W + (D - 1) * GAP)) // 2
TOP = HEADER_H + 14  # 열 라벨 아래 격자 시작 y
SAMPLES = {
    1: "1/1",
    2: "1/2",
    3: "2/1",
    4: "3/1",
    5: "2/2",
    6: "1/3",
    7: "1/4",
    8: "2/3",
    9: "3/2",
    14: "2/4",
}


def zigzag(count):
    """대각선을 번갈아 훑어 (분자, 분모, 대각선 번호, 대각선 안 순번)을 순서대로 만든다."""
    out, d = [], 1
    while len(out) < count:
        numerators = range(1, d + 1) if d % 2 == 0 else range(d, 0, -1)
        for k, p in enumerate(numerators, 1):
            out.append((p, d + 1 - p, d, k))
        d += 1
    return out


def post_solution_result(x):
    """포스트의 Python 코드 블록을 실제로 돌려 출력한다. 포스트가 없으면 None."""
    for d in ("_drafts", "_posts"):
        for path in (REPO / d).glob("*/*BaekJoon 1193 *.md"):
            code = re.search(r"```python\n(.*?)```", path.read_text(), re.DOTALL).group(
                1
            )
            stdin, buf = sys.stdin, io.StringIO()
            sys.stdin = io.StringIO(f"{x}\n")
            try:
                with redirect_stdout(buf):
                    exec(code, {})
            finally:
                sys.stdin = stdin
            return buf.getvalue().strip()
    return None


def build_frame():
    order = zigzag(max(SAMPLES))
    for n, want in SAMPLES.items():
        p, q, d, k = order[n - 1]
        assert f"{p}/{q}" == want  # 훑은 순서 = 지문 예제
        assert (p, q) == ((k, d + 1 - k) if d % 2 == 0 else (d + 1 - k, k))  # 본문 식
        sol = post_solution_result(n)
        assert sol is None or sol == want  # 포스트 코드의 출력과 같다
    p, q, d, k = order[X - 1]
    assert d == D and X - sum(range(1, d)) == k
    return dict(cells=order[: sum(range(1, D + 1))], target=(p, q, d, k))


def center(p, q):
    """분자 p가 행, 분모 q가 열인 칸의 중심."""
    return (
        X0 + (q - 1) * (CELL_W + GAP) + CELL_W / 2,
        TOP + (p - 1) * (CELL_H + GAP) + CELL_H / 2,
    )


def arrow(a, b, color, sw):
    """칸 중심 a에서 b로 가는 화살표. 글자를 피해 양 끝을 칸 가장자리 근처에서 자른다."""
    (x1, y1), (x2, y2) = a, b
    length = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / length, (y2 - y1) / length
    # 가로·세로·대각 방향마다 글자 영역(약 ±30, ±16)을 벗어나는 거리
    cut = min(32 / abs(ux) if ux else math.inf, 19 / abs(uy) if uy else math.inf)
    sx, sy = x1 + ux * cut, y1 + uy * cut
    ex, ey = x2 - ux * cut, y2 - uy * cut
    bx, by = ex - ux * 9, ey - uy * 9
    line = (
        f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{bx:.1f}" y2="{by:.1f}" '
        f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>'
    )
    head = (
        f'<path d="M{ex:.1f} {ey:.1f} L{bx - uy * 5:.1f} {by + ux * 5:.1f} '
        f'L{bx + uy * 5:.1f} {by - ux * 5:.1f} Z" fill="{color}"/>'
    )
    return line + head


def draw(c, frame, solid_bg):
    cells, (tp, tq, td, tk) = frame["cells"], frame["target"]
    out = header(c, f"X = {X}")
    for d in range(1, D + 1):
        parity = "짝수" if d % 2 == 0 else "홀수"
        out += text(
            center(1, d)[0],
            TOP - 14,
            f"d = {d} ({parity})",
            c["blue"] if d == td else c["muted"],
            15,
            mono=False,
            weight=700 if d == td else 500,
        )
    for order_no, (p, q, d, _) in enumerate(cells, 1):
        cx, cy = center(p, q)
        x, y = cx - CELL_W / 2, cy - CELL_H / 2
        if order_no == X:
            fill, stroke, sw = c["green_t"], c["green"], 3
        elif d == td:
            fill, stroke, sw = c["blue_t"], c["blue"], 2
        else:
            fill, stroke, sw = c["tint"], c["line"], 1.5
        out += rect(x, y, CELL_W, CELL_H, fill, stroke, sw)
        out += text(
            cx,
            cy + 3,
            f"{p}/{q}",
            c["green"] if order_no == X else c["text"],
            FS_CELL,
            weight=700 if order_no == X else 500,
        )
        out += text(x + 12, y + 12, order_no, c["muted"], 13)
    for order_no in range(1, len(cells)):
        a, b = cells[order_no - 1], cells[order_no]
        done = order_no < X
        out += arrow(
            center(a[0], a[1]),
            center(b[0], b[1]),
            c["ink"] if done else c["dim"],
            2.5 if done else 1.5,
        )
    bottom = TOP + D * CELL_H + (D - 1) * GAP
    legend_y = bottom + ROW
    out += legend(
        c,
        [
            (c["tint"], c["line"], 1.5, "지나간 대각선"),
            (c["blue_t"], c["blue"], 2, "X가 있는 대각선"),
            (c["green_t"], c["green"], 3, "답"),
        ],
        legend_y,
    )
    cap1_y = legend_y + LEGEND_ROW + 6
    cap2_y = cap1_y + 28
    skipped = " − ".join(str(n) for n in range(1, td))
    out += caption(
        c, cap1_y, f"{X} − {skipped} = {tk} → {td}번째 대각선의 {tk}번째 (k = {tk})"
    )
    out += caption(
        c,
        cap2_y,
        f"짝수 번째라 k / (d + 1 − k) = {tp} / {tq}",
        color=c["green"],
        weight=700,
    )
    return svg(CANVAS_W, cap2_y + 22, out, c, solid_bg)


def alt_text(frame):
    p, q, d, k = frame["target"]
    return (
        f"분수 표의 1~{D}번째 대각선을 지그재그로 지나는 순서를 화살표로 잇고, X = {X}에서 앞 대각선의 "
        f"크기를 빼 {d}번째 대각선의 {k}번째 분수 {p}/{q}를 얻는 도식"
    )


if __name__ == "__main__":
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    frame = build_frame()
    emit(out_dir, "zigzag", draw, [frame], gif=False)
    print("alt:", alt_text(frame))
    print("target:", frame["target"])
