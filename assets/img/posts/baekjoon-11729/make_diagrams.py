"""BaekJoon #11729 하노이 탑 이동 순서 포스트 1절의 도식(단계 넘기기)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-11729/`)에 프레임별 SVG를 만든다:
  hanoi-{0..7}-{light,dark}.svg   원판 3개를 1번 장대에서 3번 장대로 옮기는 7번의 이동

입력 선택 이유: N = 3이다. 위 N - 1개(2개)를 한 덩어리로 옮기는 앞뒤 두 번의 재귀가 각각 이동 3번으로 눈에 보이고, 가장 큰
  원판의 이동 1번이 그 사이에 끼는 구조가 가장 작게 드러나는 크기다(N = 2는 덩어리가 원판 1개라 덩어리라는 말이 어색하다).
구성: 프레임 0은 시작, 프레임 k는 코드가 k번째로 출력하는 이동을 한 뒤의 장대 상태다. 이동은 코드의 재귀 순서
  (위 2개를 2번으로 → 가장 큰 원판을 3번으로 → 위 2개를 3번으로)대로 나오고, 위 두 개(파랑)와 가장 큰 원판(주황)은 어느
  프레임에서나 같은 색이다. 방금 옮긴 원판은 굵은 윤곽이고, 위쪽 곡선 화살표가 출발 장대에서 도착 장대를 가리킨다.

값은 손으로 적지 않는다. 포스트 코드와 같은 재귀로 이동 목록을 만들고, 각 이동이 규칙(맨 위 원판만, 더 작은 원판 위에만)을
지키는지 따라가며 장대 상태를 얻는다. 너비 우선 탐색으로 구한 최소 이동 횟수 7(= 2^3 - 1)과, 포스트의 C++·Python 코드를
실제로 돌린 출력(`7` 다음의 이동 7줄)과 같은지 assert로 확인한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import re
import subprocess
import sys
import tempfile
from collections import deque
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
    line,
    rect,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "baekjoon-11729"
N = 3
POLE_X = [100, 280, 460]
BASE_Y = 268
DISC_H = 30
DISC_W = {1: 64, 2: 108, 3: 152}
TOP_Y = BASE_Y - N * DISC_H - 22  # 장대 위 끝
HEIGHT = 470


def hanoi_moves(n):
    """포스트 코드와 같은 재귀. (출발, 도착, 구간)을 코드가 출력하는 순서대로 모은다.
    구간: 1 = 위 n-1개를 보조로, 2 = 가장 큰 원판, 3 = 위 n-1개를 도착으로(최상위 호출 기준)."""
    out = []

    def dfs(k, frm, by, to, phase):
        if k == 0:
            return
        dfs(k - 1, frm, to, by, phase if phase else 1)
        out.append((frm, to, phase if phase else 2))
        dfs(k - 1, by, frm, to, phase if phase else 3)

    dfs(n, 1, 2, 3, 0)
    return out


def play(n, moves):
    """장대 상태를 따라가며 규칙을 검사한다. 상태 목록(이동 전부터 마지막까지)과 이동한 원판 번호를 돌려준다."""
    pegs = {1: list(range(n, 0, -1)), 2: [], 3: []}  # 아래 → 위, 원판 번호 = 크기
    states = [{k: list(v) for k, v in pegs.items()}]
    moved = [None]
    for frm, to, _ in moves:
        d = pegs[frm].pop()  # 맨 위 원판만
        assert not pegs[to] or pegs[to][-1] > d, (frm, to, d)  # 더 작은 원판 위에만
        pegs[to].append(d)
        states.append({k: list(v) for k, v in pegs.items()})
        moved.append(d)
    return states, moved


def bfs_min(n):
    """상태(원판별 장대) 그래프의 너비 우선 탐색. 재귀와 무관한 독립 계산."""
    start, goal = (1,) * n, (3,) * n
    dist = {start: 0}
    q = deque([start])
    while q:
        s = q.popleft()
        if s == goal:
            return dist[s]
        for frm in (1, 2, 3):
            ds = [i for i in range(n) if s[i] == frm]
            if not ds:
                continue
            d = min(ds)  # 장대 위쪽 = 가장 작은 번호
            for to in (1, 2, 3):
                if to == frm:
                    continue
                if any(s[i] == to and i < d for i in range(n)):
                    continue
                t = s[:d] + (to,) + s[d + 1 :]
                if t not in dist:
                    dist[t] = dist[s] + 1
                    q.append(t)
    return None


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 11729 *.md"):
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


PHASE_TEXT = {
    1: "① 위 2개를 보조 장대(2번)로 옮긴다",
    2: "② 가장 큰 원판을 3번 장대로 옮긴다",
    3: "③ 위 2개를 3번 장대의 큰 원판 위로 옮긴다",
}


def make_frames(moves, states, moved):
    total = len(moves)
    frames = []
    for k in range(total + 1):
        if k == 0:
            cap, phase, final = "원판 3개가 1번 장대에 쌓여 있다", None, False
        else:
            frm, to, phase = moves[k - 1]
            cap = f"{k}번째 이동: {frm} {to}  (원판 {moved[k]})"
            final = k == total
            if final:
                cap = f"{k}번째 이동: {frm} {to} — 7번 만에 원판 3개가 모두 3번 장대로 옮겨졌다"
        frames.append(
            dict(
                step=k,
                state=states[k],
                move=None if k == 0 else moves[k - 1][:2],
                moved=moved[k],
                phase=phase,
                cap=cap,
                final=final,
            )
        )
    return frames


def make_draw(total):
    def draw(c, f, solid_bg):
        body = header(c, f"N = {N}", f["step"], total)
        # 장대와 바닥
        body += line(24, BASE_Y, CANVAS_W - 24, BASE_Y, c["text"], 4)
        for i, x in enumerate(POLE_X):
            body += line(x, BASE_Y, x, TOP_Y, c["text"], 5)
            body += text(x, BASE_Y + 24, f"{i + 1}번", c["muted"], 14, mono=False)
        # 원판
        for peg in (1, 2, 3):
            for lv, d in enumerate(f["state"][peg]):
                x, y = POLE_X[peg - 1], BASE_Y - (lv + 1) * DISC_H
                big = d == N
                fill = c["orange_t"] if big else c["judge_t"]
                edge = c["orange"] if big else c["judge"]
                bold = d == f["moved"]
                w = DISC_W[d]
                body += rect(
                    x - w / 2,
                    y + 1,
                    w,
                    DISC_H - 4,
                    fill,
                    c["text"] if bold else edge,
                    4 if bold else 2,
                    rx=7,
                )
                body += text(x, y + DISC_H / 2 - 3, str(d), c["text"], 16, weight=W_EMP)
        # 방금 한 이동: 출발 장대 위에서 도착 장대 위로 가는 곡선 화살표
        if f["move"]:
            a, b = POLE_X[f["move"][0] - 1], POLE_X[f["move"][1] - 1]
            y0, cy = TOP_Y - 16, TOP_Y - 70
            hl = 11
            ex, ey = b, y0 + 2
            # 끝점으로 들어가는 방향(제어점 → 끝점)을 따라 화살촉을 그린다
            cx = (a + b) / 2
            dx, dy = ex - cx, ey - cy
            n = (dx * dx + dy * dy) ** 0.5
            ux, uy = dx / n, dy / n
            bx, by = ex - ux * hl, ey - uy * hl
            body += (
                f'<path d="M{a} {y0} Q{cx} {cy} {bx} {by}" fill="none" '
                f'stroke="{c["text"]}" stroke-width="3" stroke-linecap="round"/>'
            )
            body += (
                f'<path d="M{ex} {ey} L{bx - uy * 6} {by + ux * 6} '
                f'L{bx + uy * 6} {by - ux * 6} Z" fill="{c["text"]}"/>'
            )
        # 구간 설명(없는 프레임은 비워 두어 화면이 흔들리지 않게 한다)
        py = BASE_Y + 62
        if f["phase"]:
            col = c["orange"] if f["phase"] == 2 else c["judge"]
            body += text(
                MARGIN,
                py,
                PHASE_TEXT[f["phase"]],
                col,
                15,
                anchor="start",
                mono=False,
                weight=W_EMP,
            )
        cy = py + 36
        body += caption(
            c,
            cy,
            f["cap"],
            c["ok"] if f["final"] else None,
            W_EMP if f["final"] else 500,
        )
        # 범례(모든 프레임에서 같은 항목·같은 자리)
        ly = cy + 42
        lx = MARGIN
        body += rect(lx, ly - 9, 24, 18, c["judge_t"], c["judge"], 2, rx=4)
        body += text(
            lx + 32, ly, "위 2개(원판 1, 2)", c["text"], 13, anchor="start", mono=False
        )
        body += rect(lx + 190, ly - 9, 24, 18, c["orange_t"], c["orange"], 2, rx=4)
        body += text(
            lx + 222,
            ly,
            "가장 큰 원판(원판 3)",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        ly += 28
        body += rect(lx, ly - 9, 24, 18, c["cell"], c["text"], 4, rx=4)
        body += text(
            lx + 32,
            ly,
            "방금 옮긴 원판(위쪽 화살표는 출발 → 도착 장대)",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        return svg(CANVAS_W, HEIGHT, body, c)

    return draw


def main(out_dir):
    out_dir = Path(out_dir)
    moves = hanoi_moves(N)
    states, moved = play(N, moves)
    total = len(moves)
    # 최소 횟수: 재귀 = 2^N - 1 = 너비 우선 탐색
    assert total == 2**N - 1 == bfs_min(N) == 7, (total, bfs_min(N))
    assert states[-1] == {1: [], 2: [], 3: list(range(N, 0, -1))}
    # 구간: 앞 3번 ①, 가운데 1번 ②, 뒤 3번 ③
    assert [m[2] for m in moves] == [1, 1, 1, 2, 3, 3, 3], moves
    assert moved[4] == N and all(d < N for i, d in enumerate(moved) if i not in (0, 4))
    for n in range(1, 8):  # 다른 크기에서도 재귀 횟수 = 최소 횟수
        assert len(hanoi_moves(n)) == bfs_min(n) == 2**n - 1
        play(n, hanoi_moves(n))
    expect = f"{total}\n" + "\n".join(f"{a} {b}" for a, b, _ in moves)
    outs = run_post(f"{N}\n")
    assert outs is None or outs == {"c++": expect, "python": expect}, (outs, expect)
    print(
        "포스트 코드 대조:",
        "생략" if outs is None else "일치(N = 3 → 7번, 이동 7줄, C++·Python)",
    )
    frames = make_frames(moves, states, moved)
    for f in frames:
        print(f["step"], f["cap"])
    emit_frames(out_dir, "hanoi", make_draw(total), frames)
    alt = (
        "원판 3개를 1번 장대에서 3번 장대로 옮기는 7번의 이동. 위 2개를 2번 장대로 옮기는 이동 3번, "
        "가장 큰 원판을 3번 장대로 옮기는 이동 1번, 위 2개를 3번 장대로 옮기는 이동 3번으로 이루어진다"
    )
    block = stepper_block(SLUG, "hanoi", len(frames) - 1, alt)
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
