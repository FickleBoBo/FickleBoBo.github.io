"""BaekJoon #4883 삼각 그래프 포스트 1절의 도식(단계 넘기기)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-4883/`)에 프레임별 SVG를 만든다:
  min-cost-{0..3}-{light,dark}.svg   예제의 첫 두 행에서 둘째 행의 왼쪽·가운데·오른쪽 정점의 최소 비용을 차례로 구하는 과정

입력 선택 이유: 지문 예제의 첫 두 행(13 7 5 / 7 13 6)이다. 둘째 행의 세 정점이 들어오는 간선 2개·4개·3개를 모두 보여 주는 가장
  작은 입력이고, 지문 예제라 독자가 그대로 확인할 수 있다.
구성: 프레임 0은 첫 행(왼쪽은 도달할 수 없어 ∞, 가운데는 자기 비용, 오른쪽은 가운데에서 오는 경로뿐). 프레임 1~3은 둘째 행의
  정점을 코드가 계산하는 순서(왼쪽 → 가운데 → 오른쪽)로 하나씩 구한다. 구하는 정점은 주황 윤곽, 그 정점으로 들어오는 간선은
  파랑이고, 캡션에 `min(들어오는 간선의 출발 정점들의 최소 비용) + 자기 비용`을 쓴다. 원 안의 숫자는 정점 비용, 원 밖의 초록 숫자는
  그 정점까지의 최소 비용이다.

값은 손으로 적지 않는다. 포스트 코드와 같은 점화식으로 구한 값을, 간선 목록에서 벨만-포드로 구한 최단 경로와 무작위 입력으로
대조하고, 포스트의 C++·Python 코드를 실제로 돌린 출력(지문 예제 `1. 22`)과도 같은지 assert로 확인한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import math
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
    MARGIN,
    W_EMP,
    caption,
    circle,
    emit_frames,
    header,
    line,
    rect,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "baekjoon-4883"
INF = 1_000_000_000
ROWS = [[13, 7, 5], [7, 13, 6]]  # 지문 예제의 첫 두 행
FULL = [[13, 7, 5], [7, 13, 6], [14, 3, 12], [15, 6, 16]]  # 지문 예제 전체(답 22)
R = 26  # 정점 반지름
XS = [130, 280, 430]
YS = [150, 300]
HEIGHT = 548


def dp_rows(arr):
    """포스트 코드와 같은 점화식(행 순서, 한 행 안에서는 왼쪽부터)."""
    n = len(arr)
    dp = [[0] * 3 for _ in range(n)]
    dp[0][0] = INF
    dp[0][1] = arr[0][1]
    dp[0][2] = arr[0][1] + arr[0][2]
    for i in range(1, n):
        dp[i][0] = min(dp[i - 1][0], dp[i - 1][1]) + arr[i][0]
        dp[i][1] = min(dp[i][0], dp[i - 1][0], dp[i - 1][1], dp[i - 1][2]) + arr[i][1]
        dp[i][2] = min(dp[i][1], dp[i - 1][1], dp[i - 1][2]) + arr[i][2]
    return dp


def edges(n):
    """그래프 간선(출발, 도착). 한 행 안에서는 왼쪽 → 오른쪽, 아래 행으로는 지문 그림의 연결."""
    out = []
    for i in range(n):
        out += [((i, 0), (i, 1)), ((i, 1), (i, 2))]
        if i + 1 < n:
            out += [
                ((i, 0), (i + 1, 0)),
                ((i, 0), (i + 1, 1)),
                ((i, 1), (i + 1, 0)),
                ((i, 1), (i + 1, 1)),
                ((i, 1), (i + 1, 2)),
                ((i, 2), (i + 1, 1)),
                ((i, 2), (i + 1, 2)),
            ]
    return out


def bellman_ford(arr):
    """간선 목록에서 정점 비용 합이 최소인 경로(가운데 위 → 모든 정점). 점화식과 무관한 독립 계산."""
    n = len(arr)
    dist = {(i, j): math.inf for i in range(n) for j in range(3)}
    dist[(0, 1)] = arr[0][1]
    es = edges(n)
    for _ in range(3 * n):
        changed = False
        for u, v in es:
            if dist[u] + arr[v[0]][v[1]] < dist[v]:
                dist[v] = dist[u] + arr[v[0]][v[1]]
                changed = True
        if not changed:
            break
    return dist


def incoming(i, j):
    return [(u, v) for u, v in edges(i + 1) if v == (i, j)]


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 4883 *.md"):
        return q
    return None


def run_post(stdin):
    """포스트의 C++·Python 코드를 돌린 출력. 포스트가 없으면 None."""
    q = post_path()
    if q is None:
        return None
    text_ = q.read_text()
    cpp = re.search(r"```c\+\+\n(.*?)```", text_, re.S).group(1)
    py = re.search(r"```python\n(.*?)```", text_, re.S).group(1)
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
        ).stdout.strip()
    outs["python"] = subprocess.run(
        [sys.executable, "-I", "-c", py],
        input=stdin,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return outs


def shown(v):
    return "∞" if v >= INF // 2 else str(v)


def make_frames():
    dp = dp_rows(ROWS)
    a1 = ROWS[1]
    frames = [
        dict(
            target=None,
            known=[(0, 0), (0, 1), (0, 2)],
            cap=f"첫 행: 가운데는 자기 비용 {ROWS[0][1]}, 오른쪽은 {ROWS[0][1]} + {ROWS[0][2]} = {dp[0][2]}, 왼쪽은 갈 수 없어 ∞",
            final=False,
        )
    ]
    known = [(0, 0), (0, 1), (0, 2)]
    for j, name in enumerate(["왼쪽", "가운데", "오른쪽"]):
        # 포스트 코드의 min 인자 순서: 같은 행의 왼쪽 정점이 먼저, 그다음 위 행의 왼쪽부터
        srcs = sorted((u for u, _ in incoming(1, j)), key=lambda u: (-u[0], u[1]))
        vals = ", ".join(shown(dp[u[0]][u[1]]) for u in srcs)
        known = known + [(1, j)]
        frames.append(
            dict(
                target=(1, j),
                known=list(known),
                cap=f"둘째 행 {name}: min({vals}) + {a1[j]} = {dp[1][j]}",
                final=j == 2,
            )
        )
    return frames


def make_draw():
    dp = dp_rows(ROWS)
    last = len(make_frames()) - 1

    def pos(node):
        return XS[node[1]], YS[node[0]]

    def arrow(c, u, v, col, sw):
        (x1, y1), (x2, y2) = pos(u), pos(v)
        d = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / d, (y2 - y1) / d
        sx, sy = x1 + ux * (R + 2), y1 + uy * (R + 2)
        ex, ey = x2 - ux * (R + 3), y2 - uy * (R + 3)
        hl, hw = 11, 5.5
        bx, by = ex - ux * hl, ey - uy * hl
        out = line(sx, sy, bx, by, col, sw)
        out += (
            f'<path d="M{ex} {ey} L{bx - uy * hw} {by + ux * hw} '
            f'L{bx + uy * hw} {by - ux * hw} Z" fill="{col}"/>'
        )
        return out

    def draw(c, f, solid_bg):
        body = header(c, "예제의 첫 두 행", f["step"], last)
        active = set()
        if f["target"]:
            active = {(u, v) for u, v in incoming(*f["target"])}
        # 간선: 해당 없는 것은 얇은 회색, 지금 구하는 정점으로 들어오는 것은 파랑
        for u, v in edges(2):
            if (u, v) not in active:
                body += arrow(c, u, v, c["line"], 1.5)
        for u, v in edges(2):
            if (u, v) in active:
                body += arrow(c, u, v, c["judge"], 3.5)
        for i in range(2):
            for j in range(3):
                x, y = XS[j], YS[i]
                tgt = f["target"] == (i, j)
                body += circle(
                    x,
                    y,
                    R,
                    c["orange_t"] if tgt else c["cell"],
                    c["orange"] if tgt else c["text"],
                    4 if tgt else 2,
                )
                body += text(x, y, str(ROWS[i][j]), c["text"], 20, weight=W_EMP)
                if (i, j) in f["known"]:
                    # 첫 행은 원 위, 둘째 행은 원 아래에 놓아 간선과 겹치지 않게 한다
                    ty = y - R - 20 if i == 0 else y + R + 22
                    body += rect(x - 26, ty - 14, 52, 28, c["ok_t"], c["ok"], 2, rx=8)
                    body += text(x, ty, shown(dp[i][j]), c["ok"], 17, weight=W_EMP)
        cy = YS[1] + R + 84
        body += caption(
            c,
            cy,
            f["cap"],
            c["ok"] if f["final"] else None,
            W_EMP if f["final"] else 500,
        )
        ly = cy + 40
        lx = MARGIN
        body += line(lx + 2, ly, lx + 24, ly, c["judge"], 3.5)
        body += text(
            lx + 32,
            ly,
            "지금 구하는 정점으로 들어오는 간선",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        ly += 28
        body += circle(lx + 13, ly, 9, c["orange_t"], c["orange"], 3)
        body += text(
            lx + 32,
            ly,
            "지금 구하는 정점(원 안은 정점 비용)",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        ly += 28
        body += rect(lx + 1, ly - 9, 24, 18, c["ok_t"], c["ok"], 2, rx=5)
        body += text(
            lx + 32,
            ly,
            "그 정점까지의 최소 비용(정해진 것)",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        return svg(CANVAS_W, HEIGHT, body, c)

    return draw


def main(out_dir):
    out_dir = Path(out_dir)
    # 점화식 값 = 벨만-포드 최단 경로(예제 전체, 무작위 입력)
    dp = dp_rows(FULL)
    bf = bellman_ford(FULL)
    assert dp[3][1] == 22 and bf[(3, 1)] == 22, (dp, bf)
    assert dp[1] == [14, 20, 13] == [bf[(1, j)] for j in range(3)], (dp, bf)
    rng = random.Random(4883)
    for _ in range(300):
        n = rng.randint(2, 7)
        arr = [[rng.randint(-30, 30) for _ in range(3)] for _ in range(n)]
        d, b = dp_rows(arr), bellman_ford(arr)
        for i in range(1, n):
            for j in range(3):
                assert d[i][j] == b[(i, j)], (arr, i, j)
        assert d[0][1] == b[(0, 1)] and d[0][2] == b[(0, 2)]
    # 들어오는 간선 수 2, 4, 3
    assert [len(incoming(1, j)) for j in range(3)] == [2, 4, 3]
    stdin = "4\n13 7 5\n7 13 6\n14 3 12\n15 6 16\n0\n"
    outs = run_post(stdin)
    assert outs is None or outs == {"c++": "1. 22", "python": "1. 22"}, outs
    print(
        "포스트 코드 대조:",
        "생략" if outs is None else "일치(예제 → 1. 22, C++·Python)",
    )
    frames = make_frames()
    for i, f in enumerate(frames):
        f["step"] = i
        print(i, f["cap"])
    emit_frames(out_dir, "min-cost", make_draw(), frames)
    alt = (
        "예제의 첫 두 행에서 둘째 행의 왼쪽, 가운데, 오른쪽 정점에 각각 2개, 4개, 3개의 간선이 들어오고 "
        "최소 비용이 14, 20, 13으로 차례로 정해지는 과정"
    )
    block = stepper_block(SLUG, "min-cost", len(frames) - 1, alt)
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
