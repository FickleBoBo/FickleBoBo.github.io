"""BaekJoon #11729 하노이 탑의 재귀 구조 도식(GIF)을 만든다: hanoi-{light,dark}.gif

입력 선택 이유: 특정 N을 추적하지 않고 일반적인 N을 그린다. 위의 N - 1개는 덩어리 하나로, 가장 큰 원판은 따로
그려 재귀 한 단계(덩어리 옮기기, 가장 큰 원판 옮기기, 덩어리 옮기기)만 보이게 한다.
같은 폴더(`assets/img/posts/baekjoon-11729/`)에 결과를 만든다. 격자를 쓰지 않는 도식이라 칸 크기 규격은 적용하지 않는다.
세 단계가 여러 N에서 실제 이동 순서와 같은지는 포스트의 코드 블록을 돌린 결과로 assert한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더
"""

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import CANVAS_W, HEADER_H, caption, emit, header, line, rect, svg, text


def post_code(lang):
    """이 문제 포스트(_drafts 또는 _posts)의 첫 {lang} 코드 블록."""
    number = HERE.parent.name.split("-")[1]
    for d in ("_drafts", "_posts"):
        for p in (REPO / d).glob(f"*/*BaekJoon {number} *.md"):
            return re.search(
                rf"```{re.escape(lang)}\n(.*?)```", p.read_text(), re.S
            ).group(1)
    raise FileNotFoundError(number)


def run_moves(n):
    p = subprocess.run(
        [sys.executable, "-c", post_code("python")],
        input=f"{n}\n",
        capture_output=True,
        text=True,
        check=True,
    )
    lines = p.stdout.split("\n")
    seq = [tuple(map(int, s.split())) for s in lines[1:] if s]
    assert int(lines[0]) == len(seq)
    return seq


# (옮기는 것, 출발, 도착)
STEPS = [("bundle", 1, 2), ("big", 1, 3), ("bundle", 2, 3)]


def check_steps(n):
    """실제 이동 순서가 STEPS의 세 단계로 나뉘는지 원판을 옮기며 확인한다."""
    seq = run_moves(n)
    half = len(seq) // 2
    chunks = [seq[:half], seq[half : half + 1], seq[half + 1 :]]
    pegs = {1: list(range(n, 0, -1)), 2: [], 3: []}
    for (what, src, dst), chunk in zip(STEPS, chunks):
        moved = [n] if what == "big" else list(range(n - 1, 0, -1))
        assert pegs[src][-len(moved) :] == moved
        rest = pegs[src][: -len(moved)]
        before_dst = list(pegs[dst])
        for a, b in chunk:
            disc = pegs[a].pop()
            assert not pegs[b] or pegs[b][-1] > disc
            assert (disc == n) == (what == "big")
            pegs[b].append(disc)
        assert pegs[src] == rest
        assert pegs[dst] == before_dst + moved
    assert pegs[3] == list(range(n, 0, -1))


PEG_X = {1: 100, 2: 280, 3: 460}
BASE_Y = HEADER_H + 150
BIG_W, BIG_H = 164, 30
STEP_H = 26
BUNDLE_WIDTHS = [68, 102, 136]  # 위에서 아래로


def bundle_path(x, bottom):
    """원판 여러 장을 합친 계단 모양 외곽선."""
    d = []
    top = bottom - STEP_H * len(BUNDLE_WIDTHS)
    d.append(f"M{x - BUNDLE_WIDTHS[0] / 2} {top}")
    for i, w in enumerate(BUNDLE_WIDTHS):
        d.append(f"H{x - w / 2} V{top + STEP_H * (i + 1)}" if i else f"V{top + STEP_H}")
    d.append(f"H{x + BUNDLE_WIDTHS[-1] / 2}")
    for i in range(len(BUNDLE_WIDTHS) - 1, 0, -1):
        d.append(f"V{top + STEP_H * i} H{x + BUNDLE_WIDTHS[i - 1] / 2}")
    d.append(f"V{top} Z")
    return " ".join(d)


