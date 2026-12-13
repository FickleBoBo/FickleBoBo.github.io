"""BaekJoon #2504 괄호의 값 포스트 1절의 도식(단계 넘기기)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-2504/`)에 프레임별 SVG를 만든다:
  bracket-value-{0..8}-{light,dark}.svg   `(()[[]])`를 왼쪽부터 읽으며 배수를 곱하고, 안이 빈 쌍이 닫힐 때만 더해 22를 얻는 과정

입력 선택 이유: 포스트 본문의 예 `(()[[]])`(값 2 x (2 + 3 x 3) = 22)이다. 소괄호·대괄호가 모두 나오고, 안이 빈 쌍 두 개(`()`·`[]`)만 항이 되며,
  나머지 닫는 괄호(`]`·`)`)는 더하지 않는 경우가 한 번씩 드러난다.
구성: 포스트 코드의 순서를 따른다. 프레임 k는 글자 k개를 처리한 뒤의 상태이고 프레임 0은 시작이다. 여는 괄호는 `mul`에 2나 3을 곱하고 스택에 넣는다.
  닫는 괄호는 바로 앞 글자가 짝이 되는 여는 괄호일 때만 `sum += mul`을 하고, `mul`을 2나 3으로 나누고 스택에서 뺀다. 스택은 아래에서 위로 쌓고
  칸마다 괄호와 그 배수를 적으며, `mul`은 스택 칸의 배수를 곱한 식으로 쓴다. 파랑 윤곽 = 지금 처리한 글자(새로 넣은 스택 칸), 주황 윤곽 = 닫는
  괄호일 때 비교하는 바로 앞 글자. 윤곽은 칸을 모두 그린 뒤 칸 안쪽에 그린다.

값은 손으로 적지 않는다. 포스트 코드와 같은 흐름으로 계산하고, 괄호 문자열을 정의대로 재귀로 계산하는 독립 구현, 포스트의 Java·C++·Python 코드를
실제로 돌린 출력(예제와 올바른·잘못된 무작위 괄호열 200개)이 모두 같은지 assert로 확인한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    HEADER_H,
    W_EMP,
    caption,
    emit_frames,
    header,
    legend,
    rect,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "baekjoon-2504"
S = "(()[[]])"  # 포스트 본문의 예
FACTOR = {"(": 2, "[": 3}
PAIR = {")": "(", "]": "["}
CW = 52  # 글자 칸 폭
CX0 = (CANVAS_W - len(S) * CW) // 2
CY = HEADER_H + 6
SLOT_W, SLOT_H = 84, 38
STACK_X = 72
STACK_BOTTOM = CY + 46 + 46 + 3 * SLOT_H  # 맨 아래 칸의 아래쪽 y
VAL_X = 230
HEIGHT = STACK_BOTTOM + 126


# ── 계산 ──
def post_flow(s):
    """포스트 코드와 같은 흐름. 글자마다 처리 뒤의 상태를 모은다. 올바르지 않으면 None 상태에서 멈추고 0."""
    stack, total, mul, prv = [], 0, 1, ""
    states = [dict(stack=[], mul=1, total=0, terms=[], add=False)]
    terms = []
    for c in s:
        add = False
        if c in FACTOR:
            mul *= FACTOR[c]
            stack.append(c)
        else:
            if not stack or stack[-1] != PAIR[c]:
                return 0, states
            if prv == PAIR[c]:
                total += mul
                terms.append(mul)
                add = True
            mul //= FACTOR[PAIR[c]]
            stack.pop()
        prv = c
        states.append(
            dict(stack=list(stack), mul=mul, total=total, terms=list(terms), add=add)
        )
    return (total if not stack else 0), states


def value(s):
    """정의대로 재귀로 계산한 괄호값. 올바르지 않으면 0."""
    pos = 0

    def seq():
        nonlocal pos
        out = 0
        while pos < len(s) and s[pos] in FACTOR:
            out += one()
        return out

    def one():
        nonlocal pos
        o = s[pos]
        pos += 1
        inner = seq()
        if pos >= len(s) or s[pos] != {"(": ")", "[": "]"}[o]:
            raise ValueError
        pos += 1
        return FACTOR[o] * (inner or 1)

    try:
        v = seq()
    except ValueError:
        return 0
    return v if pos == len(s) else 0


def random_valid(rng, n):
    if n == 0:
        return ""
    k = rng.randrange(0, n)  # 앞 쌍 안쪽 길이 = 2k, 나머지 = 2(n-1-k)
    o, c = rng.choice(["()", "[]"])
    return o + random_valid(rng, k) + c + random_valid(rng, n - 1 - k)


def random_cases(rng, count):
    out = []
    while len(out) < count:
        s = random_valid(rng, rng.randint(0, 6))
        if rng.random() < 0.5 and s:  # 글자 하나를 바꾸거나 지워 잘못된 열을 섞는다
            i = rng.randrange(len(s))
            s = rng.choice(
                [s[:i] + s[i + 1 :], s[:i] + rng.choice("()[]") + s[i + 1 :], s[:i]]
            )
        if s:
            out.append(s)
    return out


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 2504 *.md"):
        return q
    return None


def run_post(inputs):
    """포스트의 Java·C++·Python 코드를 입력마다 돌린 출력. 포스트가 없으면 None."""
    q = post_path()
    if q is None:
        return None
    body = q.read_text()
    java = re.search(r"```java\n(.*?)```", body, re.S).group(1)
    cpp = re.search(r"```c\+\+\n(.*?)```", body, re.S).group(1)
    py = re.search(r"```python\n(.*?)```", body, re.S).group(1)
    outs = {}
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "Main.java").write_text(java)
        subprocess.run(
            ["javac", "-d", str(d), str(d / "Main.java")],
            check=True,
            capture_output=True,
        )
        (d / "a.cpp").write_text(cpp)
        # macOS의 clang에는 bits/stdc++.h가 없어, 임시 폴더에 같은 이름의 헤더를 만들어 끼워 넣는다
        shim = d / "shim" / "bits"
        shim.mkdir(parents=True)
        (shim / "stdc++.h").write_text(
            "".join(
                f"#include <{h}>\n"
                for h in ("algorithm", "iostream", "stack", "string", "vector")
            )
        )
        subprocess.run(
            [
                "g++",
                "-std=c++23",
                "-O2",
                f"-I{shim.parent}",
                "-o",
                str(d / "a.out"),
                str(d / "a.cpp"),
            ],
            check=True,
            capture_output=True,
        )
        cmds = {
            "java": ["java", "-cp", str(d), "Main"],
            "c++": [str(d / "a.out")],
            "python": [sys.executable, "-I", "-c", py],
        }
        for name, cmd in cmds.items():
            outs[name] = [
                subprocess.run(
                    cmd, input=s + "\n", capture_output=True, text=True, check=True
                ).stdout.strip()
                for s in inputs
            ]
    return outs


# ── 그리기 ──
def make_draw(states):
    n = len(S)

    def draw(c, f, solid_bg):
        k = f["k"]
        st = states[k]
        final = k == n
        body = header(c, S, k, n)
        # 글자 칸
        for i, ch in enumerate(S):
            body += rect(CX0 + i * CW, CY, CW, 46, c["cell"], c["line"], 1, rx=0)
            body += text(CX0 + i * CW + CW / 2, CY + 23, ch, c["text"], 24)
        # 스택(아래에서 위로)
        sx, sb = STACK_X, STACK_BOTTOM
        body += text(
            sx + SLOT_W / 2, sb - 3 * SLOT_H - 12, "스택", c["muted"], 14, mono=False
        )
        for j in range(3):
            y = sb - (j + 1) * SLOT_H
            body += rect(sx, y, SLOT_W, SLOT_H, c["cell"], c["line"], 1, rx=0)
        for j, o in enumerate(st["stack"]):
            y = sb - (j + 1) * SLOT_H
            body += text(
                sx + SLOT_W / 2,
                y + SLOT_H / 2,
                f"{o}  × {FACTOR[o]}",
                c["text"],
                18,
                weight=W_EMP,
            )
        # 값
        expr = " × ".join(str(FACTOR[o]) for o in st["stack"]) or "1"
        mul_s = f"{expr} = {st['mul']}" if len(st["stack"]) > 1 else str(st["mul"])
        body += text(VAL_X, CY + 46 + 38, "mul", c["muted"], 15, anchor="start")
        body += text(
            VAL_X + 50, CY + 46 + 38, mul_s, c["text"], 22, anchor="start", weight=W_EMP
        )
        terms = st["terms"]
        sum_s = " + ".join(map(str, terms)) + (
            f" = {st['total']}" if len(terms) > 1 else ""
        )
        sum_s = sum_s or "0"
        body += text(VAL_X, CY + 46 + 90, "sum", c["muted"], 15, anchor="start")
        body += text(
            VAL_X + 50,
            CY + 46 + 90,
            sum_s,
            c["ok"] if st["add"] or final else c["text"],
            22,
            anchor="start",
            weight=W_EMP,
        )
        # 윤곽은 칸을 모두 그린 뒤 칸 안쪽에
        if k:
            ch = S[k - 1]
            x = CX0 + (k - 1) * CW
            if ch in PAIR and k >= 2:
                px = CX0 + (k - 2) * CW
                body += rect(
                    px + 2.5, CY + 2.5, CW - 5, 41, "none", c["orange"], 3.5, rx=0
                )
            body += rect(x + 2.5, CY + 2.5, CW - 5, 41, "none", c["judge"], 3.5, rx=0)
            if ch in FACTOR:
                j = len(st["stack"]) - 1
                y = sb - (j + 1) * SLOT_H
                body += rect(
                    sx + 2.5,
                    y + 2.5,
                    SLOT_W - 5,
                    SLOT_H - 5,
                    "none",
                    c["judge"],
                    3.5,
                    rx=0,
                )
        body += caption(
            c,
            STACK_BOTTOM + 42,
            f["cap"],
            c["ok"] if final else None,
            700 if final else 500,
        )
        body += legend(
            c,
            [
                (c["cell"], c["judge"], 3.5, "지금 처리한 글자"),
                (c["cell"], c["orange"], 3.5, "바로 앞 글자(닫는 괄호일 때)"),
            ],
            STACK_BOTTOM + 84,
            cols=2,
            col_w=190,
        )
        return svg(CANVAS_W, HEIGHT, body, c, solid_bg)

    return draw


def captions(states):
    caps = ["시작: mul = 1, sum = 0, 스택은 비어 있다"]
    prv = ""
    for k, ch in enumerate(S, 1):
        prev, cur = states[k - 1], states[k]
        if ch in FACTOR:
            caps.append(
                f"{ch}: mul = {prev['mul']} × {FACTOR[ch]} = {cur['mul']}, 스택에 넣는다"
            )
        else:
            div = FACTOR[PAIR[ch]]
            head = (
                f"{ch}: 바로 앞 글자가 여는 괄호 {prv}라서 sum += {prev['mul']}"
                if cur["add"]
                else f"{ch}: 바로 앞 글자가 닫는 괄호 {prv}라서 더하지 않는다"
            )
            caps.append(
                f"{head}, mul = {prev['mul']} / {div} = {cur['mul']}, 스택에서 뺀다"
            )
        prv = ch
    caps[-1] = f"끝: 스택이 비었으니 sum = {states[-1]['total']}가 괄호값"
    return caps


def main(out_dir):
    out_dir = Path(out_dir)
    total, states = post_flow(S)
    assert value(S) == total == 22 and len(states) == len(S) + 1
    assert [t for st in states for t in st["terms"][-1:] if st["add"]] == [4, 18]
    assert states[-1]["stack"] == [] and states[-1]["mul"] == 1
    assert max(len(st["stack"]) for st in states) == 3
    cases = [S, "()", "[]", "(]", "([)]", "(()", "())", "]", "(()[[]])"] + random_cases(
        random.Random(2504), 200
    )
    outs = run_post(cases)
    for s_ in cases:
        assert post_flow(s_)[0] == value(s_), (s_, post_flow(s_)[0], value(s_))
    if outs is not None:
        want = [str(value(s_)) for s_ in cases]
        assert all(v == want for v in outs.values()), {
            k: [(s_, a, b) for s_, a, b in zip(cases, v, want) if a != b][:3]
            for k, v in outs.items()
        }
    print(
        "포스트 코드 대조:",
        "생략"
        if outs is None
        else f"일치(예제와 무작위 {len(cases) - 9}개, Java·C++·Python)",
    )
    caps = captions(states)
    frames = [dict(k=k, cap=caps[k]) for k in range(len(S) + 1)]
    emit_frames(out_dir, "bracket-value", make_draw(states), frames)
    alt = (
        "괄호열 (()[[]])를 왼쪽부터 읽으며 여는 괄호에서 배수 mul에 2나 3을 곱해 스택에 넣고, 닫는 괄호에서 바로 앞 글자가 짝일 때만 mul을 sum에 "
        "더한 뒤 나눈다. 더해지는 항은 4와 18이고 끝에서 스택이 비어 괄호값 22를 얻는 과정"
    )
    block = stepper_block(SLUG, "bracket-value", len(frames) - 1, alt)
    pp = post_path()
    in_post = pp.read_text() if pp else None
    print("alt:", alt)
    print(
        "포스트 스테퍼 블록 대조:",
        "생략"
        if in_post is None
        else ("일치" if block in in_post else "아직 포스트에 없음"),
    )
    print("→", out_dir)
    return block


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT)
