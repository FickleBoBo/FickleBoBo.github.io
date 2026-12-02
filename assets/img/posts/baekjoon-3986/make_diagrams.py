"""BaekJoon #3986 좋은 단어의 다시 짝짓기 도식(정적 SVG)을 만든다: re-pairing-{light,dark}.svg

입력 선택 이유: 지문 예제에는 이 교환이 일어나는 단어가 없어, 이웃한 두 글자가 각각 다른 상대와 짝지어지는 최소 단어 `AAAA`를 썼다.
같은 폴더(`assets/img/posts/baekjoon-3986/`)에 결과를 만든다. 칸 크기는 입력 전체를 폭 560에 놓으려고 기본 격자(92x60)보다 줄였다.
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


S = "AAAA"
W, G = 44, 14


def noncrossing(pairs):
    return not any(a < c < b < d for a, b in pairs for c, d in pairs)


def main(out_dir):
    before = [(0, 1), (2, 3)]
    after = [(1, 2), (0, 3)]
    for pairs in (before, after):
        assert noncrossing(pairs) and all(S[a] == S[b] for a, b in pairs)
        assert sorted(i for p in pairs for i in p) == list(range(len(S)))
    assert run_python(f"1\n{S}\n") == ["1"]
    word_w = len(S) * (W + G) - G

    def draw(c, _, solid_bg):
        body = header(c, S)
        top = HEADER_H + 78
        for x0, pairs, label in (
            (MARGIN + 16, before, "바꾸기 전"),
            (CANVAS_W - MARGIN - 16 - word_w, after, "바꾼 뒤"),
        ):
            for a, b in pairs:
                x1 = x0 + a * (W + G) + W / 2
                x2 = x0 + b * (W + G) + W / 2
                height = 28 + (b - a) * 18
                color, sw = (c["green"], 3.5) if (a, b) == (1, 2) else (c["ink"], 2.5)
                body += f'<path d="M{x1} {top} C{x1} {top - height} {x2} {top - height} {x2} {top}" fill="none" stroke="{color}" stroke-width="{sw}"/>'
            for i, ch in enumerate(S):
                x = x0 + i * (W + G)
                mid = i in (1, 2)
                body += rect(
                    x,
                    top,
                    W,
                    44,
                    c["blue_t"] if mid else c["cell"],
                    c["blue"] if mid else c["line"],
                    3.5 if mid else 1.5,
                )
                body += text(x + W / 2, top + 22, ch, c["text"], 24)
            body += text(x0 + word_w / 2, top + 68, label, c["muted"], 15, mono=False)
        body += caption(
            c,
            top + 106,
            "이웃한 두 글자끼리, 남은 상대끼리 이어도 선은 교차하지 않는다",
            c["green"],
            700,
        )
        return svg(CANVAS_W, top + 128, body, c, solid_bg)

    print(before, "->", after)
    emit(out_dir, "re-pairing", draw, [None], gif=False)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE.parent)
