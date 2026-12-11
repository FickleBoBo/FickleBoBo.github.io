"""BaekJoon 26102 도식 3개(정적 SVG).

- split: 4×6 격자가 두 색의 게임판으로 갈라지고, 각각 45도 돌려 붙인 모습
- moves: 돌린 게임판에서 세 가지 수가 직사각형을 자르는 모습
- grundy: 2×3 직사각형 하나의 그런디 값을 구하는 예. 여섯 수의 결과가 서로 달라 MEX가
  드러나는 글자 배치를 골랐다.

출력은 이 폴더의 `{이름}-light|dark.svg`.
실행: python3 assets/img/posts/baekjoon-26102/make_diagrams.py
"""

import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / ".claude/skills/_shared/image"))

from diagram import MARGIN, caption, emit, header, rect, svg, text  # noqa: E402

ROW, COL, BOTH = ("R", "B", "G")  # 가로줄 / 세로줄 / 둘 다를 지우는 글자
NAMES = {"R": "빨강", "B": "파랑", "G": "초록"}

H, W = 4, 6
CELLS = [(r, c) for r in range(H) for c in range(W)]


def rotate(r, c):
    return (r + c) // 2, (r - c + W - 1) // 2


A = [p for p in CELLS if sum(p) % 2 == 0]
B = [p for p in CELLS if sum(p) % 2 == 1]
LABEL = {p: str(i + 1) for i, p in enumerate(A)}
LABEL.update({p: "abcdefghijkl"[i] for i, p in enumerate(B)})
for group in (A, B):
    assert len({rotate(*p) for p in group}) == len(group)


def dashed(c, x, y, size):
    return (
        f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="5" fill="none" '
        f'stroke="{c["dim"]}" stroke-width="1.5" stroke-dasharray="3 3"/>'
    )


def tile(c, x, y, size, label, kind, fs=15):
    fill, stroke, sw, fg = {
        "a": (c["blue_t"], c["blue"], 2, c["text"]),
        "b": (c["orange_t"], c["orange"], 2, c["text"]),
        "keep": (c["cell"], c["ink"], 1.5, c["text"]),
        "pick": (c["blue"], c["blue"], 2.5, c["on_color"]),
        "gone": (c["blue_t"], c["blue"], 2.5, c["text"]),
    }[kind]
    return rect(x, y, size, size, fill, stroke, sw, rx=5) + text(
        x + size / 2, y + size / 2, label, fg, fs, weight=700
    )


def draw_split(c, frame, solid_bg):
    body = header(c, "4×6 격자를 두 게임판으로 나눠 45도 돌리기")
    body += text(MARGIN, 52, "원래 격자", c["muted"], 13, anchor="start", mono=False)
    top = 72
    for r, col in CELLS:
        kind = "a" if (r + col) % 2 == 0 else "b"
        body += tile(c, MARGIN + col * 36, top + r * 36, 32, LABEL[(r, col)], kind)
    body += text(245, top + 70, "→", c["muted"], 24)
    for x0, group, kind, title in (
        (264, A, "a", "게임판 1"),
        (398, B, "b", "게임판 2"),
    ):
        body += text(x0, 52, title, c["muted"], 13, anchor="start", mono=False)
        pos = {rotate(*p): p for p in group}
        rows_n = max(a for a, _ in pos) + 1
        cols_n = max(b for _, b in pos) + 1
        assert min(min(k) for k in pos) == 0
        for a in range(rows_n):
            for b in range(cols_n):
                x, y = x0 + b * 29, top + a * 29
                if (a, b) in pos:
                    body += tile(c, x, y, 26, LABEL[pos[(a, b)]], kind, 13)
                else:
                    body += dashed(c, x, y, 26)
    y = top + 5 * 29 + 24
    body += caption(
        c, y, "대각선으로 이웃한 칸이 돌린 게임판에서는 가로·세로로 이웃한다"
    )
    body += caption(
        c, y + 26, "→ 두 게임판은 서로 영향이 없어 따로 푼다", c["green"], 700
    )
    return svg(560, y + 44, body, c, solid_bg)


