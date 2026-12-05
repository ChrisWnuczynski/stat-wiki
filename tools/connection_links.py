"""Conservative conversion of prose Connections sections for the pilot."""
from __future__ import annotations

from collections.abc import Mapping
import re

LINK = re.compile(r"\[([^\n\[\]]+)]\(([^)\s]+)\)")
CITATION = re.compile(r"\{\{cite:[^}]+}}", re.I)
INTERNAL = re.compile(r"(?:\.\.?/)*(?:[\w-]+/)*[\w-]+\.qmd(?:#[\w-]+)?$", re.UNICODE)
NUMERICAL_TERMS = re.compile(r"\S+")


def to_link_list(text: str, leads: Mapping[str, str]) -> list[str] | None:
    """Return up to six unique items, or None if citations need an editor.

    Preserve a usable explicitly marked clause. Links embedded in prose do
    not always have a standalone clause, so use the target's verified lead
    instead. A no-link section returns [] so the caller can log it.
    """
    if CITATION.search(text):
        return None
    items: list[str] = []
    seen: set[str] = set()
    for line in text.splitlines():
        matches = list(LINK.finditer(line))
        for i, match in enumerate(matches):
            label, href = match.groups()
            if not INTERNAL.fullmatch(href) or href in seen:
                continue
            end = matches[i + 1].start() if i + 1 < len(matches) else len(line)
            tail = line[match.end():end].strip()
            explicit = re.match(r"^[:—-]\s*(.+)$", tail)
            clause = explicit[1] if explicit else leads.get(href, "")
            if not clause:
                continue
            words = NUMERICAL_TERMS.findall(clause)
            if len(words) > 25:
                # Do not cut a factual claim mid-sentence. Only a complete
                # shorter sentence can be retained without rewriting it.
                first = re.split(r"(?<=[.!?])\s+", clause, maxsplit=1)[0]
                if len(NUMERICAL_TERMS.findall(first)) > 25:
                    continue
                clause = first
            seen.add(href)
            items.append(f"- [{label}]({href}): {clause.strip()}")
            if len(items) == 6:
                return items
    return items
