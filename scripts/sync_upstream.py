"""Mirror the upstream Markdown snapshot and report which translations need review."""

import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / "upstream"
MIRROR = UPSTREAM / "docs"
REVISION = UPSTREAM / "REVISION"
STATUS = UPSTREAM / "STATUS.md"
SOURCE_BLOB = re.compile(r"^<!-- upstream-blob: ([0-9a-f]{40}) -->$", re.MULTILINE)


def git(checkout: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(checkout), *args])


def read_sources(checkout: Path, revision: str) -> dict[Path, tuple[str, bytes]]:
    sources = {}
    entries = git(checkout, "ls-tree", "-rz", revision, "--", "docs/").split(b"\0")
    for entry in filter(None, entries):
        header, name = entry.split(b"\t", 1)
        mode, _, object_id = header.decode("ascii").split()
        path = Path(name.decode("utf-8")).relative_to("docs")
        if mode in {"100644", "100755"} and path.suffix == ".md":
            sources[path] = (object_id, git(checkout, "cat-file", "blob", object_id))
    if not sources:
        raise SystemExit(f"No upstream Markdown files found in {revision}")
    return sources


def sync_mirror(sources: dict[Path, tuple[str, bytes]]) -> tuple[int, int, int]:
    for path in (UPSTREAM, MIRROR, REVISION, STATUS):
        if path.is_symlink():
            raise SystemExit(f"Unexpected symbolic link in the upstream mirror: {path}")
    paths = sorted(MIRROR.rglob("*"), reverse=True)
    for path in paths:
        if path.is_symlink():
            raise SystemExit(f"Unexpected symbolic link in the upstream mirror: {path}")

    existing = {path.relative_to(MIRROR) for path in paths if path.suffix == ".md" and path.is_file()}
    added = sources.keys() - existing
    removed = existing - sources.keys()
    changed = {
        path for path in existing & sources.keys()
        if (MIRROR / path).read_bytes() != sources[path][1]
    }

    if added or changed or removed:
        # A retry can detect an interrupted update even if all files were already copied.
        REVISION.unlink(missing_ok=True)
    for path in removed:
        (MIRROR / path).unlink()
    for path in paths:
        if path.is_dir() and not any(path.iterdir()):
            path.rmdir()
    for path in sorted(added | changed):
        target = MIRROR / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(sources[path][1])

    return len(added), len(changed), len(removed)


def report_translations(sources: dict[Path, tuple[str, bytes]]) -> None:
    docs = ROOT / "docs"
    entries = []
    for page in sorted(docs.rglob("*.md")):
        path = page.relative_to(docs)
        marker = SOURCE_BLOB.search(page.read_text(encoding="utf-8"))
        source = sources.get(path)
        if path == Path("index.md"):
            if marker is None:
                continue
            source = sources.get(Path("README.md"))
        if source is None:
            status = "Source missing"
        elif marker is None:
            status = "Source blob needed"
        elif marker[1] != source[0]:
            status = "Review needed"
        else:
            status = "Current"
        entries.append(f"- `{path.as_posix()}` · {status}")

    lines = ["# Translation status", "", "Compared with the Markdown snapshot in this directory.", ""]
    lines.extend(entries or ["No translations have been added yet."])
    STATUS.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(checkout: Path) -> None:
    revision = git(checkout, "rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()
    sources = read_sources(checkout, revision)
    added, changed, removed = sync_mirror(sources)
    report_translations(sources)
    if not REVISION.exists():
        REVISION.write_text(revision + "\n", encoding="ascii")
    print(f"{len(sources)} Markdown files at {revision}: {added} added, {changed} changed, {removed} removed")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 scripts/sync_upstream.py /path/to/vllm-checkout")
    main(Path(sys.argv[1]))
