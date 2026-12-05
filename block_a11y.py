"""Programmatic names for named article blocks (STA-865).

Quarto renders theorem/definition/example titles as a ``<span><strong>`` inside
a plain ``<p>``, the chapter guide as an unheaded ``<div class="chapter-guide">``,
and the infobox as an unlabelled ``<div class="infobox">``. Screen-reader users
navigating by headings or landmarks therefore miss these blocks.

This idempotent post-render pass gives all three block types programmatic names
with no visual layout change:
1. Theorem, definition, example, proposition, corollary, lemma, and remark
   titles become real headings one level below their enclosing section heading.
2. Each ``.chapter-guide`` gets a visually-hidden ``<h2>`` using its existing
   "What you need first" text (or "Study guide" when absent).
3. Each ``.infobox`` becomes a ``role="region"`` labelled by its title (falling
   back to the page ``<h1>`` title).
"""

from __future__ import annotations

import re
import sys
from html import escape
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE_DIR = ROOT / "_site"

_HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
_NAMED_BLOCK_CLASSES = frozenset(
    {"theorem", "definition", "example", "proposition", "corollary", "lemma", "remark"}
)
_VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "source", "track", "wbr",
}
_BLOCK_HEADING_STYLE = (
    "font-size:inherit;font-family:inherit;font-weight:700;"
    "line-height:inherit;margin:0 0 0.35rem;border:0;padding:0"
)
_TITLE_P_RE = re.compile(
    r"^(?P<lead>\s*)<p\b[^>]*>\s*"
    r"<span\b[^>]*\bclass=\"[^\"]*\b(?P<cls>theorem-title|proof-title)\b[^\"]*\"[^>]*>"
    r"(?P<title>.*?)</span>(?P<rest>.*?)</p>",
    flags=re.S,
)


def _classes(attrs) -> set[str]:
    for key, value in attrs:
        if key == "class" and value:
            return set(value.split())
    return set()


def _attr(attrs, name: str) -> str | None:
    for key, value in attrs:
        if key == name:
            return value
    return None


def _tag_end(text: str, start: int) -> int:
    quote = ""
    for index in range(start, len(text)):
        char = text[index]
        if quote:
            if char == quote:
                quote = ""
            continue
        if char in "\"'":
            quote = char
        elif char == ">":
            return index
    raise ValueError("Unclosed tag")


