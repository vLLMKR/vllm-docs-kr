"""Mirror the upstream Markdown snapshot and report which translations need review."""

import argparse
import re
import shutil
import subprocess
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path

if __package__:
    from .merge_translation import merge_translation
else:
    from merge_translation import merge_translation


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


def mirror_paths() -> list[Path]:
    for path in (UPSTREAM, MIRROR, REVISION, STATUS):
        if path.is_symlink():
            raise SystemExit(f"Unexpected symbolic link in the upstream mirror: {path}")
    paths = sorted(MIRROR.rglob("*"), reverse=True)
    for path in paths:
        if path.is_symlink():
            raise SystemExit(f"Unexpected symbolic link in the upstream mirror: {path}")
    return paths


def sync_mirror(sources: dict[Path, tuple[str, bytes]]) -> tuple[int, int, int]:
    paths = mirror_paths()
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


def snippets(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.lstrip().startswith("--8<--")]


@dataclass
class Review:
    path: Path
    status: str
    reviewed: str | None
    current: str | None
    mode: str
    baseline: str | None = None

    @property
    def priority(self):
        if self.status == "Current":
            return "-"
        if self.mode != "Partial" or self.path.parts[0] == "getting_started":
            return "P1"
        return "P2"


def reviewed_source(path: Path, blob: str) -> str | None:
    """Only use an English baseline recorded for this path in the mirror."""
    if not (ROOT / ".git").exists():
        return None
    mirror = (MIRROR / path).relative_to(ROOT)
    history = git(ROOT, "log", "--format=", "--raw", "--no-abbrev", "--no-renames",
                  "--", f":(literal){mirror}")
    for line in history.splitlines():
        if not line.startswith(b":"):
            continue
        _, mode, _, new_blob, change, _ = line.split(maxsplit=5)
        if mode in (b"100644", b"100755") and new_blob == blob.encode():
            return git(ROOT, "cat-file", "blob", blob).decode("utf-8")
        if change in (b"A", b"D"):
            break  # Never borrow translations from a previous use of this path.
    return None


def reviews(sources: dict[Path, tuple[str, bytes]], stage: Path | None = None) -> list[Review]:
    """Use the same decision for the report, issue tracker and actual build."""
    docs = ROOT / "docs"
    entries = []
    if docs.is_symlink() or any(path.is_symlink() for path in docs.rglob("*")):
        raise SystemExit("Unexpected symbolic link in translations")
    for page in sorted(docs.rglob("*.md")):
        if not page.is_file():
            continue
        path = page.relative_to(docs)
        text = page.read_text(encoding="utf-8")
        markers = SOURCE_BLOB.findall(text)
        reviewed = markers[0] if len(markers) == 1 and text.count("<!-- upstream-blob:") == 1 else None
        source = sources.get(path)
        overlay = None
        baseline = None
        mode = "English"
        if source is None:
            status = "Source missing"
            mode = "Removed"
            matches = [p for p, (blob, _) in sources.items() if blob == reviewed]
            if len(matches) == 1:
                status += f" - identical source at `{matches[0].as_posix()}`"
        elif reviewed is None:
            status = "Source blob needed"
        elif reviewed != source[0]:
            status = "Review needed"
            baseline = reviewed_source(path, reviewed)
            if baseline is not None and snippets(text) == snippets(baseline):
                latest = source[1].decode("utf-8")
                overlay = merge_translation(baseline, SOURCE_BLOB.sub("", text), latest)
                if overlay and snippets(overlay) == snippets(latest):
                    mode = "Partial"
                else:
                    overlay = None
        elif snippets(text) != snippets(source[1].decode("utf-8")):
            status = "Snippet mismatch"
        else:
            status = "Current"
            overlay = text
            mode = "Korean"
        if source and stage is not None:
            (stage / path).write_bytes(overlay.encode("utf-8") if overlay else source[1])
        entries.append(Review(path, status, reviewed, source[0] if source else None, mode, baseline))
    return entries


