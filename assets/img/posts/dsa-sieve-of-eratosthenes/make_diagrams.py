"""에라토스테네스의 체 포스트 3절의 진행 도식(프레임별 SVG)을 다시 만든다.

같은 폴더(`assets/img/posts/dsa-sieve-of-eratosthenes/`)에 만든다:
  sieve-100-{0..9}-{light,dark}.svg   N = 100에서 2, 3, 5, 7의 배수를 차례로 지우는 전 과정(아홉 단계)을
                                      프레임마다 낸 SVG. 포스트 3절의 이전·다음 버튼 도식이 읽는다(GIF는 쓰지 않는다).

입력 선택 이유: N = 100. 확정할 소수가 2, 3, 5, 7 넷뿐이라 전 과정이 한 화면에 들어가고,
  3의 차례에 6·12·18…이 이미 지워져 있는 것(같은 수를 여러 번 지움)과 $11^2 = 121 > 100$으로 멈추는 것이
  모두 보인다.
단계: 시작(1 제외) → 소수마다 두 프레임(소수 확정과 지울 배수 표시 → 실제로 지운 결과) → 마지막(멈춤과 결과).

값은 손으로 적지 않고 포스트 코드와 같은 순서(소수 i를 만나면 i*i부터 i씩 지움)로 실행해 얻는다.
마지막에 포스트의 Python 코드 블록을 실제로 돌린 결과와 캡션에 쓰는 수치(지운 횟수 49/31/16/8, 처음 지워진
수 49/16/6/3, 누적 49/65/71/74, 소수 25개, 지운 횟수 합 104)를 assert로 대조한다.
스타일: 칸 상자 없이 숫자만 격자로 놓고 상태는 원·색·취소선으로 가른다. 지금 보는 소수=꽉 찬 파랑 원, 확정한 소수=
옅은 초록 원, 이번에 지울 배수=옅은 빨강 원(이미 지워진 수도 코드가 다시 지우므로 똑같이), 방금 지운 수=빨강 글자+취소선,
지워진 수=회색 글자. 색은 IMAGE_STYLE.md `상태 신호 색`대로 judge(파랑, 판단 중)·ok(초록, 확정)·no(빨강, 걸러짐)·dim(회색, 이미 지워짐)이다.
한 프레임에 한 사건이라 상태 줄은 없애고 캡션 한 줄만 둔다(누적 수치는 캡션이 보여 준다).

전환 시간·글자·제목/단계/캡션 위치는 `diagram.py` 공용 틀을 따른다. 10×10 격자라 칸 간격만 공용 값이 아니다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 GIF를 눈으로 확인한 뒤 커밋한다.
"""

import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    CANVAS_W,
    HEADER_H,
    NUM_S,
    caption,
    emit_frames,
    header,
    mark,
    state_legend,
    stepper_block,
    svg,
)