class _PlainText(HTMLParser):
    """Readable plain text for an accessible name, skipping hidden/math annotation nodes."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.stack: list[bool] = []
        self.skip = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        hidden = (
            tag in {"math", "script", "style", "annotation"}
            or bool(_classes(attrs) & {"math", "katex"})
            or _attr(attrs, "aria-hidden") == "true"
        )
        if not self.skip and not hidden and tag in {"br", "p", "div"}:
            self.parts.append(" ")
        if tag not in _VOID:
            self.stack.append(hidden)
            self.skip += hidden

    def handle_endtag(self, tag: str) -> None:
        if tag not in _VOID and self.stack:
            self.skip -= self.stack.pop()

    def handle_startendtag(self, tag: str, attrs) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        if not self.skip:
            self.parts.append(data)


def _plain(fragment: str) -> str:
    parser = _PlainText()
    parser.feed(fragment)
    parser.close()
    return re.sub(r"\s+", " ", "".join(parser.parts)).strip()


class _BlockScanner(HTMLParser):
    """Locate infobox, chapter-guide, and theorem/definition/example divs inside <main>."""

    def __init__(self, text: str) -> None:
        super().__init__(convert_charrefs=False)
        self.text = text
        self.line_starts = [0]
        for idx, ch in enumerate(text):
            if ch == "\n":
                self.line_starts.append(idx + 1)
        self.in_main = 0
        self.skip_stack: list[str] = []
        self.current_heading_level = 1
        self.page_title = ""
        self._capture_h1: list[str] | None = None
        self._h1_depth = 0
        self._div_stack: list[dict | None] = []
        self.blocks: list[dict] = []

    def _pos(self) -> int:
        line, col = self.getpos()
        return self.line_starts[line - 1] + col

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in _VOID:
            return
        pos = self._pos()
        classes = _classes(attrs)
        if tag == "main":
            self.in_main += 1
        if tag in {"nav", "footer"} or (tag == "header" and self.in_main == 0):
            self.skip_stack.append(tag)
        if self._capture_h1 is not None:
            self._capture_h1.append(self.get_starttag_text())
            self._h1_depth += 1
        elif tag == "h1" and not self.page_title and not self.skip_stack:
            self._capture_h1 = []
            self._h1_depth = 1
        if self.in_main and not self.skip_stack and tag in _HEADING_TAGS:
            # Ignore headings we already synthesised inside named blocks or chapter-guide.
            if "block-heading" not in classes and "visually-hidden" not in classes:
                self.current_heading_level = int(tag[1])
        if tag == "div":
            if self.in_main and not self.skip_stack:
                open_end = _tag_end(self.text, pos)
                kind = None
                if "infobox" in classes:
                    kind = "infobox"
                elif "chapter-guide" in classes:
                    kind = "chapter-guide"
                elif classes & _NAMED_BLOCK_CLASSES:
                    kind = "named"
                if kind is not None:
                    self._div_stack.append(
                        {
                            "kind": kind,
                            "start": pos,
                            "open_end": open_end,
                            "attrs": attrs,
                            "section_level": self.current_heading_level,
                        }
                    )
                    return
            self._div_stack.append(None)

    def handle_endtag(self, tag: str) -> None:
        if tag in _VOID:
            return
        if self._capture_h1 is not None:
            self._h1_depth -= 1
            if self._h1_depth == 0:
                self.page_title = _plain("".join(self._capture_h1))
                self._capture_h1 = None
            else:
                self._capture_h1.append(f"</{tag}>")
        if tag == "div" and self._div_stack:
            item = self._div_stack.pop()
            if item is not None:
                close_end = self.text.find(">", self._pos())
                if close_end >= 0:
                    item["close_start"] = self._pos()
                    item["end"] = close_end + 1
                    self.blocks.append(item)
        if tag == "main" and self.in_main:
            self.in_main -= 1
        if self.skip_stack and tag == self.skip_stack[-1]:
            self.skip_stack.pop()

    def handle_startendtag(self, tag: str, attrs) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        if self._capture_h1 is not None:
            self._capture_h1.append(escape(data))


def _infobox_label(inner: str, page_title: str) -> str:
    match = re.search(r'<div\b[^>]*\bclass="[^"]*\binfobox-title\b[^"]*"[^>]*>(.*?)</div>', inner, flags=re.S)
    if match:
        title = _plain(match.group(1))
        if title:
            return title
    return page_title or "Summary"


def _chapter_guide_heading(inner: str) -> str:
    if re.search(r"What you need first", inner, flags=re.I):
        return "What you need first"
    return "Study guide"


def accessible_blocks(html: str) -> str:
    """Give infoboxes, chapter guides, and theorem/definition/example blocks programmatic names."""
    scanner = _BlockScanner(html)
    scanner.feed(html)
    scanner.close()
    if not scanner.blocks:
        return html

    edits: list[tuple[int, int, str]] = []
    for block in scanner.blocks:
        kind = block["kind"]
        start = block["start"]
        open_end = block["open_end"]
        close_start = block["close_start"]
        inner = html[open_end + 1 : close_start]

        if kind == "infobox":
            attrs = block["attrs"]
            additions: list[str] = []
            if _attr(attrs, "role") is None:
                additions.append(' role="region"')
            if _attr(attrs, "aria-label") is None and _attr(attrs, "aria-labelledby") is None:
                label = escape(_infobox_label(inner, scanner.page_title), quote=True)
                additions.append(f' aria-label="{label}"')
            if additions:
                edits.append((open_end, open_end, "".join(additions)))

        elif kind == "chapter-guide":
            if re.search(r"<h[1-6]\b", inner, flags=re.I):
                continue
            heading_text = escape(_chapter_guide_heading(inner))
            edits.append((open_end + 1, open_end + 1, f'\n<h2 class="visually-hidden">{heading_text}</h2>'))

        elif kind == "named":
            if re.search(r'<h[1-6]\b[^>]*\bblock-heading\b', inner, flags=re.I):
                continue
            match = _TITLE_P_RE.match(inner)
            if not match:
                continue
            level = min(max(block["section_level"] + 1, 2), 6)
            cls = match.group("cls")
            title_html = match.group("title")
            rest_html = match.group("rest").lstrip()
            lead = match.group("lead")
            heading = (
                f'{lead}<h{level} class="{cls} block-heading" '
                f'style="{_BLOCK_HEADING_STYLE}">{title_html}</h{level}>'
            )
            if rest_html:
                replacement = f"{heading}\n<p>{rest_html}</p>"
            else:
                replacement = heading
            rep_start = open_end + 1
            rep_end = rep_start + match.end()
            edits.append((rep_start, rep_end, replacement))

    if not edits:
        return html
    # Apply edits right-to-left so earlier offsets stay valid.
    for s, e, new in sorted(edits, key=lambda item: (item[0], item[1]), reverse=True):
        html = html[:s] + new + html[e:]
    return html


def main(site_dir: Path = SITE_DIR) -> None:
    if not site_dir.is_dir():
        raise SystemExit(f"Missing site: {site_dir}")
    changed = 0
    for path in sorted(site_dir.rglob("*.html")):
        if "site_libs" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        if "<title>Redirect</title>" in text and "var redirects" in text:
            continue
        if (
            "infobox" not in text
            and "chapter-guide" not in text
            and "theorem-title" not in text
            and "proof-title" not in text
        ):
            continue
        updated = accessible_blocks(text)
        if updated != text:
            path.write_text(updated, encoding="utf-8")
            changed += 1
    print(f"Named block headings and landmarks on {changed} pages")


if __name__ == "__main__":
    sys.exit(main() or 0)
