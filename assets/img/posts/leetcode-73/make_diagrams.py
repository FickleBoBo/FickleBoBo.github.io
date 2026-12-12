"""LeetCode #73 Set Matrix Zeroes 포스트 1절(첫 행·열 재사용)의 진행 도식(프레임별 SVG)을 만든다.

같은 폴더(`assets/img/posts/leetcode-73/`)에 만든다:
  first-rowcol-{0..8}-{light,dark}.svg   6×6 행렬에서 첫 행·열을 표시 칸으로 쓰는 전 과정(여덟 단계)을 프레임마다 낸 SVG.
                                         포스트 1절의 이전·다음 버튼 도식이 읽는다(GIF는 쓰지 않는다).

입력 선택 이유: 첫 행에도 0(0행 3열), 첫 열에도 0(2행 0열), 안쪽에도 0(1행 2열, 4행 4열)이 있어 풀이의 모든 분기
  (firstRowHas0·firstColHas0가 둘 다 true, 안쪽 0이 첫 행·열에 표시를 남김, 안쪽 0이 둘이라 표시가 여러 개)가 나오고,
  모든 칸이 0이 되지 않고 1이 네 개 남는 크기다.
단계: 시작 → 첫 열 훑기 → 첫 행 훑기 → 안쪽 0마다 표시 남기기(0마다 한 프레임) → 표시된 행의 안쪽 0으로 → 표시된 열의
  안쪽 0으로(코드는 한 번의 반복문이지만 원인별로 나눠 보인다. 겹친 칸은 두 단계에서 모두 강조한다) → 첫 열 0으로 → 첫 행 0으로. 첫 행·열을 마지막에 처리하는 순서는 코드와 같다.
구성: 표(칸마다 상자). 표시 칸(첫 행·열)은 안쪽과 굵은 선으로 가르고 "열 표시"·"행 표시"로 적는다.
색: judge(파랑 상자)=지금 찾은 0, no(빨강)=코드가 0을 쓴 칸(이번 단계에 쓴 칸은 옅은 빨강 상자, 앞서 쓴 칸은 빨간 글자).
  원래 0이던 칸도 코드가 다시 0을 쓰므로 똑같이 빨강이다(에라토스테네스의 체의 이미 지워진 수와 같은 기준).
  ok(초록)=결론. 아직 안 건드린 원래 0은 굵은 검정 글자, 1은 회색이라 어디가 0인지 먼저 읽힌다.

값은 손으로 적지 않고 포스트 코드와 같은 순서로 실행해 얻고, 포스트의 Python 풀이 2를 실제로 돌린 결과와 마지막 행렬이 같은지,
행·열을 직접 0으로 만든 정답과 같은지 assert한다.

사용법:
    python3 make_diagrams.py [출력 디렉토리]   # 기본: 이 스크립트가 있는 폴더

diagram.py(팔레트·헬퍼)를 바꾸면 결과가 달라진다. 다시 만들었다면 SVG를 눈으로 확인한 뒤 커밋한다.
"""

import copy
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]  # assets/img/posts/{slug}/ 기준 레포 루트
sys.path.insert(0, str(REPO / ".claude" / "skills" / "_shared" / "image"))  # diagram.py

