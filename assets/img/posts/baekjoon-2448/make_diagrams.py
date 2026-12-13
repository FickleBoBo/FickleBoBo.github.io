"""BaekJoon #2448 별 찍기 - 11 포스트 1절의 도식(단계 넘기기)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-2448/`)에 프레임별 SVG를 만든다:
  triangle-{0..4}-{light,dark}.svg   N = 12의 구획(12줄 × 24칸)이 절반 크기 셋으로, 다시 크기 3 아홉 개로 나뉘고 별이 찍히는 과정

입력 선택 이유: N = 12(= 3 × 2^2)이다. 크기 12 → 6 → 3으로 나뉘는 두 번의 분할이 모두 보이는 가장 작은 입력이다(N = 6은 분할이
  한 번뿐이라 "계속 반으로 나눈다"가 드러나지 않는다).
구성: 프레임 0은 크기 12 구획(dfs(0, 0, 12)가 맡는 12줄 × 24칸), 프레임 1은 코드의 세 호출(위 · 왼쪽 아래 · 오른쪽 아래)이 만드는 크기 6 구획 셋과
  각 호출의 인자, 프레임 2는 다시 나눠 생기는 크기 3 구획 아홉 개와 인자, 프레임 3은 크기 3에서 코드가 직접 표시하는 별 8개(1줄 1개,
  2줄 2개, 3줄 5개), 프레임 4는 아홉 구획 모두의 별 72개다. 구획은 dfs 호출 하나가 맡는 k줄 × 2k칸의 직사각형이다. 칸 하나가 가로 한 칸, 격자는 N줄 × 2N칸이다.

별 위치는 손으로 적지 않는다. 포스트 코드와 같은 재귀로 표시한 격자를 쓰고, 재귀 없이 문자열로 삼각형을 이어 붙이는 독립 구현과
같은지, 포스트의 C++·Python 코드를 실제로 돌린 출력(N = 3, 6, 12, 24)과 같은지 assert로 확인한다.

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
    caption,
    emit_frames,
    header,
    rect,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "baekjoon-2448"
N = 12
CS = 22  # 칸 크기
GX = (CANVAS_W - N * 2 * CS) // 2
GY = 84
HEIGHT = 480


def calls(n):
    """포스트 코드와 같은 재귀. 깊이별 호출 (sr, sc, n) 목록과, n == 3에서 표시하는 별 칸을 호출 순서대로 모은다."""
    levels, leaves = {}, []

    def dfs(sr, sc, k, depth):
        levels.setdefault(depth, []).append((sr, sc, k))
        if k == 3:
            stars = [(sr, sc + 2), (sr + 1, sc + 1), (sr + 1, sc + 3)]
            stars += [(sr + 2, sc + j) for j in range(5)]
            leaves.append(((sr, sc), stars))
            return
        dfs(sr, sc + k // 2, k // 2, depth + 1)
        dfs(sr + k // 2, sc, k // 2, depth + 1)
        dfs(sr + k // 2, sc + k, k // 2, depth + 1)

    dfs(0, 0, n, 0)
    return levels, leaves


def grid_of(n, leaves):
    vis = [[False] * (2 * n) for _ in range(n)]
    for _, stars in leaves:
        for r, c in stars:
            vis[r][c] = True
    return ["".join("*" if x else " " for x in row) for row in vis]


def tri_lines(n):
    """재귀 없이 문자열을 이어 붙이는 독립 구현. 크기 3의 모양에서 시작해 두 배씩 키운다."""
    cur = ["  *  ", " * * ", "*****"]
    k = 3
    while k < n:
        pad = " " * (k)
        nxt = [pad + row + pad for row in cur]
        nxt += [row + " " + row for row in cur]
        cur, k = nxt, k * 2
        assert all(len(r) == 2 * k - 1 for r in cur)
    return [r.rstrip() for r in cur]


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 2448 *.md"):
        return q
    return None


def run_post(stdin):
    """포스트의 C++·Python 코드를 돌린 출력(줄 오른쪽 공백 제거). 포스트가 없으면 None."""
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
        o = subprocess.run(
            [str(exe)], input=stdin, capture_output=True, text=True, check=True
        ).stdout
        outs["c++"] = [ln.rstrip() for ln in o.rstrip("\n").split("\n")]
    o = subprocess.run(
        [sys.executable, "-I", "-c", py],
        input=stdin,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    outs["python"] = [ln.rstrip() for ln in o.rstrip("\n").split("\n")]
    return outs


def make_frames(levels, leaves):
    first_stars = leaves[0][1]
    all_stars = [p for _, st in leaves for p in st]
    return [
        dict(
            step=0,
            now=levels[0],
            old=[],
            labels=levels[0],
            stars=[],
            cap="크기 12 구획(12줄 × 24칸) 하나에서 시작한다: dfs(0, 0, 12)",
        ),
        dict(
            step=1,
            now=levels[1],
            old=levels[0],
            labels=levels[1],
            stars=[],
            cap="절반 크기 구획 세 개를 위에 하나, 아래에 둘 놓는다",
        ),
        dict(
            step=2,
            now=levels[2],
            old=levels[0] + levels[1],
            labels=levels[2],
            stars=[],
            cap="한 번 더 나누면 크기 3 구획 9개(3줄 × 6칸)가 된다",
        ),
        dict(
            step=3,
            now=[(*leaves[0][0], 3)],
            old=levels[2][1:],
            labels=[],
            stars=first_stars,
            rows=True,
            cap="크기 3은 더 나누지 않고 별 8개를 직접 표시한다",
        ),
        dict(
            step=4,
            now=[],
            old=levels[2],
            labels=[],
            stars=all_stars,
            final=True,
            cap=f"별 8개 × 9 = {len(all_stars)}개가 표시된 격자를 줄 순서대로 출력한다",
        ),
    ]


def make_draw(total):
    def block(sr, sc, k, col, sw):
        """dfs(sr, sc, k)가 맡는 구획: k줄 × 2k칸의 직사각형. 윤곽선은 구획 안쪽에 완전히 들어가게(가장자리에서 1px 띄워)
        그려서, 이웃 구획·칸 윤곽에 가려지거나 맞닿은 변이 두 겹으로 굵어 보이지 않게 한다."""
        i = sw / 2 + 1
        return rect(
            GX + sc * CS + i,
            GY + sr * CS + i,
            2 * k * CS - 2 * i,
            k * CS - 2 * i,
            "none",
            col,
            sw,
            rx=0,
        )

    def draw(c, f, solid_bg):
        body = header(c, f"N = {N}", f["step"], total)
        # 격자 칸(표 모양). 줄별 별 개수 글자가 놓이는 칸은 윤곽을 그리지 않는다
        for r in range(N):
            for q in range(2 * N):
                free = f.get("rows") and r < 3 and q >= 15
                body += rect(
                    GX + q * CS,
                    GY + r * CS,
                    CS,
                    CS,
                    "none" if free else c["cell"],
                    "none" if free else c["line"],
                    1,
                    rx=0,
                )
        for r, q in f["stars"]:
            body += rect(  # 칸 전체를 채운다(칸 윤곽선은 그대로 두어 칸 경계가 보인다)
                GX + q * CS, GY + r * CS, CS, CS, c["ok"], c["line"], 1, rx=0
            )
        for sr, sc, k in f["old"]:
            body += block(sr, sc, k, c["muted"], 2)
        for sr, sc, k in f["now"]:
            body += block(sr, sc, k, c["judge"], 4)
        for sr, sc, k in f["labels"]:
            body += text(
                GX + (sc + k) * CS,
                GY + (sr + k / 2) * CS,
                f"dfs({sr}, {sc}, {k})",
                c["judge"],
                14 if k > 3 else 12,
                weight=W_EMP,
            )
        if f.get("rows"):
            for r, s in enumerate(["1줄: 별 1개", "2줄: 별 2개", "3줄: 별 5개"]):
                body += text(
                    GX + 15.5 * CS,
                    GY + (r + 0.5) * CS,
                    s,
                    c["text"],
                    13,
                    anchor="start",
                    mono=False,
                )
        cy = GY + N * CS + 36
        body += caption(
            c,
            cy,
            f["cap"],
            c["ok"] if f.get("final") else None,
            W_EMP if f.get("final") else 500,
        )
        # 범례(모든 프레임에서 같은 항목·같은 자리)
        ly = cy + 38
        lx = MARGIN
        body += rect(lx + 2, ly - 8, 22, 16, "none", c["judge"], 4, rx=0)
        body += text(
            lx + 34,
            ly,
            "이번에 나눈 구획(dfs 호출)",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        body += rect(lx + 222, ly - 8, 22, 16, "none", c["muted"], 2, rx=0)
        body += text(
            lx + 254, ly, "이미 나눈 구획", c["text"], 13, anchor="start", mono=False
        )
        body += rect(lx + 380, ly - 8, 16, 16, c["ok"], c["line"], 1, rx=0)
        body += text(
            lx + 404, ly, "표시된 별(*)", c["text"], 13, anchor="start", mono=False
        )
        return svg(CANVAS_W, HEIGHT, body, c)

    return draw


def main(out_dir):
    out_dir = Path(out_dir)
    levels, leaves = calls(N)
    assert [len(levels[d]) for d in range(3)] == [1, 3, 9]
    assert levels[1] == [(0, 6, 6), (6, 0, 6), (6, 12, 6)]
    assert len(leaves) == 9 and all(len(st) == 8 for _, st in leaves)
    assert leaves[0][0] == (0, 9)
    # 별 격자 = 독립 구현 = 포스트 코드 출력
    for n in (3, 6, 12, 24, 48):
        _, lv = calls(n)
        g = [r.rstrip() for r in grid_of(n, lv)]
        assert g == tri_lines(n), n
    outs = {}
    for n in (3, 6, 12, 24):
        _, lv = calls(n)
        want = [r.rstrip() for r in grid_of(n, lv)]
        got = run_post(f"{n}\n")
        outs[n] = got
        assert got is None or got == {"c++": want, "python": want}, n
    print(
        "포스트 코드 대조:",
        "생략" if outs[12] is None else "일치(N = 3, 6, 12, 24 출력, C++·Python)",
    )
    frames = make_frames(levels, leaves)
    total = len(frames) - 1
    assert len([p for _, st in leaves for p in st]) == 72 == 8 * 3**2
    for f in frames:
        print(f["step"], f["cap"])
    emit_frames(out_dir, "triangle", make_draw(total), frames)
    alt = (
        "N = 12의 12줄 × 24칸 구획이 크기 6 구획 세 개로, 다시 크기 3 구획 아홉 개로 나뉘고, "
        "크기 3에서 1줄 1개, 2줄 2개, 3줄 5개의 별 8개를 직접 표시해 모두 72개가 찍히는 과정"
    )
    block = stepper_block(SLUG, "triangle", total, alt)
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
