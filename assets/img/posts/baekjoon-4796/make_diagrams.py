"""BaekJoon #4796 캠핑 포스트 1절의 도식(정적 SVG)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-4796/`)에 만든다:
  camping-{light,dark}.svg   휴가 V일을 P일씩 끊어 줄마다 앞 L일만 쓰고, 남은 날을 min으로 더해 답을 얻는 과정

입력 선택 이유: 지문 예제 1의 두 번째 줄 `5 8 17`(출력 11)이다. P일 묶음이 2개 완성되고 남은 1일이 L보다 작아, 몫 항과 나머지 항이
  한 그림에 모두 나온다.
구성: 휴가 날짜를 P칸씩 한 줄에 놓는다(1~8, 9~16, 17). 줄마다 앞 L칸은 쓰는 날(초록), 나머지는 못 쓰는 날(회색)이다. 마지막 줄은
  남은 1일뿐이라 칸이 하나다. 줄 오른쪽에 쓰는 날 수를 적고, 아래에 코드의 식(V / P의 몫과 나머지, 몫 × L + min(나머지, L))을 쓴다.

값은 손으로 적지 않고 날짜마다 "묶음 안 위치가 L 미만이면 쓴다"를 세어 얻는다. 이 개수는 포스트 코드의 식, 포스트의 Python 코드를
실제로 돌린 출력(지문 예제 전체), 휴가를 한 칸씩 훑는 독립 계산과 assert로 대조한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    MARGIN,
    W_EMP,
    W_REG,
    emit_static,
    header,
    rect,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
L, P, V = 5, 8, 17

CW, CH, GAP = 44, 40, 4  # 칸 폭·높이·칸 사이
ROW_Y0, ROW_PITCH = 76, 54
CELLS_X = 104  # 칸 시작 x
CALC_Y = 274
HEIGHT = 404


def used_days(l, p, v):
    """날짜 1..v 중 쓰는 날: 묶음 안 위치(0부터)가 l 미만인 날."""
    return [d for d in range(1, v + 1) if (d - 1) % p < l]


def formula(l, p, v):
    return v // p * l + min(v % p, l)


def brute(l, p, v):
    """독립 계산: 앞에서부터 한 칸씩 훑으며, 직전 p일 중 쓴 날이 l일 미만일 때만 쓴다."""
    chosen = []
    for d in range(1, v + 1):
        if sum(1 for e in chosen if e > d - p) < l:
            chosen.append(d)
    return len(chosen)


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 4796 *.md"):
        return q
    return None


def run_post(cases):
    """포스트 Python 코드를 실제로 돌린 출력. 포스트가 없으면 None."""
    q = post_path()
    if q is None:
        return None
    code = re.search(r"```python\n(.*?)```", q.read_text(), re.S).group(1)
    stdin = "".join(f"{a} {b} {c}\n" for a, b, c in cases) + "0 0 0\n"
    return subprocess.run(
        [sys.executable, "-I", "-c", code],
        input=stdin,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def rows():
    """줄마다 (첫 날, 끝 날, 쓰는 날 수)."""
    out, start = [], 1
    while start <= V:
        end = min(start + P - 1, V)
        out.append(
            (start, end, sum(1 for d in used_days(L, P, V) if start <= d <= end))
        )
        start = end + 1
    return out


def make_draw():
    used = set(used_days(L, P, V))
    rs = rows()
    q, r = divmod(V, P)

    def draw(c):
        body = header(c, f"L = {L},  P = {P},  V = {V}")
        for i, (a, b, cnt) in enumerate(rs):
            y = ROW_Y0 + i * ROW_PITCH
            label = f"{a}~{b}일" if b > a else f"{a}일"
            body += text(
                MARGIN, y + CH / 2, label, c["text"], 14, anchor="start", mono=False
            )
            for d in range(a, b + 1):
                x = CELLS_X + (d - a) * (CW + GAP)
                if d in used:
                    fill, stroke, col, sw, wt = c["ok_t"], c["ok"], c["ok"], 2.5, W_EMP
                else:
                    fill, stroke, col, sw, wt = (
                        c["tint"],
                        c["text"],
                        c["muted"],
                        1.5,
                        W_REG,
                    )
                body += rect(x, y, CW, CH, fill, stroke, sw, rx=6)
                body += text(x + CW / 2, y + CH / 2, d, col, 16, weight=wt)
            rx = CELLS_X + P * (CW + GAP) + 6
            body += text(
                rx,
                y + CH / 2,
                f"{cnt}일",
                c["ok"],
                16,
                anchor="start",
                mono=False,
                weight=W_EMP,
            )
        y = CALC_Y
        rows_txt = [
            (f"{V} / {P} = {q} … {r}   (묶음 {q}개, 남은 {r}일)", c["text"], W_REG),
            (
                f"{q} × {L} + min({r}, {L}) = {q * L} + {min(r, L)}",
                c["text"],
                W_REG,
            ),
            (f"{formula(L, P, V)}일", c["ok"], W_EMP),
        ]
        for s, col, wt in rows_txt:
            body += text(
                MARGIN + 20, y, s, col, 16, anchor="start", mono=False, weight=wt
            )
            y += 30
        ly = y + 14
        lx = MARGIN + 20
        for fill, stroke, sw, label in [
            (c["ok_t"], c["ok"], 2.5, "쓰는 날"),
            (c["tint"], c["text"], 1.5, "못 쓰는 날"),
        ]:
            body += rect(lx, ly - 9, 18, 18, fill, stroke, sw, rx=4)
            body += text(lx + 26, ly, label, c["text"], 13, anchor="start", mono=False)
            lx += 26 + 13 * len(label) + 22
        return svg(CANVAS_W, HEIGHT, body, c)

    return draw


def main(out_dir):
    out_dir = Path(out_dir)
    for case in [(5, 8, 20), (5, 8, 17), (2, 3, 4), (3, 10, 25), (5, 8, 16)]:
        assert len(used_days(*case)) == formula(*case) == brute(*case), case
    assert len(used_days(L, P, V)) == formula(L, P, V) == 11
    assert [r[2] for r in rows()] == [5, 5, 1]
    cases = [(5, 8, 20), (5, 8, 17)]
    got = run_post(cases)
    want = "\n".join(f"Case {i}: {formula(*cs)}" for i, cs in enumerate(cases, 1))
    assert got is None or got == want == "Case 1: 14\nCase 2: 11", (got, want)
    print("포스트 코드 대조:", "생략" if got is None else "일치(지문 예제 14, 11)")
    emit_static(out_dir, "camping", make_draw())
    alt = (
        f"L = {L}, P = {P}, V = {V}에서 휴가 {V}일을 {P}일씩 끊어 줄마다 앞 {L}일만 쓰는 날로 표시하고, "
        f"완성된 묶음 {V // P}개에서 {V // P} × {L}일과 남은 {V % P}일을 더해 {formula(L, P, V)}일을 얻는 과정"
    )
    lines = [
        f"![{alt}](camping-light.svg){{: .light }}",
        f"![{alt}](camping-dark.svg){{: .dark }}",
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
