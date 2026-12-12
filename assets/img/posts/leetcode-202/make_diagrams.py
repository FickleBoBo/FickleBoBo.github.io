"""LeetCode #202 Happy Number 포스트 1절(플로이드 사이클 탐지)의 진행 도식(프레임별 SVG)을 만든다.

같은 폴더(`assets/img/posts/leetcode-202/`)에 만든다:
  floyd-happy-{0..4}-{light,dark}.svg     n = 19(예제 1): slow와 fast가 1에서 만나는 네 번의 반복
  floyd-unhappy-{0..7}-{light,dark}.svg   n = 2(예제 2): slow와 fast가 사이클 안의 42에서 만나는 일곱 번의 반복
  포스트 1절의 이전·다음 버튼 도식 둘이 읽는다(GIF는 쓰지 않는다).

입력 선택 이유: 지문의 두 예제다. n = 19는 1에서 만나는 가장 짧은 경우(사이클이 1 하나)이고, n = 2는 꼬리 하나(2)에
  여덟 칸 사이클이 붙은 모양이라 "사이클 안에서 fast가 slow를 따라잡는다"는 글의 근거가 그대로 보인다.
구성: 값 → step(값) 화살표로 수열을 그리고(사이클이면 되돌아오는 화살표), slow·fast 포인터를 노드 곁에 붙인다.
  한 프레임은 코드의 while 한 번(slow 한 칸, fast 두 칸)이다. 불행한 수의 사이클 가운데에는 fast에서 slow까지의
  사이클 거리를 크게 써서, 둘 다 사이클에 든 뒤 한 번마다 1씩 줄어 0이 된다는 글의 근거를 보인다.
색: 구조(노드 윤곽·화살표)는 검정(본문색)이다. slow=파랑 실선 윤곽, fast=주황 실선 윤곽(둘이 한 노드에 있으면 fast가 바깥
  겹윤곽)이고 글자(slow·fast)도 같은 색이라 색만으로 가르지 않는다. ok(초록)=1에서 만남(행복한 수), no(빨강)=1이 아닌 값에서 만남(불행한 수).

값은 손으로 적지 않고 포스트 코드와 같은 순서(slow = n, fast = step(n), 한 번마다 slow 한 칸·fast 두 칸)로 실행해 얻는다.
포스트의 Python 풀이 2를 실제로 돌린 결과(19는 True, 2는 False)와 대조하고, 사이클 거리가 한 번에 정확히 1씩 줄어
0이 되는지 assert한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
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
    W_EMP,
    caption,
    circle,
    emit_frames,
    header,
    line,
    stepper_block,
    svg,
    text,
)

DEFAULT_OUT = HERE.parent
SLUG = "leetcode-202"
NR = 26  # 노드 반지름
NUM = 22  # 노드 숫자 크기
TAG_GAP, TAG_STEP = 42, 18  # 노드 중심에서 첫 포인터 글자까지, 포인터 글자 사이 간격


def step(x):
    return sum(int(d) ** 2 for d in str(x))


def chain(n):
    """n에서 시작해 값이 처음 되풀이될 때까지의 수열과, 되풀이된 값이 수열에서 처음 나온 위치."""
    seq, seen = [n], {n: 0}
    while step(seq[-1]) not in seen:
        seen[step(seq[-1])] = len(seq)
        seq.append(step(seq[-1]))
    return seq, seen[step(seq[-1])]


def run(n):
    """포스트 코드와 같은 순서의 (slow, fast) 기록. 첫 원소가 시작, 마지막이 만난 순간."""
    slow, fast = n, step(n)
    hist = [(slow, fast)]
    while slow != fast:
        slow = step(slow)
        fast = step(step(fast))
        hist.append((slow, fast))
    return hist


def arrow(c, p, q, color, sw=2):
    """p에서 q로 가는 화살표. 양 끝은 노드 반지름만큼 줄인다."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    x1, y1 = p[0] + ux * (NR + 2), p[1] + uy * (NR + 2)
    x2, y2 = q[0] - ux * (NR + 3), q[1] - uy * (NR + 3)
    head = (
        f'<path d="M{x2:.1f} {y2:.1f} l{-ux * 11 - uy * 6:.1f} {-uy * 11 + ux * 6:.1f} '
        f'l{uy * 12:.1f} {-ux * 12:.1f} z" fill="{color}"/>'
    )
    return line(x1, y1, x2 - ux * 6, y2 - uy * 6, color, sw) + head


