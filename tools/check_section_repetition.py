"""Flag repeated prose and repeated example values within concept pages.

This tool is read-only. An optional explicit list of slugs scopes the report
to a pilot. It does not edit article text or write a repository baseline.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from decimal import Decimal
from itertools import combinations
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1] / "research" / "content"
EXCLUDED = {"history", "see also", "references"}
H2 = re.compile(r"^##[ \t]+(.+?)\s*$")
CODE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
INLINE_CODE = re.compile(r"`+[^`]*`+")
CITE = re.compile(r"\{\{cite:[^}]+}}(?:\s*\((?:pp?\.|§|ch\.|sec\.).*?\))?", re.I)
LINK = re.compile(r"!?\[([^\[\]]+)]\([^\n)]*\)")
MATH = re.compile(r"(?<!\\)\$\$.*?(?<!\\)\$\$|(?<!\\)\$(?!\$)[^\n$]*?(?<!\\)\$", re.S)
WORD = re.compile(r"[^\W\d_]+", re.UNICODE)
NUMBER = re.compile(r"(?<![\w.])[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?!\w|\.\d)")
TRIVIAL = {Decimal(i) for i in (0, 1, 2, 3, 4, 5, 10, 100)} | {Decimal("0.5")}


@dataclass(frozen=True)
class Finding:
    kind: str
    left: str
    right: str
    shared: int
    containment: float


def sections(text: str) -> dict[str, str]:
    chunks: dict[str, list[str]] = {}
    current: str | None = None
    fence: str | None = None
    for line in text.splitlines():
        marker = CODE.match(line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not line[marker.end():].strip():
                fence = None
            continue
        if marker:
            fence = marker[1]
            continue
        heading = H2.match(line)
        if heading:
            key = re.split(r"\s+—\s+|\s+\{#", heading[1], maxsplit=1)[0].strip()
            current = key if key.casefold() not in EXCLUDED else None
            continue
        if current:
            chunks.setdefault(current, []).append(line)
    return {key: "\n".join(value) for key, value in chunks.items()}


def plain(text: str) -> str:
    stripped = LINK.sub(r"\1", CITE.sub(" ", INLINE_CODE.sub(" ", text)))
    return unicodedata.normalize("NFKC", stripped).casefold()


def shingles(text: str) -> set[tuple[str, ...]]:
    tokens = WORD.findall(MATH.sub(" ", plain(text)))
    return {tuple(tokens[i:i+5]) for i in range(len(tokens) - 4)}


def values(text: str) -> set[Decimal]:
    out = set()
    for raw in NUMBER.findall(plain(text)):
        num = Decimal(raw)
        if num in TRIVIAL or (num == num.to_integral_value() and 1400 <= num <= 2100):
            continue
        out.add(num)
    return out


def measure(left: set, right: set) -> tuple[int, float]:
    shared = len(left & right)
    size = min(len(left), len(right))
    return shared, shared / size if size else 0.0


def inspect(text: str) -> list[Finding]:
    entries = [(key, shingles(body), values(body)) for key, body in sections(text).items()]
    findings: list[Finding] = []
    for (left, words_a, nums_a), (right, words_b, nums_b) in combinations(entries, 2):
        for kind, a, b, minimum, threshold in (("repeat", words_a, words_b, 10, 0.30), ("numbers", nums_a, nums_b, 4, 0.60)):
            shared, ratio = measure(a, b)
            if shared >= minimum and ratio >= threshold:
                findings.append(Finding(kind, left, right, shared, ratio))
    return findings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slugs", nargs="*")
    parser.add_argument("--check", action="store_true", help="fail if eligible prose repeats are found")
    args = parser.parse_args()
    paths = [ROOT / f"{slug}.md" for slug in args.slugs] if args.slugs else sorted(ROOT.glob("*.md"))
    repeated = 0
    for path in paths:
        for finding in inspect(path.read_text(encoding="utf-8")):
            repeated += finding.kind == "repeat"
            print(f"{path.stem}: {finding.kind}: {finding.left} / {finding.right} ({finding.shared}, {finding.containment:.3f})")
    if repeated and args.check:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
