"""BaekJoon #2504 괄호의 값의 배수·누적합 도식(GIF)을 만든다: bracket-value-{light,dark}.gif

입력 선택 이유: 지문 예제의 앞부분 `(()[[]])`(값 22)는 두 종류의 괄호가 중첩돼 더하는 장면이 두 번 나온다.
같은 폴더(`assets/img/posts/baekjoon-2504/`)에 결과를 만든다. 칸 크기는 입력 전체를 폭 560에 놓으려고 기본 격자(92x60)보다 줄였다.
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
                rf"```{re.escape(lang)}\n(.*?)```", p.read_text(), re.DOTALL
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


S = "(()[[]])"
W, G = 52, 8
MUL = {"(": 2, "[": 3, ")": 2, "]": 3}


def simulate(s):
    stack, total, mul, prv = [], 0, 1, ""
    frames = [
        dict(i=-1, stack=[], total=0, mul=1, add=0, cap="괄호를 왼쪽부터 하나씩 읽는다")
    ]
    for i, ch in enumerate(s):
        add = 0
        if ch in "([":
            mul *= MUL[ch]
            stack.append(i)
            cap = f"여는 괄호: 배수에 {MUL[ch]}{'를' if MUL[ch] == 2 else '을'} 곱한다"
        else:
            opening = s[stack.pop()]
            assert opening + ch in ("()", "[]")
            if prv == opening:
                add = mul
                total += add
                cap = f"바로 짝이 닫힘: 배수({add})를 합에 더하고 {MUL[ch]}{'로' if MUL[ch] == 2 else '으로'} 나눈다"
            else:
                cap = f"안쪽을 이미 더했으므로 {MUL[ch]}{'로' if MUL[ch] == 2 else '으로'} 나누기만 한다"
            mul //= MUL[ch]
        prv = ch
        frames.append(
            dict(i=i, stack=list(stack), total=total, mul=mul, add=add, cap=cap)
        )
    return frames


def main(out_dir):
    frames = simulate(S)
    assert run_python(S + "\n") == [str(frames[-1]["total"])] == ["22"]
    total = len(frames) - 1
    x0 = (CANVAS_W - (len(S) * (W + G) - G)) // 2

    def draw(c, f, solid_bg):
        final = f["i"] == len(S) - 1
        body = header(c, S, f["i"] + 1, total)
        for i, ch in enumerate(S):
            fill, stroke, sw = c["cell"], c["line"], 1.5
            if i in f["stack"]:
                fill, stroke, sw = c["orange_t"], c["orange"], 2.5
            if i == f["i"]:
                fill, stroke, sw = c["blue_t"], c["blue"], 3.5
            x = x0 + i * (W + G)
            body += rect(x, HEADER_H, W, 52, fill, stroke, sw)
            body += text(x + W / 2, HEADER_H + 26, ch, c["text"], 24)
        y = HEADER_H + 86
        body += text(
            MARGIN,
            y,
            "스택  " + " ".join(S[i] for i in f["stack"]),
            c["text"],
            17,
            anchor="start",
            weight=700,
        )
        body += text(
            MARGIN,
            y + 34,
            f"배수  {f['mul']}",
            c["text"],
            17,
            anchor="start",
            weight=700,
        )
        plus = f"  (+{f['add']})" if f["add"] else ""
        body += text(
            MARGIN,
            y + 68,
            f"합    {f['total']}{plus}",
            c["green"] if f["add"] or final else c["text"],
            17,
            anchor="start",
            weight=700,
        )
        body += legend(
            c,
            [
                (c["blue_t"], c["blue"], 3.5, "지금 읽는 괄호"),
                (c["orange_t"], c["orange"], 2.5, "스택에 남은 괄호"),
            ],
            y + 108,
            cols=2,
            col_w=190,
        )
        msg = f"끝: 스택이 비었으므로 괄호값은 {f['total']}이다" if final else f["cap"]
        body += caption(
            c, y + 146, msg, c["green"] if final else None, 700 if final else 500
        )
        return svg(CANVAS_W, y + 168, body, c, solid_bg)

    print([(f["mul"], f["total"]) for f in frames])
    emit(out_dir, "bracket-value", draw, frames, static=False)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE.parent)