def self_loop(c, p, color, sw=2):
    """노드 위쪽에서 돌아 같은 노드로 들어오는 화살표(자기 자신으로 돌아오는 값)."""
    x, y = p
    top = y - NR
    return (
        f'<path d="M{x - 9} {top - 1} C{x - 34} {top - 46} {x + 34} {top - 46} {x + 9} {top - 5}" '
        f'fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>'
        f'<path d="M{x + 9} {top - 1} l-2.5 -9 l-7.5 6 z" fill="{color}"/>'
    )


def ring(x, y, r, color, sw, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{color}" stroke-width="{sw}"{d}/>'


def node(c, p, v, slow_here, fast_here, result=None):
    """값 v를 담은 노드. slow는 파랑 실선 윤곽, fast는 주황 실선 윤곽(한 노드에 둘이면 fast가 바깥 겹윤곽).
    만난 노드(result="ok"/"no")는 결과 색으로 채우고 바깥 겹윤곽은 없다(두 포인터는 노드 아래 글자로 구분)."""
    x, y = p
    any_ptr = slow_here or fast_here
    if result:
        out = circle(x, y, NR, c[result + "_t"], c[result], 2.5)
        return out + text(x, y, v, c[result], NUM, weight=W_EMP)
    if slow_here:
        out = ring(x, y, NR, c["judge"], 3)
        if fast_here:
            out += ring(x, y, NR + 6, c["orange"], 3)
    elif fast_here:
        out = ring(x, y, NR, c["orange"], 3)
    else:
        out = ring(x, y, NR, c["text"], 1.5)
    return out + text(x, y, v, c["text"], NUM, weight=W_EMP if any_ptr else 500)


def tags(c, p, direction, names):
    """노드 곁 포인터 글자. 같은 노드에 둘이면 바깥쪽으로 쌓는다(fast를 안쪽에, slow를 바깥쪽에)."""
    out = ""
    ux, uy = direction
    n = math.hypot(ux, uy)
    ux, uy = ux / n, uy / n
    for i, name in enumerate(names):
        d = TAG_GAP + i * TAG_STEP
        col = c["judge"] if name == "slow" else c["orange"]
        out += text(
            p[0] + ux * d, p[1] + uy * d, name, col, 13, mono=False, weight=W_EMP
        )
    return out


def ptr_names(slow_here, fast_here):
    """같은 노드에 둘이 있어도 같은 순서로 쌓는다: 안쪽 fast, 바깥쪽 slow."""
    return [n for n, here in (("fast", fast_here), ("slow", slow_here)) if here]


# ── 예제 1: n = 19 (행복한 수), 가로 사슬 ──
def layout_happy(seq):
    xs = [64 + k * 108 for k in range(len(seq))]
    return [(x, 170) for x in xs]


def make_draw_happy(seq, hist):
    pos = layout_happy(seq)
    last = len(hist) - 1

    def draw(c, f, solid_bg):
        k = f["step"]
        s, fa = hist[k]
        body = header(c, "n = 19", k, last)
        for i in range(len(seq) - 1):
            body += arrow(c, pos[i], pos[i + 1], c["text"])
        body += self_loop(c, pos[-1], c["text"])
        for i, v in enumerate(seq):
            sh, fh = (v == s), (v == fa)
            result = "ok" if (k == last and v == s) else None
            body += node(c, pos[i], v, sh, fh, result)
            body += tags(c, pos[i], (0, 1), ptr_names(sh, fh))
        body += caption(
            c,
            272,
            f["caption"],
            c["ok"] if k == last else None,
            700 if k == last else 500,
        )
        return svg(CANVAS_W, 296, body, c, solid_bg)

    return draw


# ── 예제 2: n = 2 (불행한 수), 꼬리 하나와 사이클 ──
RING_C, RING_R = (350, 238), 108


def layout_unhappy(seq, start):
    """꼬리(사이클 밖 앞부분)는 왼쪽 한 줄, 사이클은 시계 방향 원. 사이클의 첫 노드는 9시 방향."""
    cyc = seq[start:]
    pos = {}
    tails = seq[:start]
    for i, v in enumerate(tails):
        pos[v] = (RING_C[0] - RING_R - 150 + i * 0, RING_C[1])
    outs = {v: (0, -1) for v in tails}
    for i, v in enumerate(cyc):
        th = math.pi + i * 2 * math.pi / len(cyc)
        pos[v] = (RING_C[0] + RING_R * math.cos(th), RING_C[1] + RING_R * math.sin(th))
        outs[v] = (math.cos(th), math.sin(th))
    outs[cyc[0]] = (-0.8, 0.6)  # 꼬리에서 들어오는 화살표를 피해 왼쪽 아래로
    return pos, outs, cyc


def make_draw_unhappy(seq, start, hist):
    pos, outs, cyc = layout_unhappy(seq, start)
    last = len(hist) - 1
    L = len(cyc)

    def dist(s, fa):
        """fast에서 진행 방향으로 slow까지의 사이클 거리. 둘 중 하나라도 사이클 밖이면 None."""
        if s not in cyc or fa not in cyc:
            return None
        return (cyc.index(s) - cyc.index(fa)) % L

    def draw(c, f, solid_bg):
        k = f["step"]
        s, fa = hist[k]
        body = header(c, "n = 2", k, last)
        for i in range(start):
            body += arrow(c, pos[seq[i]], pos[seq[i + 1]], c["text"])
        for i in range(L):
            body += arrow(c, pos[cyc[i]], pos[cyc[(i + 1) % L]], c["text"])
        for v in seq[:start] + cyc:
            sh, fh = (v == s), (v == fa)
            result = "no" if (k == last and v == s) else None
            body += node(c, pos[v], v, sh, fh, result)
            body += tags(c, pos[v], outs[v], ptr_names(sh, fh))
        # 사이클 가운데: fast에서 slow까지의 거리
        cx, cy = RING_C
        dd = dist(s, fa)
        if dd is None:
            body += text(cx, cy - 8, "slow가 아직", c["muted"], 13, mono=False)
            body += text(cx, cy + 10, "사이클 밖", c["muted"], 13, mono=False)
        else:
            body += text(cx, cy - 36, "fast에서 slow까지", c["muted"], 13, mono=False)
            body += text(
                cx, cy + 4, dd, c["no"] if k == last else c["text"], 40, weight=W_EMP
            )
            body += text(cx, cy + 40, "칸", c["muted"], 13, mono=False)
        body += caption(
            c,
            440,
            f["caption"],
            c["no"] if k == last else None,
            700 if k == last else 500,
        )
        return svg(CANVAS_W, 464, body, c, solid_bg)

    return draw, dist


def captions_happy(hist):
    caps = [f"시작: slow = {hist[0][0]}, fast = step({hist[0][0]}) = {hist[0][1]}"]
    for k in range(1, len(hist) - 1):
        caps.append(f"slow는 한 칸({hist[k][0]}), fast는 두 칸({hist[k][1]})")
    caps.append(f"둘 다 {hist[-1][0]}에서 만났다. 1이라 행복한 수")
    return caps


def captions_unhappy(hist, dist):
    caps = [f"시작: slow = {hist[0][0]}, fast = step({hist[0][0]}) = {hist[0][1]}"]
    for k in range(1, len(hist) - 1):
        d = dist(*hist[k])
        if k == 1:
            caps.append(f"slow도 사이클에 들어섰다. 거리 {d}칸")
        else:
            caps.append(f"slow {hist[k][0]}, fast {hist[k][1]}. 거리가 1 줄어 {d}칸")
    caps.append(f"둘 다 {hist[-1][0]}에서 만났다. 1이 아니라 불행한 수")
    return caps


def to_frames(caps):
    return [
        dict(step=k, caption=cap, final=k == len(caps) - 1)
        for k, cap in enumerate(caps)
    ]


def post_path():
    for p in (REPO / "_posts").glob("leetcode/*LeetCode 202*.md"):
        return p
    return None


def post_is_happy():
    """포스트의 Python 풀이 2를 실제로 돌려 isHappy 함수를 얻는다. 포스트가 없으면 None."""
    p = post_path()
    if p is None:
        return None
    blocks = re.findall(r"```python\n(.*?)```", p.read_text(), re.S)
    code = next(b for b in blocks if "slow" in b)
    ns = {}
    exec(code, ns)
    return ns["Solution"]().isHappy


def alt_happy(seq, hist):
    return (
        f"n = 19에서 수열 {', '.join(map(str, seq))}(1은 자기 자신으로 돌아온다)을 따라 slow와 fast가 "
        f"{len(hist) - 1}번째 반복에 {hist[-1][0]}에서 만나 행복한 수로 확인되는 과정"
    )


def alt_unhappy(seq, start, hist, dists):
    cyc = ", ".join(map(str, seq[start:]))
    return (
        f"n = 2에서 시작해 사이클({cyc})에 들어가고, slow와 fast가 {len(hist) - 1}번째 반복에 "
        f"{hist[-1][0]}에서 만나 1이 아니라 불행한 수로 확인되며, 사이클 안의 fast에서 slow까지 거리가 "
        f"{dists[0]}에서 {dists[-1]}까지 한 번에 1씩 줄어드는 과정"
    )


def main(out_dir):
    out_dir = Path(out_dir)
    # 예제 1
    seq_h, _ = chain(19)
    hist_h = run(19)
    assert seq_h == [19, 82, 68, 100, 1] and step(1) == 1
    assert hist_h[-1] == (1, 1) and len(hist_h) - 1 == 4
    # 예제 2
    seq_u, start_u = chain(2)
    hist_u = run(2)
    assert seq_u == [2, 4, 16, 37, 58, 89, 145, 42, 20] and start_u == 1
    assert hist_u[-1] == (42, 42) and len(hist_u) - 1 == 7
    draw_u, dist = make_draw_unhappy(seq_u, start_u, hist_u)
    dists = [dist(*h) for h in hist_u]
    assert dists[0] is None and dists[1:] == [6, 5, 4, 3, 2, 1, 0], dists
    # 포스트 코드 대조
    f = post_is_happy()
    assert f is None or (f(19) is True and f(2) is False)
    print("포스트 코드 대조:", "생략" if f is None else "일치(19 → True, 2 → False)")
    frames_h = to_frames(captions_happy(hist_h))
    frames_u = to_frames(captions_unhappy(hist_u, dist))
    for fr in frames_h + frames_u:
        print(fr["step"], fr["caption"])
    emit_frames(out_dir, "floyd-happy", make_draw_happy(seq_h, hist_h), frames_h)
    emit_frames(out_dir, "floyd-unhappy", draw_u, frames_u)
    # 포스트의 이전·다음 버튼 도식 HTML과 alt는 같은 값으로 만든 것과 대조한다
    ah = alt_happy(seq_h, hist_h)
    au = alt_unhappy(seq_u, start_u, hist_u, dists[1:])
    blocks = [
        stepper_block(SLUG, "floyd-happy", len(frames_h) - 1, ah),
        stepper_block(SLUG, "floyd-unhappy", len(frames_u) - 1, au),
    ]
    p = post_path()
    in_post = p.read_text() if p else None
    print("alt:", ah, "|", au)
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
