#!/usr/bin/env python3
"""블로그 모든 페이지에 GA 코드가 정확히 한 번, <head> 안에 있는지 확인합니다. (python3 -m unittest tests.test_blog_ga)"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import blog_ga  # noqa: E402


class BlogGaTest(unittest.TestCase):
    def test_every_blog_page_has_ga_once_in_head(self):
        pages = blog_ga.blog_pages(REPO)
        self.assertGreater(len(pages), 100)
        for page in pages:
            html = page.read_text(encoding="utf-8")
            with self.subTest(page=str(page.relative_to(REPO))):
                self.assertEqual(html.count(f"gtag/js?id={blog_ga.GA_ID}"), 1)
                self.assertEqual(html.count(f"gtag('config', '{blog_ga.GA_ID}')"), 1)
                self.assertLess(html.index(blog_ga.GA_ID), html.index("</head>"))

    def test_ensure_ga_is_idempotent(self):
        sample = '<!doctype html><html><head>\n<meta name="google-site-verification" content="x">\n<title>t</title></head><body></body></html>'
        once = blog_ga.ensure_ga(sample)
        self.assertEqual(blog_ga.ensure_ga(once), once)
        self.assertIn(blog_ga.GA_ID, once)
        self.assertLess(once.index('google-site-verification'), once.index(blog_ga.GA_ID))


if __name__ == "__main__":
    unittest.main()
