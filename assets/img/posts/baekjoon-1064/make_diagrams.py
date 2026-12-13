"""BaekJoon #1064 평행사변형 포스트 1절의 도식(정적 SVG)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-1064/`)에 만든다:
  parallelograms-{light,dark}.svg   삼각형 ABC의 세 변을 각각 대각선으로 삼아 만든 평행사변형 3개와 둘레, 최댓값과 최솟값의 차이

입력 선택 이유: 글자와 식으로 그리는 도식이라 값은 쓰지 않고, 그림의 모양만 직접 고른 입력 0 0 6 1 2 4를 따른다. 지문 예제 2는
  직각삼각형(3-4-5)이라 평행사변형 하나가 직사각형이 되어 일반적인 모양이 아니고, 예제 4는 거의 납작해 변이 구분되지 않는다.
  0 0 6 1 2 4는 세 변의 길이가 모두 다른 예각삼각형이다(포스트 코드가 지문 예제 5개와 이 입력에서 맞는 값을 내는지 assert로 확인한다).
구성: 위에서부터 대각선이 c, b, a인 평행사변형이다(a ≤ b ≤ c는 삼각형 ABC의 세 변을 짧은 순서로 부른 이름). 대각선으로 삼은 변은
  파랑, 평행사변형의 변이 되는 나머지 두 변은 주황이고 이름을 쓴다(맞은편 변은 같아서 검정 윤곽으로만 그린다). 오른쪽에 대각선과
  둘레를 식으로 쓰고, 아래에 최댓값·최솟값·차이를 쓴다. 점 D는 속이 빈 원으로 표시한다. 좌표는 실제 비율로 그린다.

값은 손으로 적지 않는다. 점 D의 후보를 격자 전체에서 완전탐색(네 점이 어떤 순서로든 평행사변형을 이루는 D)해 세 개뿐임을
확인하고, 세 평행사변형의 둘레를 네 변 길이의 합으로 구한 값이 2 x (남은 두 변의 합)과 같은지, 최댓값 - 최솟값이 2(c - a)와
같은지, 포스트의 C++·Python 코드 풀이 1·2를 실제로 돌린 출력(지문 예제 5개)과 같은지 assert로 대조한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import itertools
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
    W_EMP,
    W_REG,
    circle,
    emit_static,
    header,
    line,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
A, B, Cc = (0, 0), (6, 1), (2, 4)
S = 18  # 단위당 px
HEIGHT = 700


def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def add(p, q):
    return (p[0] + q[0], p[1] + q[1])


def sub(p, q):
    return (p[0] - q[0], p[1] - q[1])


def cases():
    """대각선으로 삼는 변(두 점 이름)과 평행사변형을 이루는 점 D, 윤곽 순서. 위에서부터 AB(c), BC(b), AC(a)."""
    pts = {"A": A, "B": B, "C": Cc}
    out = []
    for diag, other in [("AB", "C"), ("BC", "A"), ("AC", "B")]:
        p, q = pts[diag[0]], pts[diag[1]]
        d = sub(add(p, q), pts[other])  # 두 대각선의 중점이 같다: D = P + Q - 나머지 점
        out.append(
            dict(
                diag=diag,
                other=other,
                d=d,
                outline=[pts[other], p, d, q],  # 나머지 점 - P - D - Q(꼭짓점 순서)
            )
        )
    return out


def is_parallelogram(points):
    """네 점이 어떤 순서로든 평행사변형(퇴화 제외)인지: 한 쌍이 대각선이면 두 대각선의 중점이 같다."""
    for perm in itertools.permutations(points):
        p0, p1, p2, p3 = perm
        if add(p0, p2) == add(p1, p3):
            cross = (p1[0] - p0[0]) * (p3[1] - p0[1]) - (p1[1] - p0[1]) * (
                p3[0] - p0[0]
            )
            if cross != 0:
                return True
    return False


def perimeter(outline):
    return sum(dist(outline[i], outline[(i + 1) % 4]) for i in range(4))


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 1064 *.md"):
        return q
    return None


def run_post(inputs):
    """포스트의 C++·Python 풀이 1·2를 돌린 출력(실수). 포스트가 없으면 None."""
    q = post_path()
    if q is None:
        return None
    body = q.read_text()
    cpps = re.findall(r"```c\+\+\n(.*?)```", body, re.S)
    pys = re.findall(r"```python\n(.*?)```", body, re.S)
    assert len(cpps) == 2 and len(pys) == 2
    outs = {}
    with tempfile.TemporaryDirectory() as d:
        shim = Path(d) / "shim" / "bits"
        shim.mkdir(parents=True)
        # macOS의 clang에는 bits/stdc++.h가 없어, 임시 폴더에 같은 이름의 헤더를 만들어 끼워 넣는다
        (shim / "stdc++.h").write_text(
            "".join(
                f"#include <{h}>\n"
                for h in (
                    "algorithm",
                    "iostream",
                    "string",
                    "vector",
                    "cmath",
                    "iomanip",
                )
            )
        )
        for k, code in enumerate(cpps):
            src, exe = Path(d) / f"a{k}.cpp", Path(d) / f"a{k}.out"
            src.write_text(code)
            subprocess.run(
                [
                    "g++",
                    "-std=c++23",
                    "-O2",
                    f"-I{shim.parent}",
                    "-o",
                    str(exe),
                    str(src),
                ],
                check=True,
                capture_output=True,
            )
            outs[f"c++ 풀이 {k + 1}"] = [
                float(
                    subprocess.run(
                        [str(exe)], input=i, capture_output=True, text=True, check=True
                    ).stdout
                )
                for i in inputs
            ]
    for k, code in enumerate(pys):
        outs[f"python 풀이 {k + 1}"] = [
            float(
                subprocess.run(
                    [sys.executable, "-I", "-c", code],
                    input=i,
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout
            )
            for i in inputs
        ]
    return outs


def make_draw():
    cs = cases()
    tri = {"AB": (A, B), "BC": (B, Cc), "AC": (A, Cc)}
    by_len = sorted(tri, key=lambda n_: dist(*tri[n_]))
    letter = dict(zip(by_len, "abc"))  # 짧은 변부터 a, b, c
    a_len, b_len, c_len = (dist(*tri[n_]) for n_ in by_len)
    per = [perimeter(c["outline"]) for c in cs]
    gap = 54  # 평행사변형 사이 세로 간격
    x_origin = 70

    def draw(col):
        body = header(col, "삼각형 ABC의 세 변 a ≤ b ≤ c")
        y = HEADER_H + 40
        for c, p in zip(cs, per):
            xs = [pt[0] for pt in c["outline"]]
            ys = [pt[1] for pt in c["outline"]]
            minx, maxy = min(xs), max(ys)
            h_px = (max(ys) - min(ys)) * S

            def P(pt):
                return (x_origin + (pt[0] - minx) * S, y + (maxy - pt[1]) * S)

            o = c["outline"]
            # 윤곽: 검정. 삼각형 ABC의 변은 위에 덧그린다(대각선 파랑, 나머지 두 변 주황)
            for i in range(4):
                (x1, y1), (x2, y2) = P(o[i]), P(o[(i + 1) % 4])
                body += line(x1, y1, x2, y2, col["text"], 2)
            for name, (p1, p2) in tri.items():
                (x1, y1), (x2, y2) = P(p1), P(p2)
                color = col["judge"] if name == c["diag"] else col["orange"]
                body += line(x1, y1, x2, y2, color, 4)
                if name != c["diag"]:
                    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                    # 라벨은 평행사변형 바깥쪽(중심 반대편)
                    cx = sum(P(q)[0] for q in o) / 4
                    cy = sum(P(q)[1] for q in o) / 4
                    vx, vy = mx - cx, my - cy
                    n = math.hypot(vx, vy)
                    body += text(
                        mx + vx / n * 15,
                        my + vy / n * 15,
                        letter[name],
                        col["orange"],
                        15,
                        weight=W_EMP,
                    )
            # 꼭짓점 이름
            cx = sum(P(q)[0] for q in o) / 4
            cy = sum(P(q)[1] for q in o) / 4
            for name, pt in [("A", A), ("B", B), ("C", Cc), ("D", c["d"])]:
                px, py = P(pt)
                vx, vy = px - cx, py - cy
                n = math.hypot(vx, vy)
                if name == "D":
                    body += circle(px, py, 5, col["bg"], col["text"], 2)
                tx, ty = px + vx / n * 16, py + vy / n * 16
                body += text(tx, ty, name, col["text"], 15, mono=False, weight=W_EMP)
            # 오른쪽 설명
            tx = 292
            mid = y + h_px / 2
            body += text(
                tx,
                mid - 14,
                f"{letter[c['diag']]}({c['diag']})가 대각선",
                col["judge"],
                15,
                anchor="start",
                mono=False,
                weight=W_EMP,
            )
            rest = sorted(letter[n_] for n_ in tri if n_ != c["diag"])
            body += text(
                tx,
                mid + 14,
                f"둘레 2({rest[0]} + {rest[1]})",
                col["text"],
                16,
                anchor="start",
                mono=False,
                weight=W_REG,
            )
            y += h_px + gap
        # 아래: 최댓값, 최솟값, 차이
        y += 4
        body += text(
            MARGIN + 20,
            y,
            "a ≤ b ≤ c이므로 최댓값 2(b + c), 최솟값 2(a + b)",
            col["text"],
            16,
            anchor="start",
            mono=False,
            weight=W_REG,
        )
        body += text(
            MARGIN + 20,
            y + 32,
            "차이 2(b + c) − 2(a + b) = 2(c − a)",
            col["ok"],
            16,
            anchor="start",
            mono=False,
            weight=W_EMP,
        )
        y += 76
        for color, label in [
            (col["judge"], "대각선으로 삼은 변"),
            (col["orange"], "평행사변형의 변이 되는 나머지 두 변(이름 표시)"),
        ]:
            body += line(MARGIN + 20, y, MARGIN + 44, y, color, 4)
            body += text(
                MARGIN + 54, y, label, col["text"], 13, anchor="start", mono=False
            )
            y += 28
        return svg(CANVAS_W, HEIGHT, body, col)

    return draw, per, (a_len, c_len)


def main(out_dir):
    out_dir = Path(out_dir)
    draw, per, (a_len, c_len) = make_draw()
    # 점 D 후보 완전탐색: 격자 전체에서 평행사변형이 되는 D는 세 개뿐이고, 모두 도식의 D와 같다
    found = sorted(
        (x, y)
        for x in range(-12, 13)
        for y in range(-12, 13)
        if (x, y) not in (A, B, Cc) and is_parallelogram([A, B, Cc, (x, y)])
    )
    assert found == sorted(c["d"] for c in cases()), found
    # 둘레 = 네 변 길이의 합 = 2 x (남은 두 변의 합)
    assert per[0] < per[1] < per[2], per  # 세 변이 모두 달라 둘레도 모두 다르다
    pts = {"A": A, "B": B, "C": Cc}
    for c, p in zip(cases(), per):
        rest = [
            dist(pts[u], pts[v])
            for u, v in [("A", "B"), ("B", "C"), ("A", "C")]
            if u + v != c["diag"]
        ]
        assert abs(p - 2 * sum(rest)) < 1e-9, (c["diag"], p, rest)
    assert abs((max(per) - min(per)) - 2 * (c_len - a_len)) < 1e-9
    inputs = [
        "0 0 6 1 2 4\n",
        "0 0 0 1 1 0\n",
        "0 0 4 0 0 3\n",
        "0 0 1 0 47 0\n",
        "1 2 3 4 8 7\n",
        "2 -1 -7 2 -1 0\n",
    ]
    want = [
        2 * (c_len - a_len),
        0.8284271247461898,
        4.0,
        -1.0,
        11.547796284592874,
        -1.0,
    ]
    outs = run_post(inputs)
    if outs is not None:
        for name, vals in outs.items():
            for i, (got, w) in enumerate(zip(vals, want)):
                assert abs(got - w) < 1e-9 * max(1, abs(w)), (name, i, got, w)
    print(
        "포스트 코드 대조:",
        "생략"
        if outs is None
        else "일치(지문 예제 5개와 0 0 6 1 2 4, C++·Python 풀이 1·2)",
    )
    emit_static(out_dir, "parallelograms", draw)
    alt = (
        "삼각형 ABC의 세 변 c, b, a를 각각 대각선으로 삼은 평행사변형 3개. "
        "둘레는 2(a + b), 2(a + c), 2(b + c)이고 최댓값과 최솟값의 차이는 2(c - a)이다"
    )
    lines = [
        f"![{alt}](parallelograms-light.svg){{: .light }}",
        f"![{alt}](parallelograms-dark.svg){{: .dark }}",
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
