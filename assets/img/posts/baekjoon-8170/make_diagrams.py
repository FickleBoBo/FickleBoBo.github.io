"""BaekJoon #8170 Pebbles의 예제 두 개를 추적하는 도식(GIF 2개)을 다시 만든다.

같은 폴더(`assets/img/posts/baekjoon-8170/`)에 만든다:
  mirroring-{light,dark}.gif      예제 1(`2 2`, NIE). 홀수 번 자리에서 넘어온 값을 상대가 곧바로 한 칸 더 밀어낸다.
  winning-move-{light,dark}.gif   예제 2(`1 2 4`, TAK). 첫 수로 짝수 번 자리의 XOR을 0으로 만든다.

입력은 지문의 예제 두 개를 그대로 썼다. 각 칸의 값과 XOR은 계산해 얻고, 포스트의 풀이와 같은
판정(짝수 번 자리의 XOR)이 완전 탐색의 승패와 같은지 assert로 대조한다.
색은 IMAGE_STYLE.md 역할표대로 짝수 번 자리=blue(지금 보는 대상), 이번에 바뀐 칸=ink 굵은 윤곽,
가져간 돌=dim, 결론=green이다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더
"""

import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    CELL_H,
    CELL_W,
    FS_CELL,
    GAP,
    HEADER_H,
    MARGIN,
    ROW,
    caption,
    circle,
    emit,
    grid_x0,
    header,
    rect,
    svg,
    text,
)

PEBBLE_R = 9
PEBBLE_STEP = 22


def diffs(piles):
    return [a - b for a, b in zip(piles, [0, *piles[:-1]])]


def even_xor(piles):
    """맨 오른쪽 자리를 0번이라 할 때 짝수 번 자리의 XOR."""
    x = 0
    for v in diffs(piles)[::-1][::2]:
        x ^= v
    return x


@lru_cache(None)
def wins(piles):
    for i, size in enumerate(piles):
        low = piles[i - 1] if i else 0
        for v in range(low, size):
            if not wins(piles[:i] + (v,) + piles[i + 1 :]):
                return True
    return False


def take(piles, i, t):
    after = piles[:i] + (piles[i] - t,) + piles[i + 1 :]
    assert t > 0 and all(d >= 0 for d in diffs(after))
    return after


def frame(piles, prev, text_, final=False):
    return dict(piles=piles, prev=prev, caption=text_, final=final)


def mirroring_frames():
    start = (2, 2)
    assert not wins(start) and even_xor(start) == 0  # 예제 1: NIE
    a = take(start, 0, 1)  # 1번 자리에서 0번 자리로 1을 넘긴다
    b = take(a, 1, 1)  # 곧바로 0번 자리에서 밖으로 1을 밀어낸다
    assert even_xor(a) != 0 and even_xor(b) == even_xor(start) == 0
    return [
        frame(start, None, "짝수 번 자리의 XOR이 0이다"),
        frame(a, start, "선공이 왼쪽 더미에서 1개를 빼면 1이 0번 자리로 넘어온다"),
        frame(b, a, "후공이 오른쪽 더미에서 1개를 빼면 XOR은 다시 0이다", True),
    ]


def winning_frames():
    start = (1, 2, 4)
    assert wins(start) and even_xor(start) != 0  # 예제 2: TAK
    a = take(start, 2, 1)
    assert even_xor(a) == 0 and not wins(a)
    return [
        frame(start, None, "짝수 번 자리의 XOR이 0이 아니다"),
        frame(a, start, "맨 오른쪽 더미에서 1개를 빼 XOR을 0으로 만들면 이긴다", True),
    ]


def make_draw(frames):
    n = len(frames[0]["piles"])
    tallest = max(max(f["piles"]) for f in frames)
    pile_bottom = HEADER_H + tallest * PEBBLE_STEP
    diff_y = pile_bottom + 34
    num_y = diff_y + CELL_H + 18
    xor_y = num_y + ROW
    cap_y = xor_y + ROW

    def draw(c, f, solid_bg):
        k = frames.index(f)
        title = "더미 " + " ".join(map(str, frames[0]["piles"]))
        out = header(c, title, k, len(frames) - 1)
        out += text(MARGIN, pile_bottom - 11, "돌", c["muted"], 15, "start", mono=False)
        out += text(
            MARGIN, diff_y + CELL_H / 2, "차이", c["muted"], 15, "start", mono=False
        )
        out += text(MARGIN, num_y, "자리", c["muted"], 15, "start", mono=False)
        values = diffs(f["piles"])
        before = diffs(f["prev"]) if f["prev"] else values
        for i in range(n):
            x = grid_x0(n) + i * (CELL_W + GAP)
            cx = x + CELL_W / 2
            size = f["piles"][i]
            was = f["prev"][i] if f["prev"] else size
            for h in range(max(size, was)):
                cy = pile_bottom - h * PEBBLE_STEP - 11
                if h < size:
                    out += circle(cx, cy, PEBBLE_R, c["tint"], c["ink"], 2)
                else:  # 이번에 가져간 돌
                    out += (
                        f'<circle cx="{cx}" cy="{cy}" r="{PEBBLE_R}" fill="none" '
                        f'stroke="{c["muted"]}" stroke-width="1.5" stroke-dasharray="3 3"/>'
                    )
            pos = n - 1 - i
            even = pos % 2 == 0
            changed = values[i] != before[i]
            fill = c["blue_t"] if even else c["cell"]
            stroke = c["ink"] if changed else c["blue"] if even else c["line"]
            out += rect(x, diff_y, CELL_W, CELL_H, fill, stroke, 4 if changed else 2)
            label = f"{before[i]}→{values[i]}" if changed else str(values[i])
            out += text(
                cx,
                diff_y + CELL_H / 2,
                label,
                c["text"],
                FS_CELL,
                weight=700 if changed else 500,
            )
            out += text(
                cx,
                num_y,
                f"{pos}번",
                c["blue"] if even else c["muted"],
                15,
                mono=False,
                weight=700 if even else 500,
            )
        evens = values[::-1][::2]
        expr = " ⊕ ".join(map(str, evens))
        result = even_xor(f["piles"])
        line_ = (
            f"짝수 번 XOR: {expr} = {result}"
            if len(evens) > 1
            else (f"짝수 번 XOR: {result}")
        )
        out += text(CANVAS_W / 2, xor_y, line_, c["blue"], 16, mono=False, weight=700)
        out += caption(
            c,
            cap_y,
            f["caption"],
            c["green"] if f["final"] else None,
            700 if f["final"] else 500,
        )
        return svg(CANVAS_W, cap_y + 22, out, c, solid_bg)

    return draw


if __name__ == "__main__":
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent
    for name, frames in (
        ("mirroring", mirroring_frames()),
        ("winning-move", winning_frames()),
    ):
        emit(out_dir, name, make_draw(frames), frames, static=False)
