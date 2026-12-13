"""BaekJoon #26102 Card Game 포스트 1절의 도식 셋을 만든다(단계 넘기기 하나, 정적 하나).

같은 폴더(`assets/img/posts/baekjoon-26102/`)에 만든다:
  split-{0..2}-{light,dark}.svg    4×6 격자를 (행 + 열)의 홀짝으로 두 색으로 나누고, 한 수가 같은 색 칸만 바꿈을 보인 뒤 색마다 45도 돌려 게임판 둘로 나누는 과정
  moves-{light,dark}.svg           돌린 게임판에서 R(빨강)·B(파랑)·G(초록) 한 칸을 고르면 직사각형이 두 조각, 두 조각, 네 조각으로 잘리는 모습(정적)

입력 선택 이유: 격자는 포스트가 말하는 4×6이고 글자는 자유롭게 정했다(X 한 칸을 고르는 장면이 가운데에 오도록). moves는 규칙만 보이는 일반 4×5 직사각형이다.
구성: split 프레임 0은 격자와 두 색, 프레임 1은 G(초록) 한 칸을 골랐을 때 두 대각선(고른 칸은 파랑 채움, 지워지는 칸은 굵은 윤곽), 프레임 2는 같은 격자를
  색마다 돌린 5×5 게임판으로(대각선이 가로줄·세로줄이 된다. 빈자리는 회색). 윤곽은 칸을 모두 그린 뒤 칸 안쪽에 그린다.

값은 손으로 적지 않는다. 포스트의 좌표 변환(`(r + c) / 2`, `(r - c + m - 1) / 2`)으로 게임판을 만들고 그런디 값을 직접 계산하며, 게임을 정의대로(대각선이 비활성 칸에서 끊기는 규칙) 완전탐색한
승패(작은 격자 전부), 변환 결과가 두 색을 나누는지·대각선이 줄이 되는지, 포스트의 C++ 코드를 실제로 돌린 출력(작은 격자 무작위 200개)이 같은지 assert로 확인한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import random
import re
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    W_EMP,
    caption,
    emit_frames,
    emit_static,
    header,
    legend,
    rect,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "baekjoon-26102"
NUM = "26102"
SHOW = {
    "L": "R",
    "R": "B",
    "X": "G",
}  # 내부 글자(L: / 방향, R: \ 방향, X: 둘 다) -> 도식에 쓰는 글자
KEY = {"L": "R(빨강)", "R": "B(파랑)", "X": "G(초록)"}  # 수 이름
VERB = "치워"  # 지워 / 치워
VERB_END = "치운다"  # 지운다 / 치운다
OBJ, WITH = "카드를", "카드와"  # 칸을·칸과 / 카드를·카드와
WIN, LOSE = "W", "L"  # 포스트 코드의 출력(선공 승 / 패)
ROW_K, COL_K, BOTH_K = "L", "R", "X"

H, W = 4, 6
# 돌린 게임판(5×5, 빈자리는 '.')
BOARD0 = [
    "..R..",
    ".LLR.",
    "LXRR.",
    "XRL..",
    ".X...",
]
BOARD1 = [
    "..XL.",
    ".RRXL",
    "LRXL.",
    ".XR..",
    ".....",
]
BOARDS = [BOARD0, BOARD1]
PICK = (2, 1)  # split에서 고르는 칸: 게임판 1의 X


def rot(r, c):
    """포스트 코드와 같은 좌표 변환(0부터). (색, 행, 열)."""
    return (r + c) % 2, (r + c) // 2, (r - c + W - 1) // 2


def build_grid():
    """돌린 게임판 둘에서 4×6 격자를 되짚어 만든다(변환이 일대일이어야 한다)."""
    grid = [[None] * W for _ in range(H)]
    for r in range(H):
        for c in range(W):
            col, a, b = rot(r, c)
            ch = BOARDS[col][a][b]
            assert ch != ".", (r, c)
            grid[r][c] = ch
    return grid


GRID = build_grid()
assert len({rot(r, c) for r in range(H) for c in range(W)}) == H * W
assert sum(ch != "." for bd in BOARDS for row in bd for ch in row) == H * W
PICK_RC = next((r, c) for r in range(H) for c in range(W) if rot(r, c) == (0, *PICK))
assert GRID[PICK_RC[0]][PICK_RC[1]] == BOTH_K


# ── 그런디 값 ──
def board_grundy(board):
    """한 게임판(문자열 목록)의 부분 직사각형 그런디 값. 빈자리는 고를 수 없다."""
    n = len(board)

    @lru_cache(None)
    def g(a0, a1, b0, b1):  # 반열린 구간
        if a0 >= a1 or b0 >= b1:
            return 0
        seen = set()
        for a in range(a0, a1):
            for b in range(b0, b1):
                if board[a][b] != ".":
                    seen.add(move_value(g, board[a][b], a0, a1, b0, b1, a, b))
        v = 0
        while v in seen:
            v += 1
        return v

    return g, n


def pieces(key, a0, a1, b0, b1, a, b):
    """한 칸 (a, b)를 골랐을 때 남는 직사각형 조각들(빈 조각 제외)."""
    rows = [(a0, a), (a + 1, a1)] if key != COL_K else [(a0, a1)]
    cols = [(b0, b), (b + 1, b1)] if key != ROW_K else [(b0, b1)]
    return [(x, y, z, w) for x, y in rows for z, w in cols if x < y and z < w]


def move_value(g, key, a0, a1, b0, b1, a, b):
    v = 0
    for p in pieces(key, a0, a1, b0, b1, a, b):
        v ^= g(*p)
    return v


def whole_grundy(grid):
    """격자 전체의 그런디 값: 두 게임판 값의 XOR(포스트와 같은 변환)."""
    n, m = len(grid), len(grid[0])
    out = 0
    for color in (0, 1):
        cells = {}
        for r in range(n):
            for c in range(m):
                if (r + c) % 2 == color:
                    cells[((r + c) // 2, (r - c + m - 1) // 2)] = grid[r][c]
        size = (n + m) // 2 + 1
        board = [
            "".join(cells.get((a, b), ".") for b in range(size)) for a in range(size)
        ]
        g, _ = board_grundy(tuple(board))
        out ^= g(0, size, 0, size)
    return out


@lru_cache(None)
def brute_wins(cells):
    """정의대로 완전탐색. cells = 활성 칸 (r, c, 글자) 모음. 고를 칸이 없으면 진다.
    한 수는 고른 칸에서 대각선 방향으로 비활성 칸을 만날 때까지(끊기기 전까지) 이어진 활성 칸을 모두 비활성으로 만든다."""
    pos = {(r, c): k for r, c, k in cells}
    for p in cells:
        r, c, k = p
        dirs = []
        if k != COL_K:
            dirs += [(-1, 1), (1, -1)]  # / 방향
        if k != ROW_K:
            dirs += [(-1, -1), (1, 1)]  # \ 방향
        dead = {(r, c)}
        for dr, dc in dirs:
            rr, cc = r + dr, c + dc
            while (rr, cc) in pos:
                dead.add((rr, cc))
                rr, cc = rr + dr, cc + dc
        left = frozenset(q for q in cells if (q[0], q[1]) not in dead)
        if not brute_wins(left):
            return True
    return False


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 26102 *.md"):
        return q
    return None


def run_post(grids):
    """포스트 C++ 코드를 컴파일해 격자마다 돌린 출력. 포스트가 없으면 None."""
    q = post_path()
    if q is None:
        return None
    cpp = re.search(r"```c\+\+\n(.*?)```", q.read_text(), re.S).group(1)
    with tempfile.TemporaryDirectory() as d:
        src, exe = Path(d) / "a.cpp", Path(d) / "a.out"
        src.write_text(cpp)
        # macOS의 clang에는 bits/stdc++.h가 없어, 임시 폴더에 같은 이름의 헤더를 만들어 끼워 넣는다
        shim = Path(d) / "shim" / "bits"
        shim.mkdir(parents=True)
        (shim / "stdc++.h").write_text(
            "".join(
                f"#include <{h}>\n"
                for h in ("algorithm", "iostream", "string", "vector")
            )
        )
        subprocess.run(
            ["g++", "-std=c++23", "-O2", f"-I{shim.parent}", "-o", str(exe), str(src)],
            check=True,
            capture_output=True,
        )
        outs = []
        for grid in grids:
            stdin = f"{len(grid)} {len(grid[0])}\n" + "\n".join(
                "".join(SHOW[ch] for ch in row) for row in grid
            )
            outs.append(
                subprocess.run(
                    [str(exe)],
                    input=stdin + "\n",
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout.strip()
            )
        return outs


# ── 그리기 공통 ──
def cell(c, x, y, s, fill, label="", color=None, size=20, bold=True):
    out = rect(x, y, s, s, fill, c["line"], 1, rx=0)
    if label:
        out += text(
            x + s / 2,
            y + s / 2,
            label,
            color or c["text"],
            size,
            weight=W_EMP if bold else 500,
        )
    return out


def ring(c, x, y, s, color, sw=3.5, pad=2.5):
    """칸 안쪽에 그리는 윤곽(이웃 칸과 겹치지 않는다)."""
    return rect(x + pad, y + pad, s - 2 * pad, s - 2 * pad, "none", color, sw, rx=0)


def box(c, x, y, w, h, color, sw=2.5, pad=1.5):
    return rect(x + pad, y + pad, w - 2 * pad, h - 2 * pad, "none", color, sw, rx=0)


def tone(c, color):
    return (c["judge_t"], c["judge"]) if color == 0 else (c["orange_t"], c["orange"])


# ── split ──
SPLIT_CS = 56


def draw_split(c, f, solid_bg):
    k = f["k"]
    body = header(c, "4×6 격자", k, 2)
    if k < 2:
        x0, y0 = (CANVAS_W - W * SPLIT_CS) // 2, 80
        pr, pc = PICK_RC
        hit = set()
        if k == 1:
            hit = {
                (r, cc)
                for r in range(H)
                for cc in range(W)
                if r + cc == pr + pc or r - cc == pr - pc
            }
            assert all((r + cc) % 2 == (pr + pc) % 2 for r, cc in hit)  # 모두 같은 색
        for r in range(H):
            for cc in range(W):
                fill = tone(c, (r + cc) % 2)[0]
                if (r, cc) == (pr, pc) and k == 1:
                    fill = c["judge"]
                lab = SHOW[GRID[r][cc]]
                col = c["on_color"] if (r, cc) == (pr, pc) and k == 1 else None
                body += cell(
                    c,
                    x0 + cc * SPLIT_CS,
                    y0 + r * SPLIT_CS,
                    SPLIT_CS,
                    fill,
                    lab,
                    col,
                    22,
                )
        for r, cc in sorted(hit - {PICK_RC}):
            body += ring(c, x0 + cc * SPLIT_CS, y0 + r * SPLIT_CS, SPLIT_CS, c["ink"])
        y = y0 + H * SPLIT_CS + 36
        if k == 0:
            cap = "행 번호 + 열 번호가 짝수인 칸과 홀수인 칸으로 칠한다"
        else:
            cap = f"{KEY[BOTH_K]}를 고르면 두 대각선의 {OBJ} {VERB_END}. 모두 고른 {WITH} 같은 색이다"
        body += caption(c, y, cap)
        body += legend(
            c,
            [
                (c["judge_t"], c["line"], 1, "짝수"),
                (c["orange_t"], c["line"], 1, "홀수"),
            ]
            + (
                [
                    (c["judge"], c["judge"], 1, "고른 칸"),
                    (c["cell"], c["ink"], 3.5, f"{VERB}지는 칸"),
                ]
                if k == 1
                else []
            ),
            y + 34,
            cols=4,
            col_w=120,
        )
        return svg(CANVAS_W, y + 62, body, c, solid_bg)
    # 프레임 2: 색마다 돌린 5×5 게임판
    cs, gap = 40, 60
    x0 = (CANVAS_W - (2 * 5 * cs + gap)) // 2
    y0 = 108
    for col in (0, 1):
        bx = x0 + col * (5 * cs + gap)
        fill, stroke = tone(c, col)
        body += text(
            bx + 5 * cs / 2,
            y0 - 16,
            f"게임판 {col + 1}",
            stroke,
            15,
            weight=W_EMP,
            mono=False,
        )
        for a in range(5):
            for b in range(5):
                ch = BOARDS[col][a][b]
                if ch == ".":
                    body += rect(
                        bx + b * cs, y0 + a * cs, cs, cs, c["tint"], c["line"], 1, rx=0
                    )
                else:
                    sel = col == 0 and (a, b) == PICK
                    body += cell(
                        c,
                        bx + b * cs,
                        y0 + a * cs,
                        cs,
                        c["judge"] if sel else fill,
                        SHOW[ch],
                        c["on_color"] if sel else None,
                        18,
                    )
        if col == 0:
            for a in range(5):
                for b in range(5):
                    if (
                        (a == PICK[0] or b == PICK[1])
                        and (a, b) != PICK
                        and BOARDS[0][a][b] != "."
                    ):
                        body += ring(
                            c, bx + b * cs, y0 + a * cs, cs, c["ink"], 3.5, 2.5
                        )
    # 대각선 = 줄: 격자에서 지워지는 칸 집합과 게임판 1의 같은 줄 칸이 일치한다
    pr, pc = PICK_RC
    on_diag = {
        rot(r, cc)[1:]
        for r in range(H)
        for cc in range(W)
        if r + cc == pr + pc or r - cc == pr - pc
    }
    on_line = {
        (a, b)
        for a in range(5)
        for b in range(5)
        if BOARD0[a][b] != "." and (a == PICK[0] or b == PICK[1])
    }
    assert on_diag == on_line
    y = y0 + 5 * cs + 34
    body += caption(
        c, y, "대각선이 가로줄·세로줄이 되어, 한 수는 한 게임판 안에서만 일어난다"
    )
    body += caption(c, y + 26, "→ 두 게임판은 서로 영향이 없어 따로 푼다", c["ok"], 700)
    body += legend(
        c,
        [
            (c["tint"], c["line"], 1, "빈자리(고를 수 없다)"),
            (c["judge"], c["judge"], 1, "고른 칸"),
            (c["cell"], c["ink"], 3.5, f"{VERB}지는 칸"),
        ],
        y + 62,
        cols=3,
        col_w=185,
    )
    return svg(CANVAS_W, y + 90, body, c, solid_bg)


# ── moves ──
def draw_moves(c):
    body = header(c, "돌린 게임판에서 한 칸을 고르면")
    cs, rows, cols = 30, 4, 5
    pr, pc = 1, 2
    pw = cols * cs
    gap = 24
    x00 = (CANVAS_W - (3 * pw + 2 * gap)) // 2
    top = 100
    specs = [
        (ROW_K, "가로줄", 2),
        (COL_K, "세로줄", 2),
        (BOTH_K, "십자", 4),
    ]
    for i, (key, what, parts) in enumerate(specs):
        x0 = x00 + i * (pw + gap)
        body += text(
            x0 + pw / 2,
            top - 22,
            f"{KEY[key]}: {what}",
            c["text"],
            15,
            weight=W_EMP,
            mono=False,
        )
        for a in range(rows):
            for b in range(cols):
                gone = (key != COL_K and a == pr) or (key != ROW_K and b == pc)
                if (a, b) == (pr, pc):
                    body += cell(
                        c,
                        x0 + b * cs,
                        top + a * cs,
                        cs,
                        c["judge"],
                        SHOW[key],
                        c["on_color"],
                        15,
                    )
                else:
                    body += cell(
                        c,
                        x0 + b * cs,
                        top + a * cs,
                        cs,
                        c["judge_t"] if gone else c["cell"],
                    )
        ps = pieces(key, 0, rows, 0, cols, pr, pc)
        assert len(ps) == parts
        for a0, a1, b0, b1 in ps:
            body += box(
                c, x0 + b0 * cs, top + a0 * cs, (b1 - b0) * cs, (a1 - a0) * cs, c["ink"]
            )
        body += text(
            x0 + pw / 2,
            top + rows * cs + 24,
            f"{parts}조각",
            c["muted"],
            14,
            mono=False,
        )
    y = top + rows * cs + 62
    body += caption(c, y, "→ 어떤 수를 두어도 남는 조각은 다시 직사각형", c["ok"], 700)
    body += legend(
        c,
        [
            (c["judge"], c["judge"], 1, "고른 칸"),
            (c["judge_t"], c["line"], 1, f"{VERB}지는 칸"),
            (c["cell"], c["ink"], 2.5, "남는 조각"),
        ],
        y + 34,
        cols=3,
        col_w=170,
    )
    return svg(CANVAS_W, y + 62, body, c)


def main(out_dir):
    out_dir = Path(out_dir)
    # 전수: 작은 격자(n, m <= 4)에서 정의대로의 승패 = 두 게임판 그런디 XOR = 포스트 코드
    rng = random.Random(26102)
    grids = []
    for n in range(1, 5):
        for m in range(1, 5):
            for _ in range(12):
                grids.append([[rng.choice("LRX") for _ in range(m)] for _ in range(n)])
    grids += [GRID]
    outs = run_post(grids)
    for grid in grids:
        cells = frozenset(
            (r, cc, grid[r][cc]) for r in range(len(grid)) for cc in range(len(grid[0]))
        )
        assert brute_wins(cells) == (whole_grundy(grid) != 0), grid
    if outs is not None:
        want = [WIN if whole_grundy(g) else LOSE for g in grids]
        assert outs == want, [
            (g, a, b) for g, a, b in zip(grids, outs, want) if a != b
        ][:3]
    print(
        "포스트 코드 대조:",
        "생략"
        if outs is None
        else f"일치(작은 격자 {len(grids) - 1}개와 도식 격자 1개, C++, 완전탐색 승패와도 일치)",
    )
    emit_frames(out_dir, "split", draw_split, [dict(k=k) for k in range(3)])
    emit_static(out_dir, "moves", draw_moves)
    alts = dict(
        split="4×6 격자를 행 번호와 열 번호 합의 홀짝에 따라 두 색으로 나누면 G 카드를 골라도 같은 색 카드만 치워지고, 색마다 45도 돌리면 대각선이 가로줄과 세로줄이 되어 서로 영향이 없는 5×5 게임판 두 개가 되는 과정",
        moves="돌린 4×5 게임판에서 한 칸을 고른 세 가지 경우. 빨강은 가로줄을 치워 2조각, 파랑은 세로줄을 치워 2조각, 초록은 십자로 치워 4조각으로 나눈다",
    )
    blocks = {
        "split": stepper_block(SLUG, "split", 2, alts["split"]),
        "moves": [
            f"![{alts['moves']}](moves-light.svg){{: .light }}",
            f"![{alts['moves']}](moves-dark.svg){{: .dark }}",
        ],
    }
    pp = post_path()
    in_post = pp.read_text() if pp else None
    for name, b in blocks.items():
        parts = b if isinstance(b, list) else [b]
        print(
            f"포스트 도식 대조({name}):",
            "생략"
            if in_post is None
            else ("일치" if all(p in in_post for p in parts) else "아직 포스트에 없음"),
        )
    print("→", out_dir)
    return blocks, alts


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT)