def draw_moves(c, frame, solid_bg):
    body = header(c, "돌린 게임판에서 한 칸을 고르면")
    top, mr, mc = 78, 1, 2
    for i, (key, what, parts) in enumerate(
        ((ROW, "가로줄", 2), (COL, "세로줄", 2), (BOTH, "십자", 4))
    ):
        x0 = 25 + i * 181
        body += text(
            x0 + 73, 58, f"{NAMES[key]}: {what}", c["text"], 15, mono=False, weight=700
        )
        for a in range(4):
            for b in range(5):
                gone = (key != COL and a == mr) or (key != ROW and b == mc)
                kind = "pick" if (a, b) == (mr, mc) else "gone" if gone else "keep"
                body += tile(
                    c,
                    x0 + b * 30,
                    top + a * 30,
                    26,
                    key if kind == "pick" else "",
                    kind,
                    14,
                )
        rows = [(0, mr), (mr + 1, 4)] if key != COL else [(0, 4)]
        cols = [(0, mc), (mc + 1, 5)] if key != ROW else [(0, 5)]
        assert len(rows) * len(cols) == parts
        for r0, r1 in rows:
            for c0, c1 in cols:
                body += rect(
                    x0 + c0 * 30 - 2,
                    top + r0 * 30 - 2,
                    (c1 - c0) * 30,
                    (r1 - r0) * 30,
                    "none",
                    c["ink"],
                    2.5,
                    rx=6,
                )
        body += text(x0 + 73, top + 136, f"{parts}조각", c["muted"], 14, mono=False)
    y = top + 168
    body += caption(
        c, y, "→ 어떤 수를 두어도 남는 조각은 다시 직사각형", c["green"], 700
    )
    return svg(560, y + 18, body, c, solid_bg)


BOARD = ["RRB", "GBB"]


@lru_cache(None)
def grundy(r0, r1, c0, c1):
    if r0 >= r1 or c0 >= c1:
        return 0
    seen = {
        value(r0, r1, c0, c1, r, col)[0] for r in range(r0, r1) for col in range(c0, c1)
    }
    g = 0
    while g in seen:
        g += 1
    return g


def value(r0, r1, c0, c1, r, col):
    key = BOARD[r][col]
    rows = [(r0, r), (r + 1, r1)] if key != COL else [(r0, r1)]
    cols = [(c0, col), (col + 1, c1)] if key != ROW else [(c0, c1)]
    parts = [grundy(a, b, x, y) for a, b in rows for x, y in cols if a < b and x < y]
    total = 0
    for p in parts:
        total ^= p
    return total, parts


MOVES = [(r, col) for r in range(2) for col in range(3)]
VALUES = [value(0, 2, 0, 3, r, col)[0] for r, col in MOVES]
RESULT = grundy(0, 2, 0, 3)
assert RESULT == min(set(range(8)) - set(VALUES))


def draw_grundy(c, frame, solid_bg):
    body = header(c, "2×3 직사각형의 그런디 값 구하기")
    for i, (r, col) in enumerate(MOVES):
        key = BOARD[r][col]
        x0 = 40 + (i % 3) * 186
        top = 74 + (i // 3) * 158
        body += text(x0 + 52, top - 16, f"{key} 고르기", c["muted"], 13, mono=False)
        for a in range(2):
            for b in range(3):
                gone = (key != COL and a == r) or (key != ROW and b == col)
                kind = "pick" if (a, b) == (r, col) else "gone" if gone else "keep"
                body += tile(c, x0 + b * 36, top + a * 36, 32, BOARD[a][b], kind, 16)
        total, parts = value(0, 2, 0, 3, r, col)
        if not parts:
            expr = "남는 칸 없음"
        elif len(parts) == 1:
            expr = f"조각 값 {parts[0]}"
        else:
            expr = " ⊕ ".join(map(str, parts))
        body += text(x0 + 52, top + 86, expr, c["text"], 13, mono=False)
        body += text(x0 + 52, top + 108, f"→ {total}", c["text"], 18, weight=700)
    y = 74 + 2 * 158 + 4
    found = ", ".join(map(str, sorted(set(VALUES))))
    body += caption(c, y, f"만들 수 있는 값: {found}")
    body += caption(
        c,
        y + 26,
        f"→ 여기에 없는 가장 작은 수 {RESULT}가 이 직사각형의 그런디 값",
        c["green"],
        700,
    )
    return svg(560, y + 44, body, c, solid_bg)


emit(HERE, "split", draw_split, [None], gif=False)
emit(HERE, "moves", draw_moves, [None], gif=False)
emit(HERE, "grundy", draw_grundy, [None], gif=False)
print(BOARD, VALUES, RESULT)
