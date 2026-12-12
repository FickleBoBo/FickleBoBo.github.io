"""
`review-code` 서브에이전트의 JSON 보고를 검증해 지적 목록으로 렌더링한다. 인용이 코드의 어느 줄인지 찾아
링크를 거는 일, 분량 제한, 건수 집계는 결정적이라 오케스트레이터 대신 여기서 한다.

사용법:
    render_report.py <보고 파일> [...]

보고 파일은 서브에이전트가 낸 텍스트 그대로다(```json 펜스 한 블록, 형식은 `.claude/agents/code-reviewer.md` `## 출력 형식`).
지적이 있는 포스트만 출력하고 링크는 레포 루트 기준 상대경로다. `where` 범위의 코드에 인용이 없는 지적은
폐기한다. 제안 코드는 보고 전체에서 앞의 `MAX_CODE_BLOCKS`건만 싣는다. 형식이 틀리면 사유만 내고 종료
코드 1(아무것도 렌더링하지 않는다).
"""

import os
import re
import sys

_SKILLS_DIR = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.abspath(os.path.join(_SKILLS_DIR, "_shared")))

from post_text import classify_fences, section_span
from problem_post import CODE_SECTION_PATTERN
from repo import REPO_ROOT
from report_io import collect, exit_on_errors

KINDS = ("정석 여부", "버그/정확성", "접근 제안", "불필요 요소", "일관성")
VERDICTS = ("정석", "비정석", "불확실")
# 정석 여부 판정의 근거 등급. `비정석`은 앞의 둘만 근거로 인정한다(기억만으로는 단정하지 않는다)
GROUNDINGS = ("난이도·태그", "제약 도출", "기억")
SOLID_GROUNDINGS = GROUNDINGS[:2]
LANGUAGES = {"java": "Java", "c++": "C++", "python": "Python", "sql": "SQL"}
WHERE = re.compile(r"—|(풀이(?: \d+)?)(?: · (Java|C\+\+|Python|SQL))?")
MAX_TEXT_LENGTH = 120
MAX_CODE_LINES = 8
MAX_CODE_BLOCKS = 5
MIN_QUOTE_CHARS = 4


def scan_code(post_text):
    """코드 섹션의 (접근 → 헤딩 줄 번호, 코드 줄 목록). 코드 줄은 (접근, 언어, 줄 번호, 내용)."""
    span = section_span(post_text, CODE_SECTION_PATTERN)
    if not span:
        return {}, []
    first = post_text[: span[0]].count("\n") + 1
    lines = post_text[span[0] : span[1]].split("\n")
    kinds, _ = classify_fences(lines)

    headings, code = {}, []
    approach = language = None
    for number, (line, kind) in enumerate(zip(lines, kinds), first):
        if kind == "text" and (m := re.match(r"### (풀이(?: \d+)?)", line)):
            approach = m.group(1)
            headings[approach] = number
        elif kind == "open":
            language = LANGUAGES.get(line.strip().lstrip("`~").strip())
        elif kind == "code":
            code.append((approach, language, number, line))
    return headings, code


def finding_error(f):
    """지적 하나의 형식이 틀리면 사유 문자열, 맞으면 None."""
    if not isinstance(f, dict) or f.get("kind") not in KINDS:
        return f"kind는 {'|'.join(KINDS)} 중 하나"
    if not isinstance(f.get("where"), str) or not WHERE.fullmatch(f["where"]):
        return "where는 `—`, `풀이 [N]`, `풀이 [N] · 언어` 중 하나"
    if any(not isinstance(f.get(k, ""), str) for k in ("text", "quote", "code")):
        return "text·quote·code는 문자열"

    text = f.get("text", "")
    if "\n" in text or len(text) > MAX_TEXT_LENGTH:
        return f"text는 한 줄, {MAX_TEXT_LENGTH}자 이내(지금 {len(text)}자)"
    if len(f.get("code", "").strip("\n").split("\n")) > MAX_CODE_LINES:
        return f"code는 {MAX_CODE_LINES}줄 이내"

    if f["kind"] == "정석 여부":
        if f.get("verdict") not in VERDICTS:
            return f"정석 여부의 verdict는 {'|'.join(VERDICTS)} 중 하나"
        if f["verdict"] != "정석" and not text:
            return "정석이 아니거나 불확실하면 text(더 일반적인 해·사유)가 필요"
        grounding = f.get("grounding")
        if grounding is not None and grounding not in GROUNDINGS:
            return f"grounding은 {'|'.join(GROUNDINGS)} 중 하나"
        if f["verdict"] == "비정석" and grounding not in SOLID_GROUNDINGS:
            return (
                f"비정석은 grounding이 {'|'.join(SOLID_GROUNDINGS)}일 때만 낼 수 있다"
                "(기억만이면 불확실로 쓴다)"
            )
    elif not text or not f.get("quote", "").strip():
        return "text와 quote(코드 한 줄)가 필요"
    elif len(f["quote"].strip()) < MIN_QUOTE_CHARS:
        return f"quote는 {MIN_QUOTE_CHARS}자 이상(너무 짧으면 엉뚱한 줄에 링크됨)"
    return None


