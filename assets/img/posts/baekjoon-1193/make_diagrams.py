"""BaekJoon #1193 분수찾기 포스트 1절의 도식(정적 SVG)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-1193/`)에 만든다:
  zigzag-{light,dark}.svg   분수를 대각선 단위로 한 줄에 늘어놓고, X = 9에서 대각선 크기를 빼 3/2를 찾는 과정

입력 선택 이유: X = 9다. 대각선 1~3(크기 1, 2, 3)을 빼고 3이 남아 4번째 대각선의 3번째 분수 3/2가 된다. 앞의 대각선 셋이
  홀수·짝수·홀수라 분자가 줄고 느는 방향이 번갈아 바뀌는 것도 한 그림에서 보이고, 멈추는 대각선(4번째)은 분자가 느는 쪽이다.
구성: 위 줄에 1번째부터 10번째까지 분수를 순번과 함께 늘어놓고 대각선마다 묶는다(묶음 아래에 몇 번째 대각선인지, 분수가 몇 개인지,
  분자가 커지는지 작아지는지). 지그재그 표에서 분자 + 분모가 같은 분수를 모은 것이 한 묶음이다. 아래에는 코드의 while 반복
  (x에서 대각선 크기를 뺌)을 한 줄씩 적는다. 연한 회색 = 크기를 빼고 지나간 대각선(1~3번째), 연한 파랑 = 멈춘 대각선(4번째),
  초록 = 찾는 분수(9번째)다.

값은 손으로 적지 않고 포스트 코드의 반복(diag = 1부터, x > diag인 동안 x -= diag)과 분수 공식으로 계산한다. 순번 1~10의 분수는
포스트 Python 코드를 실제로 돌린 출력과, 대각선을 하나씩 늘어놓아(홀수 번째는 뒤집어) 만든 독립 목록을 모두 assert로 대조한다.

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
X = 9  # 찾을 순번
D = 4  # 보일 대각선 수(1~D번째)

CW, CH, GAP_IN, GAP_GROUP = 44, 50, 0, 16  # 칸 폭·높이, 묶음 안 칸 사이, 묶음 사이 간격
STRIP_Y = 92  # 분수 줄 윗변
CALC_Y = 256  # 계산 줄 첫 y
HEIGHT = 380


def frac(x):
    """포스트 코드와 같은 순서로 x번째 분수 (분자, 분모)와, 그 분수가 있는 대각선·대각선 안 순번·뺀 값들."""
    diag, subs = 1, []
    while x > diag:
        subs.append((x, diag))
        x -= diag
        diag += 1
    if diag % 2 == 0:
        p, q = x, diag + 1 - x
    else:
        p, q = diag + 1 - x, x
    return (p, q), diag, x, subs


def independent(n):
    """따로 만든 목록: 대각선 d의 분수를 분자 1..d로 늘어놓고 홀수 번째는 뒤집어 이어 붙인다."""
    out = []
    for d in range(1, n + 1):
        cells = [(p, d + 1 - p) for p in range(1, d + 1)]
        out += cells[::-1] if d % 2 == 1 else cells
        if len(out) >= n:
            break
    return out[:n]


def eul(n):
    """숫자 n 뒤에 붙는 목적격 조사(을/를)."""
    return "을" if str(n)[-1] in "013678" else "를"


def post_path():
    for p in (REPO / "_posts").glob("baekjoon/*BaekJoon 1193 *.md"):
        return p
    return None


def run_post(x):
    """포스트 Python 코드를 실제로 돌린 출력("p/q"). 포스트가 없으면 None."""
    p = post_path()
    if p is None:
        return None
    code = re.search(r"```python\n(.*?)```", p.read_text(), re.S).group(1)
    return subprocess.run(
        [sys.executable, "-I", "-c", code],
        input=f"{x}\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def layout():
    """묶음(대각선)마다 칸 왼쪽 x 목록을 만든다. 전체 폭을 가운데로 맞춘다."""
    sizes = list(range(1, D + 1))
    total = sum(sizes) * CW + (len(sizes) - 1) * GAP_GROUP
    x = (CANVAS_W - total) // 2
    groups = []
    for d in sizes:
        xs = [x + i * CW for i in range(d)]
        groups.append(xs)
        x += d * CW + GAP_GROUP
    return groups


def make_draw(order, stop_diag, target, subs, left):
    groups = layout()

    def draw(c):
        body = header(c, f"X = {X}")
        n = 0
        for d, xs in enumerate(groups, 1):
            for x in xs:
                n += 1
                p, q = order[n - 1]
                if n == target:
                    fill, stroke, col, sw, wt = c["ok_t"], c["ok"], c["ok"], 3, W_EMP
                elif d == stop_diag:
                    fill, stroke, col, sw, wt = (
                        c["judge_t"],
                        c["judge"],
                        c["judge"],
                        2,
                        W_REG,
                    )
                else:
                    fill, stroke, col, sw, wt = (
                        c["tint"],
                        c["text"],
                        c["text"],
                        1.5,
                        W_REG,
                    )
                body += text(
                    x + CW / 2,
                    STRIP_Y - 14,
                    n,
                    c["muted"] if n != target else c["ok"],
                    13,
                    weight=W_REG,
                )
                body += rect(x, STRIP_Y, CW, CH, fill, stroke, sw, rx=6)
                body += text(
                    x + CW / 2, STRIP_Y + CH / 2, f"{p}/{q}", col, 17, weight=wt
                )
            # 묶음 이름: 묶음 아래 괄호선, 몇 번째 대각선인지, 분수가 몇 개인지, 분자가 느는지 주는지
            x1, x2 = xs[0] + 3, xs[-1] + CW - 3
            by = STRIP_Y + CH + 12
            body += line(x1, by, x2, by, c["text"], 2)
            body += line(x1, by - 5, x1, by, c["text"], 2)
            body += line(x2, by - 5, x2, by, c["text"], 2)
            cx = (x1 + x2) / 2
            body += text(cx, by + 22, f"{d}번째", c["text"], 13, mono=False)
            body += text(cx, by + 42, f"{d}개", c["text"], 15, weight=W_EMP, mono=False)
            if d > 1:
                arrow = "분자 ↑" if d % 2 == 0 else "분자 ↓"
                body += text(cx, by + 62, arrow, c["muted"], 13, mono=False)
        # 계산: 코드의 while 반복을 한 줄씩
        y = CALC_Y
        chain = ",  ".join(f"{x} − {d} = {x - d}" for x, d in subs)
        rows = [
            (chain, c["text"], W_REG),
            (f"{left} ≤ {stop_diag}이므로 멈춘다", c["text"], W_REG),
            (
                f"{stop_diag}번째 대각선의 {left}번째: {order[target - 1][0]}/{order[target - 1][1]}",
                c["ok"],
                W_EMP,
            ),
        ]
        for s, col, wt in rows:
            body += text(
                MARGIN + 20, y, s, col, 16, anchor="start", mono=False, weight=wt
            )
            y += 30
        # 범례
        ly = y + 14
        items = [
            (c["tint"], c["text"], 1.5, "빼고 지나간 대각선"),
            (c["judge_t"], c["judge"], 2, "멈춘 대각선"),
            (c["ok_t"], c["ok"], 3, "찾는 분수"),
        ]
        lx = MARGIN + 20
        for fill, stroke, sw, label in items:
            body += rect(lx, ly - 9, 18, 18, fill, stroke, sw, rx=4)
            body += text(lx + 26, ly, label, c["text"], 13, anchor="start", mono=False)
            lx += 26 + 13 * len(label) + 22
        return svg(CANVAS_W, HEIGHT, body, c)

    return draw


def main(out_dir):
    out_dir = Path(out_dir)
    n_cells = D * (D + 1) // 2
    order = [frac(x)[0] for x in range(1, n_cells + 1)]
    assert order == independent(n_cells)
    (p, q), stop_diag, left, subs = frac(X)
    assert (
        (p, q) == (3, 2)
        and stop_diag == 4
        and left == 3
        and subs == [(9, 1), (8, 2), (6, 3)]
    )
    posts = [run_post(x) for x in range(1, n_cells + 1)]
    assert posts[0] is None or posts == [f"{a}/{b}" for a, b in order], posts
    print("포스트 코드 대조:", "생략" if posts[0] is None else "일치(1~10번째 분수)")
    emit_static(out_dir, "zigzag", make_draw(order, stop_diag, X, subs, left))
    alt = (
        f"분수를 분자 + 분모가 같은 대각선 단위로 1번째부터 {n_cells}번째까지 늘어놓고(대각선 d번째에는 분수가 d개), "
        f"X = {X}에서 대각선 크기 {', '.join(str(d) for _, d in subs)}{eul(subs[-1][1])} 차례로 빼 "
        f"{stop_diag}번째 대각선의 {left}번째 분수 {p}/{q}를 얻는 과정"
    )
    lines = [
        f"![{alt}](zigzag-light.svg){{: .light }}",
        f"![{alt}](zigzag-dark.svg){{: .dark }}",
    ]
    pp = post_path()
    in_post = pp.read_text() if pp else None
    print("alt:", alt)
    print(
        "포스트 이미지 줄 대조:",
        "생략"
        if in_post is None
        else ("일치" if all(l in in_post for l in lines) else "아직 포스트에 없음"),
    )
    print("→", out_dir)
    return lines


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT)
