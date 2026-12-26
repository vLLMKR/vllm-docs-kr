"""Overlay unchanged Markdown blocks on the newest source, never the reverse."""

import re
from collections import Counter, defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Block:
    line: int
    kind: str
    text: str
    scope: tuple

    @property
    def key(self):
        return self.scope, self.text

    @property
    def shape(self):
        if self.kind in ("literal", "tab", "snippet"):
            return self.kind, tuple(line.rstrip() for line in self.text.splitlines())
        return self.kind, re.findall(r'\]\(([^)]+)\)', self.text)


def kind(line):
    stripped = line.lstrip()
    if stripped.startswith("--8<--"):
        return "snippet"
    if stripped.startswith("=== "):
        return "tab"
    if stripped.startswith(("```", "~~~", "<!--")):
        return "literal"
    match = re.match(r"(#{1,6}|[-*+]|\d+\.|(?:!!!|\?\?\?\+?) +[\w-]+)\s", stripped)
    if match:
        return match[1]
    return "table" if stripped.startswith("|") else "text"


def blocks(text):
    lines = text.splitlines(keepends=True)
    section = tab = ""
    headings = {}
    result = []
    i = 0
    while i < len(lines):
        start = i
        first = lines[i].strip()
        i += 1
        if not first:
            continue
        token = kind(lines[start])
        fence = re.match(r"(`{3,}|~{3,})", first)
        if fence or (start == 0 and first == "---"):
            delimiter = fence[1] if fence else "---"
            while i < len(lines):
                candidate = lines[i].strip()
                if candidate == delimiter or (fence and candidate.startswith(delimiter)
                                               and not candidate.strip(delimiter[0])):
                    break
                i += 1
            if i == len(lines):
                return None
            i += 1
            token = "literal"
        elif token == "literal":
            while "-->" not in lines[i - 1]:
                if i == len(lines):
                    return None
                i += 1
        elif token == "snippet":
            if first.startswith(("--8<-- [start:", "--8<-- [end:")):
                section, tab, headings = first, "", {}
        elif token == "tab":
            tab = first
        elif token.startswith("#"):
            headings = {n: h for n, h in headings.items() if n < len(token)}
            headings[len(token)] = first
            tab = ""
        elif not token.startswith(("!!!", "???")):
            continuation = "table" if token == "table" else "text"
            while i < len(lines) and lines[i].strip() and kind(lines[i]) == continuation:
                i += 1
        scope = section, tuple(headings.values()), tab
        result.append(Block(start, token, "".join(lines[start:i]).rstrip("\r\n"), scope))
    return result


def merge_translation(reviewed, translated, latest):
    """Reuse exact, unambiguous matches only when the reviewed pair aligns."""
    old, ko, new = map(blocks, (reviewed, translated, latest))
    if not old or not ko or not new or len(old) != len(ko):
        return None
    if any(a.shape != b.shape for a, b in zip(old, ko)):
        return None

    candidates = defaultdict(list)
    for a, b in zip(old, ko):
        if a.kind not in ("literal", "tab", "snippet"):
            candidates[a.key].append(b.text)
    current = Counter(b.key for b in new)
    replacements = {
        key: values[0] for key, values in candidates.items()
        if len(values) == current[key] and len(set(values)) == 1 and values[0] != key[1]
    }
    if not replacements:
        return None
    lines = latest.splitlines(keepends=True)
    for block in reversed(new):
        if block.key in replacements:
            end = block.line + block.text.count("\n")
            ending = lines[end][len(lines[end].rstrip("\r\n")):]
            lines[block.line:end + 1] = [replacements[block.key] + ending]
    return "".join(lines)
