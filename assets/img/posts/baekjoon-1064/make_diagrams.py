"""BaekJoon #1064 평행사변형의 세 가지 평행사변형 도식(정적 SVG 2개)을 다시 만든다.

같은 폴더(`assets/img/posts/baekjoon-1064/`)에 만든다:
  parallelograms-{light,dark}.svg   삼각형 ABC의 세 변을 각각 대각선으로 삼은 평행사변형 3개와 둘레.

"세 변 중 하나를 대각선으로 삼는다"는 배치와 둘레가 남은 두 변의 합의 2배임을 보이는 것이 목적이다.

입력 선택 이유: A(0, 0), B(5, 0), C(1, 2)는 세 변의 길이가 모두 달라 a < b < c가 눈으로 구별되고,
세 평행사변형이 한 화면 폭에 들어간다.

D의 위치와 둘레는 계산해 얻고, 둘레의 최댓값과 최솟값의 차이가 2(c - a)이며 포스트의 Python 코드 블록
(풀이 1) 출력과 같은지 assert로 대조한다.
색은 IMAGE_STYLE.md 역할표대로 평행사변형=tint, 대각선이 된 변=blue(지금 보는 대상), 결론=green이다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더
"""

import io
import math
import re
import sys
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    FS_CAPTION,
    HEADER_H,
    caption,
    circle,
    emit,
    header,
    line,
    svg,
    text,
)

POINTS = {"A": (0, 0), "B": (5, 0), "C": (1, 2)}
SCALE = 30  # 좌표 1당 픽셀
X0 = 150  # x = 0이 놓이는 픽셀
TEXT_X = 366  # 둘레 설명 열
PANEL_GAP = 68  # 평행사변형 사이의 세로 간격
SIDES = {"a": ("C", "A"), "b": ("B", "C"), "c": ("A", "B")}  # 길이 순 a < b < c


def post_solution():
    for d in ("_drafts", "_posts"):
        for path in (REPO / d).glob("*/*BaekJoon 1064 *.md"):
            code = re.search(r"```python\n(.*?)```", path.read_text(), re.DOTALL).group(
                1
            )
            stdin, buf = sys.stdin, io.StringIO()
            line_in = " ".join(f"{x} {y}" for x, y in POINTS.values())
            sys.stdin = io.StringIO(line_in + "\n")
            try:
                with redirect_stdout(buf):
                    exec(code, {})
            finally:
                sys.stdin = stdin
            return float(buf.getvalue())
    raise FileNotFoundError("BaekJoon 1064 포스트가 없음")


def build_frame():
    length = {k: math.dist(POINTS[p], POINTS[q]) for k, (p, q) in SIDES.items()}
    assert length["a"] < length["b"] < length["c"]
    shapes = []
    for diag in ("c", "b", "a"):
        p, q = SIDES[diag]
        (r,) = set(POINTS) - {p, q}
        d = tuple(POINTS[p][i] + POINTS[q][i] - POINTS[r][i] for i in range(2))
        others = sorted(k for k in SIDES if k != diag)
        per = 2 * (math.dist(POINTS[r], POINTS[p]) + math.dist(POINTS[r], POINTS[q]))
        assert abs(per - 2 * sum(length[k] for k in others)) < 1e-9
        assert abs(math.dist(d, POINTS[p]) - math.dist(POINTS[r], POINTS[q])) < 1e-9
        shapes.append(dict(diag=diag, p=p, q=q, r=r, d=d, others=others, per=per))
    pers = [s["per"] for s in shapes]
    diff = max(pers) - min(pers)
    assert abs(diff - 2 * (length["c"] - length["a"])) < 1e-9
    assert abs(diff - post_solution()) < 1e-9
    return dict(shapes=shapes, diff=diff)


def draw(c, f, solid_bg):
    out = header(c, "A(0, 0), B(5, 0), C(1, 2)")
    out += caption(c, 50, "변의 길이 a < b < c")
    top = HEADER_H
    for s in f["shapes"]:
        pts = {**POINTS, "D": s["d"]}
        used = [pts[k] for k in "ABCD"]
        ymax, ymin = max(y for _, y in used), min(y for _, y in used)
        base = top + 14 + ymax * SCALE

        def at(name):
            x, y = pts[name]
            return X0 + x * SCALE, base - y * SCALE

        ring = [at(k) for k in (s["r"], s["p"], "D", s["q"])]
        path = "M" + " L".join(f"{x} {y}" for x, y in ring) + " Z"
        out += f'<path d="{path}" fill="{c["tint"]}" stroke="{c["line"]}" stroke-width="1.5"/>'
        for key, (p, q) in SIDES.items():
            (x1, y1), (x2, y2) = at(p), at(q)
            on = key == s["diag"]
            out += line(x1, y1, x2, y2, c["blue"] if on else c["ink"], 4 if on else 2)
        cx = sum(at(k)[0] for k in "ABC") / 3
        cy = sum(at(k)[1] for k in "ABC") / 3
        for key, (p, q) in SIDES.items():
            mx = (at(p)[0] + at(q)[0]) / 2
            my = (at(p)[1] + at(q)[1]) / 2
            # 삼각형 안쪽으로 조금 당겨 변 이름을 쓴다
            n = math.hypot(cx - mx, cy - my)
            lx, ly = mx + (cx - mx) / n * 11, my + (cy - my) / n * 11
            color = c["blue"] if key == s["diag"] else c["text"]
            out += text(lx, ly, key, color, 14, weight=700)
        for name in "ABCD":
            x, y = at(name)
            dim = name == "D"
            out += circle(
                x,
                y,
                4,
                c["muted"] if dim else c["ink"],
                c["muted"] if dim else c["ink"],
                1,
            )
            ox = -13 if x <= min(at(k)[0] for k in "ABCD") + 1 else 13
            oy = -11 if y <= cy else 13
            out += text(
                x + ox, y + oy, name, c["muted"] if dim else c["text"], 14, weight=700
            )

        mid = top + 14 + (ymax - ymin) * SCALE / 2
        x, y = s["others"]
        out += text(
            TEXT_X,
            mid - 11,
            f"대각선 {s['diag']}",
            c["blue"],
            15,
            "start",
            mono=False,
            weight=700,
        )
        out += text(TEXT_X, mid + 11, f"둘레 2({x} + {y})", c["text"], 15, "start")
        top += 14 + (ymax - ymin) * SCALE + PANEL_GAP

    base = top + 8
    out += caption(
        c, base, "최대 − 최소 = 2(b + c) − 2(a + b) = 2(c − a)", c["green"], 700
    )
    return svg(CANVAS_W, int(base + FS_CAPTION + 10), out, c, solid_bg)


if __name__ == "__main__":
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent
    emit(out_dir, "parallelograms", draw, [build_frame()], gif=False)
