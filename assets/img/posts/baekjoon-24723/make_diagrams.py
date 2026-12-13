"""BaekJoon #24723 녹색거탑 포스트 1절의 도식(정적 SVG)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-24723/`)에 만든다:
  paths-{light,dark}.svg   3층 거탑에서 블록마다 아래로 갈라지는 두 길과, 칸마다 정상에서 그 칸까지의 경로 수

입력 선택 이유: N = 3이다. 지문 예제(N = 1, 2)보다 한 층 더 쌓아야 경로 수가 위에서 이어지는 칸의 합(1, 2, 1 → 1, 3, 3, 1)으로
  모이는 파스칼 삼각형 모양이 처음 드러나고, 바닥 합 8 = 2^3이 갈림길 3번(2 × 2 × 2)과 맞는 것도 보인다.
구성: 정상 블록부터 층마다 블록이 하나씩 늘어나는 삼각형을 놓고, 블록에서 아래층 두 블록(마지막 층은 바닥 칸 두 곳)으로 선을 긋는다.
  칸 안의 숫자는 정상에서 그 칸까지 내려오는 경로 수다(위에서 이어지는 칸의 값을 더함). 바닥 칸은 초록으로 칠하고 합이 2^N임을 아래에 쓴다.

값은 손으로 적지 않는다. 칸마다 경로 수는 위에서 이어지는 칸의 합으로 계산하고, "갈림길마다 왼쪽·오른쪽"을 모두 나열한 경로(2^N개)를
오른쪽을 고른 횟수로 모아 센 독립 계산, 포스트의 Python 코드를 실제로 돌린 출력(N = 1~5)과 assert로 대조한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import re
import subprocess
import sys
from collections import Counter
from itertools import product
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
BW, BH = 56, 40  # 블록 폭·높이
PITCH, ROW_GAP = 84, 82
TOP_Y = 92
HEIGHT = 556


def counts(n):
    """층마다 칸의 경로 수. 0번째 줄은 정상, n번째 줄(길이 n + 1)은 바닥."""
    rows = [[1]]
    for _ in range(n):
        prev = rows[-1]
        rows.append(
            [
                (prev[j - 1] if j > 0 else 0) + (prev[j] if j < len(prev) else 0)
                for j in range(len(prev) + 1)
            ]
        )
    return rows


def independent(n):
    """갈림길 n번에서 왼쪽/오른쪽(0/1)을 모두 나열하고, 오른쪽을 고른 횟수별로 센 바닥 칸의 경로 수."""
    c = Counter(sum(path) for path in product((0, 1), repeat=n))
    return [c[j] for j in range(n + 1)]


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 24723 *.md"):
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
    rows = counts(N)

    def cx(k, i):
        return CANVAS_W / 2 + (i - k / 2) * PITCH

    def ry(k):
        return TOP_Y + k * ROW_GAP

    def draw(c):
        body = header(c, f"N = {N}")
        # 선: 칸마다 아래 두 칸으로
        for k in range(N):
            for i in range(k + 1):
                for d in (0, 1):
                    body += line(
                        cx(k, i),
                        ry(k) + BH,
                        cx(k + 1, i + d),
                        ry(k + 1),
                        c["text"],
                        1.5,
                    )
        for k, row in enumerate(rows):
            floor = k == N
            label = "바닥" if floor else f"{N - k}층"
            body += text(
                MARGIN,
                ry(k) + BH / 2,
                label,
                c["muted"],
                14,
                anchor="start",
                mono=False,
            )
            for i, v in enumerate(row):
                x = cx(k, i) - BW / 2
                if floor:
                    body += rect(x, ry(k), BW, BH, c["ok_t"], c["ok"], 2.5, rx=6)
                    body += text(cx(k, i), ry(k) + BH / 2, v, c["ok"], 18, weight=W_EMP)
                else:
                    body += rect(x, ry(k), BW, BH, c["tint"], c["text"], 1.5, rx=6)
                    body += text(
                        cx(k, i), ry(k) + BH / 2, v, c["text"], 18, weight=W_REG
                    )
        y = ry(N) + BH + 48
        total = sum(rows[N])
        calc = [
            (" + ".join(str(v) for v in rows[N]) + f" = {total}", c["text"], W_REG),
            (
                f"갈림길 {N}번, 매번 2가지: {' × '.join(['2'] * N)} = {total}",
                c["ok"],
                W_EMP,
            ),
        ]
        for s, col, wt in calc:
            body += text(
                MARGIN + 20, y, s, col, 16, anchor="start", mono=False, weight=wt
            )
            y += 30
        ly = y + 14
        lx = MARGIN + 20
        for fill, stroke, sw, label in [
            (c["tint"], c["text"], 1.5, "블록: 정상에서 그 블록까지의 경로 수"),
            (c["ok_t"], c["ok"], 2.5, "바닥: 정상에서 바닥까지의 경로 수"),
        ]:
            body += rect(lx, ly - 9, 18, 18, fill, stroke, sw, rx=4)
            body += text(lx + 26, ly, label, c["text"], 13, anchor="start", mono=False)
            ly += 28
        return svg(CANVAS_W, HEIGHT, body, c)

    return draw


def main(out_dir):
    out_dir = Path(out_dir)
    for n in range(1, 6):
        rows = counts(n)
        assert rows[n] == independent(n), n
        assert sum(rows[n]) == 2**n, n
        assert [len(r) for r in rows] == list(range(1, n + 2))
    assert counts(N)[N] == [1, 3, 3, 1]
    outs = {n: run_post(n) for n in range(1, 6)}
    assert outs[1] is None or all(outs[n] == str(sum(counts(n)[n])) for n in outs), outs
    assert outs[1] is None or (outs[1], outs[2]) == ("2", "4")  # 지문 예제
    print("포스트 코드 대조:", "생략" if outs[1] is None else "일치(N = 1~5, 예제 2·4)")
    emit_static(out_dir, "paths", make_draw())
    alt = (
        f"{N}층 녹색거탑에서 블록마다 아래층 두 곳으로 갈라지는 길과, 칸마다 정상에서 그 칸까지의 경로 수. "
        f"바닥의 {', '.join(str(v) for v in counts(N)[N])}을 더하면 {2**N}이다"
    )
    lines = [
        f"![{alt}](paths-light.svg){{: .light }}",
        f"![{alt}](paths-dark.svg){{: .dark }}",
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
