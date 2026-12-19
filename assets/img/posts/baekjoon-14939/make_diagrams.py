"""BaekJoon #14939 불 끄기 포스트 1절의 진행 도식(프레임별 SVG)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-14939/`)에 만든다:
  lights-{0..10}-{light,dark}.svg   지문 예제 격자에서 첫 열 스위치 조합 하나를 정한 뒤 열마다 다음 열 스위치가 정해지는 과정
                                    (0이 시작, 한 프레임이 한 열의 결정)
  포스트 1절의 이전·다음 버튼 도식이 읽는다(GIF는 쓰지 않는다).

입력 선택 이유: 지문 예제(답 4)다. 가능한 첫 열 조합 중 누른 수가 가장 적은 조합(코드가 ans를 갱신하는 조합)을 쓰므로 마지막 프레임이
  그대로 답 4가 된다. 한 줄로 이어지는 도식이라 사용한 조합 하나만 보이고, 다른 조합이 실패한다는 설명은 글에 있다.
구성: 한 프레임은 코드의 열 하나(for j)다. 격자는 그때까지 누른 스위치가 반영된 전구 상태이고, 파랑 사각 윤곽은 그 프레임에서 누르는
  스위치다. 프레임 0은 첫 열 조합(마스크)을 고른 모습이고, 프레임 j는 (j)열의 켜진 전구 때문에 (j + 1)열에서 누를 스위치가 정해진 모습이다.
  마지막 프레임은 모든 스위치를 누른 뒤의 격자로 마지막 열까지 꺼졌음을 보인다. 열 번호는 글처럼 1부터 쓴다.

값은 손으로 적지 않고 포스트 코드와 같은 순서(press가 십자 다섯 칸을 반전, 첫 열 마스크 뒤 열마다 왼쪽 전구가 켜진 행을 누름)로 실행해
얻는다. 포스트의 C++ 코드를 실제로 컴파일해 돌린 출력, 첫 행 기준으로 따로 푼 독립 계산(행·열을 바꾼 같은 방법), 지문 예제 출력 4를 모두
assert로 대조한다.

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
    caption,
    circle,
    emit_frames,
    header,
    rect,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "baekjoon-14939"
SAMPLE = """#O########
OOO#######
#O########
####OO####
###O##O###
####OO####
##########
########O#
#######OOO
########O#"""
ANSWER = 4
R = 10

CELL = 34
GX0, GY0 = 110, 92  # 격자 왼쪽 위
COL_LABEL_Y = 78
LEGEND_Y = GY0 + R * CELL + 28
CAP_Y = LEGEND_Y + 44
HEIGHT = CAP_Y + 28


def parse(s):
    return [[1 if ch == "O" else 0 for ch in row] for row in s.split("\n")]