from diagram import (
    HEADER_H,
    MARGIN,
    NUM_S,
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
SLUG = "leetcode-73"
NAME = "first-rowcol"
ORIG = [
    [1, 1, 1, 0, 1, 1],
    [1, 1, 0, 1, 1, 1],
    [0, 1, 1, 1, 1, 1],
    [1, 1, 1, 1, 1, 1],
    [1, 1, 1, 1, 0, 1],
    [1, 1, 1, 1, 1, 1],
]
M, N = len(ORIG), len(ORIG[0])
PX, PY = 60, 46
X0, Y0 = 84, HEADER_H + 40
GRID_BOTTOM = Y0 + M * PY
LEGEND_Y = GRID_BOTTOM + 24
FLAG_Y = LEGEND_Y + 30
CAPTION_Y = FLAG_Y + 36
H = CAPTION_Y + 24


def cell_xy(i, j):
    return X0 + j * PX + PX / 2, Y0 + i * PY + PY / 2


def expected(g):
    """정답: 0이 있는 행과 열을 모두 0으로."""
    rows = {i for i in range(M) if 0 in g[i]}
    cols = {j for j in range(N) if any(g[i][j] == 0 for i in range(M))}
    return [
        [0 if i in rows or j in cols else g[i][j] for j in range(N)] for i in range(M)
    ]


def build_frames():
    g = copy.deepcopy(ORIG)
    older = set()  # 앞 단계들에서 1에서 0으로 바뀐 칸
    frames = []

    def snap(now, new, caption_text, row_flag, col_flag, flag_new=None):
        frames.append(
            dict(
                step=len(frames),
                grid=copy.deepcopy(g),
                now=set(now),
                new=set(new),
                older=set(older),
                row_flag=row_flag,
                col_flag=col_flag,
                flag_new=flag_new,
                caption=caption_text,
            )
        )

    def zero(cells):
        """코드가 0을 쓰는 칸 전부(원래 0이던 칸도 코드는 다시 0을 쓰므로 똑같이 센다)."""
        new = set()
        for i, j in cells:
            g[i][j] = 0
            new.add((i, j))
        return new

    snap([], [], "첫 행·열에 0이 있는지부터 기억한다", False, False)
    # 첫 열, 첫 행에 0이 있었는지 기억한다
    col_zero = [(i, 0) for i in range(M) if g[i][0] == 0]
    assert col_zero == [(2, 0)]
    snap(col_zero, [], "첫 열에 0이 있다: firstColHas0 = true", False, True, "col")
    row_zero = [(0, j) for j in range(N) if g[0][j] == 0]
    assert row_zero == [(0, 3)]
    snap(row_zero, [], "첫 행에도 0이 있다: firstRowHas0 = true", True, True, "row")
    # 안쪽의 0마다 첫 행·열에 표시를 남긴다(코드의 이중 반복문 순서)
    inner = [(i, j) for i in range(1, M) for j in range(1, N) if g[i][j] == 0]
    assert inner == [(1, 2), (4, 4)]
    for i, j in inner:
        new = zero([(i, 0), (0, j)])
        assert new == {(i, 0), (0, j)}
        snap(
            [(i, j)],
            new,
            f"안쪽 0({i}행 {j}열): 첫 열 {i}행과 첫 행 {j}열에 표시",
            True,
            True,
        )
        older |= new
    # 표시대로 안쪽을 0으로 만든다. 코드는 한 번의 이중 반복문에서 "행 표시 또는 열 표시"를 검사하지만,
    # 도식은 원인별로 나눠 보인다: 행 표시가 걸린 칸 먼저, 이어서 열 표시만 걸린 나머지 칸.
    marked_rows = [i for i in range(1, M) if g[i][0] == 0]
    marked_cols = [j for j in range(1, N) if g[0][j] == 0]
    assert marked_rows == [1, 2, 4] and marked_cols == [2, 3, 4]
    by_row = [(i, j) for i in marked_rows for j in range(1, N)]
    new = zero(by_row)
    snap(
        [],
        new,
        f"표시된 행 {', '.join(map(str, marked_rows))}의 안쪽 칸을 0으로 만든다",
        True,
        True,
    )
    older |= new
    # 열 표시 기준은 표시된 열의 안쪽 칸 전부(행 표시와 겹친 칸도 열 표시 조건에 해당하므로 다시 강조한다)
    by_col = [(i, j) for j in marked_cols for i in range(1, M)]
    all_inner = [
        (i, j)
        for i in range(1, M)
        for j in range(1, N)
        if i in marked_rows or j in marked_cols
    ]
    assert sorted(set(by_row) | set(by_col)) == sorted(
        all_inner
    )  # 코드의 조건이 칠하는 칸과 같다
    new = zero(by_col)
    snap(
        [],
        new,
        f"표시된 열 {', '.join(map(str, marked_cols))}의 안쪽 칸을 0으로 만든다",
        True,
        True,
    )
    older |= new
    # 첫 열, 첫 행을 마지막에 0으로 바꾼다
    new = zero([(i, 0) for i in range(M)])
    snap([], new, "표시를 다 쓴 뒤, firstColHas0라서 첫 열을 0으로", True, True)
    older |= new
    new = zero([(0, j) for j in range(N)])
    snap([], new, "첫 행까지 0으로 바꾸면 끝. 추가 공간은 변수 두 개뿐", True, True)
    frames[-1]["final"] = True
    for f in frames[:-1]:
        f["final"] = False
    assert g == expected(ORIG)
    return frames, g


def legend(c, y):
    """범례: 표 칸과 같은 모양의 작은 상자. 모든 프레임에서 같은 세 항목."""
    out = ""
    x = MARGIN
    out += rect(x, y - 9, 18, 18, c["judge"], c["judge"], 1, rx=4)
    out += text(x + 26, y, "지금 찾은 0", c["text"], 13, anchor="start", mono=False)
    x = 150
    out += rect(x, y - 9, 18, 18, c["no_t"], c["no"], 1.5, rx=4)
    out += text(
        x + 26, y, "이번에 0을 쓴 칸", c["text"], 13, anchor="start", mono=False
    )
    x = 320
    out += rect(x, y - 9, 18, 18, c["cell"], c["line"], 1.2, rx=4)
    out += text(x + 9, y, 0, c["no"], 13, weight=W_EMP)
    out += text(x + 26, y, "앞서 0을 쓴 칸", c["text"], 13, anchor="start", mono=False)
    return out


def make_draw(total):
    def draw(c, f, solid_bg):
        body = header(c, f"{M}×{N} 행렬", f["step"], total)
        gx0, gx1 = X0, X0 + N * PX
        bw, bh = PX - 6, PY - 6
        for i in range(M):
            for j in range(N):
                x, y = cell_xy(i, j)
                bx, by = x - bw / 2, y - bh / 2
                v = f["grid"][i][j]
                if (i, j) in f["now"]:
                    body += rect(bx, by, bw, bh, c["judge"], c["judge"], 1.2, rx=6)
                    body += text(x, y, v, c["on_color"], NUM_S, weight=W_EMP)
                elif (i, j) in f["new"]:
                    body += rect(bx, by, bw, bh, c["no_t"], c["no"], 1.5, rx=6)
                    body += text(x, y, v, c["no"], NUM_S, weight=W_EMP)
                elif (i, j) in f["older"]:
                    body += rect(bx, by, bw, bh, c["cell"], c["line"], 1.2, rx=6)
                    body += text(x, y, v, c["no"], NUM_S, weight=W_EMP)
                elif v == 0:
                    body += rect(bx, by, bw, bh, c["cell"], c["line"], 1.2, rx=6)
                    body += text(x, y, v, c["text"], NUM_S, weight=W_EMP)
                else:
                    body += rect(bx, by, bw, bh, c["cell"], c["line"], 1.2, rx=6)
                    body += text(x, y, v, c["dim"], NUM_S, weight=500)
        # 표시 칸(첫 행·열)과 안쪽을 가르는 굵은 선(칸 사이 틈의 가운데), 그리고 이름
        # 틈의 가운데(칸 사이 6px 틈)에 맞추고, 길이는 바깥 상자 가장자리까지
        body += line(gx0 + PX, Y0 + 3, gx0 + PX, Y0 + M * PY - 3, c["muted"], 2)
        body += line(gx0 + 3, Y0 + PY, gx1 - 3, Y0 + PY, c["muted"], 2)
        body += text(cell_xy(0, 0)[0], Y0 - 16, "행 표시", c["muted"], 13, mono=False)
        body += text(
            gx1 + 4,
            cell_xy(0, 0)[1],
            "열 표시",
            c["muted"],
            13,
            anchor="start",
            mono=False,
        )
        body += legend(c, LEGEND_Y)
        for x, label, val, key in (
            (MARGIN, "firstRowHas0", f["row_flag"], "row"),
            (280, "firstColHas0", f["col_flag"], "col"),
        ):
            body += text(
                x, FLAG_Y, f"{label} =", c["muted"], 13, anchor="start", mono=False
            )
            col = (
                c["judge"] if f["flag_new"] == key else c["text"] if val else c["muted"]
            )
            body += text(
                x + 100,
                FLAG_Y,
                "true" if val else "false",
                col,
                13,
                anchor="start",
                mono=False,
                weight=W_EMP if val else 500,
            )
        body += caption(
            c,
            CAPTION_Y,
            f["caption"],
            c["ok"] if f["final"] else None,
            700 if f["final"] else 500,
        )
        return svg(560, H, body, c, solid_bg)

    return draw


def post_path():
    for p in (REPO / "_posts").glob("leetcode/*LeetCode 73*.md"):
        return p
    return None


def post_result(g):
    """포스트의 Python 풀이 2를 실제로 돌린 결과. 포스트가 없으면 None."""
    p = post_path()
    if p is None:
        return None
    blocks = re.findall(r"```python\n(.*?)```", p.read_text(), re.S)
    code = next(b for b in blocks if "first_row_has_0" in b)
    ns = {}
    exec(code, ns)
    m = copy.deepcopy(g)
    ns["Solution"]().setZeroes(m)
    return m


def rows_str(g):
    return "[" + ",".join("[" + ",".join(map(str, r)) + "]" for r in g) + "]"


def make_alt(final):
    return (
        f"{M}×{N} 행렬 {rows_str(ORIG)}에서 첫 열과 첫 행에 0이 있는지 기억하고, 안쪽의 0이 첫 행·열에 표시를 남기고, "
        f"표시대로 안쪽을 0으로 바꾼 뒤 마지막에 첫 열과 첫 행을 0으로 바꿔 {rows_str(final)}이 되는 과정"
    )


def main(out_dir):
    frames, final = build_frames()
    for f in frames:
        print(f["step"], f["caption"])
    for r in final:
        print(r)
    ref = post_result(ORIG)
    assert ref is None or ref == final, (ref, final)
    print("포스트 코드 대조:", "생략" if ref is None else "일치")
    out_dir = Path(out_dir)
    emit_frames(out_dir, NAME, make_draw(len(frames) - 1), frames)
    alt = make_alt(final)
    block = stepper_block(SLUG, NAME, len(frames) - 1, alt)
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