DEFAULT_OUT = HERE.parent
SLUG = "dsa-sieve-of-eratosthenes"
NAME = "sieve-100"
N = 100
COLS = 10
PX, PY = 48, 40  # 숫자 한 칸의 가로·세로 간격(상자는 그리지 않는다)
X0 = (CANVAS_W - COLS * PX) // 2
Y0 = HEADER_H + 4
GRID_BOTTOM = Y0 + (N // COLS) * PY
LEGEND_Y = GRID_BOTTOM + 24
CAPTION_Y = LEGEND_Y + 40
H = CAPTION_Y + 24


def eul(n):
    """수 n을 읽을 때 마지막 음절 받침에 맞는 목적격 조사(0 영, 1 일, 3 삼, 6 육, 7 칠, 8 팔은 받침 있음)."""
    return "을" if n % 10 in (0, 1, 3, 6, 7, 8) else "를"


def run_sieve():
    """포스트 코드와 같은 순서로 실행하며 소수마다 (p, 후보 배수, 새로 지운 수)를 모은다."""
    erased = {0, 1}
    steps = []
    i = 2
    while i * i <= N:
        if i not in erased:
            mult = list(range(i * i, N + 1, i))
            new = [j for j in mult if j not in erased]
            steps.append((i, mult, new))
            erased.update(mult)
        i += 1
    return steps, erased


def build_frames():
    steps, final_erased = run_sieve()
    primes = [i for i in range(2, N + 1) if i not in final_erased]
    frames = [
        dict(
            cur=None,
            confirmed=set(),
            erased={1},
            cand=set(),
            new=set(),
            status=None,
            caption="1은 소수가 아니라 지워 두고 시작한다",
        )
    ]
    erased, confirmed = {1}, set()
    for p, mult, new in steps:
        confirmed.add(p)
        dup = len(mult) - len(new)
        frames.append(
            dict(
                cur=p,
                confirmed=set(confirmed),
                erased=set(erased),
                cand=set(mult),
                new=set(),
                status=f"{p}의 배수 {len(mult)}개를 {p * p}부터 {p}씩 지운다",
                caption=f"{p}{eul(p)} 소수로 확정하고 {p * p}부터 {p}의 배수를 지운다",
            )
        )
        erased |= set(mult)
        frames.append(
            dict(
                cur=p,
                confirmed=set(confirmed),
                erased=set(erased) - set(mult),
                cand=set(),
                new=set(
                    mult
                ),  # 이미 지워진 수도 코드가 다시 false로 지우므로 모두 방금 지운 수로 그린다
                status=f"새로 지운 수 {len(new)}개 · 지금까지 지워진 수 {len(erased) - 1}개",
                caption=f"{p}의 배수 {len(mult)}개를 모두 지웠다"
                if dup == 0
                else f"{p}의 배수 {len(mult)}개를 지웠고 그중 {dup}개는 이미 지워진 수다",
            )
        )
    nxt = next(i for i in range(steps[-1][0] + 1, N + 2) if i not in erased)
    frames.append(
        dict(
            cur=None,
            confirmed=set(primes),
            erased=set(erased),
            cand=set(),
            new=set(),
            status=f"{N - 1}개 중 {len(erased) - 1}개를 지워 {len(primes)}개가 남았다",
            final=True,
            caption=f"{nxt}² = {nxt * nxt} > {N}이라 멈춘다. 남은 {len(primes)}개가 소수다",
        )
    )
    for k, f in enumerate(frames):
        f["step"] = k
    return frames, steps, primes


def cell_xy(v):
    i, j = divmod(v - 1, COLS)
    return X0 + j * PX + PX / 2, Y0 + i * PY + PY / 2


def cell_state(f, v):
    """상태 우선순위: 지금 보는 소수 > 확정한 소수 > 지울 배수 > 방금 지운 수 > 지워진 수 > 아직 안 본 수.
    이미 지워진 배수도 코드는 다시 지우므로 다른 배수와 똑같이 그린다(이미 지워진 수였다는 것은 캡션이 말한다)."""
    if v == f["cur"]:
        return "now"
    if v in f["confirmed"]:
        return "ok"
    if v in f["cand"]:
        return "target"
    if v in f["new"]:
        return "hit"
    if v in f["erased"]:
        return "done"
    return "idle"


LEGEND = [
    ("now", "지금 보는 소수"),
    ("ok", "확정한 소수"),
    ("target", "지울 배수"),
    ("hit", "방금 지운 수"),
    ("done", "지워진 수"),
]


def make_draw(total):
    def draw(c, f, solid_bg):
        body = header(c, f"N = {N}", f["step"], total)
        for v in range(1, N + 1):
            x, y = cell_xy(v)
            body += mark(c, x, y, v, cell_state(f, v), NUM_S)
        body += state_legend(
            c, LEGEND_Y, LEGEND
        )  # 범례는 모든 프레임에서 같은 다섯 개로 고정
        last = f.get("final", False)
        body += caption(
            c,
            CAPTION_Y,
            f["caption"],
            c["ok"] if last else None,
            700 if last else 500,
        )
        return svg(CANVAS_W, H, body, c, solid_bg)

    return draw


def post_text():
    """이 글의 초안·발행본 본문. 없으면 None."""
    for d in ("_drafts", "_posts"):
        for p in (REPO / d).glob("dsa/*에라토스테네스의 체*.md"):
            return p.read_text()
    return None


def make_alt(steps, primes):
    """라이트·다크 공통 alt. 수치는 계산한 값에서 가져온다."""
    news = ", ".join(str(len(n)) for _, _, n in steps)
    erased = sum(len(n) for _, _, n in steps)
    ps = ", ".join(str(p) for p, _, _ in steps)
    return (
        f"1은 처음부터 소수가 아니라 제외하고, 1부터 {N}까지의 10×10 격자에서 {ps}의 배수를 차례로 지워 새로 지운 수가 {news}개씩이고 "
        f"누적 {erased}개가 지워지며, 남은 {len(primes)}개가 {N} 이하의 소수로 확정되는 과정"
    )


def post_solution_primes():
    """포스트의 Python 코드 블록을 실제로 돌려 N 이하 소수 목록을 얻는다. 포스트가 없으면 None."""
    for d in ("_drafts", "_posts"):
        for p in (REPO / d).glob("dsa/*에라토스테네스의 체*.md"):
            code = re.search(r"```python\n(.*?)```", p.read_text(), re.S).group(1)
            ns = {}
            exec(code, ns)
            return [i for i, ok in enumerate(ns["sieve"](N)) if ok]
    return None


def main(out_dir):
    frames, steps, primes = build_frames()
    ref = [
        n for n in range(2, N + 1) if all(n % d for d in range(2, math.isqrt(n) + 1))
    ]
    assert primes == ref and len(primes) == 25
    post = post_solution_primes()
    assert post is None or post == primes, (post, primes)
    # 캡션 수치
    assert [p for p, _, _ in steps] == [2, 3, 5, 7]
    assert [len(m) for _, m, _ in steps] == [49, 31, 16, 8]
    assert [len(n) for _, _, n in steps] == [49, 16, 6, 3]
    assert [m[0] for _, m, _ in steps] == [4, 9, 25, 49]
    cum = 0
    cums = []
    for _, _, n in steps:
        cum += len(n)
        cums.append(cum)
    assert cums == [49, 65, 71, 74]
    assert sum(len(m) for _, m, _ in steps) == 104
    print("소수", len(primes), "개:", primes)
    print("포스트 코드 대조:", "생략" if post is None else "일치")
    for f in frames:
        print(
            f["step"],
            f["caption"],
            "|",
            f["status"],
            "| 확정",
            len(f["confirmed"]),
            "지움",
            len(f["erased"]),
            "후보",
            len(f["cand"]),
            "새로",
            len(f["new"]),
        )
    out_dir = Path(out_dir)
    emit_frames(out_dir, NAME, make_draw(len(frames) - 1), frames)
    # 포스트 3절의 이전·다음 버튼 도식 HTML과 alt는 손으로 옮기지 않고 같은 값으로 만든 것과 대조한다
    alt = make_alt(steps, primes)
    block = stepper_block(SLUG, NAME, len(frames) - 1, alt)
    in_post = post_text()
    assert in_post is None or block in in_post, "포스트의 스테퍼 블록이 생성값과 다르다"
    print("alt:", alt)
    print("포스트 스테퍼 블록 대조:", "생략" if in_post is None else "일치")
    print("→", out_dir)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT)