def press(g, r, c):
    for dr, dc in ((0, 0), (-1, 0), (0, 1), (1, 0), (0, -1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < R and 0 <= nc < R:
            g[nr][nc] ^= 1


def solve_by_columns(board, mask):
    """포스트 코드와 같은 순서. 프레임(열마다 누르는 스위치와 그 뒤 격자)을 함께 돌려준다."""
    cur = [row[:] for row in board]
    frames = []
    first = [i for i in range(R) if mask >> i & 1]
    frames.append(dict(grid=[row[:] for row in cur], presses=[(i, 0) for i in first]))
    for i, _ in frames[0]["presses"]:
        press(cur, i, 0)
    cnt = len(first)
    for j in range(1, R):
        ps = [(i, j) for i in range(R) if cur[i][j - 1]]
        frames.append(dict(grid=[row[:] for row in cur], presses=ps))
        for i, _ in ps:
            press(cur, i, j)
        cnt += len(ps)
    frames.append(dict(grid=[row[:] for row in cur], presses=[]))
    return cnt, all(cur[i][R - 1] == 0 for i in range(R)), frames


def best_mask(board):
    best = None
    for mask in range(1 << R):
        cnt, ok, _ = solve_by_columns(board, mask)
        if ok and (best is None or cnt < best[0]):
            best = (cnt, mask)
    return best


def best_by_rows(board):
    """따로 푼 계산: 행·열을 바꿔 첫 행의 조합을 정하고 행마다 위 행의 전구로 아래 행 스위치를 정한다."""
    t = [[board[c][r] for c in range(R)] for r in range(R)]
    ans = None
    for mask in range(1 << R):
        cur = [row[:] for row in t]
        cnt = 0
        for i in range(R):
            if mask >> i & 1:
                press(cur, 0, i)
                cnt += 1
        for r in range(1, R):
            for c in range(R):
                if cur[r - 1][c]:
                    press(cur, r, c)
                    cnt += 1
        if not any(cur[R - 1]) and (ans is None or cnt < ans):
            ans = cnt
    return ans


def captions(frames, total):
    caps = []
    n0 = len(frames[0]["presses"])
    if n0:
        caps.append(
            f"입력 격자. 첫 열 스위치 조합을 하나 고른다(1열에서 {n0}개를 누른다)"
        )
    else:
        caps.append(
            "입력 격자. 첫 열 스위치는 답을 만드는 조합을 쓰고, 이 예제에서는 누르지 않는다"
        )
    for j in range(1, R):
        n = len(frames[j]["presses"])
        lit = sum(frames[j]["grid"][i][j - 1] for i in range(R))
        if n:
            caps.append(
                f"{j}열에 켜진 전구 {lit}개가 남아 {j + 1}열 스위치 {n}개를 누른다"
            )
        else:
            caps.append(f"{j}열은 모두 꺼져 있어 {j + 1}열 스위치는 누르지 않는다")
    caps.append(f"마지막 열까지 모두 꺼졌다. 누른 스위치는 모두 {total}개")
    return caps


def make_draw(frames, caps):
    last = len(frames) - 1

    def draw(c, f, solid_bg):
        k = f["step"]
        fr = frames[k]
        body = header(c, "10 × 10 격자", k, last)
        body += text(
            MARGIN, COL_LABEL_Y, "열", c["muted"], 13, anchor="start", mono=False
        )
        for j in range(R):
            body += text(GX0 + j * CELL + CELL / 2, COL_LABEL_Y, j + 1, c["muted"], 13)
        for i in range(R):
            for j in range(R):
                cx, cy = GX0 + j * CELL + CELL / 2, GY0 + i * CELL + CELL / 2
                if fr["grid"][i][j]:
                    body += circle(cx, cy, 11, c["text"], c["text"], 0)
                else:
                    body += circle(cx, cy, 11, "none", c["line"], 1.5)
        for i, j in fr["presses"]:
            x, y = GX0 + j * CELL + 2, GY0 + i * CELL + 2
            body += rect(x, y, CELL - 4, CELL - 4, "none", c["judge"], 3, rx=6)
        # 범례(모든 프레임에서 같은 자리)
        lx = MARGIN
        body += circle(lx + 10, LEGEND_Y, 10, c["text"], c["text"], 0)
        body += text(
            lx + 28, LEGEND_Y, "켜진 전구", c["text"], 13, anchor="start", mono=False
        )
        lx2 = lx + 120
        body += circle(lx2 + 10, LEGEND_Y, 10, "none", c["line"], 1.5)
        body += text(
            lx2 + 28, LEGEND_Y, "꺼진 전구", c["text"], 13, anchor="start", mono=False
        )
        lx3 = lx2 + 120
        body += rect(lx3, LEGEND_Y - 10, 20, 20, "none", c["judge"], 3, rx=5)
        body += text(
            lx3 + 28,
            LEGEND_Y,
            "누르는 스위치",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        body += caption(
            c,
            CAP_Y,
            caps[k],
            c["ok"] if k == last else None,
            W_EMP if k == last else W_REG,
        )
        return svg(CANVAS_W, HEIGHT, body, c, solid_bg)

    return draw


def post_path():
    for base in ("_posts", "_drafts"):
        for p in (REPO / base).glob("baekjoon/*BaekJoon 14939 *.md"):
            return p
    return None


def run_post(sample):
    """포스트 C++ 코드를 실제로 컴파일·실행해 얻은 출력. 포스트가 없으면 None."""
    p = post_path()
    if p is None:
        return None
    code = re.search(r"```c\+\+\n(.*?)```", p.read_text(), re.S).group(1)
    with tempfile.TemporaryDirectory() as td:
        src, exe = Path(td) / "a.cpp", Path(td) / "a"
        src.write_text(code)
        inc = Path(td) / "inc"
        # macOS에는 bits/stdc++.h가 없어 같은 효과의 헤더 묶음을 쓴다.
        (inc / "bits").mkdir(parents=True)
        (inc / "bits" / "stdc++.h").write_text(
            "\n".join(
                f"#include <{h}>"
                for h in "algorithm array bit bitset climits cmath cstring deque iostream map "
                "numeric queue random set stack string unordered_map unordered_set utility vector".split()
            )
        )
        subprocess.run(
            ["g++", "-std=c++23", "-O2", f"-I{inc}", "-o", str(exe), str(src)],
            check=True,
        )
        out = subprocess.run(
            [str(exe)], input=sample + "\n", capture_output=True, text=True, check=True
        ).stdout.strip()
    return int(out)


def main(out_dir):
    out_dir = Path(out_dir)
    board = parse(SAMPLE)
    total, mask = best_mask(board)
    assert total == best_by_rows(board) == ANSWER  # 지문 예제 출력 4
    got = run_post(SAMPLE)
    assert got in (None, ANSWER), got
    print("포스트 코드 대조:", "생략" if got is None else f"일치({got})")
    cnt, ok, frames = solve_by_columns(board, mask)
    assert ok and cnt == total
    print("첫 열 마스크:", format(mask, "010b")[::-1], "(행 0부터)")
    caps = captions(frames, total)
    fl = [dict(step=k) for k in range(len(frames))]
    for k, cap in enumerate(caps):
        print(k, cap)
    assert not any(frames[-1]["grid"][i][R - 1] for i in range(R))
    emit_frames(out_dir, "lights", make_draw(frames, caps), fl)
    alt = (
        f"예제 격자에서 첫 열 스위치 조합을 하나 정한 뒤, 열마다 왼쪽 열에 켜진 전구가 있는 행의 스위치를 눌러 "
        f"마지막 열까지 모두 끄고 누른 스위치 {total}개를 얻는 과정"
    )
    block = stepper_block(SLUG, "lights", len(frames) - 1, alt)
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
