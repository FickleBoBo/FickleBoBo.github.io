"""BaekJoon #10799 쇠막대기의 스택 도식(GIF)을 만든다: sticks-{light,dark}.gif

입력 선택 이유: `(()((()))())`는 레이저가 더하는 값이 1, 3, 1로 바뀌어 그 순간 열린 막대만 센다는 것이 드러난다.
막대 3개를 겹쳤다가 2개를 닫아야 해서 프레임(13개)이 권장치를 하나 넘는다.
같은 폴더(`assets/img/posts/baekjoon-10799/`)에 결과를 만든다. 칸 크기는 입력 전체를 폭 560에 놓으려고 기본 격자(92x60)보다 줄였다.
값은 풀이 로직을 실행해 얻고, 포스트의 코드 블록을 실제로 돌린 결과와 assert로 대조한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더
"""

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    HEADER_H,
    MARGIN,
    caption,
    emit,
    header,
    legend,
    line,
    rect,
    svg,
    text,
)


def post_code(lang):
    """이 문제 포스트(_drafts 또는 _posts)의 첫 {lang} 코드 블록."""
    number = HERE.parent.name.split("-")[1]
    for d in ("_drafts", "_posts"):
        for p in (REPO / d).glob(f"*/*BaekJoon {number} *.md"):
            return re.search(
                rf"```{re.escape(lang)}\n(.*?)```", p.read_text(), re.S
            ).group(1)
    raise FileNotFoundError(number)


def run_python(stdin):
    p = subprocess.run(
        [sys.executable, "-c", post_code("python")],
        input=stdin,
        capture_output=True,
        text=True,
        check=True,
    )
    return p.stdout.split()


S = "(()((()))())"
W, G = 38, 5
X0 = (CANVAS_W - (len(S) * (W + G) - G)) // 2


def cx(i):
    return X0 + i * (W + G) + W / 2


def simulate(s):
    stack, total, prv, frames = (
        [],
        0,
        "",
        [dict(i=-1, stack=[], total=0, cap="괄호를 왼쪽부터 하나씩 읽는다", add=0)],
    )
    for i, ch in enumerate(s):
        add = 0
        if ch == "(":
            stack.append(i)
            cap = "여는 괄호를 스택에 쌓는다"
        elif prv == "(":
            stack.pop()
            add = len(stack)
            cap = f"레이저: 스택에 남은 막대 {add}개만큼 조각을 더한다"
        else:
            stack.pop()
            add = 1
            cap = "막대의 끝: 마지막 조각 1개를 더한다"
        total += add
        prv = ch
        frames.append(dict(i=i, stack=list(stack), total=total, cap=cap, add=add))
    return frames


def shapes(s):
    """(막대 (시작, 끝) 목록, 레이저 중심 x 목록)."""
    stack, bars, lasers = [], [], []
    for i, ch in enumerate(s):
        if ch == "(":
            stack.append(i)
        else:
            j = stack.pop()
            if i == j + 1:
                lasers.append((i, (cx(i) + cx(j)) / 2))
            else:
                bars.append((j, i, len(stack)))
    return bars, lasers


def main(out_dir):
    frames = simulate(S)
    assert run_python(S + "\n") == [str(frames[-1]["total"])]
    bars, lasers = shapes(S)
    assert (
        sum(1 + sum(cx(a) < x < cx(b) for _, x in lasers) for a, b, _ in bars)
        == frames[-1]["total"]
    )
    total = len(frames) - 1
    cell_y, bar_y = HEADER_H, HEADER_H + 92

    def draw(c, f, solid_bg):
        final = f["i"] == len(S) - 1
        body = header(c, S, f["i"] + 1, total)
        for i, ch in enumerate(S):
            fill, stroke, sw = c["cell"], c["line"], 1.5
            if i in f["stack"]:
                fill, stroke, sw = c["orange_t"], c["orange"], 2.5
            if i == f["i"]:
                fill, stroke, sw = c["blue_t"], c["blue"], 3.5
            body += rect(cx(i) - W / 2, cell_y, W, 48, fill, stroke, sw)
            body += text(cx(i), cell_y + 24, ch, c["text"], 24)
        for a, b, depth in bars:
            y = bar_y + (1 - depth) * 22
            color = (
                c["orange"]
                if a in f["stack"]
                else c["ink"]
                if b <= f["i"]
                else c["dim"]
            )
            body += line(cx(a), y, cx(b), y, color, 7)
        for end, x in lasers:
            color = (
                c["blue"] if end == f["i"] else c["ink"] if end < f["i"] else c["dim"]
            )
            body += f'<line x1="{x}" y1="{bar_y - 32}" x2="{x}" y2="{bar_y + 36}" stroke="{color}" stroke-width="2" stroke-dasharray="5 4"/>'
        y = bar_y + 70
        body += text(
            MARGIN,
            y,
            f"스택 크기 {len(f['stack'])}",
            c["text"],
            17,
            anchor="start",
            mono=False,
        )
        plus = f"  (+{f['add']})" if f["add"] else ""
        body += text(
            220,
            y,
            f"조각 수 {f['total']}{plus}",
            c["green"] if final else c["text"],
            17,
            anchor="start",
            mono=False,
            weight=700,
        )
        body += legend(
            c,
            [
                (c["blue_t"], c["blue"], 3.5, "지금 읽는 괄호"),
                (c["orange_t"], c["orange"], 2.5, "스택에 남은 막대"),
            ],
            y + 36,
            cols=2,
            col_w=190,
        )
        msg = f"끝: 잘린 조각은 모두 {f['total']}개다" if final else f["cap"]
        body += caption(
            c, y + 74, msg, c["green"] if final else None, 700 if final else 500
        )
        return svg(CANVAS_W, y + 96, body, c, solid_bg)

    print(S, "->", frames[-1]["total"], [f["total"] for f in frames])
    emit(out_dir, "sticks", draw, frames, static=False)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE.parent)
