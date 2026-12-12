"""BaekJoon #10799 쇠막대기 포스트 1절의 진행 도식(프레임별 SVG)을 만든다.

같은 폴더(`assets/img/posts/baekjoon-10799/`)에 만든다:
  sticks-{0..13}-{light,dark}.svg   지문 예제 2의 괄호열을 왼쪽부터 읽으며 막대가 잘려 조각이 쌓이는 과정(0이 시작)
  포스트 1절의 이전·다음 버튼 도식이 읽는다(GIF는 쓰지 않는다).

입력 선택 이유: 지문 예제 입력 2다(`(((()(()()))(())()))(()())`, 정답 24). 막대 여섯과 레이저 일곱에 막대가 네 겹까지
  포개져, 레이저가 자르는 막대 수가 3, 4, 4, 3, 2, 1, 1로 달라지는 장면이 다 나온다.
구성: 위에서부터 (1) 괄호열(지금 사건의 글자 = 파랑, 이미 읽은 글자 = 회색), (2) 막대와 레이저의 실제 모양(막대는 가로 띠로
  바깥 막대 위에 안쪽 막대가 얹히고, 레이저는 위에서 내려오는 세로선), (3) 스택과 조각 수다. 막대는 레이저가 닿는 곳마다 조각으로
  나뉘고, 조각은 지금 만들어지는 중(파랑 채움)이다가 레이저나 막대 끝으로 닫히면 완성(초록 채움)이 된다. 코드가 더하는 수가
  곧 이번에 완성되는 조각 수라서, 모든 프레임에서 완성된 조각 수 = 코드의 cnt가 된다(assert로 확인한다).
  한 프레임은 사건 하나(레이저 하나 또는 막대 끝 하나)이고, 그 사이의 여는 괄호는 스택에 쌓이기만 하므로 캡션과 스택 칸으로 보인다.
  사건이 열세 개라 프레임이 14개(시작 포함)다.

값은 손으로 적지 않고 포스트 코드와 같은 순서로 실행해 얻는다. 포스트의 Python 코드를 실제로 돌린 결과(예제 1은 17, 예제 2는 24),
괄호 짝으로 막대와 레이저를 따로 가려 막대마다 (자르는 레이저 수 + 1)을 더한 독립 계산, 프레임마다 완성 조각 수 = cnt를 assert로 대조한다.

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
    line,
    rect,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "baekjoon-10799"
EXAMPLE_1, ANSWER_1 = "()(((()())(())()))(())", 17
S, ANSWER = "(((()(()()))(())()))(()())", 24  # 지문 예제 입력 2와 출력 2

W = 20  # 괄호열 한 글자 폭
X0 = (CANVAS_W - len(S) * W) // 2
STR_Y = 62  # 괄호열 칸 윗변
STR_H = 26
BAR_H, BAR_PITCH = 18, 22  # 막대 띠 높이, 겹침 간격
LEVELS = 4  # 가장 많이 포개진 막대 수
BEAM_TOP = 108  # 레이저 윗끝 y
BASE_Y = BEAM_TOP + 10 + LEVELS * BAR_PITCH  # 가장 아래 막대 띠의 아랫변
BEAM_BOT = BASE_Y + 10
BOX_W, BOX_H, BOX_STEP = 44, 26, 30  # 스택 칸
STACK_X, FLOOR = 76, 372  # 스택 가운데 x, 바닥선 y
CAP = 4  # 스택 틀이 담는 칸 수(사건 직후 스택의 최대 크기)
INFO_SIZE_X, INFO_TOTAL_X = 250, 410  # 스택 크기·조각 수 열 가운데 x
INFO_Y = 330
CAP_Y, HEIGHT = 426, 454


def run(s):
    """포스트 코드와 같은 순서의 기록. 0번은 시작, 이후는 글자 하나씩(i = 글자 번호)."""
    stack, cnt, prv = [], 0, ""
    hist = [dict(i=-1, stack=[], cnt=0, delta=0, kind="start")]
    for i, ch in enumerate(s):
        if ch == "(":
            stack.append(ch)
            kind, delta = "push", 0
        elif prv == "(":
            stack.pop()
            kind, delta = "laser", len(stack)
        else:
            stack.pop()
            kind, delta = "stick", 1
        cnt += delta
        prv = ch
        hist.append(dict(i=i, stack=list(stack), cnt=cnt, delta=delta, kind=kind))
    return hist


def events_of(s):
    """사건(레이저·막대 끝)만 모은 기록. 0번은 시작. 사이의 여는 괄호는 스택에만 쌓인다."""
    hist = run(s)
    return [hist[0]] + [h for h in hist if h["kind"] in ("laser", "stick")]


def geometry(s):
    """괄호 짝에서 막대와 레이저를 가른다. 막대마다 (여는 글자, 닫는 글자, 겹침 단계, 자르는 레이저 글자 번호들)."""
    stk, pairs = [], []
    for i, ch in enumerate(s):
        if ch == "(":
            stk.append(i)
        else:
            pairs.append((stk.pop(), i))
    lasers = sorted(a for a, b in pairs if b == a + 1)  # 레이저의 여는 글자 번호
    sticks = sorted((a, b) for a, b in pairs if b != a + 1)
    out = []
    for a, b in sticks:
        level = sum(1 for p, q in sticks if p < a and q > b)
        cuts = [j for j in lasers if a < j and j + 1 < b]
        out.append(dict(a=a, b=b, level=level, cuts=cuts))
    return lasers, out


def pieces_independent(s):
    _, sticks = geometry(s)
    return sum(len(st["cuts"]) + 1 for st in sticks)


def segments(st):
    """막대 하나의 조각 목록: (왼쪽 x, 오른쪽 x, 시작 글자 번호, 닫히는 글자 번호)."""
    out = []
    left_x, start = X0 + st["a"] * W + 2, st["a"]
    for j in st["cuts"]:
        out.append((left_x, X0 + (j + 1) * W - 2, start, j + 1))
        left_x, start = X0 + (j + 1) * W + 2, j + 1
    out.append((left_x, X0 + (st["b"] + 1) * W - 2, start, st["b"]))
    return out


def captions(ev):
    caps = ["시작: 막대 6개와 레이저 7개, 스택과 조각은 비어 있다"]
    last = len(ev) - 1
    for k in range(1, len(ev)):
        h = ev[k]
        if h["kind"] == "laser":
            caps.append(
                f"레이저가 막대 {h['delta']}개를 자른다. 남은 {h['delta']}개를 더한다"
            )
        elif k == last:
            caps.append(f"마지막 막대 끝이다. 1을 더해 조각 {h['cnt']}개")
        else:
            caps.append("막대 끝이다. 마지막 조각 1개를 더한다")
    return caps


def make_draw(ev):
    last = len(ev) - 1
    lasers, sticks = geometry(S)
    assert max(st["level"] for st in sticks) + 1 == LEVELS

    def draw(c, f, solid_bg):
        k = f["step"]
        h = ev[k]
        cur = h["i"]  # 지금까지 읽은 마지막 글자 번호
        ev_chars = {cur, cur - 1} if h["kind"] == "laser" else {cur}
        body = header(c, "예제 입력 2", k, last)
        # (1) 괄호열
        for i, ch in enumerate(S):
            x = X0 + i * W
            if k > 0 and i in ev_chars:
                body += rect(x, STR_Y, W, STR_H, c["judge"], c["judge"], 1, rx=4)
                body += text(
                    x + W / 2, STR_Y + STR_H / 2, ch, c["on_color"], 17, weight=W_EMP
                )
            else:
                col = c["dim"] if i <= cur else c["text"]
                body += text(x + W / 2, STR_Y + STR_H / 2, ch, col, 17, weight=W_REG)
        # (2) 막대와 레이저
        done_pieces = 0
        for st in sticks:
            y = BASE_Y - (st["level"] + 1) * BAR_PITCH + (BAR_PITCH - BAR_H)
            for x1, x2, start, close in segments(st):
                if close <= cur:
                    fill, stroke, sw = c["ok_t"], c["ok"], 2
                    done_pieces += 1
                elif start <= cur:
                    fill, stroke, sw = c["judge_t"], c["judge"], 2
                else:
                    fill, stroke, sw = "none", c["text"], 1.5
                body += rect(x1, y, x2 - x1, BAR_H, fill, stroke, sw, rx=4)
        assert done_pieces == h["cnt"], (k, done_pieces, h["cnt"])
        for j in lasers:
            x = X0 + (j + 1) * W
            now = k > 0 and h["kind"] == "laser" and cur == j + 1
            col, sw = (c["judge"], 3.5) if now else (c["text"], 1.5)
            body += line(x, BEAM_TOP, x, BEAM_BOT - 6, col, sw)
            body += f'<path d="M{x} {BEAM_BOT} l-5 -9 h10 z" fill="{col}"/>'
        # (3) 스택과 조각 수
        body += stack_frame(c, STACK_X, FLOOR, CAP, BOX_W, BOX_STEP)
        for j, ch in enumerate(h["stack"]):
            y = FLOOR - (j + 1) * BOX_STEP + (BOX_STEP - BOX_H)
            body += rect(STACK_X - BOX_W / 2, y, BOX_W, BOX_H, "none", c["text"], 1.5)
            body += text(STACK_X, y + BOX_H / 2, ch, c["text"], 20, weight=W_REG)
        body += text(STACK_X, FLOOR + 24, "스택", c["muted"], 13, mono=False)
        size_color = c["ok"] if h["kind"] == "laser" else c["text"]
        body += text(INFO_SIZE_X, INFO_Y - 40, "스택 크기", c["muted"], 13, mono=False)
        body += text(INFO_SIZE_X, INFO_Y, len(h["stack"]), size_color, 44, weight=W_EMP)
        body += text(
            INFO_TOTAL_X, INFO_Y - 40, "완성된 조각", c["muted"], 13, mono=False
        )
        total_color = c["ok"] if k == last else c["text"]
        body += text(INFO_TOTAL_X, INFO_Y, h["cnt"], total_color, 44, weight=W_EMP)
        if h["delta"]:
            body += text(
                INFO_TOTAL_X, INFO_Y + 44, f"+{h['delta']}", c["ok"], 24, weight=W_EMP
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


def stack_frame(c, cx, floor, cap, box_w, step):
    """스택 틀: 위가 뚫린 ㄷ자(왼쪽 벽, 바닥, 오른쪽 벽). 칸은 바닥에서 위로 쌓이고 cap칸까지 들어간다."""
    x1, x2 = cx - box_w / 2 - 8, cx + box_w / 2 + 8
    top, bot = floor - cap * step - 4, floor + 4
    return (
        f'<path d="M{x1} {top} L{x1} {bot} L{x2} {bot} L{x2} {top}" fill="none" '
        f'stroke="{c["text"]}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def post_path():
    for p in (REPO / "_posts").glob("baekjoon/*BaekJoon 10799 *.md"):
        return p
    return None


def run_post(s):
    """포스트 Python 코드를 실제로 돌려 얻은 조각 수. 포스트가 없으면 None."""
    p = post_path()
    if p is None:
        return None
    code = re.search(r"```python\n(.*?)```", p.read_text(), re.S).group(1)
    out = subprocess.run(
        [sys.executable, "-I", "-c", code],
        input=s + "\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return int(out)


def main(out_dir):
    out_dir = Path(out_dir)
    for s, ans in ((EXAMPLE_1, ANSWER_1), (S, ANSWER)):
        assert run(s)[-1]["cnt"] == pieces_independent(s) == ans, s
        got = run_post(s)
        assert got in (None, ans), (s, got)
    print(
        "포스트 코드 대조:",
        "생략"
        if run_post(S) is None
        else f"일치(예제 1 → {ANSWER_1}, 예제 2 → {ANSWER})",
    )
    ev = events_of(S)
    assert max(len(h["stack"]) for h in ev) == CAP
    assert len(ev) == 14 and ev[-1]["stack"] == [] and ev[-1]["kind"] == "stick"
    lasers, sticks = geometry(S)
    assert (len(sticks), len(lasers)) == (6, 7)
    caps = captions(ev)
    frames = [dict(step=k, caption=cap) for k, cap in enumerate(caps)]
    for f in frames:
        print(f["step"], f["caption"])
    emit_frames(out_dir, "sticks", make_draw(ev), frames)
    alt = (
        f"예제 2의 괄호열 {S}를 왼쪽부터 읽으며 레이저가 자르는 막대 수와 막대 끝의 마지막 조각 1개를 더해 "
        f"조각 {ANSWER}개를 세는 과정"
    )
    block = stepper_block(SLUG, "sticks", len(frames) - 1, alt)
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
