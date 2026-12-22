import tempfile
import unittest
from pathlib import Path

from content_guard import validate_generated_content


class ContentGuardTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.content_dir = Path(self.temp_dir.name)
        (self.content_dir / "what-is-litrpg.md").write_text("---\ntitle: Existing\n---\n")

    def tearDown(self):
        self.temp_dir.cleanup()

    def draft(self, body: str, *, date: str = "2026-07-28", post_type: str = "guide", title: str = "A Useful Guide") -> str:
        return f"""---
title: "{title}"
description: "A specific description for readers."
date: "{date}"
type: "{post_type}"
author: "Editorial"
tags: ["guide"]
featured: false
---

{body}
"""

    def validate(self, content: str) -> list[str]:
        return validate_generated_content(
            content,
            content_dir=self.content_dir,
            expected_date="2026-07-28",
            expected_type="guide",
            platform_url="https://example.com",
            allowed_internal_links={"/blog/", "/new-releases/"},
        )

    def test_accepts_supported_well_formed_draft(self):
        body = (
            "[Example](https://example.com) offers a useful catalog. "
            "[Read more](/blog/what-is-litrpg/). "
            + "Readers can compare clear editorial recommendations. " * 70
        )
        self.assertEqual([], self.validate(self.draft(body)))
    def test_rejects_exact_duplicate_title(self):
        body = "[Example](https://example.com). " + "Useful editorial context. " * 180
        issues = self.validate(self.draft(body, title="Existing"))
        self.assertTrue(any("title duplicates existing post" in issue for issue in issues))

    def test_rejects_near_duplicate_evergreen_title(self):
        (self.content_dir / "dungeon-core.md").write_text(
            "---\ntitle: What Is Dungeon Core Fiction? A Complete Guide\ntype: guide\n---\n"
        )
        body = "[Example](https://example.com). " + "Useful editorial context. " * 180
        issues = self.validate(
            self.draft(body, title="Dungeon Core Fiction: The Complete Reader Guide")
        )
        self.assertTrue(any("title is too similar to existing post" in issue for issue in issues))


    def test_rejects_unsupported_metrics(self):
        body = (
            "[Example](https://example.com) is useful. "
            "According to community data, completion rates are 41% higher. "
            + "Readers can compare clear editorial recommendations. " * 70
        )
        issues = self.validate(self.draft(body))
        self.assertTrue(any("percentage claim" in issue for issue in issues))
        self.assertTrue(any("community-data attribution" in issue for issue in issues))
        self.assertTrue(any("audience-performance metric" in issue for issue in issues))

    def test_rejects_unknown_internal_route(self):
        body = (
            "[Example](https://example.com) is useful. "
            "[Missing](/blog/not-a-real-post/). "
            + "Readers can compare clear editorial recommendations. " * 70
        )
        issues = self.validate(self.draft(body))
        self.assertIn("internal link is not a known route: /blog/not-a-real-post/", issues)

    def test_rejects_wrong_frontmatter_contract(self):
        body = "[Example](https://example.com). " + "Useful editorial context. " * 180
        issues = self.validate(self.draft(body, date="2026-07-27", post_type="news"))
        self.assertTrue(any("frontmatter date" in issue for issue in issues))
        self.assertTrue(any("frontmatter type" in issue for issue in issues))

    def claim_issues(self, line: str, *, allow_sourced_claims: bool = False) -> list[str]:
        body = (
            "[Example](https://example.com) is useful. "
            + line
            + " "
            + "Readers can compare clear editorial recommendations. " * 70
        )
        return validate_generated_content(
            self.draft(body),
            content_dir=self.content_dir,
            expected_date="2026-07-28",
            expected_type="guide",
            platform_url="https://example.com",
            allowed_internal_links={"/blog/", "/new-releases/"},
            allow_sourced_claims=allow_sourced_claims,
        )

    def test_rejects_claims_credited_to_our_sites(self):
        lines = (
            "Community data shows cultivation is rising.",
            "Our database lists it as a standout.",
            "Data from [LitRPGTools.com](https://litrpgtools.com) backs this pick.",
            "Our tracking puts it near the front.",
            "It opens with a 5.0\u2605 rating.",
            "It is a perfect 5.0 opener.",
            "It holds 4.8 stars on Harem-Lit.",
        )
        for allow_sourced_claims in (False, True):
            for line in lines:
                with self.subTest(line=line, allow_sourced_claims=allow_sourced_claims):
                    self.assertTrue(self.claim_issues(line, allow_sourced_claims=allow_sourced_claims))

    def test_accepts_plain_links_opinion_and_outside_sources(self):
        lines = (
            "Browse the catalog on [LitRPGTools.com](https://litrpgtools.com).",
            "[Amazon's KDP documentation](https://kdp.amazon.com/) says Sales Rank is relative.",
            "The series runs to eleven books and the first is about 150,000 words.",
            "We give it 8.4/10 and would start with book one.",
            "Community ratings are one signal to read next to sales rank.",
        )
        for allow_sourced_claims in (False, True):
            for line in lines:
                with self.subTest(line=line, allow_sourced_claims=allow_sourced_claims):
                    self.assertEqual([], self.claim_issues(line, allow_sourced_claims=allow_sourced_claims))


if __name__ == "__main__":
    unittest.main()
