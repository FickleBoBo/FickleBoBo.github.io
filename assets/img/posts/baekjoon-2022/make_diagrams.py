"""BaekJoon #2022 사다리 포스트 1절의 도식(정적 SVG)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-2022/`)에 만든다:
  ladders-{light,dark}.svg   엇갈린 두 사다리의 교차점에서 수선을 내려 너비를 p와 q로 나누고, h/h1 + h/h2 = 1을 보이는 도식

입력 선택 이유: 글자와 식으로만 그리는 도식이라 값은 쓰지 않는다. 다만 그림의 모양(비율)은 직접 고른 입력 70 119 30(답 56)을
  따른다. 이 입력은 너비 56, 벽에 닿는 높이 42와 105, 교차 높이 30, 수선의 발이 가르는 구간 16과 40이 모두 정수라 비율이
  깔끔하다(너비 60 이하, 벽 높이 200 미만에서 이 입력 하나뿐임을 완전탐색으로 확인). 포스트 코드가 이 입력에서 56을 내는지와
  지문 예제 4개의 답을 내는지를 assert로 확인한다.
구성: 왼쪽 건물에 기댄 사다리 x(파랑)와 오른쪽 건물에 기댄 사다리 y(주황)를 실제 비율로 그린다. 교차점에서 땅에 내린 수선이 너비를
  p(왼쪽)와 q(오른쪽)로 나누고, 닮은 삼각형의 비로 h/h1 = q/w, h/h2 = p/w라 합이 1이다. 아래에 피타고라스 식, 닮은 삼각형의 비, 합이 1이라는 식, 그 정리를 글자로 쓴다.

값은 손으로 적지 않는다. 너비 w에서 벽에 닿는 높이를 피타고라스로 구하고, 두 사다리 직선의 교점을 직접 풀어 높이·수선의 발을
구한 뒤(식 h1h2/(h1+h2)를 쓰지 않는다) h = c, p/w = h/h2, q/w = h/h1인지 assert로 대조한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import math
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
    HEADER_H,
    MARGIN,
    SANS,
    W_EMP,
    W_REG,
    circle,
    emit_static,
    esc,
    header,
    line,
    rect,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
X, Y, C = 70, 119, 30
SCALE = 2.35  # 단위당 px
BLD = 120  # 건물 폭(px)
HEIGHT = 640


def wall_heights(w, x, y):
    return math.sqrt(x * x - w * w), math.sqrt(y * y - w * w)


def crossing(w, x, y):
    """두 사다리 직선의 교점을 직접 푼다. 왼쪽 벽을 t = 0, 오른쪽 벽을 t = w로 둔 (t, 높이).
    사다리 x: (w, 0) → (0, h1), 사다리 y: (0, 0) → (w, h2)."""
    h1, h2 = wall_heights(w, x, y)
    # x: 높이 = h1 (1 - t / w), y: 높이 = h2 t / w  →  h1 - h1 t / w = h2 t / w
    t = h1 / (h1 / w + h2 / w)
    return t, h2 * t / w


def solve_w(x, y, c):
    """교점 높이가 c가 되는 너비. 식 h1h2/(h1+h2)가 아니라 교점 계산(crossing)을 이분 탐색한다."""
    lo, hi = 0.0, min(x, y)
    for _ in range(200):
        mid = (lo + hi) / 2
        if crossing(mid, x, y)[1] > c:
            lo = mid
        else:
            hi = mid
    return lo


def exact_inputs(limit):
    """너비 w와 벽 높이 h1, h2가 모두 정수이고 교차 높이도 정수인 입력(피타고라스 수 쌍)."""
    out = []
    for w in range(1, limit + 1):
        legs = [
            h for h in range(1, 200) if math.isqrt(w * w + h * h) ** 2 == w * w + h * h
        ]
        for i, h1 in enumerate(legs):
            for h2 in legs[i + 1 :]:
                if (h1 * h2) % (h1 + h2) == 0:
                    out.append((w, h1, h2, h1 * h2 // (h1 + h2)))
    return out


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 2022 *.md"):
        return q
    return None


def run_post(inputs):
    """포스트의 C++·Python 코드를 돌린 출력(실수). 포스트가 없으면 None."""
    q = post_path()
    if q is None:
        return None
    body = q.read_text()
    cpp = re.search(r"```c\+\+\n(.*?)```", body, re.S).group(1)
    py = re.search(r"```python\n(.*?)```", body, re.S).group(1)
    outs = {"c++": [], "python": []}
    with tempfile.TemporaryDirectory() as d:
        src, exe = Path(d) / "a.cpp", Path(d) / "a.out"
        src.write_text(cpp)
        # macOS의 clang에는 bits/stdc++.h가 없어, 임시 폴더에 같은 이름의 헤더를 만들어 끼워 넣는다
        shim = Path(d) / "shim" / "bits"
        shim.mkdir(parents=True)
        (shim / "stdc++.h").write_text(
            "".join(
                f"#include <{h}>\n"
                for h in ("algorithm", "iostream", "string", "vector", "cmath")
            )
        )
        subprocess.run(
            ["g++", "-std=c++23", "-O2", f"-I{shim.parent}", "-o", str(exe), str(src)],
            check=True,
            capture_output=True,
        )
        for inp in inputs:
            outs["c++"].append(
                float(
                    subprocess.run(
                        [str(exe)],
                        input=inp,
                        capture_output=True,
                        text=True,
                        check=True,
                    ).stdout
                )
            )
            outs["python"].append(
                float(
                    subprocess.run(
                        [sys.executable, "-I", "-c", py],
                        input=inp,
                        capture_output=True,
                        text=True,
                        check=True,
                    ).stdout
                )
            )
    return outs


def rich(x, y, parts, fill, size, anchor="middle", weight=W_EMP):
    """글 사이에 아래첨자를 섞는 라벨. parts의 문자열은 그대로, ("_", "1")은 아래첨자다."""
    out = (
        f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
        f'text-anchor="{anchor}" font-family="{SANS}" dominant-baseline="central" '
        f'xml:space="preserve">'
    )
    drop = False
    for part in parts:
        if isinstance(part, tuple):
            out += f'<tspan font-size="{size - 4}" dy="4">{esc(part[1])}</tspan>'
            drop = True
        else:
            dy = ' dy="-4"' if drop else ""
            out += f"<tspan{dy}>{esc(part)}</tspan>"
            drop = False
    return out + "</text>"


def seg(x1, y1, x2, y2, stroke, sw):
    """끝이 평평한(butt) 선. 둥근 끝이 벽·원 윤곽 밖으로 튀어나오지 않게 클립과 함께 쓴다."""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
        f'stroke-width="{sw}" stroke-linecap="butt"/>'
    )


def make_draw():
    w = solve_w(X, Y, C)
    w_i = round(w)
    h1, h2 = wall_heights(w_i, X, Y)
    t, h = crossing(w_i, X, Y)
    h1, h2, p = round(h1), round(h2), round(t)
    q = w_i - p
    s = SCALE
    xl = (CANVAS_W - w_i * s) / 2
    xr = xl + w_i * s
    g = HEADER_H + 26 + (h2 + 10) * s  # 땅의 y

    def draw(cc):
        body = header(cc, "x, y, c가 주어질 때 건물 사이의 너비 w")
        top = g - (h2 + 10) * s
        # 사다리는 두 벽 사이로 클립해 끝이 벽에서 깔끔히 끊기게 한다(둥근 끝이 벽 안으로 번지지 않는다)
        body += (
            f'<defs><clipPath id="gap"><rect x="{xl}" y="{top}" '
            f'width="{xr - xl}" height="{g - top}"/></clipPath></defs>'
        )
        # 교점에서 땅에 내린 수선(사다리 아래에 깔아 교점이 두 사다리의 교차로만 보이게 한다)
        px, py = xl + p * s, g - h * s
        body += seg(px, py, px, g, cc["text"], 2)
        # 사다리 x: 오른쪽 아래 → 왼쪽 벽 h1, 사다리 y: 왼쪽 아래 → 오른쪽 벽 h2
        body += '<g clip-path="url(#gap)">'
        body += seg(xr, g, xl, g - h1 * s, cc["judge"], 4)
        body += seg(xl, g, xr, g - h2 * s, cc["orange"], 4)
        body += "</g>"
        # 건물: 안쪽 벽이 사다리가 닿는 벽이다
        body += rect(
            xl - BLD,
            g - (h1 + 22) * s,
            BLD,
            (h1 + 22) * s,
            cc["cell"],
            cc["text"],
            2,
            rx=0,
        )
        body += rect(
            xr, g - (h2 + 10) * s, BLD, (h2 + 10) * s, cc["cell"], cc["text"], 2, rx=0
        )
        body += line(MARGIN + 10, g, CANVAS_W - MARGIN - 10, g, cc["text"], 2.5)
        # 교점: 선보다 조금 큰 검정 점
        body += circle(px, py, 6, cc["text"], cc["text"], 0)
        # 사다리가 벽에 닿는 곳
        body += circle(xl, g - h1 * s, 6, cc["judge"], cc["judge"], 0)
        body += circle(xr, g - h2 * s, 6, cc["orange"], cc["orange"], 0)
        body += rich(px + 9, g - 15, ["c"], cc["text"], 15, "start")
        # 사다리 길이 라벨
        body += rich(xl + 10, g - h1 * s - 16, ["x"], cc["judge"], 15, "start")
        body += rich(xr - 10, g - h2 * s - 16, ["y"], cc["orange"], 15, "end")
        # 벽 높이: 건물 안쪽의 치수선
        for xx, hh, name, sign in [(xl - 30, h1, "1", -1), (xr + 30, h2, "2", 1)]:
            body += line(xx, g, xx, g - hh * s, cc["muted"], 2)
            body += line(xx - 6, g, xx + 6, g, cc["muted"], 2)
            body += line(xx - 6, g - hh * s, xx + 6, g - hh * s, cc["muted"], 2)
            body += rich(
                xx + sign * 12,
                g - hh * s / 2,
                ["h", ("_", name)],
                cc["muted"],
                15,
                "end" if sign < 0 else "start",
            )

        # 너비: 수선의 발이 p와 q로 나눈다
        def span(xa, xb, yy, label, col):
            out = line(xa, yy, xb, yy, col, 2)
            out += line(xa, yy - 6, xa, yy + 6, col, 2)
            out += line(xb, yy - 6, xb, yy + 6, col, 2)
            return out + rich((xa + xb) / 2, yy + 22, [label], col, 15, "middle")

        body += span(xl, px, g + 24, "p", cc["text"])
        body += span(px, xr, g + 24, "q", cc["text"])
        body += span(xl, xr, g + 74, "w", cc["ok"])
        # 닮은 삼각형의 비
        y0 = g + 126
        rows = [
            (
                ["h", ("_", "1"), " = √(x² − w²),  h", ("_", "2"), " = √(y² − w²)"],
                cc["text"],
            ),
            (["h / h", ("_", "1"), " = q / w"], cc["text"]),
            (["h / h", ("_", "2"), " = p / w"], cc["text"]),
            (
                ["h / h", ("_", "1"), " + h / h", ("_", "2"), " = (q + p) / w = 1"],
                cc["ok"],
            ),
            (
                ["1 / h = 1 / h", ("_", "1"), " + 1 / h", ("_", "2"), ",  h = c"],
                cc["ok"],
            ),
        ]
        for k, (parts, col) in enumerate(rows):
            body += rich(
                MARGIN + 20,
                y0 + k * 30,
                parts,
                col,
                16,
                "start",
                W_EMP if k >= 3 else W_REG,
            )
        return svg(CANVAS_W, HEIGHT, body, cc)

    return draw, dict(w=w_i, h1=h1, h2=h2, p=p, q=q, h=h, t=t)


def main(out_dir):
    out_dir = Path(out_dir)
    # 정수 입력 탐색: 너비 60 이하, 벽 높이 200 미만에서 70 119 30(너비 56)뿐이다
    found = exact_inputs(60)
    assert found == [(56, 42, 105, 30)], found
    draw, v = make_draw()
    # 직선 교점으로 구한 값이 정수이고, 닮은 삼각형의 비가 맞는다
    assert abs(v["t"] - v["p"]) < 1e-9 and abs(v["h"] - C) < 1e-9, v
    assert (v["w"], v["h1"], v["h2"], v["p"], v["q"]) == (56, 42, 105, 16, 40), v
    assert math.isclose(v["h"] / v["h1"], v["q"] / v["w"])
    assert math.isclose(v["h"] / v["h2"], v["p"] / v["w"])
    assert math.isclose(v["h"] / v["h1"] + v["h"] / v["h2"], 1)
    assert abs(solve_w(X, Y, C) - 56) < 1e-9
    # 포스트 코드: 이 입력과 지문 예제 4개(허용 오차 1e-3, 이분 탐색이 구간 폭 1e-3에서 멈춘다)
    cases = [
        ("70 119 30\n", 56.0),
        ("30 40 10\n", 26.033),
        ("12.619429 8.163332 3\n", 7.0),
        ("10 10 3\n", 8.0),
        ("10 10 1\n", 9.798),
    ]
    outs = run_post([c for c, _ in cases])
    if outs is not None:
        for lang, vals in outs.items():
            for (inp, want), got in zip(cases, vals):
                assert abs(got - want) < 2e-3, (lang, inp, got, want)
    print(
        "포스트 코드 대조:",
        "생략" if outs is None else "일치(70 119 30과 지문 예제 4개, C++·Python)",
    )
    emit_static(out_dir, "ladders", draw)
    alt = (
        "두 사다리 x, y가 높이 c에서 교차할 때, 교차점에서 수선을 내려 너비 w를 p와 q로 나누고 "
        "닮은 삼각형의 비로 h / h1 + h / h2 = q / w + p / w = 1을 얻는 도식"
    )
    lines = [
        f"![{alt}](ladders-light.svg){{: .light }}",
        f"![{alt}](ladders-dark.svg){{: .dark }}",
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
