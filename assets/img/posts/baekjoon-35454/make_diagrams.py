"""BaekJoon #35454 ㄱ-트로미노 타일링 포스트 1절의 도식(정적 SVG)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-35454/`)에 만든다:
  tiling-{light,dark}.svg   2 x 3 직사각형의 맨 왼쪽 위 칸을 덮는 첫 타일 세 가지와, 그 뒤 채워지는지 막히는지를 보이는 도식

입력 선택 이유: 지문 예제 2의 N = 3(출력 2)이다. 포스트의 논증(첫 타일이 첫 열을 모두 덮어야 하고 둘째 타일은 하나로 정해진다)이
  모두 드러나는 가장 작은 직사각형이고, 이 블록이 되풀이되므로 N = 6에서 곱이 되는 것까지 한 줄로 이어 쓸 수 있다.
구성: 맨 왼쪽 위 칸을 덮는 ㄱ 타일은 첫째·둘째 열의 2 x 2칸 안에 놓이며 세 가지다(2 x 2에서 빠지는 칸이 오른쪽 위, 오른쪽 아래,
  왼쪽 아래). 첫 타일은 파랑, 남은 세 칸이 ㄱ자라 채워지면 둘째 타일은 주황, 남은 칸을 덮을 타일이 없으면 그 칸을 빨강으로 칠한다.
  타일은 칸마다 칠하고 타일의 바깥 둘레만 굵게 그어 ㄱ 모양이 보이게 한다.

값은 손으로 적지 않는다. 세 가지 첫 타일을 코드로 열거해 남은 칸이 ㄱ자인지 판정한 결과를 그리고, 2 x N 직사각형을 ㄱ 타일로
채우는 방법을 전부 세는 완전탐색(N = 1..12)이 포스트의 식 N % 3 == 0 ? 2^(N/3) : 0과 같은지, 포스트의 C++·Python 코드를
실제로 돌린 출력(N = 2, 3, 6, 96, 99, 100)과 같은지 assert로 대조한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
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
    MARGIN,
    W_EMP,
    W_REG,
    emit_static,
    header,
    line,
    rect,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
CS = 44  # 칸 한 변(px)
HEIGHT = 452
OUT = 4  # 타일 둘레 두께(px, 타일 안쪽으로)


# ── 타일링 계산 ──
def l_tiles_in_block(c0):
    """열 c0, c0+1의 2 x 2칸에서 한 칸이 빠진 ㄱ 타일 4개. 값은 (빠진 칸, 칸 집합)."""
    block = {(r, c) for r in (0, 1) for c in (c0, c0 + 1)}
    return [(miss, frozenset(block - {miss})) for miss in sorted(block)]


def first_tiles():
    """2 x 3 직사각형에서 맨 왼쪽 위 칸 (0, 0)을 덮는 첫 타일과, 남은 세 칸이 ㄱ자(둘째 타일)인지."""
    cells = {(r, c) for r in (0, 1) for c in range(3)}
    out = []
    for miss, tile in l_tiles_in_block(0):
        if (0, 0) not in tile:
            continue
        rest = frozenset(cells - tile)
        second = next(
            (t for c0 in (0, 1) for _, t in l_tiles_in_block(c0) if t == rest),
            None,
        )
        out.append(dict(miss=miss, first=tile, rest=rest, second=second))
    # 보이는 순서: 빠진 칸이 오른쪽 위, 오른쪽 아래, 왼쪽 아래
    order = {(0, 1): 0, (1, 1): 1, (1, 0): 2}
    out.sort(key=lambda d: order[d["miss"]])
    return out


def count_tilings(n):
    """2 x n을 ㄱ 타일로 채우는 모든 방법의 수(맨 앞의 빈 칸을 덮는 타일을 전부 시도하는 완전탐색)."""
    cells = {(r, c) for r in (0, 1) for c in range(n)}
    tiles = [t for c0 in range(n - 1) for _, t in l_tiles_in_block(c0)]

    def go(empty):
        if not empty:
            return 1
        first = min(empty, key=lambda p: (p[1], p[0]))
        return sum(go(empty - t) for t in tiles if first in t and t <= empty)

    return go(frozenset(cells))


def formula(n):
    return 2 ** (n // 3) if n % 3 == 0 else 0


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 35454 *.md"):
        return q
    return None


def run_post(ns):
    """포스트의 C++·Python 코드를 돌린 출력 목록. 포스트가 없으면 None."""
    q = post_path()
    if q is None:
        return None
    body = q.read_text()
    cpp = re.search(r"```c\+\+\n(.*?)```", body, re.S).group(1)
    py = re.search(r"```python\n(.*?)```", body, re.S).group(1)
    stdin = f"{len(ns)}\n" + "".join(f"{n}\n" for n in ns)
    outs = {}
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
        outs["c++"] = subprocess.run(
            [str(exe)], input=stdin, capture_output=True, text=True, check=True
        ).stdout.split()
    outs["python"] = subprocess.run(
        [sys.executable, "-I", "-c", py],
        input=stdin,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    return outs


# ── 그리기 ──
def make_draw():
    cases = first_tiles()
    pw = 3 * CS  # 패널 폭
    gap = 28
    x0 = (CANVAS_W - (3 * pw + 2 * gap)) // 2
    y0 = 92

    def draw(c):
        body = header(c, "2 × 3 직사각형, 맨 왼쪽 위 칸을 덮는 첫 타일")
        for k, case in enumerate(cases):
            px = x0 + k * (pw + gap)
            first, second = case["first"], case["second"]
            # 칸 바탕
            for r in (0, 1):
                for col in range(3):
                    cell = (r, col)
                    if cell in first:
                        fill = c["judge_t"]
                    elif second and cell in second:
                        fill = c["orange_t"]
                    elif second is None and cell in case["rest"] and cell[1] == 0:
                        fill = c["no_t"]  # 첫 열에 남은 칸: 덮을 타일이 없다
                    else:
                        fill = c["cell"]
                    body += rect(
                        px + col * CS, y0 + r * CS, CS, CS, fill, c["line"], 1, rx=0
                    )
            # 타일 바깥 둘레만 굵게. 둘레를 칸 경계에 걸쳐 긋고 자기 타일 안쪽만 남기도록 잘라(clipPath),
            # 이웃 타일의 둘레와 서로 덮이거나 겹쳐 두꺼워지지 않게 한다.
            groups = [(first, c["judge"])]
            if second:
                groups.append((second, c["orange"]))
            else:
                groups.append(
                    (frozenset(p for p in case["rest"] if p[1] == 0), c["no"])
                )
            for j, (tile, col_) in enumerate(groups):
                cid = f"t{k}{j}"
                body += f'<clipPath id="{cid}">'
                for r, cc in tile:
                    body += f'<rect x="{px + cc * CS}" y="{y0 + r * CS}" width="{CS}" height="{CS}"/>'
                body += "</clipPath>"
                body += f'<g clip-path="url(#{cid})">'
                for r, cc in tile:
                    x, y = px + cc * CS, y0 + r * CS
                    if (r - 1, cc) not in tile:
                        body += line(x, y, x + CS, y, col_, 2 * OUT)
                    if (r + 1, cc) not in tile:
                        body += line(x, y + CS, x + CS, y + CS, col_, 2 * OUT)
                    if (r, cc - 1) not in tile:
                        body += line(x, y, x, y + CS, col_, 2 * OUT)
                    if (r, cc + 1) not in tile:
                        body += line(x + CS, y, x + CS, y + CS, col_, 2 * OUT)
                body += "</g>"
            ok = second is not None
            body += text(
                px + pw / 2,
                y0 + 2 * CS + 30,
                "둘째 타일로 채워짐" if ok else "남은 칸을 덮을 타일이 없음",
                c["ok"] if ok else c["no"],
                14,
                mono=False,
                weight=W_EMP,
            )
        y = y0 + 2 * CS + 86
        rows = [
            ("N = 3 → 채워지는 모양 2가지", c["ok"], W_EMP),
            ("N = 6 → 2 × 3 두 개를 따로 골라 2 × 2 = 4가지", c["text"], W_REG),
            (
                "N = 3k → 2 × 2 × … × 2 (k개) = 2^k가지, 3의 배수가 아니면 0가지",
                c["text"],
                W_REG,
            ),
        ]
        for s, col, wt in rows:
            body += text(
                MARGIN + 20, y, s, col, 16, anchor="start", mono=False, weight=wt
            )
            y += 30
        ly = y + 18
        for fill, stroke, label in [
            (c["judge_t"], c["judge"], "첫 타일"),
            (c["orange_t"], c["orange"], "둘째 타일(남은 세 칸)"),
            (c["no_t"], c["no"], "덮을 타일이 없는 칸"),
        ]:
            body += rect(MARGIN + 20, ly - 9, 18, 18, fill, stroke, 2.5, rx=4)
            body += text(
                MARGIN + 46, ly, label, c["text"], 13, anchor="start", mono=False
            )
            ly += 28
        return svg(CANVAS_W, HEIGHT, body, c)

    return draw


def main(out_dir):
    out_dir = Path(out_dir)
    cases = first_tiles()
    # 첫 타일 세 가지 중 채워지는 것은 정확히 2가지, 첫 열의 아래 칸을 비우는 하나만 막힌다
    assert len(cases) == 3
    assert [d["second"] is not None for d in cases] == [True, True, False]
    assert [d["miss"] for d in cases] == [(0, 1), (1, 1), (1, 0)]
    # 완전탐색 = 식
    brute = {n: count_tilings(n) for n in range(1, 13)}
    assert all(brute[n] == formula(n) for n in brute), brute
    assert brute[2] == 0 and brute[3] == 2 and brute[6] == 4, brute
    ns = [2, 3, 6, 96, 99, 100]
    outs = run_post(ns)
    want = [str(formula(n)) for n in ns]
    assert outs is None or outs == {"c++": want, "python": want}, (outs, want)
    print(
        "포스트 코드 대조:", "생략" if outs is None else f"일치(N = {ns}, C++·Python)"
    )
    emit_static(out_dir, "tiling", make_draw())
    alt = (
        "2×3 직사각형의 맨 왼쪽 위 칸을 덮는 첫 타일 세 가지. 첫 열 아래 칸을 비운 모양은 그 칸을 덮을 타일이 없어 막히고, "
        "둘째 열 위 칸 또는 아래 칸을 비운 두 모양은 둘째 타일이 남은 세 칸을 덮어 직사각형이 2가지로 채워진다"
    )
    lines = [
        f"![{alt}](tiling-light.svg){{: .light }}",
        f"![{alt}](tiling-dark.svg){{: .dark }}",
    ]
    pp = post_path()
    in_post = pp.read_text() if pp else None
    print("alt:", alt)
    print(
        "포스트 이미지 줄 대조:",
        "생략"
        if in_post is None
        else ("일치" if all(s in in_post for s in lines) else "아직 포스트에 없음"),
    )
    print("→", out_dir)
    return lines


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT)
