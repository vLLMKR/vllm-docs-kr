"""Localize document links after MkDocs has generated the full site."""

import argparse
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit


LINK = re.compile(
    r"""(<a\b[^>]*?\shref\s*=\s*["'])((?:https?:)?//docs\.vllm\.(?:ai|kr)(?:[/?#][^"']*)?)(?=["'])""",
    re.IGNORECASE,
)

# These legacy URLs in generated examples used to lead to a generic API index.
API_ALIASES = {
    ("api/offline_inference/llm", ""): ("api/vllm/entrypoints/llm", "vllm.entrypoints.llm.LLM"),
    ("api/inference_params", "sampling-parameters"): ("api/vllm/sampling_params", "vllm.sampling_params.SamplingParams"),
}


def local_url(href: str, files: dict[str, Path]) -> str | None:
    url = urlsplit(href)
    path = url.path.strip("/")
    if url.hostname == "docs.vllm.ai":
        path = re.sub(r"^en/(?:latest|stable)(?:/|$)", "", path)
    path = path.removesuffix(".html")
    if path == "index" or path.endswith("/index"):
        path = path.removesuffix("index").rstrip("/")
    path, fragment = API_ALIASES.get((path, url.fragment), (path, url.fragment))
    route = f"{path}/" if path else ""
    target = files.get(unquote(route) + "index.html")
    if target is None:
        return None
    if fragment and f'id="{unquote(fragment)}"' not in target.read_text(encoding="utf-8"):
        return None
    return url._replace(scheme="https", netloc="docs.vllm.kr", path="/" + route, fragment=fragment).geturl()


def process_site(site: Path, *, check: bool = False) -> None:
    files = {p.relative_to(site).as_posix(): p for p in site.rglob("*.html")}
    if "index.html" not in files:
        raise SystemExit("Missing site/index.html")
    rewritten = kept = verified = 0

    def replace(match: re.Match) -> str:
        nonlocal rewritten, kept, verified
        href = match[2]
        target = local_url(href, files)
        if urlsplit(href).hostname == "docs.vllm.kr":
            if not target:
                raise SystemExit(f"Missing local target in {page}: {href}")
            verified += 1
            return match[0]
        if not target:
            kept += 1
            return match[0]
        if check:
            raise SystemExit(f"Unconverted document link in {page}: {href}")
        rewritten += 1
        return match[1] + target

    for page in files.values():
        data = page.read_bytes()
        if b"docs.vllm." not in data.lower():
            continue
        html = data.decode("utf-8")
        updated = LINK.sub(replace, html)
        if updated != html:
            page.write_text(updated, encoding="utf-8")
    print(f"Document links: {rewritten} rewritten, {verified} local, {kept} without a local target")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate the published links without writing")
    process_site(Path("site"), check=parser.parse_args().check)
