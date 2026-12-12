"""Codeforces #2263B Min Matrices 포스트 1절의 구성 도식(프레임별 SVG)을 만든다.

같은 폴더(`assets/img/posts/codeforces-2263b/`)에 만든다:
  construction-{0..5}-{light,dark}.svg   n = 5, k = 7(m = 2n - k = 3)에서 행렬을 채우는 다섯 단계를 프레임마다 낸 SVG.
                                         포스트 1절의 이전·다음 버튼 도식이 읽는다.

입력 선택 이유: 글이 드는 예(n = 5, k = 7)다. m = 3이라 세 종류의 칸(행·열을 함께 맡는 칸, 열만 맡는 칸, 행만 맡는 칸)이
  모두 두 칸 이상 생기고, 8 이상의 나머지 칸이 충분히 남는다.
구성: 5×5 표(칸마다 상자)를 그리고, 위쪽 줄에 열마다의 최솟값, 오른쪽 줄에 행마다의 최솟값을 칸이 정해질 때 함께 적는다.
  대각선 칸은 같은 값이 위와 오른쪽에 모두 적혀 겹침이 보이고, 열만·행만 맡는 칸은 한쪽에만 적힌다.
  프레임은 글의 순서대로: 빈 행렬 → 대각선 앞쪽 m칸 → m행의 오른쪽 → n열의 아래 → 나머지 칸 → 결과.
색: judge(파랑 상자)=이번 단계에 놓은 칸과 그 최솟값, ok(옅은 초록 상자)=앞 단계에서 놓은 칸·최솟값과 결론, dim(회색 글자)=나머지로 채운 칸.

값은 손으로 적지 않고 포스트 코드와 같은 순서(1부터 대각선 → m행 → n열 → 나머지)로 채워 얻고, 포스트의 C++ 코드를 컴파일해
같은 입력으로 돌린 행렬과 칸마다 같은지, 마지막 행렬의 행·열 최솟값을 직접 계산한 값과 도식에 적은 값이 같은지 assert한다.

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
    HEADER_H,
    MARGIN,
    NUM_S,
    W_EMP,
    caption,
    emit_frames,
    header,
    rect,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "codeforces-2263b"
NAME = "construction"
N, K = 5, 7
PX, PY = 56, 44
X0, Y0 = 130, HEADER_H + 50
COLMIN_Y = HEADER_H + 24
ROWMIN_X = X0 + N * PX + 42
GRID_BOTTOM = Y0 + N * PY
SET_Y = GRID_BOTTOM + 26
CAPTION_Y = GRID_BOTTOM + 62
H = CAPTION_Y + 24


def cell_xy(i, j):
    return X0 + j * PX + PX / 2, Y0 + i * PY + PY / 2


def build(n, k):
    """포스트 코드와 같은 순서로 채운다. 단계별로 (새로 놓은 칸 목록)을 돌려준다."""
    m = 2 * n - k
    a = [[0] * n for _ in range(n)]
    num = 1
    groups = []
    g = []
    for i in range(m):
        a[i][i] = num
        g.append((i, i, num))
        num += 1
    groups.append(g)
    g = []
    for i in range(m, n):
        a[m - 1][i] = num
        g.append((m - 1, i, num))
        num += 1
    groups.append(g)
    g = []
    for i in range(m, n):
        a[i][n - 1] = num
        g.append((i, n - 1, num))
        num += 1
    groups.append(g)
    g = []
    for i in range(n):
        for j in range(n):
            if a[i][j] == 0:
                a[i][j] = num
                g.append((i, j, num))
                num += 1
    groups.append(g)
    return a, groups, m


def build_frames():
    a, groups, m = build(N, K)
    row_min = [min(r) for r in a]
    col_min = [min(a[i][j] for i in range(N)) for j in range(N)]
    # 행·열 최솟값이 정해지는 때: 대각선 칸은 둘 다, m행의 오른쪽은 열, n열의 아래는 행
    assert [len(g) for g in groups] == [3, 2, 2, 18]
    shown_row, shown_col = {}, {}
    frames = [dict(placed={}, new=set(), rows={}, cols={}, step=0)]
    for t, g in enumerate(groups, 1):
        prev = frames[-1]
        placed = dict(prev["placed"])
        rows, cols = dict(prev["rows"]), dict(prev["cols"])
        new = set()
        for i, j, v in g:
            placed[(i, j)] = v
            new.add((i, j))
            if t == 1:
                rows[i], cols[j] = v, v
            elif t == 2:
                cols[j] = v
            elif t == 3:
                rows[i] = v
        frames.append(dict(placed=placed, new=new, rows=rows, cols=cols, step=t))
    final = dict(frames[-1])
    final["step"] = len(frames)
    frames.append(final)
    # 마지막 행렬의 실제 행·열 최솟값과 도식에 적은 값이 같다
    assert frames[-1]["rows"] == dict(enumerate(row_min))
    assert frames[-1]["cols"] == dict(enumerate(col_min))
    distinct = sorted(set(row_min) | set(col_min))
    assert len(distinct) == K
    caps = [
        f"n = {N}, k = {K}이면 m = 2n − k = {m}이다",
        f"대각선 앞쪽 {m}칸에 1~{m}: 행과 열의 최솟값을 함께 맡는다",
        f"{m}행의 나머지 칸에 {groups[1][0][2]}, {groups[1][-1][2]}: 열의 최솟값만 맡는다",
        f"{N}열의 아래 칸에 {groups[2][0][2]}, {groups[2][-1][2]}: 행의 최솟값만 맡는다",
        f"나머지 칸을 {groups[3][0][2]}~{groups[3][-1][2]}로 채운다. 최솟값은 그대로다",
        f"서로 다른 최솟값이 {len(distinct)}개 = k",
    ]
    for f, cap in zip(frames, caps):
        f["caption"] = cap
        f["final"] = f["step"] == len(frames) - 1
    return frames, a, groups, m, row_min, col_min, distinct


def make_draw(total, groups, distinct):
    filler = {(i, j) for i, j, _ in groups[3]}

    def draw(c, f, solid_bg):
        body = header(c, f"n = {N}, k = {K}", f["step"], total)
        body += text(
            MARGIN, COLMIN_Y, "열 최솟값", c["muted"], 13, anchor="start", mono=False
        )
        body += text(ROWMIN_X, COLMIN_Y, "행 최솟값", c["muted"], 13, mono=False)
        # 표 형태: 칸마다 상자를 그린다. 안 채운 칸은 빈 상자, 이번에 놓은 칸=파랑, 앞서 놓은 칸=초록, 나머지로 채운 칸=회색 글자
        bw, bh = PX - 6, PY - 6
        for i in range(N):
            for j in range(N):
                x, y = cell_xy(i, j)
                bx, by = x - bw / 2, y - bh / 2
                v = f["placed"].get((i, j))
                if v is None:
                    body += rect(bx, by, bw, bh, c["cell"], c["line"], 1.2, rx=6)
                elif (i, j) in filler:
                    body += rect(bx, by, bw, bh, c["cell"], c["line"], 1.2, rx=6)
                    body += text(x, y, v, c["dim"], NUM_S, weight=500)
                elif (i, j) in f["new"]:
                    body += rect(bx, by, bw, bh, c["judge"], c["judge"], 1.2, rx=6)
                    body += text(x, y, v, c["on_color"], NUM_S, weight=W_EMP)
                else:
                    body += rect(bx, by, bw, bh, c["ok_t"], c["ok"], 1.5, rx=6)
                    body += text(x, y, v, c["ok"], NUM_S, weight=W_EMP)
        for j, v in f["cols"].items():
            new = any((i, j) in f["new"] and f["placed"][(i, j)] == v for i in range(N))
            col = c["judge"] if new else c["ok"]
            body += text(cell_xy(0, j)[0], COLMIN_Y, v, col, NUM_S, weight=W_EMP)
        for i, v in f["rows"].items():
            new = any((i, j) in f["new"] and f["placed"][(i, j)] == v for j in range(N))
            col = c["judge"] if new else c["ok"]
            body += text(ROWMIN_X, cell_xy(i, 0)[1], v, col, NUM_S, weight=W_EMP)
        if f["final"]:
            body += text(
                MARGIN,
                SET_Y,
                "행·열 최솟값을 합치면 " + ", ".join(map(str, distinct)),
                c["text"],
                13,
                anchor="start",
                mono=False,
            )
        body += caption(
            c,
            CAPTION_Y,
            f["caption"],
            c["ok"] if f["final"] else None,
            700 if f["final"] else 500,
        )
        return svg(560, H, body, c, solid_bg)

    return draw


def post_path():
    for p in (REPO / "_posts").glob("codeforces/*2263B*.md"):
        return p
    return None


def post_cpp_matrix(n, k):
    """포스트의 C++ 코드를 컴파일해 같은 입력으로 돌린 행렬. 포스트가 없으면 None(컴파일 실패는 멈춘다)."""
    p = post_path()
    if p is None:
        return None
    code = re.search(r"```c\+\+\n(.*?)```", p.read_text(), re.S).group(1)
    code = code.replace(
        "#include <bits/stdc++.h>",
        "#include <algorithm>\n#include <iostream>\n#include <vector>",
    )
    with tempfile.TemporaryDirectory() as td:
        src, exe = Path(td) / "s.cpp", Path(td) / "s"
        src.write_text(code)
        r = subprocess.run(
            ["g++", "-std=c++23", "-O2", "-o", str(exe), str(src)],
            capture_output=True,
            text=True,
        )
        assert r.returncode == 0, r.stderr
        out = subprocess.run(
            [str(exe)], input=f"1\n{n} {k}\n", capture_output=True, text=True
        ).stdout
    return [list(map(int, ln.split())) for ln in out.strip().split("\n")]


def make_alt(groups, row_min, col_min, distinct):
    g = [", ".join(str(v) for _, _, v in grp) for grp in groups[:3]]
    return (
        f"{N}×{N} 행렬(n = {N}, k = {K})을 대각선 앞쪽 세 칸({g[0]}), 3행의 오른쪽 두 칸({g[1]}), "
        f"{N}열의 아래 두 칸({g[2]}), 나머지 칸 순서로 채워, 행 최솟값은 {', '.join(map(str, sorted(row_min)))}이고 "
        f"열 최솟값은 {', '.join(map(str, sorted(col_min)))}라서 합치면 서로 다른 값이 {len(distinct)}개가 되는 과정"
    )


def main(out_dir):
    frames, a, groups, m, row_min, col_min, distinct = build_frames()
    for f in frames:
        print(f["step"], f["caption"])
    for r in a:
        print(" ".join(f"{v:2d}" for v in r))
    ref = post_cpp_matrix(N, K)
    assert ref is None or ref == a, (ref, a)
    print("포스트 코드 대조:", "생략" if ref is None else "일치")
    out_dir = Path(out_dir)
    emit_frames(out_dir, NAME, make_draw(len(frames) - 1, groups, distinct), frames)
    alt = make_alt(groups, row_min, col_min, distinct)
    block = stepper_block(SLUG, NAME, len(frames) - 1, alt)
    p = post_path()
    in_post = p.read_text() if p else None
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
