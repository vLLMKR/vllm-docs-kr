"""Exercise the link rewrite and publication check against rendered HTML."""

import tempfile
import unittest
from pathlib import Path

from scripts.rewrite_doc_links import process_site


class DocLinkTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.site = Path(temp.name)
        self.page = self.site / "index.html"

    def target(self, path, anchor):
        dest = self.site / path / "index.html"
        dest.parent.mkdir(parents=True)
        dest.write_text(f'<h2 id="{anchor}">Title</h2>')

    def test_routes_and_idempotence(self):
        self.target("guide", "install")
        self.page.write_text(
            '<a href="https://docs.vllm.ai/">Home</a>'
            '<a title="x" href="https://docs.vllm.ai/en/latest/guide.html?a=1&amp;b=2#install">Guide</a>'
            "<a href='//docs.vllm.ai/en/stable/guide/index.html'>Stable</a>"
            '<a href="http://docs.vllm.ai/guide/">Guide</a>'
        )
        with self.assertRaises(SystemExit):
            process_site(self.site, check=True)
        self.assertIn("docs.vllm.ai", self.page.read_text())
        process_site(self.site)
        result = self.page.read_text()
        self.assertIn('href="https://docs.vllm.kr/"', result)
        self.assertIn('href="https://docs.vllm.kr/guide/?a=1&amp;b=2#install"', result)
        self.assertEqual(result.count("https://docs.vllm.kr/guide/"), 3)
        process_site(self.site, check=True)
        process_site(self.site)
        self.assertEqual(result, self.page.read_text())

    def test_generated_api_links(self):
        self.target("api/vllm/entrypoints/llm", "vllm.entrypoints.llm.LLM")
        self.target("api/vllm/sampling_params", "vllm.sampling_params.SamplingParams")
        self.page.write_text(
            '<a href="https://docs.vllm.ai/en/latest/api/offline_inference/llm.html"><code>LLM</code></a>'
            '<a href="https://docs.vllm.ai/en/latest/api/inference_params.html#sampling-parameters">Params</a>'
        )
        process_site(self.site)
        result = self.page.read_text()
        self.assertIn("https://docs.vllm.kr/api/vllm/entrypoints/llm/#vllm.entrypoints.llm.LLM", result)
        self.assertIn("https://docs.vllm.kr/api/vllm/sampling_params/#vllm.sampling_params.SamplingParams", result)
        self.assertNotIn("docs.vllm.ai", result)

    def test_only_document_links(self):
        self.target("guide", "install")
        html = (
            '<pre><code>https://docs.vllm.ai/en/latest/guide/</code></pre>'
            '<a href="https://docs.vllm.ai.example.org/guide/">Other</a>'
            '<a href="https://github.com/vllm-project/vllm">Source</a>'
            '<img src="https://docs.vllm.ai/figure.svg">'
            '<a href="../guide/">Local</a>'
        )
        self.page.write_text(html)
        process_site(self.site)
        self.assertEqual(self.page.read_text(), html)

    def test_page_or_anchor_must_exist(self):
        self.target("guide", "install")
        html = (
            '<a href="https://docs.vllm.ai/projects/tpu/en/latest/">TPU</a>'
            '<a href="https://docs.vllm.ai/en/latest/guide/#removed">Removed</a>'
        )
        self.page.write_text(html)
        process_site(self.site)
        self.assertEqual(self.page.read_text(), html)
        process_site(self.site, check=True)
        self.page.write_text('<a href="https://docs.vllm.kr/guide/#removed">Broken</a>')
        with self.assertRaisesRegex(SystemExit, "Missing local target"):
            process_site(self.site, check=True)
