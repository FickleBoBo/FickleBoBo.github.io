"""BaekJoon #16900 이름 정하기의 겹쳐 놓기 도식(정적 SVG)을 만든다: overlap-{light,dark}.svg

입력 선택 이유: 지문 예제 `ada 3`(답 7). 접두사와 접미사 `a`가 겹쳐 2칸씩 밀린다.
같은 폴더(`assets/img/posts/baekjoon-16900/`)에 결과를 만든다. 칸 크기는 입력 전체를 폭 560에 놓으려고 기본 격자(92x60)보다 줄였다.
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

from diagram import CANVAS_W, HEADER_H, MARGIN, caption, emit, header, rect, svg, text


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


S, K = "ada", 3
W, G = 52, 6


def failure(s):
    pi, j = [0] * len(s), 0
    for i in range(1, len(s)):
        while j and s[i] != s[j]:
            j = pi[j - 1]
        if s[i] == s[j]:
            j += 1
            pi[i] = j
    return pi


def run_cpp(stdin):
    import tempfile

    code = post_code("c++").replace(
        "#include <bits/stdc++.h>",
        "#include <iostream>\n#include <string>\n#include <vector>",
    )
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "a.cpp"
        src.write_text(code)
        subprocess.run(
            ["g++", "-std=c++20", str(src), "-o", str(Path(d) / "a")], check=True
        )
        return subprocess.run(
            [str(Path(d) / "a")],
            input=stdin,
            capture_output=True,
            text=True,
            check=True,
        ).stdout


def main(out_dir):
    period = len(S) - failure(S)[-1]
    result = ["?"] * (len(S) + period * (K - 1))
    for k in range(K):
        for i, ch in enumerate(S):
            assert result[k * period + i] in ("?", ch)
            result[k * period + i] = ch
    word = "".join(result)
    assert run_cpp(f"{S} {K}\n").strip() == str(len(word)) == "7"
    x0 = (CANVAS_W - (len(word) * (W + G) - G)) // 2
    shared = {k * period + i for k in range(K) for i in range(len(S))}
    count = {
        p: sum(k * period <= p < k * period + len(S) for k in range(K)) for p in shared
    }

    def cell(c, p, y, ch, fill, stroke, sw):
        x = x0 + p * (W + G)
        return rect(x, y, W, 40, fill, stroke, sw) + text(
            x + W / 2, y + 20, ch, c["text"], 24
        )

    def draw(c, _, solid_bg):
        body = header(c, f'S = "{S}", K = {K}')
        for k in range(K):
            y = HEADER_H + k * 48
            for i, ch in enumerate(S):
                p = k * period + i
                over = count[p] > 1
                body += cell(
                    c,
                    p,
                    y,
                    ch,
                    c["orange_t"] if over else c["cell"],
                    c["orange"] if over else c["line"],
                    3 if over else 1.5,
                )
        y = HEADER_H + K * 48 + 22
        for p, ch in enumerate(word):
            body += cell(c, p, y, ch, c["green_t"], c["green"], 2.5)
        body += text(
            MARGIN,
            y + 68,
            f"겹친 글자(주황)는 서로 같고, 주기 {period}칸씩 밀려 {period}글자씩 늘어난다",
            c["text"],
            15,
            anchor="start",
            mono=False,
        )
        body += caption(
            c,
            y + 100,
            f"길이 = {len(S)} + {period} × ({K} - 1) = {len(word)}",
            c["green"],
            700,
        )
        return svg(CANVAS_W, y + 122, body, c, solid_bg)

    print(period, word, len(word))
    emit(out_dir, "overlap", draw, [None], gif=False)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE.parent)
