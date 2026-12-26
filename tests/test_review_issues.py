"""Offline checks for issue ownership and lifecycle."""

import unittest
from pathlib import Path

from scripts.review_issues import actions, issue_for
from scripts.sync_upstream import Review


class ReviewIssueTest(unittest.TestCase):
    def setUp(self):
        self.path = "guide.md"
        self.item = Review(Path(self.path), "Review needed", "a" * 40, "b" * 40, "Partial")
        self.data = issue_for("owner/repo", self.item, "Old", "New")
        self.wanted = {self.path: self.data}
        self.bot = dict(self.data, number=17, user={"login": "github-actions[bot]"})

    def test_review_priority(self):
        self.assertEqual(self.item.priority, "P2")
        self.item.mode = "English"
        self.assertEqual(self.item.priority, "P1")
        self.item.mode = "Partial"
        self.item.path = Path("getting_started/installation/gpu.cuda.inc.md")
        self.assertEqual(self.item.priority, "P1")

    def test_file_lifecycle(self):
        [(number, create)] = actions(self.wanted, [])
        self.assertIsNone(number)
        self.assertEqual(create["body"], self.data["body"])
        self.assertIn("-Old\n+New", create["body"])
        self.assertEqual(list(actions(self.wanted, [self.bot])), [])
        updated = issue_for("owner/repo", self.item, "Old", "Newer")
        self.assertEqual(list(actions({self.path: updated}, [self.bot])), [(17, updated)])
        self.assertEqual(list(actions({}, [self.bot])), [(17, {"state": "closed", "state_reason": "completed"})])
        closed = dict(self.bot, state="closed")
        self.assertEqual(list(actions({}, [closed])), [])
        self.assertEqual(list(actions(self.wanted, [closed])), [(17, self.data)])

    def test_only_bot_issues_with_the_marker(self):
        others = [dict(self.bot, user={"login": "contributor"}), dict(self.bot, pull_request={}),
                  dict(self.bot, body="Other automated task"), dict(self.bot, body=None)]
        self.assertEqual(list(actions({}, others)), [])
        [(number, _)] = actions(self.wanted, others)
        self.assertIsNone(number)

    def test_fences_and_missing_sources(self):
        fenced = issue_for("owner/repo", self.item, "old", "```\n# Heading\n```")
        self.assertIn("````diff", fenced["body"])
        self.item.current = None
        self.item.status = "Source missing"
        gone = issue_for("owner/repo", self.item, None, None)
        self.assertIn("rename or removal", gone["body"])
        self.assertNotIn("upstream-blob:", gone["body"])
