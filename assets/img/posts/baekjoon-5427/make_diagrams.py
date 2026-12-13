"""BaekJoon #5427 불 포스트 1절의 도식(단계 넘기기)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-5427/`)에 프레임별 SVG를 만든다:
  fire-escape-{0..8}-{light,dark}.svg   불과 상근이가 초마다 번갈아 퍼지고 이동해 5초에 탈출하는 과정

입력 선택 이유: 지문 예제 1의 둘째 테스트(`7 6`, 답 5)이다. 불 두 곳이 퍼지는 속도와 상근이가 위쪽 출구로 가는 길이 맞물려, 상근이가 위쪽
  통로의 칸마다 불이 붙기 1초 전에 지나가는 경쟁이 한 도식에 보이고, 상근이가 선 칸에 불이 번져도 이동을 이어 가는 규칙(3초·4초)과
  상근이가 여러 칸으로 갈라져 나가는 BFS의 모양도 보인다. 지문 예제라 독자가 그대로 확인할 수 있다.
구성: 프레임 0은 시각 0(불이 붙은 칸, 상근이의 시작 칸). 그다음은 초마다 두 프레임이다. 먼저 불이 한 단계 퍼지고(코드의 불 BFS 한 단계),
  이어서 상근이가 불이 붙지 않은 칸으로 한 단계 이동한다(코드의 상근이 BFS 한 단계). 마지막 프레임은 상근이가 가장자리 칸에
  도착한 시각이고, 그 칸에서 한 번 더 움직여 밖으로 나가므로 탈출 시간은 도착 시각 + 1이다.
표기: 주황 채움 = 불이 붙은 칸, 칸 안쪽의 굵은 주황 윤곽 = 이번 단계에 새로 번진 칸. 파란 채움 = 상근이가 지금 있는 칸(그 시각에 도착한
  칸 전부), 칸 안쪽의 굵은 파란 윤곽 = 이번 단계에 새로 이동한 칸, 파란 숫자 = 그 칸의 도착 시각. 불과 상근이를 같은 방식(채움 + 새 칸 윤곽)으로
  그린다. 한 칸에 불이 번지는 순간 상근이가 서 있으면 파란 채움에 주황 윤곽이 보인다. 윤곽은 칸을 모두 그린 뒤 그려 이웃 칸에 가려지지 않는다.

값은 손으로 적지 않는다. 불과 상근이의 도착 시각을 BFS 두 번(불 먼저, 상근이는 불보다 일찍 도착한 칸만)으로 구하고, 초 단위로 불과 상근이의
집합을 직접 넓히는 시뮬레이션, 포스트의 C++·Python 코드를 실제로 돌린 출력(지문 예제 5개와 무작위 지도 80개)과 같은지 assert로 확인한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import random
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
SLUG = "baekjoon-5427"
MAZE = [
    "###.###",
    "#*#.#*#",
    "#.....#",
    "#.....#",
    "#..@..#",
    "#######",
]  # 지문 예제 1의 둘째 테스트(답 5)
WHO = "상근이"
UNIT = "초"
START, FIRE = "@", "*"
CS = 56  # 칸 크기
INF = 10**9
DIRS = ((-1, 0), (0, 1), (1, 0), (0, -1))


def parse(maze):
    h, w = len(maze), len(maze[0])
    fires = [(r, c) for r in range(h) for c in range(w) if maze[r][c] == FIRE]
    (start,) = [(r, c) for r in range(h) for c in range(w) if maze[r][c] == START]
    return h, w, fires, start


def fire_times(maze):
    """불 BFS: 칸마다 불이 붙는 시각(벽은 못 지난다. 상근이의 시작 칸도 탄다)."""
    h, w, fires, _ = parse(maze)
    t = [[INF] * w for _ in range(h)]
    q = deque()
    for r, c in fires:
        t[r][c] = 0
        q.append((r, c))
    while q:
        r, c = q.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and maze[nr][nc] != "#" and t[nr][nc] == INF:
                t[nr][nc] = t[r][c] + 1
                q.append((nr, nc))
    return t


def person_times(maze, ft):
    """상근이 BFS: 도착 시각. 불이 그 시각 이전에 붙은 칸에는 못 들어간다(같은 시각에 붙는 칸도)."""
    h, w, _, (sr, sc) = parse(maze)
    d = [[INF] * w for _ in range(h)]
    d[sr][sc] = 0
    q = deque([(sr, sc)])
    while q:
        r, c = q.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if (
                0 <= nr < h
                and 0 <= nc < w
                and maze[nr][nc] != "#"
                and d[nr][nc] == INF
                and ft[nr][nc] > d[r][c] + 1
            ):
                d[nr][nc] = d[r][c] + 1
                q.append((nr, nc))
    return d


def is_edge(h, w, r, c):
    return r in (0, h - 1) or c in (0, w - 1)


def escape_time(maze):
    """탈출 시간(가장 이른 가장자리 도착 시각 + 1). 못 나가면 None."""
    h, w, _, _ = parse(maze)
    d = person_times(maze, fire_times(maze))
    best = min(
        (
            d[r][c]
            for r in range(h)
            for c in range(w)
            if d[r][c] < INF and is_edge(h, w, r, c)
        ),
        default=None,
    )
    return None if best is None else best + 1


def simulate(maze):
    """분 단위로 불과 상근이의 집합을 직접 넓히는 시뮬레이션(BFS 시각표와 무관한 독립 계산). 탈출 시간을 돌려준다.
    지금 선 칸에서 떠나는 것은 불이 번져도 허용하고, 되돌아가기는 도착이 더 늦어 의미 없으므로 첫 도착만 센다."""
    h, w, fires, start = parse(maze)
    burning = set(fires)
    seen = {start}
    here = {start}
    t = 0
    while here:
        if any(is_edge(h, w, r, c) for r, c in here):
            return t + 1
        new = set()
        for r, c in burning:
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < h and 0 <= nc < w and maze[nr][nc] != "#":
                    new.add((nr, nc))
        burning |= new
        nxt = set()
        for r, c in here:
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if (
                    0 <= nr < h
                    and 0 <= nc < w
                    and maze[nr][nc] != "#"
                    and (nr, nc) not in burning
                    and (nr, nc) not in seen
                ):
                    nxt.add((nr, nc))
        seen |= nxt
        here = nxt
        t += 1
    return None


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 5427 *.md"):
        return q
    return None


class PostRunner:
    """포스트의 C++·Python 코드를 한 번 준비해 여러 입력으로 돌린다. 포스트가 없으면 쓸 수 없다."""

    def __init__(self):
        q = post_path()
        text_ = q.read_text()
        self.cpp = re.search(r"```c\+\+\n(.*?)```", text_, re.S).group(1)
        self.py = re.search(r"```python\n(.*?)```", text_, re.S).group(1)
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        (d / "a.cpp").write_text(self.cpp)
        # macOS의 clang에는 bits/stdc++.h가 없어, 임시 폴더에 같은 이름의 헤더를 만들어 끼워 넣는다
        shim = d / "shim" / "bits"
        shim.mkdir(parents=True)
        (shim / "stdc++.h").write_text(
            "".join(
                f"#include <{h}>\n"
                for h in ("algorithm", "iostream", "string", "vector", "queue")
            )
        )
        subprocess.run(
            [
                "g++",
                "-std=c++23",
                "-O2",
                f"-I{shim.parent}",
                "-o",
                str(d / "a.out"),
                str(d / "a.cpp"),
            ],
            check=True,
            capture_output=True,
        )
        self.exe = d / "a.out"

    def run(self, stdin):
        a = subprocess.run(
            [str(self.exe)], input=stdin, capture_output=True, text=True, check=True
        ).stdout.strip()
        b = subprocess.run(
            [sys.executable, "-I", "-c", self.py],
            input=stdin,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        return {"c++": a, "python": b}


def as_input(mazes):
    """테스트 케이스 여러 개를 한 입력으로(첫 줄은 개수, 케이스마다 `w h`와 지도 h줄)."""
    out = [str(len(mazes))]
    for m in mazes:
        out.append(f"{len(m[0])} {len(m)}")
        out += m
    return "\n".join(out) + "\n"


def random_maze(rng):
    """가장자리는 벽이 많고(대부분 입구 몇 칸만 열림) 안쪽은 듬성듬성한 무작위 지도."""
    h, w = rng.randint(3, 8), rng.randint(3, 8)
    cells = [
        [
            ("#" if rng.random() < (0.75 if is_edge(h, w, r, c) else 0.25) else ".")
            for c in range(w)
        ]
        for r in range(h)
    ]
    free = [(r, c) for r in range(1, h - 1) for c in range(1, w - 1)]
    rng.shuffle(free)
    r, c = free.pop()
    cells[r][c] = START
    for _ in range(rng.randint(1, 2)):
        if free:
            r, c = free.pop()
            cells[r][c] = FIRE
    if not any(FIRE in row for row in cells):
        return None
    return ["".join(row) for row in cells]


def make_frames(maze):
    h, w, fires, (sr, sc) = parse(maze)
    ft = fire_times(maze)
    d = person_times(maze, ft)
    esc = escape_time(maze)
    assert esc is not None
    last = esc - 1  # 가장자리에 도착한 시각
    frames = [
        dict(
            fire=lambda r, c: ft[r][c] <= 0,
            new=lambda r, c: False,
            seen=lambda r, c: d[r][c] <= 0,
            here=lambda r, c: d[r][c] == 0,
            cap=f"시각 0: 불은 주황 칸, {WHO}는 파란 0 칸에서 시작한다",
            note="회색 칸은 벽이다",
            exit=None,
            final=False,
        )
    ]
    for t in range(1, last + 1):
        burned_under = [
            (r, c)
            for r in range(h)
            for c in range(w)
            if d[r][c] == t - 1 and ft[r][c] == t
        ]
        frames.append(
            dict(
                fire=lambda r, c, t=t: ft[r][c] <= t,
                new=lambda r, c, t=t: ft[r][c] == t,
                seen=lambda r, c, t=t: d[r][c] <= t - 1,
                here=lambda r, c, t=t: d[r][c] == t - 1,
                cap=f"{t}{UNIT}: 불이 먼저 한 칸씩 퍼진다",
                note=(
                    f"{WHO}가 선 칸에 불이 붙어도 그 칸에서 이동은 할 수 있다"
                    if burned_under
                    else ""
                ),
                exit=None,
                final=False,
            )
        )
        frames.append(
            dict(
                fire=lambda r, c, t=t: ft[r][c] <= t,
                new=lambda r, c: False,
                seen=lambda r, c, t=t: d[r][c] <= t,
                here=lambda r, c, t=t: d[r][c] == t,
                arrive=lambda r, c, t=t: d[r][c] == t,
                cap=(
                    f"{t}{UNIT}: {WHO}가 불이 붙지 않은 칸으로 한 칸 이동한다"
                    if t < last
                    else f"{t}{UNIT}: 가장자리 칸에 도착했다. 한 번 더 움직여 {esc}{UNIT}에 탈출한다"
                ),
                note="",
                exit=None if t < last else "last",
                final=t == last,
            )
        )
    for f in frames:
        if f["exit"] == "last":
            edge = [
                (r, c)
                for r in range(h)
                for c in range(w)
                if d[r][c] == last and is_edge(h, w, r, c)
            ]
            f["exit"] = edge[0]
    for i, f in enumerate(frames):
        f["step"] = i
        f.setdefault("arrive", lambda r, c: False)
    return frames, ft, d, esc


def make_draw(maze, ft, d, total):
    h, w = len(maze), len(maze[0])
    gx = (CANVAS_W - w * CS) // 2
    gy = 108
    height = gy + h * CS + 218

    def draw(c, f, solid_bg):
        body = header(c, f"건물 {w} × {h}", f["step"], total)
        for r in range(h):
            for q in range(w):
                x, y = gx + q * CS, gy + r * CS
                if maze[r][q] == "#":
                    body += rect(x, y, CS, CS, c["line"], c["line"], 1.5, rx=0)
                    continue
                body += rect(
                    x,
                    y,
                    CS,
                    CS,
                    c["judge_t"]
                    if f["here"](r, q)
                    else (c["orange_t"] if f["fire"](r, q) else c["cell"]),
                    c["line"],
                    1.5,
                    rx=0,
                )
        # 윤곽·표식은 칸을 모두 그린 뒤에 그려, 이웃 칸의 채움과 테두리에 가려지지 않게 한다
        for r in range(h):
            for q in range(w):
                if maze[r][q] == "#":
                    continue
                x, y = gx + q * CS, gy + r * CS
                if f["new"](
                    r, q
                ):  # 이번에 새로 번진 칸: 칸 안쪽에 고른 굵기의 주황 윤곽
                    body += rect(
                        x + 3.25,
                        y + 3.25,
                        CS - 6.5,
                        CS - 6.5,
                        "none",
                        c["orange"],
                        3.5,
                        rx=0,
                    )
                if f["arrive"](
                    r, q
                ):  # 이번에 새로 이동한 칸: 칸 안쪽에 고른 굵기의 파란 윤곽
                    body += rect(
                        x + 3.25,
                        y + 3.25,
                        CS - 6.5,
                        CS - 6.5,
                        "none",
                        c["judge"],
                        3.5,
                        rx=0,
                    )
                if f["seen"](r, q):  # 도착 시각(지금 있는 칸은 굵게)
                    body += text(
                        x + CS / 2,
                        y + CS / 2,
                        str(d[r][q]),
                        c["judge"],
                        22,
                        weight=W_EMP if f["here"](r, q) else 500,
                    )
        # 마지막 프레임: 가장자리 칸에서 밖으로 나가는 화살표
        if f["exit"]:
            r, q = f["exit"]
            cx, cy = gx + q * CS + CS / 2, gy + r * CS + CS / 2
            if r == 0:
                vx, vy = 0, -1
            elif r == h - 1:
                vx, vy = 0, 1
            elif q == 0:
                vx, vy = -1, 0
            else:
                vx, vy = 1, 0
            sx, sy = cx + vx * (CS / 2 - 8), cy + vy * (CS / 2 - 8)
            ex, ey = cx + vx * (CS / 2 + 26), cy + vy * (CS / 2 + 26)
            body += line(sx, sy, ex - vx * 8, ey - vy * 8, c["ok"], 4)
            body += (
                f'<path d="M{ex} {ey} L{ex - vx * 12 - vy * 7} {ey - vy * 12 + vx * 7} '
                f'L{ex - vx * 12 + vy * 7} {ey - vy * 12 - vx * 7} Z" fill="{c["ok"]}"/>'
            )
        cy = gy + h * CS + 38
        body += caption(
            c,
            cy,
            f["cap"],
            c["ok"] if f["final"] else None,
            W_EMP if f["final"] else 500,
        )
        body += text(
            MARGIN, cy + 28, f["note"], c["muted"], 13, anchor="start", mono=False
        )
        # 범례(모든 프레임에서 같은 항목·같은 자리)
        ly = cy + 64
        body += rect(MARGIN, ly - 11, 22, 22, c["orange_t"], c["orange"], 4, rx=0)
        body += text(
            MARGIN + 32,
            ly,
            "불이 붙은 칸(굵은 주황 윤곽: 이번에 새로 번진 칸)",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        ly += 30
        body += rect(MARGIN, ly - 11, 22, 22, c["judge_t"], c["line"], 1.5, rx=0)
        body += text(
            MARGIN + 32,
            ly,
            "상근이가 있는 칸(파란 채움, 칸 안 숫자는 도착 시각)",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        ly += 30
        body += rect(MARGIN + 2.5, ly - 8.5, 17, 17, "none", c["judge"], 5, rx=0)
        body += text(
            MARGIN + 32,
            ly,
            "상근이가 이번에 새로 이동한 칸(굵은 파란 윤곽)",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        return svg(CANVAS_W, height, body, c)

    return draw


def main(out_dir):
    out_dir = Path(out_dir)
    # 시각표 = 초 단위 시뮬레이션 (예제와 무작위 지도)
    assert escape_time(MAZE) == simulate(MAZE) == 5
    rng = random.Random(5427)
    cases = []
    while len(cases) < 80:
        m = random_maze(rng)
        if m is not None:
            cases.append(m)
    for m in cases:
        assert escape_time(m) == simulate(m), m
    assert any(escape_time(m) is None for m in cases) and any(
        escape_time(m) for m in cases
    )
    # 포스트 코드(C++·Python) 대조
    pp = post_path()
    statement = [
        ["####", "#*@.", "####"],
        ["###.###", "#*#.#*#", "#.....#", "#.....#", "#..@..#", "#######"],
        ["###.###", "#....*#", "#@....#", ".######"],
        [".....", ".***.", ".*@*.", ".***.", "....."],
        ["###", "#@#", "###"],
    ]
    assert [escape_time(m) for m in statement] == [2, 5, None, None, None]
    if pp:
        runner = PostRunner()
        for batch, name in ((statement, "예제"), (cases, "무작위")):
            want = "\n".join(
                "IMPOSSIBLE" if escape_time(m) is None else str(escape_time(m))
                for m in batch
            )
            assert runner.run(as_input(batch)) == {"c++": want, "python": want}, name
    print(
        "포스트 코드 대조:",
        "생략" if not pp else "일치(지문 예제 5개, 무작위 지도 80개, C++·Python)",
    )
    frames, ft, d, esc = make_frames(MAZE)
    assert esc == 5 and len(frames) == 9
    # 위쪽 통로(가운데 열의 0~2행)는 불이 붙기 1초 전에 지난다
    assert [(ft[r][3], d[r][3]) for r in (2, 1, 0)] == [(3, 2), (4, 3), (5, 4)]
    total = len(frames) - 1
    for f in frames:
        print(f["step"], f["cap"], "|", f["note"])
    emit_frames(out_dir, "fire-escape", make_draw(MAZE, ft, d, total), frames)
    alt = (
        "7×6 건물에서 불과 상근이가 초마다 번갈아 한 칸씩 퍼지고 이동하는 과정. 상근이는 위쪽 통로의 세 칸을 "
        "불이 붙기 1초 전에 지나 4초에 가장자리 칸에 도착하고 5초에 탈출한다"
    )
    block = stepper_block(SLUG, "fire-escape", total, alt)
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
