"""BaekJoon #13506 카멜레온 부분 문자열의 실패 함수 활용 도식(GIF)을 만든다: chameleon-{light,dark}.gif

입력 선택 이유: 지문 예제 `papapapap`. 첫 후보(7)는 m = 6보다 커서 버려지고 다음 후보(5)가 답이 되어,
m을 구하는 단계와 후보를 따라 내려가는 단계가 한 번씩 모두 드러난다.
같은 폴더(`assets/img/posts/baekjoon-13506/`)에 결과를 만든다. 칸 크기는 글자 9개를 폭 560에 놓으려고 기본 격자(92x60)보다 줄였다.
값은 풀이 로직을 실행해 얻고, 포스트의 C++ 코드를 실제로 컴파일해 돌린 결과와 assert로 대조한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더
"""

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
    caption,
    emit,
    header,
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
                rf"```{re.escape(lang)}\n(.*?)```", p.read_text(), re.DOTALL
            ).group(1)
    raise FileNotFoundError(number)


def run_cpp(stdin):
    # macOS에는 bits/stdc++.h가 없어 표준 헤더로 바꿔 컴파일한다
    code = post_code("c++").replace(
        "#include <bits/stdc++.h>",
        "#include <iostream>\n#include <string>\n#include <vector>",
    )
    with tempfile.TemporaryDirectory() as tmp:
        src, exe = Path(tmp) / "a.cpp", Path(tmp) / "a"
        src.write_text(code)
        subprocess.run(["g++", "-std=c++20", "-o", exe, src], check=True)
        p = subprocess.run(
            [exe], input=stdin, capture_output=True, text=True, check=True
        )
    return p.stdout.strip()


S = "papapapap"


def failure(s):
    pi, j = [0] * len(s), 0
    for i in range(1, len(s)):
        while j > 0 and s[i] != s[j]:
            j = pi[j - 1]
        if s[i] == s[j]:
            j += 1
            pi[i] = j
    return pi


PI = failure(S)
M = max(PI[:-1])
FIRST = PI[-1]
SECOND = PI[FIRST - 1]

W, G = 48, 5
LABEL_W = 62
X0 = MARGIN + LABEL_W
CELL_Y = HEADER_H
VALUE_Y = CELL_Y + 52
BAR_Y = VALUE_Y + 70
BAR_ROW = 28
STATUS_Y = BAR_Y + 3 * BAR_ROW + 14


def left(i):
    return X0 + i * (W + G)


def occurrences(length, start):
    assert S[start : start + length] == S[:length]
    return (start, start + length - 1)


def build_frames():
    end_of_m = PI[:-1].index(M)  # 값이 m인 위치
    start_of_m = end_of_m - M + 1
    assert start_of_m > 0 and end_of_m < len(S) - 1
    assert FIRST > M >= SECOND > 0
    chain = [FIRST]
    while PI[chain[-1] - 1] > 0:
        chain.append(PI[chain[-1] - 1])
    assert chain == [n for n in range(len(S) - 1, 0, -1) if S[:n] == S[-n:]]
    assert chain[1] == SECOND
    # 가장 긴 후보는 중간에 없고, 다음 후보는 뒤 FIRST글자의 앞부분에 자동으로 나타난다
    assert not any(S[i : i + FIRST] == S[:FIRST] for i in range(1, len(S) - FIRST))
    middle = len(S) - FIRST
    assert 0 < middle and middle + SECOND < len(S)

    def ends(n):
        return {"접두사": occurrences(n, 0), "접미사": occurrences(n, len(S) - n)}

    answer = {**ends(SECOND), "중간": occurrences(SECOND, middle)}
    return [
        {
            "hot": None,
            "scan": False,
            "bars": {},
            "m": False,
            "cap": "각 위치의 실패 함수 값을 구해 둔다",
        },
        {
            "hot": len(S) - 1,
            "scan": False,
            "bars": ends(FIRST),
            "m": False,
            "cap": f"가장 긴 후보: 마지막 위치의 값 {FIRST}",
        },
        {
            "hot": FIRST - 1,
            "scan": False,
            "bars": answer,
            "m": False,
            "cap": f"다음 후보 {SECOND}: 뒤 {FIRST}글자의 앞부분이라 중간에도 있다",
        },
        {
            "hot": end_of_m,
            "scan": True,
            "bars": {"중간": occurrences(M, start_of_m)},
            "m": True,
            "cap": f"남은 확인: {FIRST}도 중간에 있나? 마지막을 뺀 최댓값 m = {M}",
        },
        {
            "hot": FIRST - 1,
            "scan": False,
            "bars": answer,
            "m": True,
            "cap": f"{FIRST}은 m보다 커서 중간에 없다. 다음 후보 {SECOND}가 답",
        },
    ]


def draw(c, f, solid_bg):
    final = f["k"] == f["total"]
    body = header(c, S, f["k"], f["total"])

    def label(y, s):
        return text(MARGIN, y, s, c["muted"], 15, anchor="start", mono=False)

    body += label(CELL_Y + 22, "문자")
    body += label(VALUE_Y + 22, "값")
    for i, ch in enumerate(S):
        x = left(i)
        body += rect(x, CELL_Y, W, 44, c["cell"], c["line"], 1.5)
        body += text(x + W / 2, CELL_Y + 22, ch, c["text"], 22)
        fill, stroke, sw = c["cell"], c["line"], 1.5
        if i == f["hot"]:
            fill, stroke, sw = c["blue_t"], c["blue"], 3.5
            if final:
                fill, stroke = c["green_t"], c["green"]
        body += rect(x, VALUE_Y, W, 44, fill, stroke, sw)
        body += text(x + W / 2, VALUE_Y + 22, PI[i], c["text"], 22, weight=700)
    if f["scan"]:
        width = (len(S) - 1) * (W + G) - G
        body += rect(left(0) - 3, VALUE_Y - 4, width + 6, 52, "none", c["ink"], 2)
    for row, name in enumerate(("접두사", "중간", "접미사")):
        y = BAR_Y + row * BAR_ROW
        a, b = f["bars"].get(name, (0, -1))
        body += label(y, f"{name} {b - a + 1}" if b >= a else name)
        body += line(left(0), y, left(len(S) - 1) + W, y, c["dim"], 1)
        if name in f["bars"]:
            color = c["green"] if final else c["blue"]
            body += line(left(a) + 5, y, left(b) + W - 5, y, color, 8)
    if f["m"]:
        body += text(
            MARGIN, STATUS_Y, f"m = {M}", c["text"], 17, anchor="start", weight=700
        )
    if final:
        body += text(
            120,
            STATUS_Y,
            f"답 {S[:SECOND]}",
            c["green"],
            17,
            anchor="start",
            mono=False,
            weight=700,
        )
    body += caption(
        c,
        STATUS_Y + 34,
        f["cap"],
        c["green"] if final else None,
        700 if final else 500,
    )
    return svg(CANVAS_W, STATUS_Y + 56, body, c, solid_bg)


def main(out_dir):
    assert run_cpp(S + "\n") == S[:SECOND]
    print(S, PI, "m =", M, "후보", FIRST, "->", SECOND, S[:SECOND])
    frames = build_frames()
    for k, f in enumerate(frames):
        f.update(k=k, total=len(frames) - 1)
    emit(out_dir, "chameleon", draw, frames, static=False)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE.parent)
