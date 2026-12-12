"""
포스트의 코드 펜스를 꺼내거나, 검증에 쓴 하니스가 게시된 코드를 그대로 담았는지 확인한다. LLM 판단 없음.
개념 글의 "컴파일·실행으로 검증한 코드 = 독자가 읽는 코드"를 보장하는 용도다(`write-concept`).

사용법:
    python3 extract_code.py extract <포스트.md> <출력 디렉토리>   # 블록마다 NN.<확장자>로 저장, 목록 출력
    python3 extract_code.py verify <포스트.md> <하니스 디렉토리>  # 게시된 블록이 하니스 파일에 그대로 있는지 확인

`verify`는 줄 끝 공백과 앞뒤 빈 줄만 무시하고 블록 전체가 같은 언어(확장자)의 하니스 파일 안에 부분 문자열로
있는지 본다. 하니스는 블록을 감싸는 `main`·테스트 코드를 마음대로 둘 수 있지만 블록 자체는 한 글자도 다르면
안 된다. 종료 코드: 0 전부 일치, 1 불일치 있음, 2 사용법·파일 오류.
"""

import os
import re
import sys

from post_text import classify_fences

LANG_EXT = {
    "java": "java",
    "cpp": "cpp",
    "c++": "cpp",
    "python": "py",
    "py": "py",
    "sql": "sql",
}
_OPEN_RE = re.compile(r"^\s*(?:`{3,}|~{3,})\s*(\S*)")


def code_blocks(text):
    """`[(여는 펜스 줄 번호(1부터), 언어, 코드)]`. 언어 표기는 소문자로 돌려준다."""
    lines = text.split("\n")
    kinds, _ = classify_fences(lines)
    blocks, cur = [], None
    for i, (line, kind) in enumerate(zip(lines, kinds)):
        if kind == "open":
            cur = (i + 1, _OPEN_RE.match(line).group(1).lower(), [])
        elif kind == "code" and cur:
            cur[2].append(line)
        elif kind == "close" and cur:
            blocks.append((cur[0], cur[1], "\n".join(cur[2])))
            cur = None
    return blocks


def normalize(code):
    return "\n".join(ln.rstrip() for ln in code.strip("\n").split("\n"))


def _read_post(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def extract(post, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    n = 0
    for no, lang, code in code_blocks(_read_post(post)):
        ext = LANG_EXT.get(lang)
        if ext is None:
            continue
        n += 1
        name = f"{n:02d}.{ext}"
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            f.write(normalize(code) + "\n")
        print(f"{name}\t{post}:{no}\t{lang}")
    print(f"-- 블록 {n}개", file=sys.stderr)
    return 0


def verify(post, harness_dir):
    harness = {}  # 확장자 -> [정규화한 하니스 본문]
    for name in sorted(os.listdir(harness_dir)):
        path = os.path.join(harness_dir, name)
        ext = name.rsplit(".", 1)[-1]
        if os.path.isfile(path) and ext in LANG_EXT.values():
            with open(path, encoding="utf-8") as f:
                harness.setdefault(ext, []).append(normalize(f.read()))

    missing = checked = 0
    for no, lang, code in code_blocks(_read_post(post)):
        ext = LANG_EXT.get(lang)
        if ext is None:
            continue
        checked += 1
        body = normalize(code)
        if not any(body in h for h in harness.get(ext, [])):
            first = body.split("\n", 1)[0]
            print(
                f"{post}:{no}: [코드 불일치] {lang} 블록이 하니스에 그대로 없음: {first}"
            )
            missing += 1
    print(f"-- 블록 {checked}개, 불일치 {missing}건", file=sys.stderr)
    return 1 if missing else 0


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("extract", "verify"):
        print(__doc__)
        sys.exit(2)
    mode, post, directory = sys.argv[1:]
    try:
        sys.exit((extract if mode == "extract" else verify)(post, directory))
    except (OSError, ValueError) as e:
        print(f"읽기 실패({getattr(e, 'strerror', None) or e})")
        sys.exit(2)


if __name__ == "__main__":
    main()