def piece(c, what, x, bottom, fill, stroke, sw, ghost=False):
    dash = ' stroke-dasharray="6 5"' if ghost else ""
    if what == "bundle":
        out = (
            f'<path d="{bundle_path(x, bottom)}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linejoin="round"{dash}/>'
        )
        label, ly = "N - 1개", bottom - STEP_H / 2
    else:
        out = rect(x - BIG_W / 2, bottom - BIG_H, BIG_W, BIG_H, fill, stroke, sw, rx=6)
        if ghost:
            out = out.replace("/>", f"{dash}/>")
        label, ly = "가장 큰 원판", bottom - BIG_H / 2
    if not ghost:
        out += text(x, ly, label, c["text"], 15, mono=False, weight=700)
    return out


def arrow(c, src, dst):
    x1, x2 = PEG_X[src], PEG_X[dst]
    y = HEADER_H + 24
    tip = 1 if x2 > x1 else -1
    return (
        f'<path d="M{x1} {y} Q{(x1 + x2) / 2} {y - 40} {x2 - 4 * tip} {y - 3}" fill="none" '
        f'stroke="{c["blue"]}" stroke-width="2.5" stroke-linecap="round"/>'
        f'<path d="M{x2} {y} L{x2 - 13 * tip} {y - 2} L{x2 - 5 * tip} {y - 12} Z" '
        f'fill="{c["blue"]}"/>'
    )


CAPTIONS = [
    "목표: 원판 N개를 1번에서 3번 장대로 옮긴다",
    "위의 N - 1개를 1번에서 2번으로: 3번이 보조인 같은 문제",
    "남은 가장 큰 원판을 3번으로 옮긴다",
    "N - 1개를 2번에서 3번으로: 1번이 보조인 같은 문제",
]


def build_frames():
    where = {"big": 1, "bundle": 1}
    frames = [dict(k=0, where=dict(where), moved=None)]
    for k, (what, src, dst) in enumerate(STEPS, 1):
        assert where[what] == src
        where[what] = dst
        frames.append(dict(k=k, where=dict(where), moved=(what, src, dst)))
    assert where == {"big": 3, "bundle": 3}
    return frames


def draw(c, f, solid_bg):
    k, where = f["k"], f["where"]
    final = k == len(STEPS)
    body = header(c, "원판 N개", k, len(STEPS))
    for p, x in PEG_X.items():
        body += line(x, BASE_Y - 126, x, BASE_Y, c["line"], 6)
        body += line(x - 84, BASE_Y + 2, x + 84, BASE_Y + 2, c["ink"], 3)
        body += text(x, BASE_Y + 22, f"{p}번", c["text"], 15, mono=False, weight=700)

    def bottom_of(what, at):
        # 덩어리가 가장 큰 원판과 같은 장대에 있으면 그 위에 얹힌다
        return BASE_Y - (BIG_H if what == "bundle" and at["big"] == at["bundle"] else 0)

    if f["moved"]:
        what, src, _ = f["moved"]
        before = {**where, what: src}
        body += piece(
            c, what, PEG_X[src], bottom_of(what, before), "none", c["blue"], 2, True
        )
    for what in ("big", "bundle"):
        fill, stroke, sw = c["tint"], c["ink"], 2
        if f["moved"] and f["moved"][0] == what:
            fill, stroke, sw = c["blue_t"], c["blue"], 3.5
        if final:
            fill, stroke = c["green_t"], c["green"]
        body += piece(
            c, what, PEG_X[where[what]], bottom_of(what, where), fill, stroke, sw
        )
    if f["moved"]:
        body += arrow(c, f["moved"][1], f["moved"][2])
    body += caption(
        c,
        BASE_Y + 62,
        CAPTIONS[k],
        c["green"] if final else None,
        700 if final else 500,
    )
    return svg(CANVAS_W, BASE_Y + 84, body, c, solid_bg)


def main(out_dir):
    for n in range(2, 11):
        check_steps(n)
    print("세 단계 분해 확인: N = 2..10")
    emit(out_dir, "hanoi", draw, build_frames(), static=False)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE.parent)
