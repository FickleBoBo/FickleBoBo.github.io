"""BaekJoon #2373 Fibonacci Game 포스트 아이디어의 도식(정적 SVG)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-2373/`)에 만든다:
  segments-{light,dark}.svg   N = 2 ~ 20의 답을 피보나치 수 F에서 시작하는 구간으로 나눠 늘어놓고,
                              F = 13의 구간이 F = 8의 구간과 F = 5의 구간을 이어 붙인 모양임을 색으로 보인다

입력 선택 이유: 지문 예제 N = 100은 칸이 80개가 넘어 한 장에 읽히지 않는다. N = 20까지면 구간이 다섯 개이고
  마지막 구간(8칸)에서 앞 구간 5칸, 이음매 1칸, 그 앞 구간의 나머지 2칸이 모두 드러난다.
색: 파랑 = 직전 구간(F = 8), 주황 = 그 앞 구간(F = 5), 초록 = 뒤에 붙인 구간의 첫 칸(-1 대신 F를 빼고 남은 수).

값은 손으로 적지 않는다. 남은 개수와 상한을 상태로 둔 완전탐색으로 N = 2 ~ 20의 답을 구하고,
포스트의 C++ 코드를 실제로 돌린 출력과 같은지, 마지막 구간이 앞 두 구간을 이어 붙인 모양인지 assert로 대조한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import re
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    HEADER_H,
    MARGIN,
    W_EMP,
    W_REG,
    caption,
    emit_static,
    header,
    rect,
    svg,
    text,
)

STARTS = [2, 3, 5, 8, 13]  # 구간이 시작하는 N(피보나치 수)
END = 20


@lru_cache(None)
def win(n, limit):
    """구슬 n개, 이번에 최대 limit개를 가져갈 수 있을 때 차례인 사람이 이기는가."""
    return any(
        k == n or not win(n - k, min(2 * k, n - k)) for k in range(1, min(limit, n) + 1)
    )


def answer(n):
    for k in range(1, n):
        if not win(n - k, min(2 * k, n - k)):
            return k
    return -1


def post_answers():
    """포스트의 C++ 코드를 N = 2 ~ END로 돌린 출력."""
    post = next((REPO / "_drafts").glob("baekjoon/*BaekJoon 2373 *.md"), None) or next(
        (REPO / "_posts").glob("baekjoon/*BaekJoon 2373 *.md")
    )
    code = re.search(r"```c\+\+\n(.*?)```", post.read_text(), re.S).group(1)
    heads = ["iostream", "vector", "algorithm"]
    code = code.replace(
        "#include <bits/stdc++.h>", "\n".join(f"#include <{h}>" for h in heads)
    )
    with tempfile.TemporaryDirectory() as d:
        src, exe = Path(d) / "a.cpp", Path(d) / "a.out"
        src.write_text(code)
        subprocess.run(["g++", "-std=c++23", "-o", str(exe), str(src)], check=True)
        return [
            int(
                subprocess.run(
                    [str(exe)],
                    input=f"{n}\n",
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout
            )
            for n in range(2, END + 1)
        ]


def segments():
    values = [answer(n) for n in range(2, END + 1)]
    assert values == post_answers()
    ends = STARTS[1:] + [END + 1]
    segs = [values[s - 2 : e - 2] for s, e in zip(STARTS, ends)]
    prev, before = segs[-2], segs[-3]
    seam = END + 1 - STARTS[-1] - len(prev) - len(before) + 1
    assert seam == 1 and before[0] == -1
    assert segs[-1] == prev + [len(prev)] + before[1:]
    return segs


def make_draw(segs):
    x0, cw, ch, gap = 124, 48, 38, 14
    last = len(segs) - 1
    n_prev = len(segs[last - 1])

    def fills(i, j, c):
        """i번 구간 j번 칸의 (채움, 글자색, 굵기)."""
        if i == last - 1 or (i == last and j < n_prev):
            return c["judge_t"], c["text"], W_REG
        if i == last and j == n_prev:
            return c["ok_t"], c["ok"], W_EMP
        if i == last - 2 or i == last:
            if i == last - 2 and j == 0:
                return c["cell"], c["text"], W_REG
            return c["orange_t"], c["text"], W_REG
        return c["cell"], c["text"], W_REG

    def draw(c):
        body = header(c, "N = 2 ~ 20의 답")
        y = HEADER_H
        ends = STARTS[1:] + [END + 1]
        for i, (seg, s, e) in enumerate(zip(segs, STARTS, ends)):
            label = f"N = {s}" if e - s == 1 else f"N = {s} ~ {e - 1}"
            body += text(MARGIN, y + ch / 2, label, c["text"], 15, anchor="start")
            for j, v in enumerate(seg):
                fill, color, weight = fills(i, j, c)
                x = x0 + j * cw
                body += rect(x, y, cw, ch, fill, c["line"], 1.5, rx=0)
                body += text(x + cw / 2, y + ch / 2, v, color, 19, weight=weight)
            y += ch + gap
        y += 16
        body += caption(c, y, "13의 구간 = 8의 구간 + 5의 구간")
        body += caption(
            c, y + 26, "뒤에 붙인 구간의 첫 -1만 5로 바뀐다", c["ok"], W_EMP
        )
        return svg(CANVAS_W, y + 48, body, c)

    return draw


def main(out_dir):
    segs = segments()
    emit_static(out_dir, "segments", make_draw(segs))
    last = ", ".join(map(str, segs[-1]))
    alt = (
        "N = 2부터 20까지의 답을 2, 3, 5, 8, 13에서 시작하는 구간으로 나눈 표. "
        f"13에서 시작하는 구간 {last}는 8에서 시작하는 구간 뒤에 5에서 시작하는 구간을 이어 붙이고 "
        f"뒤에 붙인 구간의 첫 -1을 {len(segs[-2])}로 바꾼 것이다"
    )
    for mode in ("light", "dark"):
        print(f"![{alt}](segments-{mode}.svg){{: .{mode} }}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE.parent)
