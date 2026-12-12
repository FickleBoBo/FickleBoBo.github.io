"""Codeforces #2275D Precision Alignment 포스트 1절의 "막힌 실험실" 도식(프레임별 SVG)을 만든다.

같은 폴더(`assets/img/posts/codeforces-2275d/`)에 만든다:
  stuck-lab-{0..5}-{light,dark}.svg   (a, b, c) = (1, 2, 3)에서 합을 1 올리는 전 과정(다섯 단계)을 프레임마다 낸 SVG.
                                      포스트 1절의 이전·다음 버튼 도식이 읽는다(GIF는 쓰지 않는다).

입력 선택 이유: a < b < c인 가장 작은 모양이고 b 쪽과 c 쪽의 m이 1로 같아 m = 2가 되며, "깎았다가 되찾는" 과정이
  다섯 연산으로 짧게 끝난다. 글에서 "합을 1 올리는 데 5번"으로 인용하는 예다.
구성: 위쪽은 세 값과 값 사이의 대소(막힘이 풀리는 순간 a > b가 초록으로 켜진다), 아래쪽은 연산마다의 합을 이은 선과
  원래 합의 기준선이다. 마지막 프레임에 선의 세 구간을 깎기 m번·되찾기 m번·올리기 d번으로 이름 붙여 d + 2m을 보인다.
색: judge(파랑)=이번에 바꾼 값과 지금의 합, ok(초록)=막힘이 풀리는 조건과 결론. 빨강은 쓰지 않는다(합이 내려가는 것은 걸러짐이 아니다).

값은 손으로 적지 않고 지문의 연산(a += sgn(b - c), b += sgn(a - c), c += sgn(a - b))을 실행해 얻고,
모든 연산 순서를 너비 우선으로 훑은 최소 횟수와 글의 d + 2m이 같은지, 포스트의 C++ 코드를 컴파일해 돌린 답이
이 한 실험실의 합 변화와 맞는지 assert로 대조한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import re
import subprocess
import sys
import tempfile
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    HEADER_H,
    MARGIN,
    NUM_L,
    W_EMP,
    caption,
    circle,
    emit_frames,
    header,
    line,
    mark,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "codeforces-2275d"
NAME = "stuck-lab"
START = (1, 2, 3)
OPS = [
    1,
    1,
    2,
    2,
    2,
]  # 바꾸는 값의 번호(0=a, 1=b, 2=c): b를 두 번 내리고 c를 세 번 올린다
VARS = "abc"

COL_X = [140, 280, 420]  # 세 값의 가운데 x
NAME_Y, VAL_Y, DELTA_Y = HEADER_H + 10, HEADER_H + 38, HEADER_H + 68
PT_X0, PT_DX = 110, 72  # 합 선의 점 간격
SUM_Y = {7: 180, 6: 208, 5: 236, 4: 264}  # 합 → y(한 칸 28)
BRACKET_Y = 292
CAPTION_Y = 342
H = 362


def sgn(x):
    return (x > 0) - (x < 0)


def apply(state, i):
    """지문의 연산 하나: i번째 값이 바뀐다."""
    a, b, c = state
    if i == 0:
        a += sgn(b - c)
    elif i == 1:
        b += sgn(a - c)
    else:
        c += sgn(a - b)
    return (a, b, c)


def min_ops(start, target):
    """합이 target 이상이 되는 최소 연산 횟수(모든 연산 순서를 너비 우선으로 탐색)."""
    seen = {start}
    q = deque([(start, 0)])
    while q:
        s, d = q.popleft()
        if sum(s) >= target:
            return d
        for i in range(3):
            n = apply(s, i)
            if n not in seen:
                seen.add(n)
                q.append((n, d + 1))


def rel(x, y):
    return "<" if x < y else ">" if x > y else "="


def build_frames():
    states = [START]
    for i in OPS:
        states.append(apply(states[-1], i))
    sums = [sum(s) for s in states]
    a, b, c = START
    d = 1
    m = min(b - a, c - b) + 1
    # 글의 논증과 대조: 시작에서 어떤 연산도 합을 늘리지 못하고, b를 두 번 내려야 a > b가 되며,
    # 그다음부터 c를 올릴 때마다 합이 1씩 오른다.
    assert all(sum(apply(START, i)) < sum(START) for i in range(3))
    assert sums == [6, 5, 4, 5, 6, 7]
    assert states[1] == (1, 1, 3) and all(
        sum(apply(states[1], i)) <= sums[1] for i in range(3)
    )
    assert states[2][0] > states[2][1] and sum(apply(states[2], 2)) == sums[2] + 1
    assert sums[-1] == sum(START) + d
    assert len(OPS) == min_ops(START, sum(START) + d) == d + 2 * m == 5
    assert m == 2 and OPS.count(1) == m and OPS.count(2) == m + d
    caps = [
        "a < b < c라 어느 연산도 합을 늘리지 못한다",
        f"b를 내렸다(합 {sums[1]}). 아직 a = b라 못 늘린다",
        "a > b가 되어 이제 c를 올릴 수 있다",
        f"c를 올렸다(합 {sums[3]})",
        f"합이 원래 값 {sums[0]}에 돌아왔다(내림 {m}번 + 회복 {m}번)",
        f"합을 {d} 올리는 데 모두 {len(OPS)}번(d + 2m = {d} + {2 * m})",
    ]
    frames = []
    for k, s in enumerate(states):
        frames.append(
            dict(
                step=k,
                state=s,
                sums=sums[: k + 1],
                changed=OPS[k - 1] if k else None,
                delta=(s[OPS[k - 1]] - states[k - 1][OPS[k - 1]]) if k else 0,
                caption=caps[k],
                final=k == len(states) - 1,
            )
        )
    return frames, states, sums, m, d


def pt(k, s):
    return PT_X0 + k * PT_DX, SUM_Y[s]


def make_draw(total, m, d):
    def draw(c, f, solid_bg):
        body = header(c, "(a, b, c) = (1, 2, 3)", f["step"], total)
        # 위쪽: 세 값과 값 사이의 대소
        for j, v in enumerate(f["state"]):
            x = COL_X[j]
            body += text(x, NAME_Y, VARS[j], c["muted"], 13, mono=False)
            state = "now" if f["changed"] == j else "idle"
            body += mark(c, x, VAL_Y, v, state, NUM_L)
            if f["changed"] == j:
                body += text(
                    x,
                    DELTA_Y,
                    f"{f['delta']:+d}".replace("-", "−"),
                    c["judge"],
                    13,
                    weight=W_EMP,
                )
        a, b, cc = f["state"]
        for j, (x, y) in enumerate(((a, b), (b, cc))):
            r = rel(x, y)
            gx = (COL_X[j] + COL_X[j + 1]) // 2
            if r == ">":
                body += text(gx, VAL_Y, r, c["ok"], 24, weight=W_EMP)
            else:
                body += text(gx, VAL_Y, r, c["muted"], 20)
        # 아래쪽: 연산마다의 합(선)과 원래 합의 기준선
        base = SUM_Y[f["sums"][0]]
        body += (
            f'<line x1="40" y1="{base}" x2="{CANVAS_W - 16}" y2="{base}" '
            f'stroke="{c["line"]}" stroke-width="1.2" stroke-dasharray="5 5"/>'
        )
        body += text(
            CANVAS_W - MARGIN,
            base - 14,
            f"원래 합 {f['sums'][0]}",
            c["muted"],
            13,
            anchor="end",
            mono=False,
        )
        n = len(f["sums"])
        for k in range(1, n):
            x1, y1 = pt(k - 1, f["sums"][k - 1])
            x2, y2 = pt(k, f["sums"][k])
            last_seg = k == n - 1 and f["step"] > 0
            body += line(
                x1,
                y1,
                x2,
                y2,
                c["judge"] if last_seg and not f["final"] else c["line"],
                2.5 if last_seg and not f["final"] else 2,
            )
        for k, s in enumerate(f["sums"]):
            x, y = pt(k, s)
            cur = k == n - 1
            if cur and f["final"]:
                body += circle(x, y, 6, c["ok"], c["ok"], 0)
                body += text(x, y - 18, s, c["ok"], 15, weight=W_EMP)
            elif cur:
                body += circle(x, y, 6, c["judge"], c["judge"], 0)
                body += text(x, y - 18, s, c["judge"], 15, weight=W_EMP)
            else:
                body += circle(x, y, 4, c["dim"], c["dim"], 0)
                body += text(x, y - 16, s, c["dim"], 13)
        # 마지막 프레임: 선의 세 구간에 이름을 붙인다(깎기 m번, 되찾기 m번, 올리기 d번)
        if f["final"]:
            spans = [
                (0, m, f"깎기 {m}번 (m)", c["muted"]),
                (m, 2 * m, f"되찾기 {m}번 (m)", c["muted"]),
                (2 * m, 2 * m + d, f"올리기 {d}번 (d)", c["ok"]),
            ]
            for k1, k2, label, col in spans:
                x1, x2 = PT_X0 + k1 * PT_DX + 3, PT_X0 + k2 * PT_DX - 3
                body += line(x1, BRACKET_Y, x2, BRACKET_Y, col, 2)
                body += line(x1, BRACKET_Y - 5, x1, BRACKET_Y, col, 2)
                body += line(x2, BRACKET_Y - 5, x2, BRACKET_Y, col, 2)
                body += text(
                    (x1 + x2) / 2,
                    BRACKET_Y + 16,
                    label,
                    col,
                    13,
                    mono=False,
                    weight=W_EMP if col == c["ok"] else 500,
                )
        body += caption(
            c,
            CAPTION_Y,
            f["caption"],
            c["ok"] if f["final"] else None,
            700 if f["final"] else 500,
        )
        return svg(CANVAS_W, H, body, c, solid_bg)

    return draw


def post_path():
    for p in (REPO / "_posts").glob("codeforces/*2275D*.md"):
        return p
    return None


def post_cpp_answer(k):
    """포스트의 C++ 코드를 컴파일해 한 실험실(1, 2, 3), 연산 k번의 답을 얻는다. 포스트가 없으면 None(컴파일 실패는 멈춘다)."""
    p = post_path()
    if p is None:
        return None
    code = re.search(r"```c\+\+\n(.*?)```", p.read_text(), re.S).group(1)
    with tempfile.TemporaryDirectory() as td:
        src, exe = Path(td) / "s.cpp", Path(td) / "s"
        # macOS의 clang에는 bits/stdc++.h가 없어 같은 뜻의 표준 헤더로 바꿔 컴파일한다
        code = code.replace(
            "#include <bits/stdc++.h>",
            "#include <algorithm>\n#include <iostream>\n#include <vector>",
        )
        src.write_text(code)
        r = subprocess.run(
            ["g++", "-std=c++23", "-O2", "-o", str(exe), str(src)],
            capture_output=True,
            text=True,
        )
        assert r.returncode == 0, r.stderr
        out = subprocess.run(
            [str(exe)], input=f"1\n1 {k}\n1 2 3\n", capture_output=True, text=True
        ).stdout
        return int(out)


def make_alt(sums):
    s = ", ".join(map(str, sums))
    return (
        f"(a, b, c) = (1, 2, 3)에서 b를 {OPS.count(1)}번 내려 a > b가 되게 한 뒤 c를 {OPS.count(2)}번 올려, "
        f"합이 {s}로 바뀌며 합을 1 올리는 데 {len(OPS)}번이 드는 과정"
    )


def main(out_dir):
    frames, states, sums, m, d = build_frames()
    for f in frames:
        print(f["step"], f["state"], "합", f["sums"][-1], "|", f["caption"])
    # 포스트 코드 대조: 연산 5번이면 합 7, 4번이면 6이 한계다(한 실험실의 합 변화와 같다)
    ans5, ans4 = post_cpp_answer(len(OPS)), post_cpp_answer(len(OPS) - 1)
    assert (ans5, ans4) in ((sums[-1], sums[0]), (None, None)), (ans5, ans4)
    print(
        "포스트 코드 대조:",
        "생략" if ans5 is None else f"일치(k=5 → {ans5}, k=4 → {ans4})",
    )
    out_dir = Path(out_dir)
    emit_frames(out_dir, NAME, make_draw(len(frames) - 1, m, d), frames)
    alt = make_alt(sums)
    block = stepper_block(SLUG, NAME, len(frames) - 1, alt)
    p = post_path()
    in_post = p.read_text() if p else None
    print("alt:", alt)
    print(
        "포스트 스테퍼 블록 대조:",
        "생략"
        if in_post is None
        else ("일치" if block in in_post else "아직 포스트에 없음"),
    )
    print("→", out_dir)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT)
