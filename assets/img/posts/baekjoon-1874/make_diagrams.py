"""BaekJoon #1874 스택 수열의 push·pop 도식(GIF)을 만든다:
stack-possible-{light,dark}.gif, stack-impossible-{light,dark}.gif

입력 선택 이유: 지문 예제 2(`1 2 5 3 4`)는 push·pop이 이어지다가 `NO`가 되는 장면까지 나온다.
가능한 쪽은 앞 세 수가 같고 뒤만 바꾼 `1 2 5 4 3`이라 두 도식이 갈리는 지점이 바로 보인다.
같은 폴더(`assets/img/posts/baekjoon-1874/`)에 결과를 만든다. 칸 크기는 입력 전체를 폭 560에 놓으려고 기본 격자(92x60)보다 줄였다.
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


CASES = [
    ("stack-possible", "가능", [1, 2, 5, 4, 3]),
    ("stack-impossible", "불가능", [1, 2, 5, 3, 4]),
]
OBJ = {1: "1을", 2: "2를", 3: "3을", 4: "4를", 5: "5를"}  # 목적격 조사를 붙인 표기
W, G = 52, 8


def simulate(seq):
    stack, ops, cur, done = [], [], 1, 0
    snap = lambda cap, buried=None: dict(
        stack=list(stack), ops=list(ops), done=done, cap=cap, buried=buried
    )
    frames = [snap("수열의 수를 차례로 꺼내야 한다")]
    for x in seq:
        while cur <= x:
            stack.append(cur)
            ops.append("+")
            frames.append(snap(f"{OBJ[x]} 꺼내려면 아직 안 넣은 {OBJ[cur]} push한다"))
            cur += 1
        if stack[-1] != x:
            frames.append(snap(f"꺼낼 수 {x}은 맨 위의 {stack[-1]} 아래에 있다: NO", x))
            return frames, None
        stack.pop()
        ops.append("-")
        done += 1
        frames.append(snap(f"맨 위가 {x}이므로 pop한다"))
    frames[-1]["cap"] += ". 모두 꺼냈으므로 만들 수 있다"
    return frames, ops


def render(out_dir, name, label, seq):
    frames, ops = simulate(seq)
    out = run_python(f"{len(seq)}\n" + "".join(f"{v}\n" for v in seq))
    assert out == (["NO"] if ops is None else ops)
    total = len(frames) - 1
    for k, f in enumerate(frames):
        f["k"] = k
    x0 = (CANVAS_W - (len(seq) * (W + G) - G)) // 2
    base = HEADER_H + 78 + 4 * 34

    def draw(c, f, solid_bg):
        final = f["k"] == total
        body = header(c, f"{label}: 수열 " + " ".join(map(str, seq)), f["k"], total)
        for i, v in enumerate(seq):
            fill, stroke, sw = c["cell"], c["line"], 1.5
            if i < f["done"]:
                fill, stroke, sw = c["green_t"], c["green"], 2.5
            elif i == f["done"]:
                fill, stroke, sw = c["blue_t"], c["blue"], 3.5
            body += rect(x0 + i * (W + G), HEADER_H, W, 44, fill, stroke, sw)
            body += text(x0 + i * (W + G) + W / 2, HEADER_H + 22, v, c["text"], 24)
        body += text(CANVAS_W / 2, base + 18, "스택", c["muted"], 15, mono=False)
        for level, v in enumerate(f["stack"]):
            y = base - (level + 1) * 34
            fill, stroke, sw = c["orange_t"], c["orange"], 2.5
            if v == f["buried"]:
                fill, stroke, sw = c["blue_t"], c["blue"], 3.5
            body += rect(CANVAS_W / 2 - 40, y, 80, 30, fill, stroke, sw, rx=6)
            body += text(CANVAS_W / 2, y + 15, v, c["text"], 17, weight=700)
        body += text(
            MARGIN,
            base + 52,
            "연산  " + " ".join(f["ops"]),
            c["text"],
            17,
            anchor="start",
            weight=700,
        )
        body += legend(
            c,
            [
                (c["blue_t"], c["blue"], 3.5, "꺼낼 수"),
                (c["orange_t"], c["orange"], 2.5, "스택에 든 수"),
                (c["green_t"], c["green"], 2.5, "꺼낸 수"),
            ],
            base + 88,
        )
        body += caption(
            c,
            base + 126,
            f["cap"],
            c["green"] if final and f["buried"] is None else None,
            700 if final else 500,
        )
        return svg(CANVAS_W, base + 148, body, c, solid_bg)

    print(name, len(frames), [f["cap"] for f in frames])
    emit(out_dir, name, draw, frames, static=False)


def main(out_dir):
    for name, label, seq in CASES:
        render(out_dir, name, label, seq)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE.parent)
