"""에라토스테네스의 체 포스트의 프리뷰 카드 `preview.png`(1200×630, 2x 렌더 → 2400×1260)를 다시 만든다.

도식 가이드(`_shared/image/IMAGE_STYLE.md`)와 같은 방식이다: 장식 없는 평평한 어두운 배경, Pretendard, 다크 도식 색
(`diagram.THEMES["dark"]`), 숫자만 있는 격자에서 소수는 확정 초록 원이고 나머지는 흐린 회색이다(소수는 코드로 계산).
로컬 Chrome이 필요하다(`CHROME_BIN`으로 경로 지정 가능).

사용법:
    python3 make_preview.py   # 이 스크립트가 있는 폴더에 preview.png
"""

import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(
    0,
    str(
        Path(__file__).resolve().parents[4] / ".claude" / "skills" / "_shared" / "image"
    ),
)
from diagram import THEMES  # noqa: E402

OUT = Path(__file__).resolve().parent / "preview.png"
N = 100
CHROME = [
    os.environ.get("CHROME_BIN", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome",
    "chromium",
]


def find_chrome():
    for c in CHROME:
        if c and (os.path.isabs(c) and os.path.exists(c) or shutil.which(c)):
            return c if os.path.isabs(c) else shutil.which(c)
    raise RuntimeError("Chrome을 못 찾음(CHROME_BIN 환경변수로 지정 가능)")


def grid_html():
    primes = {
        n for n in range(2, N + 1) if all(n % d for d in range(2, math.isqrt(n) + 1))
    }
    cells = "".join(
        f'<div class="c{" p" if v in primes else ""}">{v}</div>'
        for v in range(1, N + 1)
    )
    return f'<div class="grid">{cells}</div>'


def build_html():
    d = THEMES["dark"]
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;font-family:Pretendard,"Apple SD Gothic Neo",sans-serif;background:{d["bg"]};color:{d["text"]};position:relative;overflow:hidden}}
.left{{position:absolute;left:72px;top:0;height:630px;width:600px;display:flex;flex-direction:column;justify-content:center}}
.tag{{font-size:26px;font-weight:700;color:{d["ok"]};margin-bottom:22px}}
h1{{font-size:62px;line-height:1.15;font-weight:700;letter-spacing:-.02em}}
h1 span{{display:block;font-size:34px;font-weight:500;margin-top:14px;color:{d["muted"]};letter-spacing:0}}
.facts{{margin-top:52px;font-size:28px;font-weight:500;color:{d["muted"]};line-height:1.7}}
.facts b{{color:{d["text"]};font-weight:700}}
.grid{{position:absolute;right:72px;top:78px;display:grid;grid-template-columns:repeat(10,42px);gap:6px}}
.c{{height:42px;display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:500;color:{d["dim"]}}}
.c.p{{color:{d["bg"]};font-weight:700;background:{d["ok"]};border-radius:50%;transform:scale(.88)}}
</style></head><body>
<div class="left"><div class="tag">DSA</div><h1>에라토스테네스의 체<span>Sieve of Eratosthenes</span></h1>
<div class="facts">시간 <b>O(N log log N)</b><br>공간 <b>O(N)</b></div></div>
{grid_html()}</body></html>"""


def main():
    chrome = find_chrome()
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "card.html")
        with open(src, "w", encoding="utf-8") as f:
            f.write(build_html())
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--force-device-scale-factor=2",
                "--window-size=1200,630",
                f"--screenshot={OUT}",
                f"file://{src}",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=90,
            check=True,
        )
    print("→", OUT)


if __name__ == "__main__":
    main()
