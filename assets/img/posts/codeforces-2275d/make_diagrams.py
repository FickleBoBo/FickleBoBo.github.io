"""Codeforces #2275D Precision Alignment의 막힌 실험실을 푸는 과정 도식(GIF)을 다시 만든다.

같은 폴더(`assets/img/posts/codeforces-2275d/`)에 만든다:
  stuck-lab-{light,dark}.gif   (1, 2, 3)에서 b를 두 번 내린 뒤 c를 올린다.

입력 선택 이유: 지문 네 번째 테스트 케이스의 첫 실험실이고, a < b < c인 가장 작은 모양이라
m = 2로 "깎았다가 되찾는" 과정이 짧게 보인다. b 쪽과 c 쪽의 m이 같아 b 쪽을 따라간다.

값은 손으로 적지 않고 지문의 연산을 실행해 얻는다. 모든 연산 순서를 너비 우선으로 훑은 최소
횟수가 본문의 `d + 2m`과 같은지 assert로 대조한다.
색은 IMAGE_STYLE.md 역할표대로 이번에 바꾼 칸=blue, 마지막 결론=green.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 GIF를 눈으로 확인한 뒤 커밋한다.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    CELL_H,
    CELL_W,
    FS_CAPTION,
    FS_CELL,
    ROW,
    caption,
    cell_xy,
    emit,
    grid_bottom,
    header,
    rect,
    svg,
    text,
)

START = (1, 2, 3)
NAMES = "abc"
PICKS = [1, 1, 2, 2, 2]  # 바꿀 값의 위치: b, b, c, c, c


def sgn(x):
    return (x > 0) - (x < 0)


def apply(state, i):
    """지문의 연산: a += sgn(b - c), b += sgn(a - c), c += sgn(a - b)."""
    a, b, c = state
    delta = [sgn(b - c), sgn(a - c), sgn(a - b)][i]
    out = list(state)
    out[i] += delta
    return tuple(out)


def min_ops(start, target):
    """합이 target 이상이 되는 최소 연산 횟수(모든 연산 순서를 너비 우선 탐색)."""
    frontier, seen, ops = [start], {start}, 0
    while True:
        if any(sum(s) >= target for s in frontier):
            return ops
        nxt = []
        for s in frontier:
            for i in range(3):
                t = apply(s, i)
                if t not in seen:
                    seen.add(t)
                    nxt.append(t)
        frontier, ops = nxt, ops + 1


def build_frames():
    a, b, c = START
    m = min(b - a, c - b) + 1
    states = [START]
    for i in PICKS:
        states.append(apply(states[-1], i))
    sums = [sum(s) for s in states]
    assert m == 2
    assert states[m][0] > states[m][1], states  # m번 내리면 a > b
    assert sums[2 * m] == sum(START), sums  # 2m번 뒤에야 원래 합
    for d in range(1, 6):  # 합을 d 올리는 최소 횟수 = d + 2m
        assert min_ops(START, sum(START) + d) == d + 2 * m, d
    return states, sums, m


def make_draw(states, sums, m):
    total = len(states) - 1
    sum_y = grid_bottom(1) + ROW
    cap_y = sum_y + ROW
    height = cap_y + 22

    def message(k):
        if k == 0:
            return "a < b < c라 어느 연산도 합을 늘리지 못한다"
        name = NAMES[PICKS[k - 1]]
        before, after = states[k - 1][PICKS[k - 1]], states[k][PICKS[k - 1]]
        change = f"{name}: {before} → {after}."
        if k < m:
            return f"{change} 합이 1 줄고 아직 a = b이다"
        if k == m:
            return f"{change} a > b가 되어 이제 c를 올릴 수 있다"
        if k < 2 * m:
            return f"{change} 깎인 합을 되찾는 중이다"
        if k == 2 * m:
            return f"{change} {2 * m}번 만에 원래 합 {sums[0]}으로 돌아왔다"
        return f"{change} 합 {sums[k]}. 1 올리는 데 1 + 2 × {m} = {k}번이 든다"

    def draw(c, frame, solid_bg):
        k = frame
        body = header(c, "(a, b, c) = (1, 2, 3)", k, total)
        for j, value in enumerate(states[k]):
            x, y = cell_xy(0, j, 3)
            changed = k > 0 and j == PICKS[k - 1]
            fill = c["blue_t"] if changed else c["cell"]
            stroke = c["blue"] if changed else c["ink"]
            body += rect(x, y, CELL_W, CELL_H, fill, stroke, 3 if changed else 1.5)
            body += text(x + CELL_W / 2, y + 23, value, c["text"], FS_CELL, weight=700)
            body += text(x + CELL_W / 2, y + 47, NAMES[j], c["muted"], 15)
        trail = " → ".join(str(s) for s in sums[: k + 1])
        body += text(
            CANVAS_W / 2, sum_y, f"합 {trail}", c["text"], FS_CAPTION, weight=700
        )
        last = k == total
        body += caption(
            c,
            cap_y,
            message(k),
            c["green"] if last else None,
            700 if last else 500,
        )
        return svg(CANVAS_W, height, body, c, solid_bg)

    return draw


def main(out_dir):
    states, sums, m = build_frames()
    print("states", states)
    print("sums", sums, "m", m)
    emit(
        out_dir,
        "stuck-lab",
        make_draw(states, sums, m),
        list(range(len(states))),
        static=False,
    )
    print("→", out_dir)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE.parent)
