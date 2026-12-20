"""Check the built site before publishing, without restricting article citations."""

import re
from pathlib import Path


def check_site(site: Path, revision: str) -> None:
    home = site / "index.html"
    if f'name="vllm-revision" content="{revision}"' not in home.read_text(encoding="utf-8"):
        raise SystemExit("Home page is missing the pinned vLLM revision")
    official = re.compile(
        r'''href=["'](?:https?:)?//(?:(?:[\w.-]+\.)?vllm\.ai|github\.com/vllm-project)(?:[/#"'?]|$)''',
        re.IGNORECASE,
    )
    count = 0
    for path in site.rglob("*.html"):
        html = path.read_text(encoding="utf-8")
        if any(widget in html for widget in ('class="md-source"', 'class="github-button"', "buttons.github.io/")):
            raise SystemExit(f"Repository widget in {path}")
        if path != home and "<article " in html:
            html = html.partition("<article ")[0] + html.rpartition("</article>")[2]
        if match := official.search(html):
            raise SystemExit(f"Official link outside a technical article in {path}: {match[0]}")
        count += 1
    print(f"Checked home and navigation across {count} HTML files at {revision}")


if __name__ == "__main__":
    check_site(Path("site"), Path("upstream/REVISION").read_text().strip())
