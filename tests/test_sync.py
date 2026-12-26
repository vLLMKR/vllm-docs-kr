"""Exercise the sync and build entry points against a real, disposable Git history."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SyncTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.checkout = self.root / "vllm"
        self.source = self.checkout / "docs"
        self.source.mkdir(parents=True)
        self.docs = self.root / "docs"
        self.docs.mkdir()
        (self.root / "home.md").write_text("# Local home\n\n[Guide](guide.md){ .md-button }\n")
        (self.root / "scripts").mkdir()
        for name in ("sync_upstream.py", "merge_translation.py"):
            shutil.copy(ROOT / "scripts" / name, self.root / "scripts")
        self.git("init", "-q")
        (self.source / "README.md").write_text("# Home")
        (self.source / "guide.md").write_text("English")
        self.commit()
        self.blob = self.git("rev-parse", "HEAD:docs/guide.md")
        self.page = self.docs / "guide.md"
        self.page.write_text(f"<!-- upstream-blob: {self.blob} -->\nKorean")
        self.report = self.root / "upstream/STATUS.md"

    def git(self, *args):
        return subprocess.check_output(["git", "-C", self.checkout, *args], text=True).strip()

    def commit(self):
        self.git("add", "-A")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "update")

    def run_script(self, *options):
        return subprocess.check_output(
            [sys.executable, "scripts/sync_upstream.py", *options, self.checkout],
            cwd=self.root, text=True,
        )

    def test_current_changed_reviewed_and_reverted(self):
        self.run_script()
        self.assertIn("Current", self.report.read_text())
        self.run_script("--stage")
        source = self.source / "guide.md"
        self.assertIn("Korean", source.read_text())
        source.write_text("Updated")
        self.commit()
        self.run_script()
        self.assertIn("Review needed", self.report.read_text())
        self.assertIn(self.blob, self.report.read_text())
        self.run_script("--stage")
        self.assertEqual(source.read_text(), "Updated")
        self.assertIn("Korean", self.page.read_text())
        updated = self.git("rev-parse", "HEAD:docs/guide.md")
        self.page.write_text(f"<!-- upstream-blob: {updated} -->\nReviewed")
        self.run_script("--stage")
        self.assertIn("Reviewed", source.read_text())
        source.write_text("English")
        self.commit()
        self.run_script()
        self.run_script("--stage")
        self.assertEqual(source.read_text(), "English")

    def test_mixed_build_uses_reviewed_mirror_history_across_updates(self):
        source = self.source / "guide.md"
        source.write_text("Intro\n\nOld.\n\nEnd.\n")
        self.commit()
        blob = self.git("rev-parse", "HEAD:docs/guide.md")
        translation = f"<!-- upstream-blob: {blob} -->\nIntro KO\n\nOld KO.\n\nEnd KO.\n"
        self.page.write_text(translation)
        self.run_script()
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "add", "upstream"], cwd=self.root, check=True)
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                        "commit", "-qm", "mirror"], cwd=self.root, check=True)
        for value in ("New.", "Newer."):
            source.write_text(f"Intro\n\n{value}\n\nEnd.\n")
            self.commit()
            self.run_script()
            self.assertIn("Review needed | Partial | P2", self.report.read_text())
            self.assertEqual(self.run_script("--stage"), self.report.read_text())
            self.assertEqual(source.read_text(), f"Intro KO\n\n{value}\n\nEnd KO.\n")
            self.assertEqual(self.page.read_text(), translation)

        # A mismatched Korean include cannot be substituted into a new source.
        self.page.write_text(translation + '\n--8<-- "wrong"\n')
        self.run_script("--stage")
        self.assertEqual(source.read_text(), "Intro\n\nNewer.\n\nEnd.\n")
        self.page.write_text(translation)
        source.write_text("Intro\n\nOld.\n\nEnd.\n")
        self.commit()
        self.assertIn("Current | Korean", self.run_script())
        self.run_script("--stage")
        self.assertEqual(source.read_text(), translation)

    def test_move_delete_and_path_reuse(self):
        self.run_script()
        (self.source / "guide.md").rename(self.source / "new.md")
        self.commit()
        self.run_script()
        self.assertIn("Source missing", self.report.read_text())
        self.assertIn("new.md", self.report.read_text())
        self.run_script("--stage")
        home = (self.source / "README.md").read_text()
        self.assertIn("Local home", home)
        self.assertNotIn("guide.md", home)
        self.assertNotIn("md-button", home)
        self.assertFalse((self.source / "guide.md").exists())
        self.assertFalse((self.root / "upstream/docs/guide.md").exists())
        self.assertEqual((self.source / "new.md").read_text(), "English")
        (self.source / "new.md").unlink()
        (self.source / "guide.md").write_text("Unrelated")
        self.commit()
        self.run_script()
        self.run_script("--stage")
        self.assertEqual((self.source / "guide.md").read_text(), "Unrelated")
        self.assertIn("Korean", self.page.read_text())

    def test_invalid_markers_never_override_english(self):
        self.run_script()
        marker = f"<!-- upstream-blob: {self.blob} -->"
        for value in ("", "<!-- upstream-blob: bad -->", f"{marker}\n{marker}"):
            with self.subTest(value=value):
                self.page.write_text(f"{value}\nKorean")
                output = self.run_script("--stage")
                self.assertIn("Source blob needed", output)
                self.assertEqual((self.source / "guide.md").read_text(), "English")

    def test_generated_content_and_includes_must_survive(self):
        source = self.source / "guide.md"
        directive = '--8<-- "gen:metrics"'
        source.write_text(f"English\n{directive}")
        self.commit()
        blob = self.git("rev-parse", "HEAD:docs/guide.md")
        self.page.write_text(f"<!-- upstream-blob: {blob} -->\nKorean")
        self.run_script()
        self.assertIn("Snippet mismatch", self.report.read_text())
        self.run_script("--stage")
        self.assertIn(directive, source.read_text())

    def test_committed_snapshot_and_non_markdown_updates(self):
        self.run_script()
        revision = self.root / "upstream/REVISION"
        before = revision.read_text()
        (self.checkout / "example.py").write_text("print(1)")
        self.commit()
        (self.source / "guide.md").write_text("Uncommitted")
        self.assertIn("0 added, 0 changed, 0 removed", self.run_script())
        self.assertNotEqual(before, revision.read_text())
        self.assertEqual((self.root / "upstream/docs/guide.md").read_text(), "English")
        self.assertIn("Current", self.report.read_text())
        self.assertIn("0 added, 0 changed, 0 removed", self.run_script())

    def test_partial_translation_and_asset_do_not_mask_updates(self):
        include = self.source / "shared.inc.md"
        include.write_text("First")
        self.commit()
        self.run_script()
        blob = self.git("rev-parse", "HEAD:docs/shared.inc.md")
        (self.docs / include.name).write_text(f"<!-- upstream-blob: {blob} -->\nTranslated")
        (self.docs / "assets").mkdir()
        (self.docs / "assets/example.svg").write_text("Figure")
        (self.docs / "assets/old.md").write_text("No source")
        (self.docs / "assets/diagram.svg").write_text("Old diagram")
        (self.source / "assets").mkdir()
        (self.source / "assets/diagram.svg").write_text("Upstream diagram")
        include.write_text("Second")
        self.commit()
        self.run_script()
        self.run_script("--stage")
        self.assertEqual(include.read_text(), "Second")
        self.assertIn("Korean", (self.source / "guide.md").read_text())
        self.assertEqual((self.source / "assets/example.svg").read_text(), "Figure")
        self.assertEqual((self.source / "assets/diagram.svg").read_text(), "Upstream diagram")
        self.assertFalse((self.source / "assets/old.md").exists())

    def test_status_refresh_without_an_upstream_checkout(self):
        self.run_script()
        self.page.unlink()
        subprocess.run([sys.executable, "scripts/sync_upstream.py", "--status"],
                       cwd=self.root, check=True, capture_output=True)
        tracked, backlog = self.report.read_text().split("## Untranslated Markdown files")
        self.assertNotIn("guide.md", tracked)
        self.assertIn("guide.md", backlog)


if __name__ == "__main__":
    unittest.main()