def entry_errors(entry):
    if not isinstance(entry, dict) or not os.path.isfile(str(entry.get("post"))):
        return ["post가 없거나 존재하지 않는 경로"]
    if entry.get("source") not in ("확인", "미확인"):
        return ["source는 확인|미확인"]
    findings = entry.get("findings")
    if not isinstance(findings, list):
        return ["findings가 배열이 아님"]
    errors = [
        f"findings[{i}]: {e}" for i, f in enumerate(findings) if (e := finding_error(f))
    ]
    with open(entry["post"], encoding="utf-8") as f:
        headings, _ = scan_code(f.read())
    rows = [
        f.get("where")
        for f in findings
        if isinstance(f, dict) and f.get("kind") == "정석 여부"
    ]
    if sorted(map(str, rows)) != sorted(headings):
        errors.append(
            f"정석 여부 행의 where는 접근마다 하나씩 {list(headings)}여야 함(지금: {rows})"
        )
    return errors


def locate(finding, headings, code):
    """지적이 가리키는 (표시 이름, 줄 번호, 일치한 줄 수) 목록. 인용이 있으면 `where` 범위의 코드 블록마다
    처음 나온 줄이고, 인용이 없는 `정석 여부` 지적은 접근 헤딩이다. 인용을 못 찾으면 빈 목록."""
    approach, language = WHERE.fullmatch(finding["where"]).groups()
    quote = finding.get("quote", "").strip()
    if not quote:
        return [(approach, headings[approach], 1)]

    found = {}
    for block_approach, block_language, number, line in code:
        if approach not in (None, block_approach):
            continue
        if language not in (None, block_language):
            continue
        if quote in line:
            first, count = found.get((block_approach, block_language), (number, 0))
            found[(block_approach, block_language)] = (first, count + 1)

    prefix = len(headings) > 1
    return [
        (f"{a} {lang}" if prefix else str(lang), number, count)
        for (a, lang), (number, count) in found.items()
    ]


def link(path, label, number, count=1):
    target = os.path.relpath(path, REPO_ROOT)
    for char in "% ()":
        target = target.replace(char, f"%{ord(char):02X}")
    more = f" (같은 인용 {count}줄 중 첫 줄)" if count > 1 else ""
    return f"[{label}:{number}]({target}#L{number}){more}"


def render(entry, code_budget):
    """지적이 있는 포스트 하나를 출력한다. (출력한 지적 수, 폐기 수, 남은 코드 블록 수)."""
    with open(entry["post"], encoding="utf-8") as f:
        headings, code = scan_code(f.read())

    blocks, dropped = [], 0
    for f in entry["findings"]:
        if f["kind"] == "정석 여부" and f["verdict"] == "정석":
            continue
        places = locate(f, headings, code)
        if not places:
            dropped += 1
            continue

        kind = f["verdict"] if f["kind"] == "정석 여부" else f["kind"]
        if f.get("grounding"):
            kind += f"({f['grounding']})"
        links = " · ".join(link(entry["post"], *place) for place in places)
        block = f"- {kind}: {f['text']} — {links}"
        if f.get("code") and code_budget:
            code_budget -= 1
            fence = places[0][0].split()[-1].lower() if f.get("quote") else ""
            body = "\n".join(f"  {ln}" for ln in f["code"].strip("\n").split("\n"))
            block += f"\n\n  ```{fence}\n{body}\n  ```"
        blocks.append(block)

    if blocks:
        print(f"**{post_name(entry)}**\n")
        print("\n".join(blocks) + "\n")
    return len(blocks), dropped, code_budget


def post_name(entry):
    name = os.path.splitext(os.path.basename(entry["post"]))[0]
    return re.sub(r"^\d{4}-\d{2}-\d{2}-", "", name)


def main():
    if len(sys.argv) < 2:
        sys.exit("사용법: render_report.py <보고 파일> [...]")
    entries, errors = collect(sys.argv[1:], entry_errors)
    exit_on_errors(errors)

    code_budget = MAX_CODE_BLOCKS
    flagged, unverified, discarded = 0, [], []
    for entry in entries:
        count, dropped, code_budget = render(entry, code_budget)
        flagged += bool(count)
        if entry["source"] == "미확인":
            unverified.append(post_name(entry))
        if dropped:
            discarded.append(f"{post_name(entry)} {dropped}건")

    print(f"지적 {flagged}편 · 이상 없음 {len(entries) - flagged}편")
    if unverified:
        print(f"원문 미확인: {', '.join(unverified)}")
    if discarded:
        print(f"인용 불일치로 폐기: {', '.join(discarded)}")


if __name__ == "__main__":
    main()
