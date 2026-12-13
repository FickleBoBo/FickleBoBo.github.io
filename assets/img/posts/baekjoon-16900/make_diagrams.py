"""BaekJoon #16900 이름 정하기 포스트 1절의 도식(단계 넘기기)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-16900/`)에 프레임별 SVG를 만든다:
  overlap-{0..3}-{light,dark}.svg   S를 가장 짧은 주기 p칸씩 밀어 K번 겹쳐 놓아 길이 L + p(K - 1)인 문자열을 만드는 과정

입력 선택 이유: `abaab 3`이다(지문 예제가 아니라 직접 고른 입력). 접두사 ab와 접미사 ab가 2칸 겹쳐 실패 함수 마지막 값이 2, p = 5 - 2 = 3이다.
  글자가 a, b로 섞여 있어 겹치는 칸의 글자가 실제로 같다는 것이 보이고, 겹침이 한 칸뿐인 `ada 3`(예제 1)보다 접두사 = 접미사의 모양이 잘 드러난다.
  지문 예제 6(`abcabcabca 3`)은 칸이 16개라 모바일에서 글자가 너무 작아져 쓰지 않았다.
구성: 0) S를 놓고 접두사와 접미사(실패 함수 마지막 값만큼)를 파랑으로 표시, 1) S를 p칸 밀어 두 번째로 놓음(겹치는 칸이 파랑), 2) 한 번 더 밀어 세 번째로 놓음,
  3) 완성된 문자열과 식. 맨 아래 줄은 지금까지 놓은 S들이 이루는 문자열(초록)이다.

값은 손으로 적지 않는다. 실패 함수로 p를 구하고, S를 p칸씩 밀어 놓은 칸마다 글자가 어긋나지 않는지와 만든 문자열이 S를 K번 이상 품는지를 직접 확인한다.
독립 계산(S에 쓰인 글자만으로 길이 1, 2, ...인 문자열을 모두 만들어 S가 K번 이상 나오는 첫 길이를 찾는 완전 탐색)과, 포스트의 C++ 코드를 컴파일해
돌린 출력(지문 예제 6개와 `abaab 3`)과 assert로 대조한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import re
import subprocess
import sys
import tempfile
from itertools import product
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
    emit_frames,
    header,
    rect,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "baekjoon-16900"
S, K = "abaab", 3

CW, CH = 36, 36
CELLS_X = 112
ROW_Y0, ROW_PITCH = 84, 46
HEIGHT = 400
ORD = ["첫 번째", "두 번째", "세 번째", "네 번째", "다섯 번째"]


def failure(s):
    pi = [0] * len(s)
    j = 0
    for i in range(1, len(s)):
        while j > 0 and s[i] != s[j]:
            j = pi[j - 1]
        if s[i] == s[j]:
            j += 1
        pi[i] = j
    return pi


def shortest_period(s):
    return len(s) - failure(s)[-1]


def answer(s, k):
    return len(s) + shortest_period(s) * (k - 1)


def build(s, k, p):
    """S를 p칸씩 밀어 k번 놓는다. 칸마다 글자가 어긋나면 AssertionError."""
    cells = {}
    for t in range(k):
        for i, ch in enumerate(s):
            pos = t * p + i
            assert cells.setdefault(pos, ch) == ch, (s, k, p, pos)
    return "".join(cells[i] for i in range(len(cells)))


def count_occ(t, s):
    return sum(1 for i in range(len(t) - len(s) + 1) if t[i : i + len(s)] == s)


def brute(s, k):
    """독립 계산: s의 글자만으로 만든 모든 문자열 중 s가 k번 이상 나오는 가장 짧은 길이."""
    alpha = sorted(set(s))
    n = len(s)
    while True:
        for tup in product(alpha, repeat=n):
            if count_occ("".join(tup), s) >= k:
                return n
        n += 1


def post_path():
    for q in (REPO / "_posts").glob("baekjoon/*BaekJoon 16900 *.md"):
        return q
    return None


def run_post(cases):
    """포스트 C++ 코드를 컴파일해 돌린 출력. 포스트가 없으면 None."""
    q = post_path()
    if q is None:
        return None
    code = re.search(r"```c\+\+\n(.*?)```", q.read_text(), re.S).group(1)
    with tempfile.TemporaryDirectory() as d:
        src, exe = Path(d) / "a.cpp", Path(d) / "a.out"
        src.write_text(code)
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
        return [
            subprocess.run(
                [str(exe)],
                input=f"{s} {k}\n",
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
            for s, k in cases
        ]


def make_frames(s, k):
    """프레임 목록: 놓은 복사본 수 n(0이면 S 하나만 놓고 접두사·접미사를 표시)과 캡션."""
    p = shortest_period(s)
    b = failure(s)[-1]
    caps = [
        f"접두사 = 접미사 = {s[:b]}(실패 함수 마지막 값 {b}), p = {len(s)} − {b} = {p}"
    ]
    for n in range(2, k + 1):
        caps.append(
            f"{p}칸 밀어 {ORD[n - 1]}로 놓는다. 겹친 칸의 글자가 같고 길이는 {len(s) + p * (n - 1)}"
        )
    caps.append(f"{len(s)} + {p} × ({k} − 1) = {len(s) + p * (k - 1)}")
    return [
        dict(n=min(i + 1, k), final=i == len(caps) - 1, cap=c)
        for i, c in enumerate(caps)
    ]


def make_draw(s, k):
    p = shortest_period(s)
    b = failure(s)[-1]
    last = len(make_frames(s, k)) - 1

    def draw(c, f, solid_bg):
        n = f["n"]
        body = header(c, f'S = "{s}",  K = {k}', f["step"], last)
        # 겹치는 칸: 놓은 복사본 두 개 이상이 같은 열에 놓이는 칸
        cover = {}
        for t in range(n):
            for i in range(len(s)):
                cover.setdefault(t * p + i, []).append(t)
        for t in range(n):
            y = ROW_Y0 + t * ROW_PITCH
            body += text(
                MARGIN, y + CH / 2, ORD[t], c["text"], 14, anchor="start", mono=False
            )
            for i, ch in enumerate(s):
                col = t * p + i
                hot = len(cover[col]) > 1 or (n == 1 and (i < b or i >= len(s) - b))
                if hot:
                    fill, stroke, colr, sw, wt = (
                        c["judge_t"],
                        c["judge"],
                        c["judge"],
                        2.5,
                        W_EMP,
                    )
                else:
                    fill, stroke, colr, sw, wt = (
                        c["tint"],
                        c["text"],
                        c["text"],
                        1.5,
                        W_REG,
                    )
                x = CELLS_X + col * CW
                body += rect(x, y, CW, CH, fill, stroke, sw, rx=6)
                body += text(x + CW / 2, y + CH / 2, ch, colr, 17, weight=wt)
        # 지금까지 놓은 복사본이 이루는 문자열
        t_str = build(s, n, p)
        y = ROW_Y0 + k * ROW_PITCH + 12
        body += text(
            MARGIN,
            y + CH / 2,
            "문자열",
            c["ok"],
            14,
            anchor="start",
            mono=False,
            weight=W_EMP,
        )
        for col, ch in enumerate(t_str):
            x = CELLS_X + col * CW
            body += rect(x, y, CW, CH, c["ok_t"], c["ok"], 2.5, rx=6)
            body += text(x + CW / 2, y + CH / 2, ch, c["ok"], 17, weight=W_EMP)
        cy = y + CH + 40
        body += caption(
            c,
            cy,
            f["cap"],
            c["ok"] if f["final"] else None,
            W_EMP if f["final"] else 500,
        )
        ly = cy + 40
        lx = MARGIN
        for fill, stroke, sw, label in [
            (c["judge_t"], c["judge"], 2.5, "접두사·접미사가 겹치는 칸(같은 글자)"),
            (c["ok_t"], c["ok"], 2.5, "지금까지 만든 문자열"),
        ]:
            body += rect(lx, ly - 9, 18, 18, fill, stroke, sw, rx=4)
            body += text(lx + 26, ly, label, c["text"], 13, anchor="start", mono=False)
            ly += 28
        return svg(CANVAS_W, HEIGHT, body, c)

    return draw


def main(out_dir):
    out_dir = Path(out_dir)
    p = shortest_period(S)
    t = build(S, K, p)
    assert (p, len(t), t) == (3, 11, "abaabaabaab") and count_occ(t, S) >= K
    assert answer(S, K) == brute(S, K) == len(t)
    for s, k in [
        ("ada", 3),
        ("abc", 2),
        ("r", 7),
        ("rr", 5),
        ("aab", 3),
        ("abab", 3),
        ("aaa", 4),
        ("abaab", 4),
    ]:
        assert answer(s, k) == brute(s, k), (s, k)
        assert count_occ(build(s, k, shortest_period(s)), s) >= k
    cases = [
        ("ada", 3),
        ("abc", 2),
        ("r", 7),
        ("rr", 5),
        ("abbababbbbababababba", 2),
        ("abcabcabca", 3),
        (S, K),
    ]
    want = ["7", "6", "7", "6", "36", "16", "11"]
    assert [str(answer(*cs)) for cs in cases] == want
    outs = run_post(cases)
    assert outs is None or outs == want, (outs, want)
    print(
        "포스트 코드 대조:",
        "생략" if outs is None else "일치(지문 예제 6개, abaab 3 → 11)",
    )
    frames = make_frames(S, K)
    for i, f in enumerate(frames):
        f["step"] = i
        print(i, f["cap"])
    emit_frames(out_dir, "overlap", make_draw(S, K), frames)
    alt = (
        f"{S}를 {p}칸씩 밀어 {K}번 겹쳐 놓으며 접두사와 접미사가 같은 {len(S) - p}칸이 겹치고, "
        f"길이 {len(S)} + {p} × ({K} - 1) = {len(t)}인 {t}를 만드는 과정"
    )
    block = stepper_block(SLUG, "overlap", len(frames) - 1, alt)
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