def translations(sources: dict[Path, tuple[str, bytes]], stage: Path | None = None) -> str:
    entries = reviews(sources, stage)
    pending = [r for r in entries if r.status != "Current"]
    untranslated = sorted(p for p in sources.keys() - {r.path for r in entries}
                          if p.as_posix() not in ("README.md", "index.md") and not p.name.endswith(".template.md"))
    lines = [
        "# Translation status", "",
        f"{len(entries) - len(pending)} current, {len(pending)} awaiting review, "
        f"{len(untranslated)} without a Korean file. Counts include snippets and exclude the custom home and templates.",
        "",
        "**Partial** keeps matched Korean blocks and takes everything else from the latest English file. "
        "Review P1 files first (Getting Started, full fallback or missing source), then P2.",
        "", "| File | Status | Published | Priority | Reviewed blob | Upstream blob |", "| --- | --- | --- | --- | --- | --- |",
    ]
    for r in sorted(entries, key=lambda r: (r.priority == "-", r.priority, r.path)):
        lines.append(f"| [`{r.path}`](../docs/{r.path}) | {r.status} | {r.mode} | {r.priority} "
                     f"| `{r.reviewed or '-'}` | `{r.current or '-'}` |")
    lines += ["", "## Untranslated Markdown files", ""]
    for folder, group in groupby(untranslated, key=lambda p: p.parts[0]):
        paths = list(group)
        lines += ["<details>", f"<summary>{folder} ({len(paths)})</summary>", ""]
        lines += [f"- [`{p}`](docs/{p})" for p in paths]
        lines += ["", "</details>", ""]
    return "\n".join(lines)


def mirror_sources() -> dict[Path, tuple[str, bytes]]:
    paths = [p for p in mirror_paths() if p.suffix == ".md" and p.is_file()]
    if not paths or not REVISION.exists():
        raise SystemExit("Missing upstream snapshot")
    blobs = git(ROOT, "hash-object", "--no-filters", *map(str, paths)).decode("ascii").splitlines()
    return {p.relative_to(MIRROR): (blob, p.read_bytes()) for p, blob in zip(paths, blobs, strict=True)}


def refresh_status() -> None:
    report = translations(mirror_sources())
    STATUS.write_text(report, encoding="utf-8")
    print(report, end="")


def stage_home(target: Path, sources: dict[Path, tuple[str, bytes]]) -> None:
    # Never restore upstream widgets. A removed guide must not break the landing page.
    def link(match: re.Match) -> str:
        if Path(match[2]) in sources:
            return match[0]
        print(f"Home link omitted: {match[2]}")
        return "" if match[3] or ":material-" in match[1] else match[1]

    home = (ROOT / "home.md").read_text(encoding="utf-8")
    home = re.sub(r"\[([^\]]+)\]\(([^)#]+\.md)(?:#[^)]+)?\)(\{[^}]+\})?", link, home)
    name = "index.md" if Path("index.md") in sources else "README.md"
    (target / name).write_text(home, encoding="utf-8")


def main(checkout: Path, stage: bool) -> None:
    revision = git(checkout, "rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()
    sources = read_sources(checkout, revision)
    if stage:
        if REVISION.read_text(encoding="ascii").strip() != revision:
            raise SystemExit("Build checkout does not match upstream/REVISION")
        target = checkout / "docs"
        stage_home(target, sources)
        print(translations(sources, target), end="")
        for asset in (ROOT / "docs/assets").rglob("*"):
            if not asset.is_file() or asset.suffix == ".md":
                continue
            dest = target / asset.relative_to(ROOT / "docs")
            if dest.exists():
                print(f"Keeping upstream asset: {dest.relative_to(target)}")
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(asset, dest)
        return

    added, changed, removed = sync_mirror(sources)
    report = translations(sources)
    STATUS.write_text(report, encoding="utf-8")
    if not REVISION.exists() or REVISION.read_text(encoding="ascii").strip() != revision:
        REVISION.write_text(revision + "\n", encoding="ascii")
    print(f"{len(sources)} Markdown files at {revision}: {added} added, {changed} changed, {removed} removed")
    print(f"\n{report}", end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("checkout", nargs="?", type=Path, help="Sync from a vLLM checkout")
    mode.add_argument("--stage", type=Path, help="Apply translations to a fresh build checkout")
    mode.add_argument("--status", action="store_true", help="Refresh the report from the local mirror")
    args = parser.parse_args()
    if args.status:
        refresh_status()
    else:
        main(args.stage or args.checkout, args.stage is not None)
