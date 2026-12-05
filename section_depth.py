"""Per-section depth tags (Core / Extension / Skip on first pass) — STA-1015.

Accessibility brainstorm session 29 (Chris option B): rather than mandating one
fixed section order, let readers see which sections of a page are Core,
Extension, or Skip on first pass. Each badge is programmatically determinable
via visible text, a visually-hidden ``Section depth: `` prefix, and a
``data-section-depth`` attribute (never colour alone).

Pilot set: central-limit-theorem, kaplan-meier-estimator, normal-distribution.
"""

from __future__ import annotations

import re

DEPTH_LABELS: dict[str, str] = {
    "core": "Core",
    "extension": "Extension",
    "skip-on-first-pass": "Skip on first pass",
}

PILOT_SECTION_DEPTHS: dict[str, dict[str, str]] = {
    "central-limit-theorem": {
        "statement": "core",
        "motivating-example": "core",
        "intuition": "core",
        "key-results": "core",
        "generalizations": "extension",
        "related-concepts": "extension",
        "statistical-use": "core",
        "common-misconceptions": "core",
        "check-yourself": "core",
        "history": "skip-on-first-pass",
        "examples": "extension",
    },
    "kaplan-meier-estimator": {
        "intuition": "core",
        "definition": "core",
        "properties": "skip-on-first-pass",
        "statistical-use": "core",
        "worked-example": "core",
        "common-misconceptions": "core",
        "assumptions-and-limits": "extension",
        "connections": "extension",
        "check-yourself": "core",
        "history": "skip-on-first-pass",
    },
    "normal-distribution": {
        "motivating-example": "core",
        "definition": "core",
        "properties": "extension",
        "related-distributions": "extension",
        "used-in": "core",
        "generating-random-samples": "skip-on-first-pass",
        "worked-example": "core",
        "examples": "extension",
        "common-misconceptions": "core",
        "check-yourself": "core",
        "history": "skip-on-first-pass",
    },
}

_SECTION_DEPTH_STYLE_BLOCK = """```{=html}
<style id="section-depth-styles">
.section-depth-bar{margin:-0.25rem 0 0.75rem}
.section-depth{display:inline-block;padding:0.12rem 0.55rem;border:1px solid currentColor;border-radius:999px;font-size:0.78rem;font-weight:600;line-height:1.4;letter-spacing:0.02em}
.section-depth-core{color:#14532d;background:#ecfdf5}
.section-depth-extension{color:#1e3a8a;background:#eff6ff}
.section-depth-skip-on-first-pass{color:#7c2d12;background:#fff7ed}
body.quarto-dark .section-depth-core{color:#86efac;background:#12291c}
body.quarto-dark .section-depth-extension{color:#93c5fd;background:#152238}
body.quarto-dark .section-depth-skip-on-first-pass{color:#fdba74;background:#2e1a10}
@media (forced-colors:active){.section-depth{color:CanvasText;background:Canvas;border-color:CanvasText}}
</style>
```"""

_H2_ANCHOR_RE = re.compile(r"(?m)^(## [^\n]*\{#([a-z0-9-]+)[^}]*\})[ \t]*$")


def render_depth_badge(tag: str) -> str:
    if tag not in DEPTH_LABELS:
        raise ValueError(f"Unknown section depth tag: {tag!r}")
    label = DEPTH_LABELS[tag]
    return (
        "```{=html}\n"
        f'<p class="section-depth-bar" data-section-depth="{tag}">'
        f'<span class="section-depth section-depth-{tag}">'
        f'<span class="visually-hidden">Section depth: </span>{label}</span></p>\n'
        "```"
    )


def apply_section_depth_tags(markdown: str, slug: str) -> str:
    """Attach per-section depth tags to a pilot article without altering section order."""
    mapping = PILOT_SECTION_DEPTHS.get(slug)
    if not mapping:
        return markdown
    if 'id="section-depth-styles"' in markdown:
        return markdown

    tagged = 0

    def repl(match: re.Match[str]) -> str:
        nonlocal tagged
        heading = match.group(1)
        anchor = match.group(2)
        tag = mapping.get(anchor)
        if not tag:
            return match.group(0)
        tagged += 1
        return f"{heading}\n\n{render_depth_badge(tag)}"

    updated = _H2_ANCHOR_RE.sub(repl, markdown)
    if not tagged:
        return markdown
    m_first_h2 = _H2_ANCHOR_RE.search(updated)
    if m_first_h2:
        idx = m_first_h2.start()
        return f"{updated[:idx]}{_SECTION_DEPTH_STYLE_BLOCK}\n\n{updated[idx:]}"
    return f"{updated.rstrip()}\n\n{_SECTION_DEPTH_STYLE_BLOCK}\n"
