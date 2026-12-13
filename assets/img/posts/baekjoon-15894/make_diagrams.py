"""BaekJoon #15894 수학은 체육과목 입니다 포스트 1절의 도식(정적 SVG)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-15894/`)에 만든다:
  perimeter-{light,dark}.svg   n = 3 계단 도형의 둘레를 위·아래·왼쪽·오른쪽을 향한 변으로 나눠 각각 n임을 보이는 도식

입력 선택 이유: 지문 예제 2의 n = 3(출력 12)이다. 윗줄이 아랫줄에 반 칸씩 어긋나 올라가는 모양과, 한 줄에 두 조각으로 나뉘는 윗변
  (2번째 줄, 3번째 줄)이 모두 나오는 가장 작은 입력이다.
구성: 정사각형을 지문 그림대로 쌓아 놓고 둘레의 변만 굵게 칠한다. 가로 변(위·아래를 향한 변)은 파랑, 세로 변(왼쪽·오른쪽을 향한 변)은
  주황이다. 위·아래·왼쪽·오른쪽 방향마다 변의 길이를 모으면 도형의 폭 또는 높이와 같은 3이라 괄호로 표시하고, 아래에 네 방향의 합을 쓴다.

값은 손으로 적지 않는다. 정사각형 좌표에서 이웃이 없는 변을 방향별로 모아 길이를 더하고, 반 칸 격자에 도형을 채워 경계의 길이를 세는
독립 계산과 같은지, 포스트의 Python 코드를 실제로 돌린 출력(n = 1, 3, 10^9)과 같은지 assert로 대조한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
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
N = 3
U = 56  # 정사각형 한 변(px)
HEIGHT = 456


def squares(n):
    """줄 r(위가 0)에는 r + 1개. 왼쪽 위 모서리를 반 칸 단위로 (r, 반칸 x)로 적는다."""
    return [(r, (n - r - 1) + 2 * i) for r in range(n) for i in range(r + 1)]


def exposed(n):
    """이웃이 없는 변을 방향별로 모은다. 값은 (줄, 반 칸 시작 x, 반 칸 길이) 목록이다.

    위쪽 변: 한 줄 위 정사각형이 덮지 않는 반 칸. 아래쪽 변: 한 줄 아래가 덮지 않는 반 칸.
    왼쪽·오른쪽 변: 같은 줄에 바로 옆 정사각형이 없는 쪽(길이는 1칸 = 반 칸 2개).
    """
    sq = squares(n)
    cover = {}  # (줄, 반 칸 x) -> 그 칸을 덮는 정사각형이 있는지
    for r, x in sq:
        for h in (x, x + 1):
            cover[(r, h)] = True
    out = {"up": [], "down": [], "left": [], "right": []}
    for r, x in sq:
        for h in (x, x + 1):
            if not cover.get((r - 1, h)):
                out["up"].append((r, h, 1))
            if not cover.get((r + 1, h)):
                out["down"].append((r, h, 1))
        if not cover.get((r, x - 1)):
            out["left"].append((r, x, 2))
        if not cover.get((r, x + 2)):
            out["right"].append((r, x + 2, 2))
    return out


def lengths(n):
    """방향별 길이 합(칸 단위). 가로 변의 반 칸은 0.5칸, 세로 변은 줄 높이 1칸이다."""
    e = exposed(n)
    return {
        "up": sum(l for _, _, l in e["up"]) / 2,
        "down": sum(l for _, _, l in e["down"]) / 2,
        "left": float(len(e["left"])),
        "right": float(len(e["right"])),
    }


def boundary_independent(n):
    """독립 계산: 반 칸 격자(가로 반 칸, 세로 1칸)에 도형을 채우고 경계를 센다."""
    filled = set()
    for r, x in squares(n):
        filled |= {(r, x), (r, x + 1)}
    total = 0.0
    for r, h in filled:
        if (r - 1, h) not in filled:
            total += 0.5
        if (r + 1, h) not in filled:
            total += 0.5
        if (r, h - 1) not in filled:
            total += 1
        if (r, h + 1) not in filled:
            total += 1
    return total


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 15894 *.md"):
        return q
    return None


def run_post(n):
    """포스트 Python 코드를 실제로 돌린 출력. 포스트가 없으면 None."""
    q = post_path()
    if q is None:
        return None
    code = re.search(r"```python\n(.*?)```", q.read_text(), re.S).group(1)
    return subprocess.run(
        [sys.executable, "-I", "-c", code],
        input=f"{n}\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def make_draw():
    e = exposed(N)
    sq = squares(N)
    w = N * U
    x0 = (CANVAS_W - w) // 2
    y0 = 118
    ln = lengths(N)

    def px(hx):
        return x0 + hx * U / 2

    def py(r):
        return y0 + r * U

    def draw(c):
        body = header(c, f"n = {N}")
        for r, x in sq:
            body += rect(px(x), py(r), U, U, c["tint"], c["text"], 1, rx=0)
        sw = 4
        for r, h, ln_ in e["up"]:
            body += line(px(h), py(r), px(h + ln_), py(r), c["judge"], sw)
        for r, h, ln_ in e["down"]:
            body += line(px(h), py(r + 1), px(h + ln_), py(r + 1), c["judge"], sw)
        for r, h, _ in e["left"]:
            body += line(px(h), py(r), px(h), py(r + 1), c["orange"], sw)
        for r, h, _ in e["right"]:
            body += line(px(h), py(r), px(h), py(r + 1), c["orange"], sw)

        # 방향마다 변을 모으면 폭 또는 높이를 채우므로, 그 길이를 괄호로 보인다
        def hbracket(y, d, label, col):
            s = ""
            s += line(x0, y, x0 + w, y, col, 2)
            s += line(x0, y, x0, y + d, col, 2)
            s += line(x0 + w, y, x0 + w, y + d, col, 2)
            ty = y - 12 if d > 0 else y + 22
            return s + text(x0 + w / 2, ty, label, col, 15, mono=False, weight=W_EMP)

        def vbracket(x, d, label, col, anchor):
            s = ""
            s += line(x, y0, x, y0 + w, col, 2)
            s += line(x, y0, x + d, y0, col, 2)
            s += line(x, y0 + w, x + d, y0 + w, col, 2)
            tx = x - 10 if d > 0 else x + 10
            return s + text(
                tx, y0 + w / 2, label, col, 15, anchor=anchor, mono=False, weight=W_EMP
            )

        body += hbracket(y0 - 16, 6, f"위 {ln['up']:g}", c["judge"])
        body += hbracket(y0 + w + 16, -6, f"아래 {ln['down']:g}", c["judge"])
        body += vbracket(x0 - 20, 6, f"왼쪽 {ln['left']:g}", c["orange"], "end")
        body += vbracket(
            x0 + w + 20, -6, f"오른쪽 {ln['right']:g}", c["orange"], "start"
        )

        y = y0 + w + 74
        total = sum(ln.values())
        rows = [
            (
                f"{ln['up']:g} + {ln['down']:g} + {ln['left']:g} + {ln['right']:g} = {total:g}",
                c["text"],
                W_REG,
            ),
            (f"4 × {N} = {total:g}", c["ok"], W_EMP),
        ]
        for s, col, wt in rows:
            body += text(
                MARGIN + 20, y, s, col, 16, anchor="start", mono=False, weight=wt
            )
            y += 30
        ly = y + 12
        lx = MARGIN + 20
        for col, label in [
            (c["judge"], "위·아래를 향한 변"),
            (c["orange"], "왼쪽·오른쪽을 향한 변"),
        ]:
            body += line(lx, ly, lx + 24, ly, col, 4)
            body += text(lx + 32, ly, label, c["text"], 13, anchor="start", mono=False)
            lx += 32 + 13 * len(label) + 22
        return svg(CANVAS_W, HEIGHT, body, c)

    return draw


def main(out_dir):
    out_dir = Path(out_dir)
    for n in range(1, 9):
        ln = lengths(n)
        assert all(v == n for v in ln.values()), (n, ln)
        assert sum(ln.values()) == boundary_independent(n) == 4 * n, n
    outs = {n: run_post(n) for n in (1, N, 10**9)}
    assert all(v is None for v in outs.values()) or outs == {
        1: "4",
        N: "12",
        10**9: str(4 * 10**9),
    }, outs
    first = outs[1]
    print("포스트 코드 대조:", "생략" if first is None else "일치(n = 1, 3, 10^9)")
    emit_static(out_dir, "perimeter", make_draw())
    alt = (
        f"n = {N}인 계단 도형의 둘레를 위·아래·왼쪽·오른쪽을 향한 변으로 나눠 모으면 "
        f"각 방향의 길이가 도형의 폭 또는 높이인 {N}이고, 합이 4 × {N} = {4 * N}인 도식"
    )
    lines = [
        f"![{alt}](perimeter-light.svg){{: .light }}",
        f"![{alt}](perimeter-dark.svg){{: .dark }}",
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
