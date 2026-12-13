"""BaekJoon #8170 Pebbles 포스트 1절의 도식(단계 넘기기 두 개)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-8170/`)에 프레임별 SVG를 만든다:
  mirroring-{0..4}-{light,dark}.svg      더미 2 2(NIE): 선공이 값을 한 칸 밀 때마다 후공이 곧바로 밀어내 짝수 번 자리의 XOR이 다시 0이 되는 과정
  winning-move-{0..1}-{light,dark}.svg   더미 1 2 4(TAK): 맨 오른쪽 더미의 돌 1개를 가져가 짝수 번 자리의 XOR을 3에서 0으로 만드는 첫 수

입력 선택 이유: 지문 예제 두 개다. `2 2`는 가장 작은 NIE라 선공이 낼 수 있는 수가 몇 개 안 되고 선공·후공의 수가 끝까지 보이며,
  `1 2 4`는 포스트 본문의 예라 더미의 차이(`1 1 2`)와 한 수가 만드는 변화가 본문과 그대로 이어진다.
구성: 더미마다 돌을 쌓아 그리고(회색 채움 = 남은 돌, 주황 윤곽의 빈 원 = 이번 수로 가져간 돌), 그 아래에 더미 크기의 차이(가장 왼쪽 더미는 크기 그대로)를
  칸으로 적는다. 맨 오른쪽 자리를 0번으로 하고 짝수 번 자리의 칸은 파랑으로 칠해 XOR의 대상임을 보인다. 이번 수로 값이 바뀐 칸
  (돌을 가져간 더미의 칸과 그 오른쪽 칸)은 주황 윤곽으로 표시한다. 윤곽은 칸을 모두 그린 뒤 칸 안쪽에 그린다.

값은 손으로 적지 않는다. 더미 크기에서 차이·XOR을 계산하고, 수는 규칙(왼쪽 더미보다 작아지지 않는 만큼만 가져간다)대로 적용한다.
정의대로 완전탐색한 승패, 수마다 합법인지, 후공의 대응이 XOR을 0으로 돌려놓는지, 포스트의 C++ 코드를 실제로 돌린 출력(예제와
무작위 더미 150개)이 같은지 assert로 확인한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import random
import re
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    HEADER_H,
    MARGIN,
    W_EMP,
    emit_frames,
    header,
    legend,
    rect,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "baekjoon-8170"
COL_W = 110  # 더미 한 줄(칸 폭)
X0 = 120
R = 10  # 돌 반지름
STEP = 26  # 돌 세로 간격
CELL_H = 44


# ── 계산 ──
def diffs(piles):
    return [a - b for a, b in zip(piles, (0, *piles[:-1]))]


def even_values(piles):
    """맨 오른쪽 자리를 0번으로 할 때 짝수 번 자리의 값(오른쪽부터)."""
    return diffs(piles)[::-1][::2]


def even_xor(piles):
    x = 0
    for v in even_values(piles):
        x ^= v
    return x


@lru_cache(None)
def wins(piles):
    """정의대로 완전탐색: 번갈아 한 더미에서 왼쪽 더미보다 작아지지 않게 돌을 가져가고, 못 가져가면 진다."""
    for i, size in enumerate(piles):
        low = piles[i - 1] if i else 0
        for v in range(low, size):
            if not wins(piles[:i] + (v,) + piles[i + 1 :]):
                return True
    return False


def take(piles, i, t):
    """i번째 더미(왼쪽부터 0)에서 돌 t개를 가져간다. 합법인지 확인한다."""
    after = piles[:i] + (piles[i] - t,) + piles[i + 1 :]
    assert t > 0 and piles[i] - t >= (piles[i - 1] if i else 0)
    return after


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 8170 *.md"):
        return q
    return None


def run_post(games):
    """포스트 C++ 코드를 한 번에 돌린 출력(게임마다 TAK/NIE). 포스트가 없으면 None."""
    q = post_path()
    if q is None:
        return None
    cpp = re.search(r"```c\+\+\n(.*?)```", q.read_text(), re.S).group(1)
    stdin = f"{len(games)}\n" + "".join(
        f"{len(g)}\n{' '.join(map(str, g))}\n" for g in games
    )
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
        return subprocess.run(
            [str(exe)], input=stdin, capture_output=True, text=True, check=True
        ).stdout.split()


# ── 프레임 ──
def play(start, moves):
    """moves = [(누가, 왼쪽부터 더미 번호, 가져간 개수)]. 프레임마다 상태와 이번 수를 모은다."""
    frames = [dict(piles=start, prev=None, mover=None, i=None, t=0)]
    cur = start
    for who, i, t in moves:
        nxt = take(cur, i, t)
        frames.append(dict(piles=nxt, prev=cur, mover=who, i=i, t=t))
        cur = nxt
    return frames


def mirroring_frames():
    start = (2, 2)
    assert not wins(start) and even_xor(start) == 0  # 예제 1: NIE
    frames = play(
        start,
        [("선공", 0, 1), ("후공", 1, 1), ("선공", 0, 1), ("후공", 1, 1)],
    )
    # 선공이 두면 XOR이 0이 아니게 되고, 후공의 대응이 곧바로 0으로 돌려놓으며, 모든 상태가 후공 승(=현재 차례의 패)이다
    for k, f in enumerate(frames):
        if k % 2 == 0:
            assert even_xor(f["piles"]) == 0 and not wins(f["piles"])
        else:
            assert even_xor(f["piles"]) != 0 and wins(f["piles"])
    assert frames[-1]["piles"] == (0, 0)  # 선공은 더 가져갈 돌이 없다
    return frames


def winning_frames():
    start = (1, 2, 4)
    assert wins(start) and even_xor(start) == 3  # 예제 2: TAK
    frames = play(start, [("선공", 2, 1)])
    assert even_xor(frames[1]["piles"]) == 0 and not wins(frames[1]["piles"])
    # 이기는 첫 수는 정확히 XOR을 0으로 만드는 수들이다
    good = [
        (i, t)
        for i, s in enumerate(start)
        for t in range(1, s - (start[i - 1] if i else 0) + 1)
        if not wins(take(start, i, t))
    ]
    assert all(even_xor(take(start, i, t)) == 0 for i, t in good)
    assert (2, 1) in good
    return frames


def caption_for(frames, k, n, last_text):
    f = frames[k]
    xs = even_values(f["piles"])
    xor = even_xor(f["piles"])
    expr = " XOR ".join(map(str, xs)) + (f" = {xor}" if len(xs) > 1 else "")
    if k == 0:
        head = "시작"
    else:
        p = n - 1 - f["i"]
        t = f["t"]
        head = f"{f['mover']}: {p}번 자리 더미에서 돌 {t}개를 가져간다"
        head += f". {p}번 자리 값 -{t}, " + (
            f"{p - 1}번 자리 값 +{t}" if p else f"{t}은 사라진다"
        )
    last = k == len(frames) - 1
    return head, f"짝수 번 자리의 XOR: {expr}", (last_text if last else None)


# ── 그리기 ──
def make_draw(frames, last_text, last_kind):
    n = len(frames[0]["piles"])
    tallest = max(max(f["piles"]) for f in frames)
    peb_bottom = HEADER_H + 6 + tallest * STEP
    diff_y = peb_bottom + 16
    pos_y = diff_y + CELL_H + 22
    head_y = pos_y + 40
    xor_y = head_y + 30
    cap_y = xor_y + 34
    leg_y = cap_y + 40
    height = leg_y + 40

    def draw(c, f, solid_bg):
        k = f["k"]
        fr = frames[k]
        out = header(
            c, "더미 " + " ".join(map(str, frames[0]["piles"])), k, len(frames) - 1
        )
        out += text(
            MARGIN, peb_bottom - 14, "돌", c["muted"], 14, anchor="start", mono=False
        )
        out += text(
            MARGIN,
            diff_y + CELL_H / 2,
            "차이",
            c["muted"],
            14,
            anchor="start",
            mono=False,
        )
        out += text(MARGIN, pos_y, "자리", c["muted"], 14, anchor="start", mono=False)
        vals = diffs(fr["piles"])
        for i in range(n):
            x = X0 + i * COL_W
            cx = x + COL_W / 2
            size = fr["piles"][i]
            gone = fr["t"] if fr["i"] == i else 0
            for h in range(size + gone):
                cy = peb_bottom - h * STEP - STEP / 2
                if h < size:
                    out += (
                        f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{c["line"]}" '
                        f'stroke="{c["ink"]}" stroke-width="1.5"/>'
                    )
                else:  # 이번 수로 가져간 돌
                    out += (
                        f'<circle cx="{cx}" cy="{cy}" r="{R - 1.5}" fill="none" '
                        f'stroke="{c["orange"]}" stroke-width="3"/>'
                    )
            pos = n - 1 - i
            fill = c["judge_t"] if pos % 2 == 0 else c["cell"]
            out += rect(x, diff_y, COL_W, CELL_H, fill, c["line"], 1, rx=0)
            out += text(cx, diff_y + CELL_H / 2, vals[i], c["text"], 22, weight=W_EMP)
            out += text(
                cx,
                pos_y,
                f"{pos}번",
                c["judge"] if pos % 2 == 0 else c["muted"],
                15,
                weight=W_EMP if pos % 2 == 0 else 500,
                mono=False,
            )
        # 윤곽은 칸을 모두 그린 뒤 칸 안쪽에: 돌을 가져간 더미의 칸과 그 오른쪽 칸
        if fr["i"] is not None:
            for i in (fr["i"], fr["i"] + 1):
                if i < n:
                    out += rect(
                        X0 + i * COL_W + 2.5,
                        diff_y + 2.5,
                        COL_W - 5,
                        CELL_H - 5,
                        "none",
                        c["orange"],
                        3.5,
                        rx=0,
                    )
        head, xor_s, last = caption_for(frames, k, n, last_text)
        out += text(MARGIN, head_y, head, c["text"], 16, anchor="start", mono=False)
        out += text(
            MARGIN,
            xor_y,
            xor_s,
            c["text"],
            16,
            anchor="start",
            mono=False,
            weight=W_EMP,
        )
        if last:
            out += text(
                MARGIN,
                cap_y,
                last,
                c[last_kind],
                16,
                anchor="start",
                mono=False,
                weight=700,
            )
        out += legend(
            c,
            [
                (c["judge_t"], c["line"], 1, "짝수 번 자리"),
                (c["line"], c["ink"], 1.5, "남은 돌"),
                (c["cell"], c["orange"], 3.5, "이번 수로 바뀜·가져간 돌"),
            ],
            leg_y,
            cols=3,
            col_w=170,
        )
        return svg(CANVAS_W, height, out, c, solid_bg)

    return draw


def main(out_dir):
    out_dir = Path(out_dir)
    # 지문 예제와 무작위 더미에서 완전탐색 승패 = XOR 판정 = 포스트 코드
    rng = random.Random(8170)
    games = [(2, 2), (1, 2, 4)]
    while len(games) < 152:
        n = rng.randint(1, 5)
        games.append(tuple(sorted(rng.randint(1, 6) for _ in range(n))))
    outs = run_post(games)
    for g in games:
        assert wins(g) == (even_xor(g) != 0), g
    want = ["TAK" if wins(g) else "NIE" for g in games]
    assert want[:2] == ["NIE", "TAK"]
    assert outs is None or outs == want, [
        (g, a, b) for g, a, b in zip(games, outs, want) if a != b
    ][:3]
    print(
        "포스트 코드 대조:",
        "생략" if outs is None else f"일치(예제와 무작위 {len(games) - 2}개, C++)",
    )
    specs = [
        (
            "mirroring",
            mirroring_frames(),
            "선공이 가져갈 돌이 없다: NIE(후공 승)",
            "no",
            "더미 2 2에서 선공이 한 자리의 값을 오른쪽으로 밀 때마다 후공이 곧바로 0번 자리에서 밀어내 짝수 번 자리의 XOR이 매번 다시 0이 되고, "
            "마지막에 선공이 가져갈 돌이 없어 지는 과정",
        ),
        (
            "winning-move",
            winning_frames(),
            "XOR이 0이 되었다: TAK(선공 승)",
            "ok",
            "더미 1 2 4에서 맨 오른쪽 더미의 돌 1개를 가져가 짝수 번 자리의 XOR을 3에서 0으로 만드는 첫 수",
        ),
    ]
    pp = post_path()
    in_post = pp.read_text() if pp else None
    blocks = []
    for name, frames, last_text, kind, alt in specs:
        fs = [dict(k=k) for k in range(len(frames))]
        emit_frames(out_dir, name, make_draw(frames, last_text, kind), fs)
        block = stepper_block(SLUG, name, len(frames) - 1, alt)
        blocks.append((name, block))
        print("alt:", alt)
        print(
            f"포스트 스테퍼 블록 대조({name}):",
            "생략"
            if in_post is None
            else ("일치" if block in in_post else "아직 포스트에 없음"),
        )
    print("→", out_dir)
    return blocks


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT)
