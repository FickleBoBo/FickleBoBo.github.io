"""BaekJoon #13136 Do Not Touch Anything 포스트 1절의 도식(정적 SVG)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-13136/`)에 만든다:
  cctv-{light,dark}.svg   좌석을 N칸 구역으로 끊어 구역마다 한 대를 두면 되고, N칸 간격으로 고른 좌석이 그 수만큼 있어 더 줄일 수 없다는 도식

입력 선택 이유: 지문 예제 `7 9 3`(출력 9)이다. 행(7)과 열(9)이 모두 N(3)으로 나누어떨어지지 않는 쪽이 있어(7은 3으로 나누면 1이 남는다)
  올림이 보이고, 마지막 구역 줄이 좁아지는 모양까지 한 그림에 나온다.
구성: R × C 좌석 격자를 그리고 N칸씩 끊은 구역 경계를 굵은 검은 선으로 긋는다. 구역마다 한 대를 두면 모두 덮이므로 구역 수 = 올림(R/N) × 올림(C/N)이다.
  1행·1열부터 N칸 간격인 좌석은 파랑으로 칠하고 행·열 번호도 파랑으로 쓴다. 이 좌석들은 서로 행이나 열이 N 이상 떨어져 한 대에 둘이 찍힐 수 없고, 개수가 구역 수와 같아 대수가 그보다 적을 수 없다.

값은 손으로 적지 않는다. 구역 수는 포스트 코드의 올림식으로, 고른 좌석은 번호 조건으로 직접 세고, 두 수가 같은지와 고른 좌석 사이의 거리(행 차이 또는 열 차이가 N 이상)를 모든 쌍에 대해 assert한다.
포스트의 Python 코드를 실제로 돌린 출력(지문 예제, 10^6 10^6 1)과도 대조한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import re
import subprocess
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    MARGIN,
    W_EMP,
    W_REG,
    circle,
    emit_static,
    header,
    line,
    rect,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
R, C, N = 7, 9, 3
CELL = 40
GRID_Y = 92
HEIGHT = 548


def zones(r, c, n):
    """구역 (행 범위, 열 범위) 목록. 1부터 시작, 끝은 포함."""
    out = []
    for a in range(1, r + 1, n):
        for b in range(1, c + 1, n):
            out.append(((a, min(a + n - 1, r)), (b, min(b + n - 1, c))))
    return out


def picked(r, c, n):
    """1행·1열부터 n칸 간격인 좌석."""
    return [(i, j) for i in range(1, r + 1, n) for j in range(1, c + 1, n)]


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 13136 *.md"):
        return q
    return None


def run_post(r, c, n):
    """포스트 Python 코드를 실제로 돌린 출력. 포스트가 없으면 None."""
    q = post_path()
    if q is None:
        return None
    code = re.search(r"```python\n(.*?)```", q.read_text(), re.S).group(1)
    return subprocess.run(
        [sys.executable, "-I", "-c", code],
        input=f"{r} {c} {n}\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def make_draw():
    zs = zones(R, C, N)
    ps = set(picked(R, C, N))
    rows_p = {i for i, _ in ps}
    cols_p = {j for _, j in ps}
    w, h = C * CELL, R * CELL
    x0 = (CANVAS_W - w) // 2 + 10
    y0 = GRID_Y

    def draw(c):
        body = header(c, f"R = {R},  C = {C},  N = {N}")
        for i in range(1, R + 1):
            for j in range(1, C + 1):
                x, y = x0 + (j - 1) * CELL, y0 + (i - 1) * CELL
                if (i, j) in ps:
                    body += rect(
                        x + 3,
                        y + 3,
                        CELL - 6,
                        CELL - 6,
                        c["judge_t"],
                        c["judge"],
                        2.5,
                        rx=6,
                    )
                    body += circle(
                        x + CELL / 2, y + CELL / 2, 4, c["judge"], c["judge"], 1
                    )
                else:
                    body += rect(
                        x + 3, y + 3, CELL - 6, CELL - 6, c["bg"], c["line"], 1, rx=4
                    )
        # 구역 경계(구조: 검정 굵은 선)
        for (ra, rb), (ca, cb) in zs:
            body += rect(
                x0 + (ca - 1) * CELL,
                y0 + (ra - 1) * CELL,
                (cb - ca + 1) * CELL,
                (rb - ra + 1) * CELL,
                "none",
                c["text"],
                3,
                rx=4,
            )
        for j in range(1, C + 1):
            on = j in cols_p
            body += text(
                x0 + (j - 1) * CELL + CELL / 2,
                y0 - 14,
                j,
                c["judge"] if on else c["muted"],
                14,
                weight=W_EMP if on else W_REG,
            )
        for i in range(1, R + 1):
            on = i in rows_p
            body += text(
                x0 - 16,
                y0 + (i - 1) * CELL + CELL / 2,
                i,
                c["judge"] if on else c["muted"],
                14,
                weight=W_EMP if on else W_REG,
            )
        zr = -(-R // N)
        zc = -(-C // N)
        y = y0 + h + 46
        rows = [
            (f"⌈{R} / {N}⌉ × ⌈{C} / {N}⌉ = {zr} × {zc}", c["text"], W_REG),
            (f"{zr * zc}대", c["ok"], W_EMP),
        ]
        for s, col, wt in rows:
            body += text(
                MARGIN + 20, y, s, col, 16, anchor="start", mono=False, weight=wt
            )
            y += 30
        ly = y + 14
        lx = MARGIN + 20
        body += rect(lx, ly - 9, 18, 18, c["judge_t"], c["judge"], 2.5, rx=4)
        body += text(
            lx + 26,
            ly,
            f"{N}칸 간격 좌석 {len(ps)}개: 서로 {N}칸 이상 떨어져 한 대에 하나만 찍힌다",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        ly += 28
        body += rect(lx, ly - 9, 18, 18, "none", c["text"], 3, rx=3)
        body += text(
            lx + 26,
            ly,
            "구역: 한 대가 맡는 N × N",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        return svg(CANVAS_W, HEIGHT, body, c)

    return draw


def main(out_dir):
    out_dir = Path(out_dir)
    zs = zones(R, C, N)
    ps = picked(R, C, N)
    # 구역 수 = 올림식 = 고른 좌석 수, 구역이 좌석을 겹침 없이 모두 덮는다
    assert len(zs) == -(-R // N) * -(-C // N) == len(ps) == 9
    seen = {
        (i, j)
        for (ra, rb), (ca, cb) in zs
        for i in range(ra, rb + 1)
        for j in range(ca, cb + 1)
    }
    assert seen == {(i, j) for i in range(1, R + 1) for j in range(1, C + 1)}
    assert sum((rb - ra + 1) * (cb - ca + 1) for (ra, rb), (ca, cb) in zs) == R * C
    # 고른 좌석은 어느 두 곳이든 행 차이 또는 열 차이가 N 이상이다
    assert all(
        abs(a[0] - b[0]) >= N or abs(a[1] - b[1]) >= N for a, b in combinations(ps, 2)
    )
    # 고른 좌석 하나마다 구역이 정확히 하나씩 대응한다
    assert all(
        sum(ra <= i <= rb and ca <= j <= cb for (ra, rb), (ca, cb) in zs) == 1
        for i, j in ps
    )
    cases = [(R, C, N), (10**6, 10**6, 1), (1, 1, 1), (10, 3, 4)]
    outs = [run_post(*cs) for cs in cases]
    want = [str(-(-a // n) * -(-b // n)) for a, b, n in cases]
    assert outs[0] is None or outs == want, (outs, want)
    assert want[:2] == ["9", str(10**12)]
    print(
        "포스트 코드 대조:",
        "생략" if outs[0] is None else "일치(예제 9, 10^6 10^6 1 → 10^12 외)",
    )
    emit_static(out_dir, "cctv", make_draw())
    alt = (
        f"R = {R}, C = {C}, N = {N}의 좌석을 {N} × {N} 구역 {len(zs)}개로 나눠 구역마다 CCTV를 한 대씩 두고, "
        f"1행·1열부터 {N}칸 간격인 좌석 {len(ps)}개는 CCTV 한 대에 하나만 찍혀 답이 {len(zs)}대임을 보이는 도식"
    )
    lines = [
        f"![{alt}](cctv-light.svg){{: .light }}",
        f"![{alt}](cctv-dark.svg){{: .dark }}",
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
