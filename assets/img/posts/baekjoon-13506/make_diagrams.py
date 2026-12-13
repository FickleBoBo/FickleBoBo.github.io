"""BaekJoon #13506 카멜레온 부분 문자열 포스트 1절의 도식(단계 넘기기)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-13506/`)에 프레임별 SVG를 만든다:
  chameleon-{0..4}-{light,dark}.svg   실패 함수 값에서 m을 구하고, 가장 긴 후보부터 줄여 가며 답을 고르는 과정

입력 선택 이유: 지문 예제 `papapapap`이다. 가장 긴 후보(7)가 m = 6보다 커서 버려지고 다음 후보(5)가 답이 되어,
  코드의 `while`이 한 번 도는 경우가 그대로 드러난다.
구성: 포스트 코드의 순서를 따른다. 프레임 0은 실패 함수 `pi`(칸마다 그 위치에서 끝나는 부분이 접두사와 일치하는 길이),
  프레임 1은 마지막 위치를 뺀 최댓값 `mx`(포스트의 m), 프레임 2는 `len = pi.back()`(가장 긴 후보)과 `len > mx` 판정,
  프레임 3은 `len = pi[len - 1]`로 내려간 다음 후보와 `len > mx` 판정, 프레임 4는 출력 `s.substr(0, len)`이다.
  접두사·중간·접미사 막대는 길이 len인 접두사가 문자열의 어디에 놓이는지 보인다(접두사 = 맨 앞, 접미사 = 맨 뒤, 중간 = 값이 len 이상인
  위치에서 끝나는 자리). 칸의 윤곽은 칸을 모두 그린 뒤 칸 안쪽에 그린다.

값은 손으로 적지 않는다. 실패 함수를 직접 구현해 계산하고, 문자열마다 가장 긴 답을 정의대로 완전탐색한 값(접두사이면서 접미사이고 중간에도
있는 가장 긴 부분 문자열)과, 포스트의 C++ 코드를 실제로 돌린 출력(예제와 작은 알파벳의 무작위 문자열 300개)이 같은지 assert로 확인한다.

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
    MARGIN,
    W_EMP,
    caption,
    emit_frames,
    header,
    line,
    rect,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "baekjoon-13506"
S = "papapapap"  # 지문 예제
W = 48  # 칸 폭
LABEL_W = 70
X0 = MARGIN + LABEL_W
IDX_Y = HEADER_H
CELL_Y = IDX_Y + 18
VALUE_Y = CELL_Y + 52
BAR_Y = VALUE_Y + 44 + 38
BAR_ROW = 28
STATUS_Y = BAR_Y + 3 * BAR_ROW + 12
HEIGHT = STATUS_Y + 62


def failure(s):
    pi, j = [0] * len(s), 0
    for i in range(1, len(s)):
        while j > 0 and s[i] != s[j]:
            j = pi[j - 1]
        if s[i] == s[j]:
            pi[i] = j = j + 1
    return pi


def solve(s):
    """포스트 코드와 같은 흐름. (pi, mx, 후보를 거친 len 목록, 답)."""
    pi = failure(s)
    mx = max(pi[:-1], default=0)
    ln = pi[-1]
    seq = [ln]
    while ln > mx:
        ln = pi[ln - 1]
        seq.append(ln)
    return pi, mx, seq, (s[:ln] if ln else "-1")


def brute(s):
    """정의대로: 접두사이면서 접미사이고 중간(첫 글자가 아닌 곳에서 시작해 마지막 글자 전에 끝남)에도 있는 가장 긴 부분 문자열."""
    n = len(s)
    for ln in range(n - 1, 0, -1):
        t = s[:ln]
        if s.endswith(t) and any(s[i : i + ln] == t for i in range(1, n - ln)):
            return t
    return "-1"


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 13506 *.md"):
        return q
    return None


def run_post(inputs):
    """포스트 C++ 코드를 컴파일해 입력마다 돌린 출력 목록. 포스트가 없으면 None."""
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
        return [
            subprocess.run(
                [str(exe)], input=s + "\n", capture_output=True, text=True, check=True
            ).stdout.strip()
            for s in inputs
        ]


PI, MX, SEQ, ANS = solve(S)


def left(i):
    return X0 + i * W


def span(n, end):
    """끝 위치가 end인 길이 n 구간 (시작, 끝)."""
    return (end - n + 1, end)


def build_frames():
    n = len(S)
    first, second = SEQ
    m_end = PI[:-1].index(MX)  # 값이 m인 첫 위치
    assert (first, second, MX, ANS) == (7, 5, 6, "papap")
    # 가장 긴 후보는 중간에 없고, 다음 후보는 중간(m_end가 아닌 자리)에도 있다
    assert not any(S[i : i + first] == S[:first] for i in range(1, n - first))
    assert PI[second - 1 + (n - first)] >= second  # 뒤 first글자 안의 같은 자리
    mid = span(second, second - 1 + (n - first))
    assert S[mid[0] : mid[1] + 1] == S[:second]
    frames = [
        dict(
            cap="pi[i]: 0번째부터 i번째까지에서 접두사와 접미사가 같은 가장 긴 길이(전체는 제외)"
        ),
        dict(
            hot=m_end,
            box=True,
            bars={"접두사": span(MX, MX - 1), "중간": span(MX, m_end)},
            status=(f"m = {MX}: 마지막 위치를 뺀 pi의 최댓값", "text"),
            cap=f"길이 {MX}인 접두사가 2~7번 자리(중간)에도 나타난다",
        ),
        dict(
            hot=n - 1,
            bars={"접두사": span(first, first - 1), "접미사": span(first, n - 1)},
            status=(f"len = pi.back() = {first} > m = {MX}", "no"),
            cap=f"가장 긴 후보 {first}: m보다 커서 중간에 없다",
        ),
        dict(
            hot=first - 1,
            bars={
                "접두사": span(second, second - 1),
                "중간": mid,
                "접미사": span(second, n - 1),
            },
            status=(f"len = pi[{first} − 1] = {second} ≤ m = {MX}", "ok"),
            cap=f"다음 후보 {second}: m 이하라 중간에도 있다. 반복을 멈춘다",
        ),
        dict(
            bars={
                "접두사": span(second, second - 1),
                "중간": mid,
                "접미사": span(second, n - 1),
            },
            status=(f"s.substr(0, {second}) = {ANS}", "ok"),
            cap=f"접두사이면서 접미사이고 중간에도 있는 가장 긴 부분 문자열: {ANS}",
            final=True,
        ),
    ]
    for k, f in enumerate(frames):
        f.update(k=k)
    return frames


def draw(c, f, solid_bg):
    final = f.get("final", False)
    bar_color = c["ok"] if final else c["judge"]
    body = header(c, S, f["k"], 4)

    def label(y, s, color=None):
        return text(MARGIN, y, s, color or c["muted"], 14, anchor="start", mono=False)

    body += label(CELL_Y + 22, "문자")
    body += label(VALUE_Y + 22, "pi")
    for i, ch in enumerate(S):
        x = left(i)
        body += text(x + W / 2, IDX_Y + 7, i, c["muted"], 12)
        body += rect(x, CELL_Y, W, 44, c["cell"], c["line"], 1, rx=0)
        body += text(x + W / 2, CELL_Y + 22, ch, c["text"], 22)
        body += rect(x, VALUE_Y, W, 44, c["cell"], c["line"], 1, rx=0)
        body += text(x + W / 2, VALUE_Y + 22, PI[i], c["text"], 22, weight=W_EMP)
    # 읽는 칸의 윤곽은 칸을 모두 그린 뒤 칸 안쪽에 그린다
    hot = f.get("hot")
    if hot is not None:
        col = c["ok"] if final else c["judge"]
        fill = c["judge_t"]
        body += rect(left(hot), VALUE_Y, W, 44, fill, c["line"], 1, rx=0)
        body += text(
            left(hot) + W / 2, VALUE_Y + 22, PI[hot], c["text"], 22, weight=W_EMP
        )
        body += rect(left(hot) + 2.5, VALUE_Y + 2.5, W - 5, 39, "none", col, 3.5, rx=0)
    if f.get("box"):
        x1, x2 = left(0), left(len(S) - 1)
        body += rect(x1 - 4, VALUE_Y - 4, x2 - x1 + 8, 52, "none", c["ink"], 2, rx=3)
    for row, name in enumerate(("접두사", "중간", "접미사")):
        y = BAR_Y + row * BAR_ROW
        a, b = f.get("bars", {}).get(name, (0, -1))
        body += label(y, f"{name} {b - a + 1}" if b >= a else name)
        body += line(left(0), y, left(len(S)), y, c["dim"], 1)
        if b >= a:
            body += line(left(a) + 4, y, left(b + 1) - 4, y, bar_color, 8)
    if "status" in f:
        s, kind = f["status"]
        body += text(
            MARGIN,
            STATUS_Y,
            s,
            c[kind],
            16,
            anchor="start",
            mono=False,
            weight=W_EMP,
        )
    body += caption(
        c,
        STATUS_Y + 34,
        f["cap"],
        c["ok"] if final else None,
        700 if final else 500,
    )
    return svg(CANVAS_W, HEIGHT, body, c, solid_bg)


def main(out_dir):
    out_dir = Path(out_dir)
    # 예제와 무작위 문자열에서 포스트 코드·정의대로의 완전탐색·이 스크립트의 계산이 모두 같다
    rng = random.Random(13506)
    cases = [S, "a", "aa", "aaa", "ab", "abcabc", "abab"] + [
        "".join(rng.choice("ab") for _ in range(rng.randint(1, 14))) for _ in range(300)
    ]
    outs = run_post(cases)
    for s_, o in zip(cases, outs or [None] * len(cases)):
        assert solve(s_)[3] == brute(s_), (s_, solve(s_)[3], brute(s_))
        assert o is None or o == brute(s_), (s_, o, brute(s_))
    assert PI == [0, 0, 1, 2, 3, 4, 5, 6, 7] and ANS == "papap"
    print(
        "포스트 코드 대조:",
        "생략" if outs is None else f"일치(예제와 무작위 {len(cases) - 7}개, C++)",
    )
    frames = build_frames()
    emit_frames(out_dir, "chameleon", draw, frames)
    alt = (
        "papapapap의 실패 함수 값에서 마지막을 뺀 최댓값 m = 6을 구하고, 가장 긴 후보 7이 m보다 커 중간에 없어 버려진 뒤 "
        "다음 후보 5가 m 이하라 중간에도 있음을 확인해 papap을 답으로 고르는 과정"
    )
    block = stepper_block(SLUG, "chameleon", len(frames) - 1, alt)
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
