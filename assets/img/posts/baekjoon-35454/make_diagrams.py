"""BaekJoon #35454 ㄱ-트로미노 타일링의 정적 도식(SVG 2개: 라이트·다크)을 다시 만든다.

같은 폴더(`assets/img/posts/baekjoon-35454/`)에 만든다:
  tiling-{light,dark}.svg   2×3 직사각형의 맨 왼쪽 위 칸을 덮는 첫 타일 세 가지와 그 뒤의 결과.

입력 선택 이유: N = 3이 가장 작은 3의 배수라 "맨 왼쪽 열을 덮는 타일 → 2×3 직사각형 하나"
논증(아이디어 첫 문단)을 한 장에 다 담는다.
  - 맨 왼쪽 위 칸을 덮는 ㄱ-트로미노는 첫째·둘째 열의 2×2칸에서 한 칸을 뺀 세 가지다.
  - 첫 열 아래 칸을 비운 모양은 그 칸을 덮을 타일이 없어 막히고, 둘째 열의 한 칸을 비운
    두 모양은 둘째 타일이 남은 세 칸을 덮어 2×3 직사각형이 완성된다 → 2가지.

값은 손으로 적지 않고 완전 탐색으로 얻는다(타일 배치 열거 → 남은 칸 채우기). 마지막에
포스트의 Python 코드 블록(N = 3)을 실제로 돌린 결과와 채움 가짓수가 같은지 assert로 대조한다.
색은 IMAGE_STYLE.md 역할표대로 첫 타일=blue, 둘째 타일=green, 덮을 곳이 없는 칸=orange.
정적 도식이라 칸 안 글자는 두지 않는다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    CELL_H,
    CELL_W,
    GAP,
    HEADER_H,
    MARGIN,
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
R, C = 2, 3
PANEL_H = R * CELL_H + (R - 1) * GAP
PANEL_GAP = 26
GRID_X = MARGIN
LABEL_X = GRID_X + C * CELL_W + (C - 1) * GAP + 20


def tiles(n_cols):
    """2×n_cols 판에서 ㄱ-트로미노가 놓일 수 있는 모든 배치(2×2칸에서 한 칸을 뺀 모양)."""
    out = []
    for c in range(n_cols - 1):
        box = [(r, cc) for r in range(R) for cc in (c, c + 1)]
        for omit in box:
            out.append(frozenset(x for x in box if x != omit))
    return out


def completions(free, all_tiles):
    """남은 칸 free를 타일로 빈틈없이 채우는 모든 방법(타일 목록의 목록)."""
    if not free:
        return [[]]
    first = min(free)  # 열 우선이 아니라도 모든 방법을 세는 데는 상관없다
    out = []
    for t in all_tiles:
        if first in t and t <= free:
            for rest in completions(free - t, all_tiles):
                out.append([t] + rest)
    return out


def analyze(n_cols):
    all_tiles = tiles(n_cols)
    board = frozenset((r, c) for r in range(R) for c in range(n_cols))
    panels = []
    for t in all_tiles:
        if (0, 0) not in t:  # 맨 왼쪽 위 칸을 덮는 타일만
            continue
        free = board - t
        comps = completions(free, all_tiles)
        omit = next(
            x for x in [(r, cc) for r in range(R) for cc in (0, 1)] if x not in t
        )
        panels.append(dict(first=t, omit=omit, comps=comps, free=free))
    panels.sort(key=lambda p: (len(p["comps"]), p["omit"]))  # 막히는 모양이 맨 위
    return board, panels


def post_answer(n):
    """포스트의 Python 코드 블록을 실제로 돌려 N = n의 답을 얻는다. 포스트가 없으면 None."""
    for d in ("_drafts", "_posts"):
        for p in (REPO / d).glob("*/*BaekJoon 35454 *.md"):
            code = p.read_text().split("```python\n", 1)[1].split("```", 1)[0]
            r = subprocess.run(
                [sys.executable, "-c", code],
                input=f"1\n{n}\n",
                capture_output=True,
                text=True,
                check=True,
            )
            return int(r.stdout.split()[0])
    return None


def cell_xy(panel_k, r, c):
    x = GRID_X + c * (CELL_W + GAP)
    y = HEADER_H + panel_k * (PANEL_H + PANEL_GAP) + r * (CELL_H + GAP)
    return x, y


def make_draw(panels):
    n = len(panels)
    legend_y = HEADER_H + n * PANEL_H + (n - 1) * PANEL_GAP + ROW + 6
    caption_y = legend_y + ROW + 6
    h = caption_y + 22
    ways = sum(len(p["comps"]) for p in panels)

    def draw(c, _frame, solid_bg):
        body = header(c, f"{R}×{C} 직사각형 (N = 3)")
        for k, p in enumerate(panels):
            second = p["comps"][0][0] if p["comps"] else frozenset()
            for r in range(R):
                for cc in range(C):
                    x, y = cell_xy(k, r, cc)
                    pos = (r, cc)
                    if pos in p["first"]:
                        fill, stroke, sw = c["blue_t"], c["blue"], 3
                    elif pos in second:
                        fill, stroke, sw = c["green_t"], c["green"], 3
                    elif not p["comps"] and pos == p["omit"]:
                        fill, stroke, sw = c["orange_t"], c["orange"], 3
                    else:
                        fill, stroke, sw = c["cell"], c["line"], 1.5
                    body += rect(x, y, CELL_W, CELL_H, fill, stroke, sw)
                    if not p["comps"] and pos == p["omit"]:
                        body += text(
                            x + CELL_W / 2,
                            y + CELL_H / 2,
                            "×",
                            c["orange"],
                            24,
                            weight=700,
                        )
            ly = HEADER_H + k * (PANEL_H + PANEL_GAP) + PANEL_H / 2
            side = "위" if p["omit"][0] == 0 else "아래"
            col = "첫" if p["omit"][1] == 0 else "둘째"
            body += text(
                LABEL_X,
                ly - 14,
                f"{col} 열 {side} 칸을 비운 모양",
                c["text"],
                15,
                anchor="start",
                mono=False,
                weight=700,
            )
            body += text(
                LABEL_X,
                ly + 12,
                "둘째 타일이 남은 세 칸을 덮는다"
                if p["comps"]
                else "그 칸을 덮을 타일이 없다",
                c["green"] if p["comps"] else c["orange"],
                15,
                anchor="start",
                mono=False,
            )
        body += legend(
            c,
            [
                (c["blue_t"], c["blue"], 3, "첫 타일"),
                (c["green_t"], c["green"], 3, "둘째 타일"),
                (c["orange_t"], c["orange"], 3, "덮을 곳 없는 칸"),
            ],
            legend_y,
            col_w=150,
        )
        body += caption(
            c,
            caption_y,
            f"{R}×{C} 직사각형을 채우는 방법은 {ways}가지",
            c["green"],
            700,
        )
        return svg(CANVAS_W, h, body, c, solid_bg)

    return draw, ways


def main(out_dir):
    board, panels = analyze(3)
    draw, ways = make_draw(panels)
    assert len(panels) == 3  # 맨 왼쪽 위 칸을 덮는 첫 타일은 세 가지
    assert [len(p["comps"]) for p in panels] == [0, 1, 1]
    assert ways == 2 == 2 ** (3 // 3)
    post = post_answer(3)
    assert post is None or post == ways, (post, ways)
    for p in panels:
        print(
            "첫 타일", sorted(p["first"]), "비운 칸", p["omit"], "채움", len(p["comps"])
        )
    print("가짓수", ways, "(포스트 코드 대조:", "생략" if post is None else "일치", ")")
    emit(out_dir, "tiling", draw, [None], gif=False)
    print("→", out_dir)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT)
