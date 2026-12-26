"""Keep reviewed text without reviving obsolete content or executable examples."""

import unittest

from scripts.merge_translation import merge_translation


class MergeTest(unittest.TestCase):
    def test_edit_add_remove_and_reorder(self):
        old = "# Guide\n\nFirst.\n\nSecond\nparagraph.\n\nLast.\n\nObsolete.\n"
        translated = "# Guide KO {#guide}\n\nFirst KO.\n\nSecond KO.\n\nLast KO.\n\nObsolete KO.\n"
        latest = "# Guide\n\nLast.\n\nNew.\n\nSecond\nupdated.\n\nFirst.\n"
        self.assertEqual(merge_translation(old, translated, latest),
                         "# Guide KO {#guide}\n\nLast KO.\n\nNew.\n\nSecond\nupdated.\n\nFirst KO.\n")

    def test_list_insertion_and_fence_with_blank_lines(self):
        old = "Intro\n\n- One\n- Two\n\n```sh\nold\n\nIntro\n```\n"
        ko = "Intro KO\n\n- One KO\n- Two KO\n\n```sh\nold\n\nIntro\n```\n"
        new = old.replace("- Two", "- Added\n- Two").replace("old", "new")
        self.assertEqual(merge_translation(old, ko, new),
                         "Intro KO\n\n- One KO\n- Added\n- Two KO\n\n```sh\nnew\n\nIntro\n```\n")

    def test_duplicate_paragraphs_and_changed_tab(self):
        old = '=== "CPU"\n\n    Run.\n\n=== "GPU"\n\n    Run.\n'
        ko = '=== "CPU"\n\n    CPU KO.\n\n=== "GPU"\n\n    GPU KO.\n'
        self.assertEqual(merge_translation(old, ko, old.replace('"CPU"', '"NPU"')),
                         '=== "NPU"\n\n    Run.\n\n=== "GPU"\n\n    GPU KO.\n')
        self.assertIsNone(merge_translation("Same\n\nSame", "A\n\nB", "Same"))
        self.assertIsNone(merge_translation("Same\n\nSame", "A\n\nB", "Same\n\nSame\n\nNew"))
        self.assertEqual(merge_translation("Same\n\nSame", "A\n\nA", "Same\n\nNew\n\nSame"),
                         "A\n\nNew\n\nA")

    def test_changed_heading_and_snippet_context(self):
        old = '# GPU\n\nCheck.\n\n--8<-- [start:cpu]\n\nRun.\n\n--8<-- [end:cpu]\n'
        ko = old.replace("Check.", "Check KO.").replace("Run.", "Run KO.")
        latest = old.replace("cpu", "gpu")
        self.assertEqual(merge_translation(old, ko, latest), latest.replace("Check.", "Check KO."))
        renamed = old.replace("GPU", "CPU")
        self.assertEqual(merge_translation(old, ko, renamed), renamed.replace("Run.", "Run KO."))

    def test_unsafe_structure_uses_english(self):
        self.assertIsNone(merge_translation("One\n\nTwo", "Combined", "One\n\nNew"))
        self.assertIsNone(merge_translation("Run\n\n```sh\nold\n```", "Run KO\n\n```sh\nold\n```",
                                            "Run\n\n```sh\nnew"))
        self.assertIsNone(merge_translation("Read [a](a)", "Read [b](b)", "Read [a](a)\n\nNew"))
        self.assertIsNone(merge_translation("Old", "Old KO", "Replacement"))

    def test_front_matter_table_and_include(self):
        old = '---\ntitle: Old\n---\n\nHello\n\n|A|B|\n|-|-|\n|1|2|\n\n--8<-- "a"\n'
        ko = old.replace("Hello", "KO").replace("|A|", "|KO|")
        new = old.replace("Old", "New").replace("1|2", "3|4").replace('"a"', '"b"')
        self.assertEqual(merge_translation(old, ko, new), new.replace("Hello", "KO"))
