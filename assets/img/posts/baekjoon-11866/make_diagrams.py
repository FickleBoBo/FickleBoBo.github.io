"""BaekJoon #11866 요세푸스 문제 0 포스트 1절의 진행 도식(프레임별 SVG)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-11866/`)에 만든다:
  josephus-{0..7}-{light,dark}.svg   N = 7, K = 3에서 큐로 제거 순서를 얻는 과정(0이 시작, 한 프레임이 한 차례)
  포스트 1절의 이전·다음 버튼 도식이 읽는다(GIF는 쓰지 않는다).

입력 선택 이유: 지문 예제(7 3)다. 일곱 명이 한 차례씩 제거되며 제거 순서가 <3, 6, 2, 7, 5, 1, 4>로 한 바퀴를 넘어 돌고,
  남은 사람이 둘·하나로 K = 3보다 적어지는 마지막 두 차례에서 글의 "큐가 한 바퀴 이상 돌 뿐이다"가 그대로 나온다.
구성: 한 프레임은 코드의 while 한 번(rotate 후 popleft)이라 큐 두 줄을 위아래로 둔다. 위 줄은 차례가 시작할 때의 큐, 아래 줄은
  끝난 뒤의 큐다(왼쪽이 맨 앞). 위 줄에서 파랑 윤곽은 뒤로 돌아가는 앞 K - 1명, 빨강은 제거되는 사람이고, 아래 줄에서 파랑 윤곽은
  뒤로 돌아간 사람이 간 자리다. 남은 사람이 K - 1명 이하면 같은 동작이 한 바퀴 이상 돌아 제자리가 되므로(rotate는 남은 수로 나눈
  나머지만큼만 실제로 옮긴다) 파랑 없이 "돌려도 제자리"로 쓰고 맨 앞이 제거된다. 맨 아래에 제거 순서가 하나씩 쌓인다.

값은 손으로 적지 않고 포스트 코드와 같은 순서(deque.rotate(-(K - 1)), popleft)로 실행해 얻는다. 포스트의 Python 코드를 실제로 돌린
출력과, 리스트 인덱스로 따로 푼 독립 계산(idx = (idx + K - 1) % 남은 수)을 모두 assert로 대조한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import re
import subprocess
import sys
from collections import deque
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
SLUG = "baekjoon-11866"
N, K = 7, 3

NR, PITCH = 24, 64  # 사람 반지름, 사람 사이 간격
X0 = 96  # 첫 사람 가운데 x
ROW1_Y, ROW2_Y = 128, 238
OUT_LABEL_Y, OUT_Y = 296, 322
LEGEND_Y = 364
CAP_Y, HEIGHT = 406, 434


def run(n, k):
    """포스트 코드와 같은 순서의 차례 기록. 한 차례 = rotate(-(k - 1)) 뒤 popleft."""
    q = deque(range(1, n + 1))
    rounds = []
    while q:
        before = list(q)
        m = len(before)
        r = (k - 1) % m  # rotate가 실제로 옮기는 수
        q.rotate(-(k - 1))
        removed = q.popleft()
        after = list(q)
        assert removed == before[r] and after == before[r + 1 :] + before[:r]
        rounds.append(dict(before=before, r=r, removed=removed, after=after))
    return rounds


def independent(n, k):
    """따로 푼 계산: 리스트에서 (idx + k - 1) % 남은 수번째를 빼 간다."""
    people, idx, out = list(range(1, n + 1)), 0, []
    while people:
        idx = (idx + k - 1) % len(people)
        out.append(people.pop(idx))
    return out


def captions(rounds):
    caps = [f"시작: {N}명이 줄을 서 있다. K = {K}"]
    last = len(rounds)
    for i, rd in enumerate(rounds, 1):
        if i == last:
            caps.append(f"{rd['removed']} 제거. 큐가 비어 제거 순서가 완성됐다")
        elif rd["r"] == 0:
            caps.append(f"{K - 1}번 돌려도 제자리, 맨 앞 {rd['removed']} 제거")
        else:
            caps.append(f"앞 {rd['r']}명을 뒤로 돌리고 맨 앞 {rd['removed']} 제거")
    return caps


def queue_frame(c, y):
    """큐 틀: 양끝(앞·뒤)이 뚫린 두 줄(위·아래 벽). 사람은 이 안에서 왼쪽(맨 앞)부터 선다. N명이 들어가는 길이다."""
    x1, x2 = X0 - NR - 14, X0 + (N - 1) * PITCH + NR + 14
    out = ""
    for yy in (y - NR - 8, y + NR + 8):
        out += (
            f'<path d="M{x1} {yy} L{x2} {yy}" fill="none" stroke="{c["text"]}" '
            f'stroke-width="2.5" stroke-linecap="round"/>'
        )
    return out


def person(c, x, y, v, tone):
    """tone: None 보통, "move" 뒤로 돌린 사람(파랑 윤곽), "remove" 제거되는 사람(빨강 채움)."""
    if tone == "move":
        return circle(x, y, NR, "none", c["judge"], 3) + text(
            x, y, v, c["judge"], 20, weight=W_EMP
        )
    if tone == "remove":
        return circle(x, y, NR, c["no_t"], c["no"], 2.5) + text(
            x, y, v, c["no"], 20, weight=W_EMP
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
            row1, r, row2, removed = list(range(1, N + 1)), 0, None, None
        else:
            rd = rounds[k - 1]
            row1, r, row2, removed = rd["before"], rd["r"], rd["after"], rd["removed"]
        # 위 줄: 차례가 시작할 때의 큐
        body += queue_frame(c, ROW1_Y)
        body += text(
            MARGIN,
            ROW1_Y - 54,
            "큐: 이번 차례 시작",
            c["muted"],
            13,
            anchor="start",
            mono=False,
        )
        body += text(
            MARGIN, ROW1_Y, "맨 앞", c["muted"], 13, anchor="start", mono=False
        )
        for i, v in enumerate(row1):
            tone = None
            if k > 0:
                tone = "move" if i < r else ("remove" if i == r else None)
            body += person(c, X0 + i * PITCH, ROW1_Y, v, tone)
        # 아래 줄: 끝난 뒤의 큐(뒤로 돌아간 사람은 파랑 윤곽 그대로)
        if row2 is not None:
            body += queue_frame(c, ROW2_Y)
            body += text(
                MARGIN,
                ROW2_Y - 54,
                "큐: 이번 차례가 끝난 뒤",
                c["muted"],
                13,
                anchor="start",
                mono=False,
            )
            if row2:
                body += text(
                    MARGIN, ROW2_Y, "맨 앞", c["muted"], 13, anchor="start", mono=False
                )
            else:
                body += text(
                    X0 - NR, ROW2_Y, "빈 큐", c["muted"], 15, anchor="start", mono=False
                )
            for i, v in enumerate(row2):
                tone = "move" if i >= len(row2) - r else None
                body += person(c, X0 + i * PITCH, ROW2_Y, v, tone)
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
            "뒤로 돌아가는 사람",
            c["text"],
            13,
            anchor="start",
            mono=False,
        )
        lx2 = lx + 190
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
    for p in (REPO / "_posts").glob("baekjoon/*BaekJoon 11866 *.md"):
        return p
    return None


def run_post(n, k):
    """포스트 Python 코드를 실제로 돌려 얻은 제거 순서. 포스트가 없으면 None."""
    p = post_path()
    if p is None:
        return None
    code = re.search(r"```python\n(.*?)```", p.read_text(), re.S).group(1)
    out = subprocess.run(
        [sys.executable, "-I", "-c", code],
        input=f"{n} {k}\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return [int(x) for x in out[1:-1].split(", ")]


def main(out_dir):
    out_dir = Path(out_dir)
    rounds = run(N, K)
    order = [rd["removed"] for rd in rounds]
    assert order == independent(N, K) == [3, 6, 2, 7, 5, 1, 4]
    assert [rd["r"] for rd in rounds] == [2, 2, 2, 2, 2, 0, 0]
    got = run_post(N, K)
    assert got in (None, order), got
    print("포스트 코드 대조:", "생략" if got is None else f"일치({got})")
    caps = captions(rounds)
    frames = [dict(step=k, caption=cap) for k, cap in enumerate(caps)]
    for f in frames:
        print(f["step"], f["caption"])
    emit_frames(out_dir, "josephus", make_draw(rounds, order), frames)
    alt = (
        f"N = {N}, K = {K}에서 큐 앞의 {K - 1}명을 뒤로 돌리고 맨 앞 사람을 제거하는 일을 큐가 빌 때까지 반복해 "
        f"제거 순서 {', '.join(map(str, order))}를 얻는 과정"
    )
    block = stepper_block(SLUG, "josephus", len(frames) - 1, alt)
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
