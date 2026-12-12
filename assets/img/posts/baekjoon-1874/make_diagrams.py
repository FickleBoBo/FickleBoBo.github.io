"""BaekJoon #1874 스택 수열 포스트 1절의 진행 도식(프레임별 SVG) 둘을 만든다.

같은 폴더(`assets/img/posts/baekjoon-1874/`)에 만든다:
  stack-possible-{0..10}-{light,dark}.svg     수열 1 2 5 4 3: push·pop 열 번으로 끝까지 만든다(0이 시작)
  stack-impossible-{0..9}-{light,dark}.svg    수열 1 2 5 3 4: 꺼낼 3이 4 아래에 있어 NO가 된다(0이 시작)
  포스트 1절의 이전·다음 버튼 도식 둘이 읽는다(GIF는 쓰지 않는다).

입력 선택 이유: n = 5에서 앞 세 수(1 2 5)가 같고 뒤 두 수만 바뀐 수열 쌍이다. 두 도식이 5를 꺼낸 같은 장면까지 똑같이 가다가
  `4 3`이면 4를 먼저 꺼내 3이 나오고, `3 4`이면 3이 4 아래에 묻혀 NO가 되는 지점이 바로 보인다.
구성: 위에 만들 수열(꺼낸 수 = 초록, 지금 꺼낼 수 = 파랑), 아래 왼쪽에 스택(맨 위가 위), 오른쪽에 코드의 cur(다음에 넣을 수),
  맨 아래에 연산 기록(+ push, - pop)이다. 한 프레임은 연산 하나(push 하나 또는 pop 하나)이고, 방금 넣은 수는 파랑 윤곽,
  마지막 연산 칸은 파랑으로 채운다. 불가능한 쪽의 마지막 프레임은 꺼낼 수 위에 얹힌 수(4)를 빨강으로, 연산 기록 전체를 회색으로
  바꿔 포스트 마지막 문장("모아 두었다가 끝까지 성공했을 때만 출력")대로 기록을 버림을 보인다.

값은 손으로 적지 않고 포스트 코드와 같은 순서로 실행해 얻는다(while cur <= x: push, 맨 위가 x가 아니면 NO, 아니면 pop).
포스트의 Python 코드를 실제로 돌린 출력(가능: 연산 열 줄, 불가능: NO)과 assert로 대조한다.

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
SLUG = "baekjoon-1874"
POSSIBLE = [1, 2, 5, 4, 3]
IMPOSSIBLE = [1, 2, 5, 3, 4]

SEQ_CW, SEQ_CH, SEQ_PITCH = 44, 44, 52  # 수열 칸
SEQ_Y = 88  # 수열 칸 윗변
BOX_W, BOX_H, BOX_STEP = 64, 36, 40  # 스택 칸
STACK_X, FLOOR = 110, 284  # 스택 가운데 x, 바닥선 y
CAP = 3  # 스택 틀이 담는 칸 수(스택의 최대 크기)
CUR_X = 340  # cur 열 가운데 x
CHIP_W, CHIP_H, CHIP_PITCH = 30, 28, 36  # 연산 기록 칸
CHIP_Y = 352
CAP_Y, HEIGHT = 408, 436


def run(seq):
    """포스트 코드와 같은 순서의 기록. 0번은 시작, 이후는 push·pop·NO 한 번씩. 마지막 기록의 kind가 "no"면 만들 수 없다."""
    stack, cur, ops, done = [], 1, [], 0
    hist = [dict(kind="start", stack=[], cur=1, ops=[], done=0, x=seq[0])]

    def add(kind, v, x):
        hist.append(
            dict(
                kind=kind,
                v=v,
                x=x,
                stack=list(stack),
                cur=cur,
                ops=list(ops),
                done=done,
            )
        )

    for x in seq:
        while cur <= x:
            stack.append(cur)
            cur += 1
            ops.append("+")
            add("push", cur - 1, x)
        if stack[-1] != x:
            add("no", None, x)
            return hist
        stack.pop()
        ops.append("-")
        done += 1
        add("pop", x, seq[done] if done < len(seq) else None)
    return hist


def eul(n):
    """숫자 n 뒤에 붙는 주격 조사(이/가)."""
    return "이" if str(n)[-1] in "013678" else "가"


def captions(hist):
    caps = ["시작: 스택은 비어 있고 cur = 1"]
    last = len(hist) - 1
    for k in range(1, len(hist)):
        h = hist[k]
        if h["kind"] == "push":
            caps.append(f"꺼낼 수 {h['x']}까지 넣어야 한다: {h['v']} push")
        elif h["kind"] == "pop":
            if k == last:
                caps.append(f"{h['v']} pop. 수열을 끝까지 만들었다")
            else:
                caps.append(f"맨 위가 꺼낼 수와 같다: {h['v']} pop")
        else:
            top = h["stack"][-1]
            caps.append(f"꺼낼 수 {h['x']} 위에 {top}{eul(top)} 있어 꺼낼 수 없다. NO")
    return caps


def make_draw(seq, hist):
    last = len(hist) - 1
    n = len(seq)
    x0 = (CANVAS_W - ((n - 1) * SEQ_PITCH + SEQ_CW)) // 2

    def draw(c, f, solid_bg):
        k = f["step"]
        h = hist[k]
        no = h["kind"] == "no"
        body = header(c, "수열 " + " ".join(map(str, seq)), k, last)
        body += text(
            x0, SEQ_Y - 14, "꺼낼 수열", c["muted"], 13, anchor="start", mono=False
        )
        # 만들 수열: 꺼낸 수 = 초록, 지금 꺼낼 수 = 파랑(NO면 빨강)
        for i, v in enumerate(seq):
            x = x0 + i * SEQ_PITCH
            cx, cy = x + SEQ_CW / 2, SEQ_Y + SEQ_CH / 2
            if i < h["done"]:
                body += rect(x, SEQ_Y, SEQ_CW, SEQ_CH, c["ok_t"], c["ok"], 2)
                body += text(cx, cy, v, c["ok"], 22, weight=W_EMP)
            elif i == h["done"] and k > 0:
                tone = "no" if no else "judge"
                body += rect(x, SEQ_Y, SEQ_CW, SEQ_CH, c[tone + "_t"], c[tone], 2.5)
                body += text(cx, cy, v, c[tone], 22, weight=W_EMP)
            else:
                body += rect(x, SEQ_Y, SEQ_CW, SEQ_CH, "none", c["text"], 1.5)
                body += text(cx, cy, v, c["text"], 22, weight=W_REG)
        # 스택
        body += stack_frame(c, STACK_X, FLOOR, CAP, BOX_W, BOX_STEP)
        for j, v in enumerate(h["stack"]):
            y = FLOOR - (j + 1) * BOX_STEP + (BOX_STEP - BOX_H)
            top = j == len(h["stack"]) - 1
            if no and top:
                fill, stroke, col, sw = c["no_t"], c["no"], c["no"], 2.5
            elif h["kind"] == "push" and top:
                fill, stroke, col, sw = "none", c["judge"], c["judge"], 2.5
            else:
                fill, stroke, col, sw = "none", c["text"], c["text"], 1.5
            body += rect(STACK_X - BOX_W / 2, y, BOX_W, BOX_H, fill, stroke, sw)
            body += text(
                STACK_X,
                y + BOX_H / 2,
                v,
                col,
                22,
                weight=W_EMP if col != c["text"] else W_REG,
            )
        body += text(STACK_X, FLOOR + 24, "스택", c["muted"], 13, mono=False)
        # cur
        body += text(CUR_X, 186, "다음에 넣을 수 cur", c["muted"], 13, mono=False)
        body += text(CUR_X, 232, h["cur"], c["text"], 44, weight=W_EMP)
        # 연산 기록
        label = "연산 기록(NO라서 출력하지 않는다)" if no else "연산 기록"
        body += text(16, CHIP_Y - 16, label, c["muted"], 13, anchor="start", mono=False)
        for i, op in enumerate(h["ops"]):
            x = 16 + i * CHIP_PITCH
            newest = i == len(h["ops"]) - 1 and not no and k < last
            end = k == last and not no
            if newest:
                body += rect(
                    x, CHIP_Y, CHIP_W, CHIP_H, c["judge"], c["judge"], 1.5, rx=6
                )
                body += text(
                    x + CHIP_W / 2,
                    CHIP_Y + CHIP_H / 2,
                    op,
                    c["on_color"],
                    20,
                    weight=W_EMP,
                )
            else:
                col = c["dim"] if no else (c["ok"] if end else c["text"])
                body += rect(
                    x,
                    CHIP_Y,
                    CHIP_W,
                    CHIP_H,
                    "none",
                    c["dim"] if no else c["text"],
                    1.5,
                    rx=6,
                )
                body += text(
                    x + CHIP_W / 2, CHIP_Y + CHIP_H / 2, op, col, 20, weight=W_REG
                )
        if k == last and not no:
            col, wt = c["ok"], W_EMP
        elif no:
            col, wt = c["no"], W_EMP
        else:
            col, wt = None, W_REG
        body += caption(c, CAP_Y, f["caption"], col, wt)
        return svg(CANVAS_W, HEIGHT, body, c, solid_bg)

    return draw


def stack_frame(c, cx, floor, cap, box_w, step):
    """스택 틀: 위가 뚫린 ㄷ자(왼쪽 벽, 바닥, 오른쪽 벽). 칸은 바닥에서 위로 쌓이고 cap칸까지 들어간다."""
    x1, x2 = cx - box_w / 2 - 8, cx + box_w / 2 + 8
    top, bot = floor - cap * step - 4, floor + 4
    return (
        f'<path d="M{x1} {top} L{x1} {bot} L{x2} {bot} L{x2} {top}" fill="none" '
        f'stroke="{c["text"]}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def post_path():
    for p in (REPO / "_posts").glob("baekjoon/*BaekJoon 1874 *.md"):
        return p
    return None


def run_post(seq):
    """포스트 Python 코드를 실제로 돌린 출력 줄들. 포스트가 없으면 None."""
    p = post_path()
    if p is None:
        return None
    code = re.search(r"```python\n(.*?)```", p.read_text(), re.S).group(1)
    out = subprocess.run(
        [sys.executable, "-I", "-c", code],
        input=f"{len(seq)}\n" + "\n".join(map(str, seq)) + "\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return out.split()


def main(out_dir):
    out_dir = Path(out_dir)
    hp, hi = run(POSSIBLE), run(IMPOSSIBLE)
    assert len(hp) == 11 and hp[-1]["kind"] == "pop" and hp[-1]["stack"] == []
    assert len(hi) == 10 and hi[-1]["kind"] == "no" and hi[-1]["stack"] == [3, 4]
    assert max(len(h["stack"]) for h in hp + hi) == CAP  # 스택 틀을 세 칸으로 그린다
    gp, gi = run_post(POSSIBLE), run_post(IMPOSSIBLE)
    assert gp in (None, hp[-1]["ops"]) and gi in (None, ["NO"]), (gp, gi)
    print(
        "포스트 코드 대조:", "생략" if gp is None else f"일치({''.join(gp)} / {gi[0]})"
    )
    blocks = []
    for name, seq, hist, tail in (
        ("stack-possible", POSSIBLE, hp, "을 push와 pop만으로 끝까지 만드는 과정"),
        (
            "stack-impossible",
            IMPOSSIBLE,
            hi,
            "를 만들다가 꺼낼 3이 4 아래에 있어 NO가 되는 과정",
        ),
    ):
        caps = captions(hist)
        frames = [dict(step=k, caption=cap) for k, cap in enumerate(caps)]
        for f in frames:
            print(name, f["step"], f["caption"])
        emit_frames(out_dir, name, make_draw(seq, hist), frames)
        alt = f"수열 {' '.join(map(str, seq))}{tail}"
        blocks.append(stepper_block(SLUG, name, len(frames) - 1, alt))
        print("alt:", alt)
    p = post_path()
    in_post = p.read_text() if p else None
    print(
        "포스트 스테퍼 블록 대조:",
        "생략"
        if in_post is None
        else ("일치" if all(b in in_post for b in blocks) else "아직 포스트에 없음"),
    )
    print("→", out_dir)
    return blocks


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT)
