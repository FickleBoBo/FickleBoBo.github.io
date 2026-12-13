"""BaekJoon #14956 Philosopher's Walk 포스트 1절의 도식(단계 넘기기)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-14956/`)에 프레임별 SVG를 만든다:
  quadrants-{0..11}-{light,dark}.svg   2×2 기본 곡선으로 4×4 곡선을 만들고, 완성된 4×4 곡선을 다시 기본 곡선으로 삼아 8×8 곡선을 만드는 과정

입력 선택 이유: 1단계는 지문 예제 1 `4 10`(답 3 4), 2단계는 지문 예제 2 `8 19`(답 2 6)다. 1단계는 사분면 한 변이 2라 네 사분면의 옮기는 방식
  (맞바꿈·평행이동 둘·대각선 뒤집기)이 가장 작은 크기에서 모두 보이고, 2단계는 1단계의 결과(4×4)가 그대로 기본 곡선이 되어 같은 규칙이
  한 깊이 더 적용되는 것을 보인다. 두 예제 모두 지문이 직접 답을 알려 준다.
구성: 프레임 0~5가 1단계, 6~11이 2단계다. 각 단계는 시작(기본 곡선과 빈 격자), 코드의 분기(q = 0, 1, 2, 3) 순서대로 기본 곡선의 칸을
  사분면의 좌표로 옮겨 놓는 4프레임(방금 놓은 사분면은 파랑, 먼저 놓은 사분면은 검정), m의 칸을 찾는 프레임(몫으로 사분면, 나머지 + 1로 기본 곡선의
  칸, 옮긴 좌표)이다. 2단계는 시작 프레임이 없이 완성된 4×4 곡선이 기본 곡선 자리로 올라오는 프레임 6이 시작이다. 큰 격자는 두 단계 모두
  같은 크기·같은 자리라 화면이 흔들리지 않는다. 좌표는 x가 오른쪽, y가 위쪽이고 칸 안의 숫자는 밟는 순서 m이다.

곡선은 손으로 그리지 않는다. 포스트 코드의 재귀(`hilbert`)로 모든 칸의 좌표를 구해 쓰고, 본문의 옮기기 규칙으로 절반 곡선을 옮긴 결과가
같은지, 교과서식 힐베르트 곡선(d2xy)을 뒤집거나 돌린 것과 같은지, 이웃한 칸끼리 이어지고 (1, 1)에서 (n, 1)로 끝나는지 assert로
확인한다. 포스트의 C++·Python 코드를 실제로 돌린 출력(지문 예제 둘 등)도 대조한다.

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
    line,
    rect,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "baekjoon-14956"
STAGES = {1: (4, 10), 2: (8, 19)}  # 단계 → (n, m)
CIRCLED = ["①", "②", "③", "④"]
QUAD_NAME = ["왼쪽 아래", "왼쪽 위", "오른쪽 위", "오른쪽 아래"]
BIG = 288  # 큰 격자 한 변(px). 두 단계 모두 같은 크기·같은 자리
GX = (CANVAS_W - BIG) // 2
GY = 250
REF = 124  # 참조(기본) 곡선 한 변(px)
REF_X, REF_Y = MARGIN + 4, 76
TEXT_X = REF_X + REF + 28
HEIGHT = GY + BIG + 140


def hilbert(n, m):
    """포스트 코드와 같은 재귀. m번째 칸의 (x, y)."""
    if n == 1:
        return (1, 1)
    ln = n // 2
    area = ln * ln
    q = (m - 1) // area
    nxt = (m - 1) % area + 1
    x, y = hilbert(ln, nxt)
    if q == 0:
        return (y, x)
    if q == 1:
        return (x, y + ln)
    if q == 2:
        return (x + ln, y + ln)
    return (2 * ln - y + 1, ln - x + 1)


def d2xy(n, d):
    """교과서식 힐베르트 곡선(위키백과의 d2xy). 0 기반 d → 0 기반 (x, y). 재귀 규칙과 무관한 독립 계산."""
    x = y = 0
    t = d
    s = 1
    while s < n:
        rx = 1 & (t // 2)
        ry = 1 & (t ^ rx)
        if ry == 0:
            if rx == 1:
                x, y = s - 1 - x, s - 1 - y
            x, y = y, x
        x += s * rx
        y += s * ry
        t //= 4
        s *= 2
    return x, y


def transform(q, p, ln):
    """본문의 옮기기 규칙: 기본 곡선의 칸 p를 사분면 q의 좌표로."""
    x, y = p
    return [
        (y, x),
        (x, y + ln),
        (x + ln, y + ln),
        (2 * ln - y + 1, ln - x + 1),
    ][q]


def symmetries(n):
    """정사각형을 자기 자신에 옮기는 8가지 대칭."""
    f = [
        lambda x, y: (x, y),
        lambda x, y: (n - 1 - y, x),
        lambda x, y: (n - 1 - x, n - 1 - y),
        lambda x, y: (y, n - 1 - x),
        lambda x, y: (n - 1 - x, y),
        lambda x, y: (x, n - 1 - y),
        lambda x, y: (y, x),
        lambda x, y: (n - 1 - y, n - 1 - x),
    ]
    return f


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 14956 *.md"):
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


def rule_text(q, ln, x, y, ans):
    """옮긴 좌표를 사분면의 규칙으로 쓴 식."""
    return [
        f"x와 y를 맞바꿈: ({y}, {x}) = {ans}",
        f"평행이동: ({x}, {y} + {ln}) = {ans}",
        f"평행이동: ({x} + {ln}, {y} + {ln}) = {ans}",
        f"대각선 뒤집기: (2·{ln} − {y} + 1, {ln} − {x} + 1) = {ans}",
    ][q]


def stage_data(stage):
    n, m = STAGES[stage]
    ln = n // 2
    area = ln * ln
    base = [hilbert(ln, k) for k in range(1, area + 1)]
    quad = [[transform(q, p, ln) for p in base] for q in range(4)]
    q = (m - 1) // area
    nxt = (m - 1) % area + 1
    ans = hilbert(n, m)
    assert ans == transform(q, base[nxt - 1], ln)
    return dict(n=n, m=m, ln=ln, area=area, base=base, quad=quad, q=q, nxt=nxt, ans=ans)


def make_frames():
    frames = []
    for stage in (1, 2):
        d = stage_data(stage)
        m, ln, q, nxt = d["m"], d["ln"], d["q"], d["nxt"]
        base_cell = d["base"][nxt - 1]
        frames.append(dict(stage=stage, placed=0, kind="start"))
        for k in range(4):
            frames.append(dict(stage=stage, placed=k + 1, kind="place"))
        frames.append(
            dict(
                stage=stage,
                placed=4,
                kind="hit",
                lines=[
                    (
                        f"({m} − 1)을 {d['area']}로 나눈 몫 {q} → {CIRCLED[q]} {QUAD_NAME[q]}",
                        "judge",
                        W_EMP,
                        15,
                    ),
                    (
                        f"나머지 + 1 = {nxt} → 기본 곡선의 {nxt}번째 칸 {base_cell}",
                        "text",
                        500,
                        14,
                    ),
                    (rule_text(q, ln, *base_cell, d["ans"]), "text", 500, 14),
                ],
                cap=(
                    f"m = {m}의 좌표는 {d['ans']}"
                    if stage == 2
                    else f"m = {m}의 좌표는 {d['ans']}. 4×4 곡선이 완성됐다"
                ),
                final=stage == 2,
            )
        )
    for i, f in enumerate(frames):
        f["step"] = i
    return frames


def make_draw(total):
    def poly(pts, col, sw):
        d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        return (
            f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )

    def draw(c, f, solid_bg):
        st = stage_data(f["stage"])
        n, m, ln, area = st["n"], st["m"], st["ln"], st["area"]
        cs = BIG // n  # 큰 격자 칸
        rcs = REF // ln  # 참조 곡선 칸
        small = f["stage"] == 2
        nsz = 10 if small else 13

        def gpx(x, y):
            return GX + (x - 1) * cs, GY + (n - y) * cs

        def rpx(x, y):
            return REF_X + (x - 1) * rcs, REF_Y + (ln - y) * rcs

        def center(px, py, size):
            return px + size / 2, py + size / 2

        body = header(c, f"n = {n}, m = {m}", f["step"], total)
        placed, hit = f["placed"], f["kind"] == "hit"
        # ── 참조(기본) 곡선
        for i, p in enumerate(st["base"]):
            px, py = rpx(*p)
            hot = hit and i + 1 == st["nxt"]
            body += rect(
                px,
                py,
                rcs,
                rcs,
                c["judge_t"] if hot else c["cell"],
                c["line"],
                1.2,
                rx=0,
            )
        body += poly(
            [center(*rpx(*p), rcs) for p in st["base"]],
            c["judge"] if f["kind"] == "place" else c["text"],
            3.5 if ln == 2 else 2.5,
        )
        for i, p in enumerate(st["base"]):
            px, py = rpx(*p)
            body += text(
                px + 8,
                py + 9,
                str(i + 1),
                c["muted"],
                12 if ln == 2 else 10,
                weight=500,
            )
        body += rect(REF_X, REF_Y, REF, REF, "none", c["text"], 2, rx=0)
        if hit:  # 강조 칸 윤곽은 모든 선을 그린 뒤, 칸 안쪽에 그려 가려지지 않게 한다
            px, py = rpx(*st["base"][st["nxt"] - 1])
            body += rect(
                px + 1.5, py + 1.5, rcs - 3, rcs - 3, "none", c["judge"], 3, rx=0
            )
        body += text(
            REF_X + REF / 2,
            REF_Y + REF + 16,
            f"기본 곡선({ln}×{ln})",
            c["muted"],
            12,
            mono=False,
        )
        # ── 설명
        if f["kind"] == "start":
            if f["step"] == 0:
                lines = [
                    (
                        "기본 곡선을 네 사분면에 옮겨 4×4 곡선을 만든다",
                        "text",
                        W_EMP,
                        15,
                    ),
                    ("곡선은 ① → ② → ③ → ④ 사분면 순서로 지난다", "text", 500, 14),
                    ("x는 오른쪽, y는 위쪽, 칸 안의 숫자는 순서 m", "muted", 500, 13),
                ]
            else:
                lines = [
                    ("완성된 4×4 곡선이 기본 곡선이 된다", "text", W_EMP, 15),
                    (
                        "같은 방식으로 네 사분면에 옮겨 8×8 곡선을 만든다",
                        "text",
                        500,
                        14,
                    ),
                    ("이번에는 len = 4", "muted", 500, 13),
                ]
        elif hit:
            lines = f["lines"]
        else:
            q = placed - 1
            rule = [
                "(x, y) → (y, x)",
                "(x, y) → (x, y + len)",
                "(x, y) → (x + len, y + len)",
                "(x, y) → (2·len − y + 1, len − x + 1)",
            ][q]
            note = [
                "x와 y를 맞바꾼다",
                "위로 len만큼 옮긴다",
                "오른쪽과 위로 len만큼 옮긴다",
                "왼쪽 위와 오른쪽 아래를 잇는 대각선에 대해 뒤집어 옮긴다",
            ][q]
            lines = [
                (f"{CIRCLED[q]} {QUAD_NAME[q]}: {rule}", "judge", W_EMP, 15),
                (note, "text", 500, 14),
                (f"len = {ln}", "muted", 500, 13),
            ]
        ty = REF_Y + 14
        for s_, col, wt, sz in lines:
            body += text(
                TEXT_X, ty, s_, c[col], sz, anchor="start", mono=False, weight=wt
            )
            ty += 32
        # ── 큰 곡선: 칸, 사분면 번호, 곡선
        for y in range(1, n + 1):
            for x in range(1, n + 1):
                px, py = gpx(x, y)
                body += rect(
                    px, py, cs, cs, c["cell"], c["line"], 1.5 if n == 4 else 1, rx=0
                )
        for q in range(placed, 4):  # 아직 놓지 않은 사분면은 번호만
            xs = [p[0] for p in st["quad"][q]]
            ys = [p[1] for p in st["quad"][q]]
            px, py = gpx(min(xs), max(ys))
            mx, my = px + ln * cs / 2, py + ln * cs / 2
            body += f'<circle cx="{mx}" cy="{my}" r="26" fill="{c["cell"]}"/>'
            body += text(mx, my, CIRCLED[q], c["muted"], 34, mono=False, weight=500)
        lw = 4 if n == 4 else 3.5
        for q in range(placed):
            col = (
                c["judge"] if (q == placed - 1 and f["kind"] == "place") else c["text"]
            )
            body += poly([center(*gpx(*p), cs) for p in st["quad"][q]], col, lw)
            if q > 0:  # 앞 사분면의 끝과 이 사분면의 시작을 잇는 선
                a = center(*gpx(*st["quad"][q - 1][-1]), cs)
                b = center(*gpx(*st["quad"][q][0]), cs)
                body += poly([a, b], c["text"], lw)
        for q in range(placed):
            for i, p in enumerate(st["quad"][q]):
                px, py = gpx(*p)
                body += text(
                    px + nsz - 2,
                    py + nsz - 2,
                    str(q * area + i + 1),
                    c["muted"],
                    nsz + 2 if n == 4 else 10,
                    weight=500,
                )
        if hit:
            px, py = gpx(*st["ans"])
            body += rect(px, py, cs, cs, c["ok_t"], c["line"], 1, rx=0)
            if n == 4:  # 칸이 커서 순서 m과 좌표를 같이 쓴다
                body += text(px + 17, py + 15, str(m), c["ok"], 14, weight=W_EMP)
                body += text(
                    *center(px, py + 6, cs), str(st["ans"]), c["ok"], 17, weight=W_EMP
                )
            else:  # 칸이 작아 순서 m만 쓴다(좌표는 설명 줄과 캡션에 있다)
                body += text(*center(px, py, cs), str(m), c["ok"], 15, weight=W_EMP)
        # 사분면 경계(구조는 검정)
        body += line(GX + ln * cs, GY, GX + ln * cs, GY + BIG, c["text"], 3)
        body += line(GX, GY + ln * cs, GX + BIG, GY + ln * cs, c["text"], 3)
        body += rect(GX, GY, BIG, BIG, "none", c["text"], 3, rx=0)
        if hit:  # 강조 윤곽(사분면 파랑, 정답 칸 초록)은 구조선을 그린 뒤 안쪽에, 서로 겹치지 않게 그린다
            q = st["q"]
            hx = GX + (ln * cs if q in (2, 3) else 0)
            hy = GY + (ln * cs if q in (0, 3) else 0)
            body += rect(
                hx + 1.5,
                hy + 1.5,
                ln * cs - 3,
                ln * cs - 3,
                "none",
                c["judge"],
                3,
                rx=0,
            )
            px, py = gpx(*st["ans"])
            gi, gw = (
                (4.5, 3) if n == 4 else (2.5, 2.5)
            )  # 사분면 윤곽과 겹치지 않게 안쪽으로
            body += rect(
                px + gi, py + gi, cs - 2 * gi, cs - 2 * gi, "none", c["ok"], gw, rx=0
            )
        # ── 캡션과 범례
        if f["kind"] == "start":
            cap = (
                "빈 4×4 칸에 기본 곡선을 네 번 옮겨 놓는다"
                if f["step"] == 0
                else "빈 8×8 칸에 4×4 곡선을 네 번 옮겨 놓는다"
            )
        elif hit:
            cap = f["cap"]
        else:
            cap = f"{CIRCLED[placed - 1]} {QUAD_NAME[placed - 1]}에 기본 곡선을 옮겨 놓는다"
        cy = GY + BIG + 34
        body += caption(
            c,
            cy,
            cap,
            c["ok"] if f.get("final") else None,
            W_EMP if f.get("final") else 500,
        )
        ly = cy + 36
        body += line(MARGIN + 2, ly, MARGIN + 28, ly, c["judge"], 4)
        body += text(
            MARGIN + 38,
            ly,
            "방금 놓은 사분면의 곡선",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        body += line(MARGIN + 220, ly, MARGIN + 246, ly, c["text"], 4)
        body += text(
            MARGIN + 256,
            ly,
            "앞서 놓은 사분면의 곡선",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        ly += 28
        body += rect(MARGIN, ly - 9, 24, 18, c["judge_t"], c["judge"], 3, rx=0)
        body += text(
            MARGIN + 34,
            ly,
            "지금 따라가는 칸·사분면",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        body += rect(MARGIN + 220, ly - 9, 24, 18, c["ok_t"], c["ok"], 3, rx=0)
        body += text(
            MARGIN + 254,
            ly,
            "좌표가 정해진 칸",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        return svg(CANVAS_W, HEIGHT, body, c)

    return draw


def main(out_dir):
    out_dir = Path(out_dir)
    # 재귀 규칙 검증
    for n in (2, 4, 8, 16):
        cells = [hilbert(n, m) for m in range(1, n * n + 1)]
        assert len(set(cells)) == n * n  # 모든 칸을 한 번씩
        assert cells[0] == (1, 1) and cells[-1] == (n, 1)
        for (x1, y1), (x2, y2) in zip(cells, cells[1:]):
            assert abs(x1 - x2) + abs(y1 - y2) == 1  # 이웃한 칸끼리 이어진다
        ref_ = [d2xy(n, d) for d in range(n * n)]
        assert any(
            [(f(x, y)[0] + 1, f(x, y)[1] + 1) for x, y in ref_] == cells
            for f in symmetries(n)
        ), n
        ln = n // 2
        half = [hilbert(ln, m) for m in range(1, ln * ln + 1)]
        for q in range(4):
            got = cells[q * ln * ln : (q + 1) * ln * ln]
            assert got == [transform(q, p, ln) for p in half], (n, q)
    # 1단계의 결과(4×4 곡선)가 그대로 2단계의 기본 곡선이다
    d1, d2 = stage_data(1), stage_data(2)
    assert [p for q in range(4) for p in d1["quad"][q]] == d2["base"]
    assert [p for q in range(4) for p in d2["quad"][q]] == [
        hilbert(8, m) for m in range(1, 65)
    ]
    assert (d1["q"], d1["nxt"], d1["ans"]) == (2, 2, (3, 4))
    assert (d2["q"], d2["nxt"], d2["ans"]) == (1, 3, (2, 6))
    # 포스트 코드(C++·Python) 대조: 지문 예제 둘과 몇 가지 경계
    cases = [("4 10", "3 4"), ("8 19", "2 6")]
    for n, m in ((8, 1), (8, 64), (16, 100), (2, 3)):
        x, y = hilbert(n, m)
        cases.append((f"{n} {m}", f"{x} {y}"))
    outs = [run_post(f"{a}\n") for a, _ in cases]
    assert all(
        o is None or o == {"c++": b, "python": b} for o, (_, b) in zip(outs, cases)
    ), (outs, cases)
    print(
        "포스트 코드 대조:",
        "생략"
        if outs[0] is None
        else f"일치({len(cases)}개 입력, 지문 예제 4 10 → 3 4, 8 19 → 2 6, C++·Python)",
    )
    frames = make_frames()
    total = len(frames) - 1
    assert total == 11
    for f in frames:
        print(f["step"], f["stage"], f["kind"], f.get("cap"))
    emit_frames(out_dir, "quadrants", make_draw(total), frames)
    alt = (
        "2×2 기본 곡선을 왼쪽 아래(x와 y 맞바꿈), 왼쪽 위(위로 평행이동), 오른쪽 위(오른쪽 위로 평행이동), "
        "오른쪽 아래(대각선 뒤집기) 사분면에 차례로 옮겨 4×4 곡선을 만들고 m = 10이 (3, 4)임을 찾은 뒤, "
        "완성된 4×4 곡선을 기본 곡선으로 삼아 같은 방식으로 8×8 곡선을 만들고 m = 19가 (2, 6)임을 찾는 과정"
    )
    block = stepper_block(SLUG, "quadrants", total, alt)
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
