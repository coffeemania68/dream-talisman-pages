#!/usr/bin/env python3
"""블로그 모든 페이지(blog/, en/blog/)에 Google Analytics(GA4) 코드를 넣고, 빠진 곳이 없는지 확인합니다.

- 측정 ID는 사주 사이트(saju.mypawstory.com)와 같은 G-E436CS20H8 입니다. 한 속성에서 같이 봅니다.
- 새 글을 만든 뒤에는 반드시 `python3 scripts/blog_ga.py` 를 한 번 실행하세요(이미 있으면 건너뜁니다).
- 빠진 페이지가 있는지만 보려면 `python3 scripts/blog_ga.py --check` (빠졌으면 종료 코드 1).
- 새 글 HTML을 직접 만들거나 생성기를 만들 때는 GA_SNIPPET 을 <head> 안, google-site-verification 메타 바로 아래에 넣으면 됩니다.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

GA_ID = "G-E436CS20H8"
GA_SNIPPET = f"""<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{GA_ID}');
</script>"""
ANCHOR_PREFIX = '<meta name="google-site-verification"'
ROOT = Path(__file__).resolve().parents[1]


def blog_pages(root: Path = ROOT) -> list[Path]:
    pages = []
    for base in (root / "blog", root / "en" / "blog"):
        pages.extend(sorted(base.glob("index.html")))
        pages.extend(sorted(base.glob("*/index.html")))
    return pages


def has_ga(html: str) -> bool:
    return GA_ID in html and "googletagmanager.com/gtag/js" in html


def ensure_ga(html: str) -> str:
    """GA 코드가 없으면 google-site-verification 메타 바로 아래에(없으면 <head> 바로 아래에) 넣어 돌려줍니다."""
    if has_ga(html):
        return html
    snippet = GA_SNIPPET.replace("\n", "\r\n") if "\r\n" in html else GA_SNIPPET   # 줄바꿈 방식을 파일에 맞춤
    nl = "\r\n" if "\r\n" in html else "\n"
    start = html.find(ANCHOR_PREFIX)
    if start >= 0:
        end = html.index(">", start) + 1
        return html[:end] + nl + snippet + html[end:]
    head = html.find("<head>")
    if head < 0:
        raise ValueError("<head> 를 찾지 못했습니다")
    head += len("<head>")
    return html[:head] + nl + snippet + html[head:]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="고치지 않고 빠진 페이지만 알려 줍니다")
    args = parser.parse_args()
    missing, changed = [], 0
    pages = blog_pages()
    for page in pages:
        html = page.read_bytes().decode("utf-8")   # 줄바꿈을 바꾸지 않도록 바이트로 읽음
        if has_ga(html):
            continue
        missing.append(page)
        if not args.check:
            page.write_bytes(ensure_ga(html).encode("utf-8"))
            changed += 1
    if args.check:
        for page in missing:
            print("GA 없음:", page.relative_to(ROOT))
        print(f"{len(pages)}개 중 {len(missing)}개에 GA가 없습니다")
        return 1 if missing else 0
    print(f"{len(pages)}개 페이지 중 {changed}개에 GA를 넣었습니다")
    return 0


if __name__ == "__main__":
    sys.exit(main())
