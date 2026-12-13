"""BaekJoon #16478 원의 분할 포스트 1절의 도식(정적 SVG)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-16478/`)에 만든다:
  chords-{light,dark}.svg   원 안에서 만나는 두 현을 교점에서 네 선분으로 나눠, 곱이 같음(방멱 정리)을 보이는 도식

입력 선택 이유: 지문 예제 2의 9 8 13(출력 14.625)이다. 네 길이가 모두 달라 어느 선분이 어느 현의 조각인지 구분되고,
  답이 정수가 아니라 식을 거쳐야 나온다는 점이 보인다.
구성: 지문 그림처럼 위쪽 영역이 a, 왼쪽이 b, 아래쪽이 c, 오른쪽이 d다. 한 현(파랑)은 p_ab와 p_cd로, 다른 현(주황)은
  p_bc와 p_da로 나뉜다. 길이는 실제 비율로 그린다(주어진 세 길이로 끝점 셋을 놓아 원을 구하고, 넷째 끝점은 식이 아니라
  그 원과 반직선이 만나는 곳으로 구한다). 아래에 두 곱과 답을 쓴다.

값은 손으로 적지 않는다. 세 끝점으로 원을 구하고, 교점에서 네 번째 반직선이 그 원과 만나는 거리를 이차방정식으로 풀어
p_da와 같은지, 포스트의 Python 코드를 실제로 돌린 출력(예제 1, 2)과 같은지 assert로 대조한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import math
import re
import subprocess
import sys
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
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
PAB, PBC, PCD = 9, 8, 13
HEIGHT = 520
R_PX = 138  # 원 반지름(px)
ANG1 = math.radians(
    128
)  # 현 1(p_ab 쪽 끝이 왼쪽 위): 교점에서 p_ab 쪽 반직선의 각도(수학 좌표, y 위)
ANG2 = math.radians(38)  # 현 2(p_da 쪽 끝이 오른쪽 위)


def answer(ab, bc, cd):
    return ab * cd / bc


def unit(a):
    return (math.cos(a), math.sin(a))


def circumcircle(p, q, r):
    ax, ay = p
    bx, by = q
    cx, cy = r
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = (
        (ax * ax + ay * ay) * (by - cy)
        + (bx * bx + by * by) * (cy - ay)
        + (cx * cx + cy * cy) * (ay - by)
    ) / d
    uy = (
        (ax * ax + ay * ay) * (cx - bx)
        + (bx * bx + by * by) * (ax - cx)
        + (cx * cx + cy * cy) * (bx - ax)
    ) / d
    return (ux, uy), math.hypot(ax - ux, ay - uy)


def ray_hit(center, r, direction):
    """교점(원점)에서 direction 방향 반직선이 원과 만나는 거리(이차방정식)."""
    ux, uy = center
    dx, dy = direction
    # |t d - u|^2 = r^2  ->  t^2 - 2 t (d.u) + |u|^2 - r^2 = 0
    b = dx * ux + dy * uy
    cc = ux * ux + uy * uy - r * r
    return b + math.sqrt(b * b - cc)


def geometry(ab, bc, cd):
    """교점을 원점으로, 세 길이로 놓은 끝점 3개와 거기서 구한 원. 수학 좌표(y 위)."""
    u1, u2 = unit(ANG1), unit(ANG2)
    a_end = (ab * u1[0], ab * u1[1])  # a와 b 사이 선분의 바깥 끝
    c_end = (-cd * u1[0], -cd * u1[1])  # c와 d 사이
    b_end = (-bc * u2[0], -bc * u2[1])  # b와 c 사이
    center, r = circumcircle(a_end, c_end, b_end)
    d_len = ray_hit(center, r, u2)  # d와 a 사이 선분의 길이
    return dict(
        u1=u1,
        u2=u2,
        a_end=a_end,
        c_end=c_end,
        b_end=b_end,
        d_end=(d_len * u2[0], d_len * u2[1]),
        d_len=d_len,
        center=center,
        r=r,
    )


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 16478 *.md"):
        return q
    return None


def run_post(inp):
    q = post_path()
    if q is None:
        return None
    code = re.search(r"```python\n(.*?)```", q.read_text(), re.S).group(1)
    return subprocess.run(
        [sys.executable, "-I", "-c", code],
        input=inp,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def rich(x, y, parts, fill, size, anchor="middle", weight=W_EMP):
    """글 사이에 아래첨자를 섞는 라벨. parts의 문자열은 그대로, ("_", "ab")는 아래첨자(p_ab의 ab)다."""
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


def pl(subs):
    """p_xx 부분: ["p", ("_", "ab")]."""
    return ["p", ("_", subs)]


def seg(x1, y1, x2, y2, stroke, sw):
    """끝이 평평한(butt) 선. 둥근 끝이 벽·원 윤곽 밖으로 튀어나오지 않게 클립과 함께 쓴다."""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
        f'stroke-width="{sw}" stroke-linecap="butt"/>'
    )


def make_draw():
    g = geometry(PAB, PBC, PCD)
    s = R_PX / g["r"]
    cx0, cy0 = CANVAS_W / 2, HEADER_H + 24 + R_PX

    def P(pt):
        """수학 좌표 -> 화면(교점 기준). 원 중심이 캔버스 가운데에 오도록 옮긴다."""
        return (
            cx0 + (pt[0] - g["center"][0]) * s,
            cy0 - (pt[1] - g["center"][1]) * s,
        )

    o = P((0, 0))
    d_len = g["d_len"]

    def draw(c):
        body = header(c, f"입력 {PAB} {PBC} {PCD}")
        body += circle(cx0, cy0, R_PX, c["cell"], c["cell"], 0)
        ends = {
            "ab": (P(g["a_end"]), c["judge"]),
            "cd": (P(g["c_end"]), c["judge"]),
            "bc": (P(g["b_end"]), c["orange"]),
            "da": (P(g["d_end"]), c["orange"]),
        }
        # 현은 원판으로 클립해 끝이 원 윤곽에서 깔끔히 끊기게 하고, 윤곽은 그 위에 그린다
        body += (
            f'<defs><clipPath id="disc"><circle cx="{cx0}" cy="{cy0}" r="{R_PX}"/>'
            "</clipPath></defs>"
        )
        body += '<g clip-path="url(#disc)">'
        for k, (e, col) in ends.items():
            body += seg(o[0], o[1], e[0], e[1], col, 4)
        body += "</g>"
        body += circle(cx0, cy0, R_PX, "none", c["text"], 2)
        # 교점: 선보다 조금 큰 검정 점
        body += circle(o[0], o[1], 6, c["text"], c["text"], 0)

        # 영역 이름: 이웃한 두 반직선의 이등분선 방향, 교점에서 원까지 거리의 절반 지점
        rays = {
            "a": (ANG1, ANG2),
            "b": (ANG1, ANG2 + math.pi),
            "c": (ANG1 + math.pi, ANG2 + math.pi),
            "d": (ANG1 + math.pi, ANG2 + 2 * math.pi),
        }
        for name, (t1, t2) in rays.items():
            mid = (t1 + t2) / 2
            dx, dy = math.cos(mid), math.sin(mid)
            t = ray_hit(g["center"], g["r"], (dx, dy))
            px, py = P((dx * t * 0.5, dy * t * 0.5))
            body += text(px, py, name, c["muted"], 22, mono=False, weight=W_EMP)

        # 선분 길이 라벨: 바깥 끝점 옆(원 밖)
        def end_label(key, subs, val, dx, dy, anchor):
            e, col = ends[key]
            return rich(e[0] + dx, e[1] + dy, pl(subs) + [f" = {val}"], col, 16, anchor)

        body += end_label("ab", "ab", f"{PAB:g}", -10, -6, "end")
        body += end_label("cd", "cd", f"{PCD:g}", 10, 8, "start")
        body += end_label("bc", "bc", f"{PBC:g}", -10, 10, "end")
        body += end_label("da", "da", f"{d_len:g}", 10, -8, "start")

        y = cy0 + R_PX + 44
        rows = [
            (
                [f"{PAB} × {PCD} = {PAB * PCD}   (한 현의 두 조각의 곱)"],
                c["judge"],
                W_REG,
            ),
            (
                [f"{PBC} × "]
                + pl("da")
                + [f" = {PAB * PCD}   (다른 현의 두 조각의 곱)"],
                c["orange"],
                W_REG,
            ),
            (pl("da") + [f" = {PAB * PCD} / {PBC} = {d_len:g}"], c["ok"], W_EMP),
        ]
        for parts, col, wt in rows:
            body += rich(MARGIN + 20, y, parts, col, 16, "start", wt)
            y += 30
        return svg(CANVAS_W, HEIGHT, body, c)

    return draw


def main(out_dir):
    out_dir = Path(out_dir)
    g = geometry(PAB, PBC, PCD)
    # 구한 원 위에 네 끝점이 모두 있고(세 점으로 구했으니 d_end가 독립 검증), 길이가 식과 같다
    for key in ("a_end", "c_end", "b_end", "d_end"):
        dist = math.hypot(g[key][0] - g["center"][0], g[key][1] - g["center"][1])
        assert abs(dist - g["r"]) < 1e-9, key
    assert abs(g["d_len"] - answer(PAB, PBC, PCD)) < 1e-9, g["d_len"]
    assert abs(g["d_len"] - 14.625) < 1e-9
    # 임의의 입력에서도 같은지
    for ab, bc, cd in [(5, 5, 5), (3, 7, 11), (10000, 1, 10000), (1, 10000, 1)]:
        gg = geometry(ab, bc, cd)
        assert abs(gg["d_len"] - answer(ab, bc, cd)) < 1e-6 * answer(ab, bc, cd), (
            ab,
            bc,
            cd,
        )
    outs = {s: run_post(s) for s in ("5 5 5\n", "9 8 13\n")}
    if all(v is not None for v in outs.values()):
        assert abs(float(outs["5 5 5\n"]) - 5) < 1e-6, outs
        assert abs(float(outs["9 8 13\n"]) - 14.625) < 1e-6, outs
    print("포스트 코드 대조:", "생략" if None in outs.values() else "일치(예제 1, 2)")
    emit_static(out_dir, "chords", make_draw())
    alt = (
        f"원 안에서 만나는 두 현을 교점에서 나눈 네 선분. 입력 {PAB} {PBC} {PCD}에서 "
        f"한 현의 조각 9와 13의 곱 117이 다른 현의 조각 8과 14.625의 곱과 같다"
    )
    lines = [
        f"![{alt}](chords-light.svg){{: .light }}",
        f"![{alt}](chords-dark.svg){{: .dark }}",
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
