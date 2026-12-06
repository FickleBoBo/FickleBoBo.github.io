"""BaekJoon #4179 불! 의 진행 도식(GIF 2개: 라이트·다크)을 다시 만든다.

같은 폴더(`assets/img/posts/baekjoon-4179/`)에 만든다:
  fire-escape-{light,dark}.gif   불과 지훈이가 같은 시각에 번갈아 퍼지는 과정(아이디어의 동시 이동 설명).

입력 선택 이유: 가장 작은 입력으로 "지훈이가 선 칸에 같은 시각에 불이 붙어도 그 칸에서 이동을 이어
가는 것"을 보인다.
  ####
  #JF#      지훈이 J가 불 F 바로 옆이라 첫 분에 그 칸이 탄다.
  #..#      그래도 같은 시각에 아래 칸으로 이동한다.
  #..#
값은 손으로 적지 않고 포스트 풀이와 같은 순서(매 시각 불을 한 단계 먼저 퍼뜨린 뒤 지훈이가 한 단계
이동, 가장자리 칸에서 한 번 더 움직여 탈출)로 실행해 얻는다. 마지막에 포스트의 Python 코드 블록을
실제로 돌린 결과와 탈출 시간이 같은지 assert로 대조한다.
색은 IMAGE_STYLE.md 역할표대로 지훈이=blue, 불=red(새 역할로 등록), 탈출=green, 벽=dim.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 GIF를 눈으로 확인한 뒤 커밋한다.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    CELL_H,
    CELL_W,
    FS_CELL,
    ROW,
    caption,
    cell_xy,
    emit,
    grid_bottom,
    header,
    legend,
    rect,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
MAZE = ["####", "#JF#", "#..#", "#..#"]
H_, W_ = len(MAZE), len(MAZE[0])
UNIT = "분"
WHO = "지훈이"
PERSON, FIRE = "J", "F"
LEGEND_Y = grid_bottom(H_) + ROW
CAPTION_Y = LEGEND_Y + ROW + 6
H = CAPTION_Y + 22
DR = (-1, 0, 1, 0)
DC = (0, 1, 0, -1)


def simulate(maze):
    """포스트 풀이와 같은 순서로 실행하며 단계마다 프레임을 모은다. (프레임들, 탈출 시간)."""
    h, w = len(maze), len(maze[0])
    grid = [list(row) for row in maze]
    walls = {(i, j) for i in range(h) for j in range(w) if grid[i][j] == "#"}
    fire = {(i, j) for i in range(h) for j in range(w) if grid[i][j] == FIRE}
    fq = sorted(fire)
    people = {(i, j) for i in range(h) for j in range(w) if grid[i][j] == PERSON}
    assert len(people) == 1
    q = sorted(people)
    vis = set(q)
    trail = set()
    frames = []

    def snap(caption, **kw):
        frame = dict(
            step=len(frames),
            walls=walls,
            fire=set(fire),
            new_fire=set(),
            people=set(q),
            trail=set(trail),
            exited=False,
            caption=caption,
        )
        frame.update(kw)
        frames.append(frame)

    snap("처음 상태")
    dist = 0
    while q:
        # 1) 불을 먼저 한 단계 퍼뜨려 이 시각에 타는 칸을 정한다
        new = set()
        nxt_fq = []
        for r, c in fq:
            for d in range(4):
                nr, nc = r + DR[d], c + DC[d]
                if not (0 <= nr < h and 0 <= nc < w):
                    continue
                if (nr, nc) in walls or (nr, nc) in fire:
                    continue
                fire.add((nr, nc))
                new.add((nr, nc))
                nxt_fq.append((nr, nc))
        fq = nxt_fq
        stood = set(q) & new  # 사람이 선 칸에 같은 시각에 불이 붙었나
        cap = f"{dist + 1}{UNIT}: 불이 한 칸씩 번진다"
        if stood:
            cap = f"{dist + 1}{UNIT}: 불이 번져 {WHO}가 선 칸도 탄다"
        snap(cap, new_fire=new)
        # 2) 사람이 한 단계 이동한다(가장자리 칸이면 밖으로 나간다)
        moved = []
        escaped = False
        for r, c in q:
            if r in (0, h - 1) or c in (0, w - 1):
                escaped = True
                break
            for d in range(4):
                nr, nc = r + DR[d], c + DC[d]
                if not (0 <= nr < h and 0 <= nc < w):
                    continue
                if (nr, nc) in walls or (nr, nc) in fire or (nr, nc) in vis:
                    continue
                vis.add((nr, nc))
                moved.append((nr, nc))
        if escaped:
            snap(
                f"{dist + 1}{UNIT}: 가장자리 칸에서 밖으로 나간다. 탈출 시간 {dist + 1}",
                exited=True,
            )
            return frames, dist + 1
        trail |= set(q)
        cap = f"{dist + 1}{UNIT}: {WHO}가 한 칸 이동한다"
        if stood:
            cap = f"{dist + 1}{UNIT}: {WHO}가 불이 붙은 칸에서 다음 칸으로 이동한다"
        q = moved
        snap(cap)
        dist += 1
    return frames, -1


def post_answer(inp):
    """포스트의 Python 코드 블록을 실제로 돌려 답을 얻는다. 포스트가 없으면 None."""
    for d in ("_drafts", "_posts"):
        for p in (REPO / d).glob("*/*BaekJoon 4179 *.md"):
            code = p.read_text().split("```python\n", 1)[1].split("```", 1)[0]
            r = subprocess.run(
                [sys.executable, "-c", code],
                input=inp,
                capture_output=True,
                text=True,
                check=True,
            )
            return r.stdout.split()[0]
    return None


def make_draw(total):
    def draw(c, frame, solid_bg):
        body = header(c, "4×4 미로", frame["step"], total)
        for i in range(H_):
            for j in range(W_):
                x, y = cell_xy(i, j, W_)
                pos = (i, j)
                label, lcolor, weight = "", c["text"], 500
                if pos in frame["walls"]:
                    fill, stroke, sw = c["dim"], c["dim"], 1.5
                else:
                    fill, stroke, sw = c["cell"], c["line"], 1.5
                    if pos in frame["trail"]:
                        fill = c["tint"]
                    if pos in frame["fire"]:
                        fill, stroke = c["red_t"], c["red"]
                        sw = 3 if pos in frame["new_fire"] else 1.5
                        label, lcolor, weight = "F", c["red"], 700
                    if pos in frame["people"]:
                        if frame["exited"]:
                            fill, stroke = c["green_t"], c["green"]
                            label, lcolor = "J", c["green"]
                        else:
                            stroke, label, lcolor = c["blue"], "J", c["blue"]
                            if pos not in frame["fire"]:
                                fill = c["blue_t"]
                        sw, weight = 3, 700
                body += rect(x, y, CELL_W, CELL_H, fill, stroke, sw)
                if label:
                    body += text(
                        x + CELL_W / 2,
                        y + CELL_H / 2,
                        label if label != "J" else "J",
                        lcolor,
                        FS_CELL,
                        weight=weight,
                    )
        body += legend(
            c,
            [
                (c["red_t"], c["red"], 3, "불"),
                (c["blue_t"], c["blue"], 3, WHO),
                (c["dim"], c["dim"], 1.5, "벽"),
            ],
            LEGEND_Y,
            cols=3,
            col_w=135,
        )
        last = frame["step"] == total
        body += caption(
            c,
            CAPTION_Y,
            frame["caption"],
            c["green"] if last else None,
            700 if last else 500,
        )
        return svg(CANVAS_W, H, body, c, solid_bg)

    return draw


def main(out_dir):
    frames, answer = simulate(MAZE)
    post = post_answer("4 4\n####\n#JF#\n#..#\n#..#\n")
    assert answer == 3, answer
    assert post is None or post == str(answer), (post, answer)
    print(
        "탈출 시간",
        answer,
        "(포스트 코드 대조:",
        "생략" if post is None else "일치",
        ")",
    )
    for f in frames:
        print(
            f["step"],
            "불",
            sorted(f["fire"]),
            "사람",
            sorted(f["people"]),
            f["caption"],
        )
    emit(out_dir, "fire-escape", make_draw(len(frames) - 1), frames, static=False)
    print("→", out_dir)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT)
