"""BaekJoon #1168 요세푸스 문제 2 포스트 1절의 진행 도식(프레임별 SVG)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-1168/`)에 만든다:
  josephus2-{0..7}-{light,dark}.svg   N = 7, K = 3에서 시작점의 순서 c와 남은 사람 수 m으로 제거 대상을 찾는 과정
                                      (0이 시작, 한 프레임이 한 명의 제거)
  포스트 1절의 이전·다음 버튼 도식이 읽는다(GIF는 쓰지 않는다).

입력 선택 이유: 지문 예제(7 3)다. 제거 순서가 <3, 6, 2, 7, 5, 1, 4>로 한 바퀴를 넘어 돌고, 시작점의 순서 c가 남은 사람 수 m과
  같아져(끝을 넘어) 맨 앞으로 돌아오는 차례(5번째 제거)와 제거 대상이 시작한 사람 자신인 차례(6·7번째 제거)가 모두 나와,
  글의 "다음 시작점의 순서는 방금 제거한 사람의 순서와 같고, 끝을 넘으면 나머지 연산이 처음으로 돌려 보낸다"가 그대로 보인다.
구성: 한 프레임은 코드의 for 한 번이다. 위에는 그 차례가 시작할 때 살아 있는 사람을 번호 순으로 놓고 그 아래에 순서(0부터)를 쓴다.
  파랑 윤곽은 세기를 시작하는 사람(순서 c, c가 m 이상이면 맨 앞), 빨강은 제거되는 사람((c + K - 1) mod m번째)이다. 둘이 같은 사람이면
  빨강 채움에 파랑 바깥 윤곽을 덧댄다. 식 줄에는 c, m으로 계산한 값을 쓰고 맨 아래에 제거 순서가 하나씩 쌓인다.

값은 손으로 적지 않고 포스트 코드와 같은 규칙(cur = (cur + k - 1) % alive, 제거 뒤 cur는 그대로)으로 실행해 얻는다. 포스트의 C++ 코드를
실제로 컴파일해 돌린 출력, 사람 목록에서 pop으로 따로 푼 독립 계산, 지문 예제 출력을 모두 assert로 대조한다.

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
    W_REG,
    caption,
    circle,
    emit_frames,
    header,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "baekjoon-1168"
N, K = 7, 3

NR, PITCH, X0 = 24, 64, 96  # 사람 반지름, 사람 사이 간격, 첫 사람 가운데 x
ROW_LABEL_Y, ROW_Y, RANK_Y = 84, 128, 172
FORMULA_Y = 218
OUT_LABEL_Y, OUT_Y = 262, 288
LEGEND_Y = 332
CAP_Y, HEIGHT = 376, 404


def run(n, k):
    """포스트 코드와 같은 규칙의 차례 기록. 한 차례 = 제거 하나."""
    people = list(range(1, n + 1))
    cur, rounds = 0, []
    for _ in range(n):
        m = len(people)
        p = (cur + k - 1) % m
        rounds.append(dict(people=list(people), c=cur, m=m, p=p, removed=people[p]))
        people.pop(p)
        cur = p  # 제거한 사람 뒤가 당겨지므로 시작점의 순서는 그대로 p
    return rounds


def independent(n, k):
    """따로 푼 계산: 원형 리스트에서 K번째마다 pop한다(시작점 이동을 회전으로 처리)."""
    people, out = list(range(1, n + 1)), []
    while people:
        r = (k - 1) % len(people)
        people = people[r:] + people[:r]
        out.append(people.pop(0))
    return out


def captions(rounds):
    caps = [f"시작: {N}명이 앉아 있고 세기는 맨 앞(c = 0)에서 시작한다. K = {K}"]
    last = len(rounds)
    for i, rd in enumerate(rounds, 1):
        if i == last:
            caps.append(f"{rd['removed']} 제거. 모두 제거되어 제거 순서가 완성됐다")
        elif rd["c"] >= rd["m"]:
            caps.append(
                f"c가 m과 같아 맨 앞에서 센다. {rd['p']}번째 {rd['removed']} 제거"
            )
        else:
            caps.append(f"{rd['p']}번째 {rd['removed']} 제거. 다음 c = {rd['p']}")
    return caps


def person(c, x, y, v, tone):
    """tone: None 보통, "start" 세기를 시작하는 사람(파랑 윤곽), "remove" 제거되는 사람(빨강 채움),
    "both" 시작한 사람이 곧 제거되는 사람(빨강 채움 + 파랑 바깥 윤곽)."""
    out = ""
    if tone == "both":
        out += circle(x, y, NR + 5, "none", c["judge"], 3)
    if tone in ("remove", "both"):
        return (
            out
            + circle(x, y, NR, c["no_t"], c["no"], 2.5)
            + text(x, y, v, c["no"], 20, weight=W_EMP)
        )
    if tone == "start":
        return circle(x, y, NR, "none", c["judge"], 3) + text(
            x, y, v, c["judge"], 20, weight=W_EMP
        )
    return circle(x, y, NR, "none", c["text"], 1.5) + text(
        x, y, v, c["text"], 20, weight=W_REG
    )


def make_draw(rounds, order):
    last = len(rounds)

    def draw(c, f, solid_bg):
        k = f["step"]
        body = header(c, f"N = {N}, K = {K}", k, last)
        if k == 0:
            row, cur, m, p = list(range(1, N + 1)), 0, N, None
        else:
            rd = rounds[k - 1]
            row, cur, m, p = rd["people"], rd["c"], rd["m"], rd["p"]
        start = cur % m
        body += text(
            MARGIN,
            ROW_LABEL_Y,
            "살아 있는 사람",
            c["muted"],
            13,
            anchor="start",
            mono=False,
        )
        for i, v in enumerate(row):
            tone = None
            if i == start and i == p:
                tone = "both"
            elif i == start:
                tone = "start"
            elif i == p:
                tone = "remove"
            body += person(c, X0 + i * PITCH, ROW_Y, v, tone)
            body += text(X0 + i * PITCH, RANK_Y, i, c["muted"], 15)
        body += text(MARGIN, RANK_Y, "순서", c["muted"], 13, anchor="start", mono=False)
        # 식 줄(모든 프레임에서 같은 자리)
        if p is None:
            body += text(
                MARGIN, FORMULA_Y, f"c = 0, m = {N}", c["text"], 16, anchor="start"
            )
        else:
            body += text(
                MARGIN,
                FORMULA_Y,
                f"c = {cur}, m = {m}  →  ({cur} + {K} - 1) mod {m} = {p}",
                c["text"],
                16,
                anchor="start",
                weight=W_EMP,
            )
        # 제거 순서
        body += text(
            MARGIN, OUT_LABEL_Y, "제거 순서", c["muted"], 13, anchor="start", mono=False
        )
        done = order[:k]
        if not done:
            body += text(
                MARGIN, OUT_Y, "아직 없음", c["muted"], 15, anchor="start", mono=False
            )
        elif k == last:
            body += text(
                MARGIN,
                OUT_Y,
                "<" + ", ".join(map(str, done)) + ">",
                c["ok"],
                22,
                anchor="start",
                weight=W_EMP,
            )
        else:
            body += text(
                MARGIN,
                OUT_Y,
                ", ".join(map(str, done)),
                c["text"],
                22,
                anchor="start",
                weight=W_EMP,
            )
        # 범례(모든 프레임에서 같은 자리)
        lx = MARGIN
        body += circle(lx + 10, LEGEND_Y, 10, "none", c["judge"], 3)
        body += text(
            lx + 28,
            LEGEND_Y,
            "세기를 시작하는 사람",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        lx2 = lx + 200
        body += circle(lx2 + 10, LEGEND_Y, 10, c["no_t"], c["no"], 2.5)
        body += text(
            lx2 + 28,
            LEGEND_Y,
            "제거되는 사람",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        body += caption(
            c,
            CAP_Y,
            f["caption"],
            c["ok"] if k == last else None,
            W_EMP if k == last else W_REG,
        )
        return svg(CANVAS_W, HEIGHT, body, c, solid_bg)

    return draw


def post_path():
    for base in ("_posts", "_drafts"):
        for p in (REPO / base).glob("baekjoon/*BaekJoon 1168 *.md"):
            return p
    return None


def run_post(n, k):
    """포스트 C++ 코드를 실제로 컴파일·실행해 얻은 출력. 포스트가 없으면 None."""
    p = post_path()
    if p is None:
        return None
    code = re.search(r"```c\+\+\n(.*?)```", p.read_text(), re.S).group(1)
    with tempfile.TemporaryDirectory() as td:
        src, exe = Path(td) / "a.cpp", Path(td) / "a"
        src.write_text(code)
        inc = Path(td) / "inc"
        # macOS에는 bits/stdc++.h가 없어 같은 효과의 헤더 묶음을 쓴다(없으면 그대로 컴파일).
        (inc / "bits").mkdir(parents=True)
        (inc / "bits" / "stdc++.h").write_text(
            "\n".join(
                f"#include <{h}>"
                for h in "algorithm array bit bitset climits cmath cstring deque iostream map "
                "numeric queue random set stack string unordered_map unordered_set utility vector".split()
            )
        )
        subprocess.run(
            ["g++", "-std=c++23", "-O2", f"-I{inc}", "-o", str(exe), str(src)],
            check=True,
        )
        out = subprocess.run(
            [str(exe)], input=f"{n} {k}\n", capture_output=True, text=True, check=True
        ).stdout.strip()
    return [int(x) for x in out[1:-1].split(", ")]


def main(out_dir):
    out_dir = Path(out_dir)
    rounds = run(N, K)
    order = [rd["removed"] for rd in rounds]
    assert order == independent(N, K) == [3, 6, 2, 7, 5, 1, 4]  # 지문 예제 출력
    assert [rd["p"] for rd in rounds] == [2, 4, 1, 3, 2, 0, 0]
    assert [rd["c"] for rd in rounds] == [0, 2, 4, 1, 3, 2, 0]
    for n, k in [
        (1, 1),
        (5, 1),
        (6, 6),
        (10, 4),
        (13, 5),
    ]:  # 규칙 자체도 다른 입력으로 대조
        assert [rd["removed"] for rd in run(n, k)] == independent(n, k)
    got = run_post(N, K)
    assert got in (None, order), got
    print("포스트 코드 대조:", "생략" if got is None else f"일치({got})")
    caps = captions(rounds)
    frames = [dict(step=k, caption=cap) for k, cap in enumerate(caps)]
    for f in frames:
        print(f["step"], f["caption"])
    emit_frames(out_dir, "josephus2", make_draw(rounds, order), frames)
    alt = (
        f"N = {N}, K = {K}에서 시작점의 순서 c와 남은 사람 수 m으로 (c + K - 1) mod m번째 사람을 구해 제거하고, "
        f"제거한 사람의 순서를 다음 c로 삼아 제거 순서 {', '.join(map(str, order))}를 얻는 과정"
    )
    block = stepper_block(SLUG, "josephus2", len(frames) - 1, alt)
    p = post_path()
    in_post = p.read_text() if p else None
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
