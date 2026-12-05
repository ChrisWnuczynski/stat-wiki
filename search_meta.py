"""Write what search engines read about each page, after quarto render.

- Every page gets a meta description of its own. A page keeps the description
  it was written with when that is specific to it (the laboratories have
  one). Otherwise the description is the page's opening sentences: the
  summary under a chapter's title, the first paragraph of a topic page, the
  text of a question. Simple maths becomes plain text (theta, X_0 and t^2
  become θ, X₀ and t²); a sentence with harder maths ends the description
  there. A page with no usable opening gets a sentence made from its title.
  The same text becomes the Open Graph and Twitter description, so a shared
  link describes its own page.
- The home page gets a longer title naming StatWiki.io, the site
  description, and WebSite structured data giving Google the site's name
  and the alternatives to use if that name is taken.
- sitemap.xml lists the home page at the site root, its canonical URL,
  rather than at index.html.
- Every page title ends in "- StatWiki.io", so the site is told apart from
  the older StatWiki (SPSS/SEM) in search results. A question page's title
  also says it is a practice question, so it never reads the same as the
  article of the same name.
- Pages carry Schema.org structured data: a DefinedTerm for each concept
  article, gathered in one DefinedTermSet on the glossary page; Education
  Q&A on answered question pages; a LearningResource on chapters and labs;
  a BreadcrumbList on every inner page; and a SearchAction in the home
  page's WebSite block.
- The "Edit this page" action Quarto generates points at the generated
  .qmd, which is not in the repository, so it 404s. Each page's edit link
  is rewritten to the tracked file the page was generated from; a page
  with no single tracked source gets a pre-filled suggestion form instead.
  The "Report an issue" action is left alone.
- sitemap.xml entries use each page's own canonical URL, and each entry
  gains a <lastmod> from the last commit that touched the page's tracked
  source — never the build date. A page whose source has no history in
  this checkout keeps no <lastmod> rather than a made-up one.
- search.json drops the leading "Skip to main content" text that Quarto
  indexes from _theme-body.html, while rendered pages keep the skip link.

Google ignores a description repeated on many pages. Two pages that end up
with the same one get their titles put in front; any still shared are
reported, without stopping the build.
"""

from __future__ import annotations

import html
import json
import re
import subprocess
import sys
import urllib.parse
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

SITE = "https://www.statwiki.io/"
SITE_NAME = "StatWiki"
TITLE_SUFFIX = f" – {SITE_NAME}.io"
# Google tries these in order if it does not use SITE_NAME. The lowercase
# domain is its documented last resort.
ALTERNATE_NAMES = ["StatWiki.io", "statwiki.io"]
HOME_TITLE = "StatWiki.io: Statistics notes, practice questions and labs"
REPO_URL = "https://github.com/ChrisWnuczynski/stat-wiki"
EDIT_BASE = f"{REPO_URL}/edit/main/"
ISSUE_BASE = f"{REPO_URL}/issues/new"
TERM_SET_ID = f"{SITE}reference/glossary.html#defined-term-set"
DESCRIPTION = (
    "A statistics study wiki: chapters from probability to statistical learning, "
    "practice questions with worked answers, interactive labs and R in your browser."
)
LIMIT = 160  # Google cuts a snippet at about this many characters.
SHORTEST = 50

# Share and search text names no course code and no code host.
BANNED = re.compile(r"STAT\s*\d|github", re.I)

ROOT = Path(__file__).resolve().parent
SITE_DIR = ROOT / "_site"


# ---------------------------------------------------------------- maths

GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "varepsilon": "ε",
    "zeta": "ζ", "eta": "η", "theta": "θ", "vartheta": "ϑ", "iota": "ι", "kappa": "κ",
    "lambda": "λ", "mu": "μ", "nu": "ν", "xi": "ξ", "pi": "π", "rho": "ρ", "sigma": "σ",
    "tau": "τ", "upsilon": "υ", "phi": "φ", "varphi": "φ", "chi": "χ", "psi": "ψ", "omega": "ω",
    "Gamma": "Γ", "Delta": "Δ", "Theta": "Θ", "Lambda": "Λ", "Xi": "Ξ", "Pi": "Π",
    "Sigma": "Σ", "Phi": "Φ", "Psi": "Ψ", "Omega": "Ω",
}
SYMBOLS = {
    "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "ne": "≠", "neq": "≠", "to": "→",
    "rightarrow": "→", "infty": "∞", "cdot": "·", "times": "×", "sim": "~", "ldots": "…",
    "dots": "…", "cdots": "…", "in": "∈", "notin": "∉", "mid": "|", "pm": "±", "approx": "≈",
    "subset": "⊂", "subseteq": "⊆", "cup": "∪", "cap": "∩", "emptyset": "∅", "partial": "∂",
    "propto": "∝", "perp": "⊥", "ell": "ℓ", "vert": "|", "lvert": "|", "rvert": "|",
    "langle": "⟨", "rangle": "⟩", "quad": " ", "qquad": " ", "{": "{", "}": "}", "%": "%",
    "_": "_", ",": " ", ";": " ", ":": " ", " ": " ", "!": "", "log": "log", "exp": "exp",
    "ln": "ln", "max": "max", "min": "min", "sin": "sin", "cos": "cos", "det": "det",
}
DROPPED = {"left", "right", "big", "Big", "bigg", "Bigg", "displaystyle", "textstyle", "limits"}
WRAPPERS = {
    "mathrm", "operatorname", "text", "textrm", "textit", "mathbf", "boldsymbol", "bm",
    "mathbb", "mathcal", "mathit", "mathsf", "mathtt", "textbf", "emph",
}
ACCENTS = {"hat": "̂", "widehat": "̂", "bar": "̄", "overline": "̄",
           "tilde": "̃", "widetilde": "̃", "dot": "̇"}
SUB = dict(zip("0123456789+-=()aehijklmnoprstuvx", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓ"))
SUP = dict(zip("0123456789+-=()abcdefghijklmnoprstuvwxyzT", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖʳˢᵗᵘᵛʷˣʸᶻᵀ"))
SUP["*"] = "*"
SUP["′"] = "′"


class Hard(Exception):
    """Maths with no faithful plain-text form."""


# Marks the end of an operator name such as Var or log: a space follows it
# when a letter or digit comes next, as in Var X, but not before a bracket.
WORD = "\x01"
TOKEN = re.compile(r"\\[A-Za-z]+|\\.|[{}^_]|[^\\{}^_]")


def latex_to_text(source: str) -> str:
    """Plain text for simple inline maths. Raise Hard for anything else."""
    tokens = TOKEN.findall(source.replace("\n", " "))
    out, rest = _sequence(tokens, 0, closing=False)
    if rest != len(tokens):
        raise Hard(source)
    text = re.sub(WORD + r"(?=\w)", " ", out).replace(WORD, "")
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        raise Hard(source)
    return text


def _sequence(tokens: list[str], i: int, closing: bool) -> tuple[str, int]:
    parts: list[str] = []
    while i < len(tokens):
        tok = tokens[i]
        if tok == "}":
            if closing:
                return "".join(parts), i + 1
            raise Hard("unbalanced")
        if tok in "^_":
            if not parts:
                raise Hard("script without base")
            body, i = _argument(tokens, i + 1)
            table = SUP if tok == "^" else SUB
            if tok == "^" and body in ("\\prime", "'"):
                parts.append("′")
                continue
            if not body or any(ch not in table for ch in body):
                raise Hard(f"script {body!r}")
            parts.append("".join(table[ch] for ch in body))
            continue
        text, i = _atom(tokens, i)
        parts.append(text)
    if closing:
        raise Hard("unclosed group")
    return "".join(parts), i


def _argument(tokens: list[str], i: int) -> tuple[str, int]:
    """One argument: a braced group or a single atom."""
    if i >= len(tokens):
        raise Hard("missing argument")
    if tokens[i] == "{":
        return _sequence(tokens, i + 1, closing=True)
    return _atom(tokens, i)


def _atom(tokens: list[str], i: int) -> tuple[str, int]:
    tok = tokens[i]
    if tok == "{":
        return _sequence(tokens, i + 1, closing=True)
    if not tok.startswith("\\"):
        if tok in "&$#~":
            raise Hard(tok)
        return ("" if tok.isspace() else tok), i + 1
    name = tok[1:]
    if name in GREEK:
        return GREEK[name], i + 1
    if name in SYMBOLS:
        symbol = SYMBOLS[name]
        return (symbol + WORD if symbol.isalpha() and len(symbol) > 1 else symbol), i + 1
    if name in DROPPED:
        return "", i + 1
    if name == "prime":
        return "′", i + 1
    if name in WRAPPERS:
        body, j = _argument(tokens, i + 1)
        return (body + WORD if body.isalpha() and len(body) > 1 else body), j
    if name in ACCENTS:
        body, j = _argument(tokens, i + 1)
        if len(body) != 1:
            raise Hard(f"accent over {body!r}")
        return body + ACCENTS[name], j
    if name in ("frac", "dfrac", "tfrac"):
        top, j = _argument(tokens, i + 1)
        bottom, j = _argument(tokens, j)
        wrap = lambda s: s if re.fullmatch(r"[\w.′]+", s) else f"({s})"  # noqa: E731
        return f"{wrap(top)}/{wrap(bottom)}", j
    if name == "sqrt":
        body, j = _argument(tokens, i + 1)
        return ("√" + body) if re.fullmatch(r"[\w.]+", body) else f"√({body})", j
    raise Hard(name)


# ---------------------------------------------------------------- reading pages

SKIP_TAGS = {"script", "style", "nav", "table", "figure", "pre", "button", "svg", "img", "details", "header", "form"}
SKIP_CLASSES = {
    "hatnote", "infobox", "mainarticle", "callout", "level", "qnav", "qpos", "pager",
    "proof-title", "theorem-title", "quarto-appendix", "portal-box", "ask-statwiki",
    "sourceCode", "cell-output", "code-copy-button", "lab-root",
}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
HARD = "\x00"


class Opening(HTMLParser):
    """The paragraphs of a page's main text, in order, with maths marked."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_main = False
        self.depth = 0  # elements open inside <main>
        self.skip_at: int | None = None
        self.math_at: int | None = None
        self.math_display = False
        self.math: list[str] = []
        self.p_at: int | None = None
        self.p: list[str] = []
        self.paragraphs: list[str] = []
        self.hatnote: str | None = None
        self.hat: list[str] | None = None

    def handle_starttag(self, tag, attrs):
        if tag == "main" and not self.in_main:
            self.in_main = True
            self.depth = 0
            return
        if not self.in_main or tag in VOID:
            return
        self.depth += 1
        if self.skip_at is not None:
            return
        classes = set((dict(attrs).get("class") or "").split())
        if tag in SKIP_TAGS or classes & SKIP_CLASSES:
            self.skip_at = self.depth
            if "hatnote" in classes and self.hatnote is None:
                self.hat = []
            return
        if tag == "span" and "math" in classes:
            self.math_at = self.depth
            self.math_display = "display" in classes
            self.math = []
            return
        if tag in ("p", "li") and self.p_at is None:
            self.p_at = self.depth
            self.p = []

    def handle_endtag(self, tag):
        if not self.in_main or tag in VOID:
            return
        if tag == "main" and self.depth == 0:
            self.in_main = False
            return
        if self.skip_at is not None and self.depth == self.skip_at:
            self.skip_at = None
            if self.hat is not None:
                self.hatnote = re.sub(r"\s+", " ", "".join(self.hat)).strip()
                self.hat = None
        elif self.math_at is not None and self.depth == self.math_at:
            self.math_at = None
            if self.p_at is not None:
                if self.math_display:
                    self.p.append(HARD)
                else:
                    try:
                        self.p.append(latex_to_text("".join(self.math)))
                    except Hard:
                        self.p.append(HARD)
        elif self.p_at is not None and self.depth == self.p_at:
            self.p_at = None
            self.paragraphs.append("".join(self.p))
        self.depth -= 1

    def handle_data(self, data):
        if self.hat is not None:
            self.hat.append(data)
        if not self.in_main or self.skip_at is not None:
            return
        if self.math_at is not None:
            self.math.append(data)
        elif self.p_at is not None:
            self.p.append(data)


LABEL = re.compile(r"^(?:Description|Summary|Definition|Example|Remark|Note)\s*\d*\.\s+")
MARKS = re.compile(r"\[\s*\d+\s*marks?\s*\]", re.I)
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(“\"‘'θμσλπαβγ])")
SKIP_PARAGRAPH = re.compile(r"^(What you need first|Size of this preview|Topic:|Part of )")


def clean(paragraph: str) -> str:
    text = MARKS.sub(" ", paragraph)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\s+([,.;:!?)])", r"\1", text)
    text = re.sub(r"([(])\s+", r"\1", text)
    return LABEL.sub("", text)


def shorten(sentence: str, limit: int = LIMIT) -> str:
    cut = sentence[: limit - 1]
    cut = cut[: cut.rfind(" ")] if " " in cut else cut
    return cut.rstrip(" ,;:–-") + "…"


TERMINAL = re.compile(r"[.!?…][\"”’)\]]*$")


def opening_description(paragraphs: list[str]) -> str | None:
    """The page's first sentences, up to LIMIT characters, or None.

    The description ends at the first displayed formula, the first sentence
    with maths that has no plain-text form, and the first sentence that does
    not end like one (a lead-in such as "They fit:" introduces a formula).
    """
    chosen: list[str] = []
    for raw in paragraphs:
        text = clean(raw)
        if len(text.replace(HARD, "")) < 25:
            if HARD in text:
                return finish(chosen)
            continue
        if SKIP_PARAGRAPH.match(text):
            continue
        for sentence in SENTENCE_END.split(text):
            if HARD in sentence or BANNED.search(sentence) or not TERMINAL.search(sentence):
                return finish(chosen)
            joined = " ".join(chosen + [sentence])
            if len(joined) > LIMIT:
                so_far = len(" ".join(chosen))
                if so_far < SHORTEST:
                    room = LIMIT - so_far - (1 if chosen else 0)
                    return finish(chosen + [shorten(sentence, room)])
                return finish(chosen)
            chosen.append(sentence)
        # Carry on into the next paragraph only while the text is short.
        if len(" ".join(chosen)) >= 90:
            break
    return finish(chosen)


def finish(sentences: list[str]) -> str | None:
    text = " ".join(sentences).strip()
    return text if len(text) >= SHORTEST else None


def title_of(text: str) -> str:
    match = re.search(r"<title>(.*?)</title>", text, re.S)
    title = html.unescape(match.group(1)).strip() if match else ""
    return title.removesuffix(TITLE_SUFFIX).removesuffix(f" – {SITE_NAME}").strip()


HATNOTE = re.compile(
    r"^(?P<kind>[A-Z][a-z]+)(?: taught in| of) (?P<chapter>.+?), part of (?P<part>[^·]+?)\s*(?:·|$)")
QUESTION_HATNOTE = re.compile(r"^(?P<level>Beginner|Intermediate|Advanced)?\s*Topic: (?P<topic>.+?)\s*·")


def fallback(rel: str, title: str, hatnote: str | None = None) -> str:
    """A sentence made from the title, for a page with no usable opening."""
    match = HATNOTE.match(hatnote or "")
    if rel.startswith("articles/") and match:
        kind = match["kind"].lower()
        place = "from" if kind != "topic" else "in"
        article = "an" if kind[0] in "aeiou" else "a"
        part = "" if match["part"] == match["chapter"] else f", in {match['part']}"
        long = f"{title}: {article} {kind} {place} {match['chapter']}{part}, with the questions that use it, on {SITE_NAME}."
        if len(long) <= LIMIT:
            return long
        return f"{title}: {article} {kind} {place} {match['chapter']}, on {SITE_NAME}."
    if rel.startswith("notes/"):
        return f"{title}: chapter notes with definitions, worked examples and practice questions on {SITE_NAME}."
    if rel.startswith("articles/"):
        return f"{title}: what it means, the chapter that teaches it, and the questions that use it, on {SITE_NAME}."
    question = QUESTION_HATNOTE.match(hatnote or "")
    if rel.startswith("questions/") and question:
        level = f"{question['level']} practice" if question["level"] else "Practice"
        base = f"{level} question on {question['topic']}: {title}."
        for ending in (f" Try it, then open the worked answer on {SITE_NAME}.", " Try it, then open the worked answer.", ""):
            if len(base + ending) <= LIMIT:
                return base + ending
    if rel.startswith("questions/"):
        return f"Practice question on {SITE_NAME}: {title}. Try it, then open the worked answer."
    if rel.startswith("files/"):
        return f"{title}: a figure from {SITE_NAME}, with its description, downloads and the pages that use it."
    return f"{title} on {SITE_NAME}, a statistics study wiki of chapters, topic pages and practice questions."


def existing_description(text: str) -> str | None:
    match = re.search(r'<meta name="description" content="([^"]*)">', text)
    return html.unescape(match.group(1)) if match else None


# ---------------------------------------------------------------- page sources
#
# A rendered page's tracked source: the repository file a reader should edit
# to change the page, and the file whose history dates the page. Generated
# pages with no single tracked source map to the generator itself for dating
# and to no file at all for editing (see edit_target).

CHAPTER_DIRS = (
    "sources/book/chapters",
    "sources/stat2003/chapters",
    "sources/stat2004/chapters",
    "sources/stat1301/chapters",
    "sources/using-r/chapters",
    "sources/stat3004/chapters",
    "sources/stat3006/chapters",
    "sources/prep/chapters",
)
PRACTICE_TEX = "sources/practice/stat3500_final_practice.tex"
DEPTH_JSON = "sources/depth-questions.json"
GENERATOR = "build_wiki.py"
ANCHOR = re.compile(r"\{#((?:exr|ex|sol)-[\w-]+)[\s}]")
QUESTION_LIST_PAGES = {"index", "by-topic", "random"}


def chapter_files(root: Path = ROOT) -> dict[str, str]:
    """Chapter file name -> tracked path, across every course's chapters."""
    found: dict[str, str] = {}
    for folder in CHAPTER_DIRS:
        directory = root / folder
        if directory.is_dir():
            for path in sorted(directory.glob("*.qmd")):
                found.setdefault(path.name, f"{folder}/{path.name}")
    return found


def anchor_files(root: Path = ROOT) -> dict[str, str]:
    """Exercise/solution anchor id -> the tracked chapter file holding it."""
    found: dict[str, str] = {}
    for folder in CHAPTER_DIRS:
        directory = root / folder
        if directory.is_dir():
            for path in sorted(directory.glob("*.qmd")):
                for anchor in ANCHOR.findall(path.read_text(encoding="utf-8")):
                    found.setdefault(anchor, f"{folder}/{path.name}")
    return found


_DEPTH_IDS: set[str] | None = None


def depth_ids(root: Path = ROOT) -> set[str]:
    """Question ids that live in the depth-questions file.

    Book research exercises share the exr- prefix, so the pattern alone
    cannot tell a depth question from a book one; membership can.
    """
    global _DEPTH_IDS
    if _DEPTH_IDS is None:
        try:
            rows = json.loads((root / DEPTH_JSON).read_text(encoding="utf-8"))
            _DEPTH_IDS = {row["id"] for row in rows}
        except (OSError, ValueError, KeyError, TypeError):
            _DEPTH_IDS = set()
    return _DEPTH_IDS


def tracked_source(rel: str, chapters: dict[str, str], anchors: dict[str, str],
                   root: Path = ROOT) -> str | None:
    """The tracked file a rendered page (site-relative .html path) came from."""
    parts = rel.split("/")
    stem = parts[-1].removesuffix(".html")
    if rel == "index.html" or rel == "search.html":
        return GENERATOR
    if rel in ("overview.html", "404.html"):
        return f"{stem}.qmd"
    if rel == "history.html":
        return "research/content/history-of-statistics.md"
    if parts[0] == "articles" and len(parts) == 2:
        source = f"research/content/{stem}.md"
        return source if (root / source).is_file() else None
    if parts[0] == "notes" and len(parts) == 2:
        if stem == "index":
            return "sources/book/index.qmd"
        if stem == "final-preparation":
            return "sources/prep/index.qmd"
        if stem == "final-bayesian":
            return "sources/prep/chapters/ian.qmd"
        if stem == "final-applied":
            return "sources/prep/chapters/alan.qmd"
        return chapters.get(f"{stem}.qmd")
    if parts[0] == "labs" and len(parts) == 2:
        source = f"labs/{stem}.qmd"
        return source if (root / source).is_file() else None
    if parts[0] == "questions" and len(parts) == 2:
        if stem in QUESTION_LIST_PAGES:
            return GENERATOR
        if re.fullmatch(r"[cq]-\d+", stem):
            return PRACTICE_TEX
        if stem in depth_ids(root):
            return DEPTH_JSON
        return anchors.get(stem)
    if parts[0] == "answers" and len(parts) == 3:
        group = parts[1]
        if group in ("concepts", "practice"):
            return PRACTICE_TEX
        if group == "depth":
            return DEPTH_JSON
        return anchors.get(stem)
    if parts[0] == "reference":
        if stem == "distributions":
            return "distributions.json"
        if stem == "notation":
            return "general_notation.json"
        if stem == "formulas":
            for name, path in chapters.items():
                if name.endswith("-reference.qmd"):
                    return path
            return None
        return GENERATOR
    if parts[0] == "files" and len(parts) == 2:
        figure = f"sources/book/figures/{stem}.pdf"
        return figure if (root / figure).is_file() else None
    return None


def edit_target(rel: str, chapters: dict[str, str], anchors: dict[str, str],
                root: Path = ROOT) -> str | None:
    """The tracked file the page's edit link should open, if there is one."""
    source = tracked_source(rel, chapters, anchors, root)
    if source is None or source == GENERATOR:
        return None
    return source


def file_iso_lastmod(path: Path) -> str:
    """A file's mtime in the format Quarto stamps sitemap <lastmod> with."""
    ms = path.stat().st_mtime_ns // 1_000_000
    dt = datetime.fromtimestamp(ms / 1000.0, tz=timezone.utc)
    return f"{dt:%Y-%m-%dT%H:%M:%S}.{ms % 1000:03d}Z"


def git_lastmods(sources: set[str], root: Path = ROOT) -> dict[str, str]:
    """Last commit date (ISO 8601) per tracked source, from this checkout.

    A source with no history here — a shallow checkout, or git missing —
    is simply absent from the result; callers then omit <lastmod> rather
    than invent a date.
    """
    dates: dict[str, str] = {}
    for source in sorted(sources):
        try:
            out = subprocess.run(
                ["git", "log", "-1", "--format=%cI", "--", source],
                cwd=root, capture_output=True, text=True, timeout=60,
            )
        except (OSError, subprocess.SubprocessError):
            continue
        date = out.stdout.strip()
        if out.returncode == 0 and date:
            dates[source] = date
    return dates


# ---------------------------------------------------------------- writing pages

def set_meta(text: str, pattern: str, tag: str, after: str) -> str:
    if re.search(pattern, text):
        return re.sub(pattern, lambda _: tag, text, count=1)
    match = re.search(after, text)
    if not match:
        raise SystemExit(f"Nowhere to put {tag[:40]}")
    return text[: match.end()] + "\n" + tag + text[match.end():]


def with_description(text: str, description: str) -> str:
    value = html.escape(description, quote=True)
    text = set_meta(text, r'<meta name="description" content="[^"]*">',
                    f'<meta name="description" content="{value}">', r"</title>")
    for key, attr in (("og:description", "property"), ("twitter:description", "name")):
        text = set_meta(text, rf'<meta {attr}="{key}" content="[^"]*">',
                        f'<meta {attr}="{key}" content="{value}">', r"</title>")
    return text


def canonical_of(text: str, rel: str) -> str:
    """The page's canonical URL: its own canonical link, else its address."""
    match = re.search(r'<link rel="canonical" href="([^"]+)"', text)
    return match.group(1) if match else SITE + rel


def base_title(text: str) -> str:
    """The page title with any site suffix taken off."""
    title = title_of(text)
    return title.removesuffix(TITLE_SUFFIX).strip()


def fix_title(text: str, rel: str) -> str:
    """Standardise the title suffix; mark question pages as questions.

    Quarto titles every page "<title> – StatWiki". The suffix becomes
    "- StatWiki.io" (STA-869), and an individual question page gains a
    "· Practice question" marker so its title cannot be identical to the
    article of the same name.
    """
    match = re.search(r"<title>(.*?)</title>", text, re.S)
    if not match:
        return text
    base = base_title(text)
    if rel.startswith("questions/") and rel.split("/")[-1].removesuffix(".html") not in QUESTION_LIST_PAGES:
        if not base.endswith("· Practice question"):
            base = f"{base} · Practice question"
    new = f"{base}{TITLE_SUFFIX}"
    if html.unescape(match.group(1)).strip() == new:
        return text
    return text[: match.start(1)] + html.escape(new) + text[match.end(1):]


def website_data() -> str:
    data = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": SITE_NAME,
        "alternateName": ALTERNATE_NAMES,
        "url": SITE,
        "description": DESCRIPTION,
        "inLanguage": "en",
        "potentialAction": {
            "@type": "SearchAction",
            "target": {
                "@type": "EntryPoint",
                "urlTemplate": f"{SITE}search.html?query={{search_term_string}}",
            },
            "query-input": "required name=search_term_string",
        },
    }
    body = json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f'<script type="application/ld+json" id="website-data">\n{body}\n</script>'


def json_ld_script(data, element_id: str) -> str:
    body = json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f'<script type="application/ld+json" id="{element_id}">\n{body}\n</script>'


def with_json_ld(text: str, data, element_id: str = "page-data") -> str:
    # Strip the block with the newline this function writes after it, so a
    # second pass over its own output is byte-identical (warm renders).
    text = re.sub(rf'<script type="application/ld\+json" id="{element_id}">.*?</script>\n?', "", text, flags=re.S)
    return text.replace("</head>", json_ld_script(data, element_id) + "\n</head>", 1)


# The section a page sits in, for breadcrumbs: the sidebar's own grouping.
SECTIONS = {
    "articles": ("Topics", "notes/index.html"),
    "notes": ("Topics", "notes/index.html"),
    "questions": ("Question bank", "questions/index.html"),
    "answers": ("Question bank", "questions/index.html"),
    "labs": ("Laboratories", "labs/index.html"),
    "reference": ("Reference", "reference/index.html"),
    "files": ("Files", "files/index.html"),
}


def breadcrumb_data(rel: str, title: str, canonical: str, canonicals: dict[str, str]) -> dict | None:
    if rel == "index.html":
        return None
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE}]
    parts = rel.split("/")
    if len(parts) > 1 and parts[0] in SECTIONS:
        name, index_rel = SECTIONS[parts[0]]
        if rel != index_rel:
            items.append({
                "@type": "ListItem", "position": 2, "name": name,
                "item": canonicals.get(index_rel, SITE + index_rel),
            })
    items.append({"@type": "ListItem", "position": len(items) + 1, "name": title, "item": canonical})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def article_data(title: str, description: str, canonical: str) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "DefinedTerm",
        "name": title,
        "description": description,
        "url": canonical,
        "inDefinedTermSet": {"@id": TERM_SET_ID},
    }


def term_set_data(terms: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "DefinedTermSet",
        "@id": TERM_SET_ID,
        "name": f"{SITE_NAME} glossary of terms",
        "url": f"{SITE}reference/glossary.html",
        "hasDefinedTerm": [
            {"@type": "DefinedTerm", "name": name, "url": url} for name, url in terms
        ],
    }


def learning_resource_data(title: str, description: str, canonical: str, kind: str) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "LearningResource",
        "name": title,
        "description": description,
        "url": canonical,
        "inLanguage": "en",
        "learningResourceType": kind,
        "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": SITE},
    }


MATH_SPAN = re.compile(r'<span class="math (?:inline|display)">(.*?)</span>', re.S)
ANY_TAG = re.compile(r"<[^>]+>")
DETAILS = re.compile(r"<details[^>]*>(.*?)</details>", re.S)
ANSWER_HEADING = re.compile(
    r"<h[23][^>]*>(?:(?!</h[23]>).)*?(?:Answer|Solution)(?:(?!</h[23]>).)*?</h[23]>", re.S)
WORKED_ANSWER = re.compile(r'<div[^>]*id="worked-answer"[^>]*>')
DIV_TAG = re.compile(r"</?div\b[^>]*>")


def worked_answer_fragment(body: str) -> str | None:
    """The #worked-answer callout's HTML, found by balancing its divs."""
    match = WORKED_ANSWER.search(body)
    if not match:
        return None
    depth = 1
    for tag in DIV_TAG.finditer(body, match.end()):
        text = tag.group(0)
        if text.startswith("</"):
            depth -= 1
            if depth == 0:
                return body[match.start():tag.end()]
        elif not text.endswith("/>"):
            depth += 1
    return body[match.start():]


def plain_fragment(fragment: str) -> str:
    """Rendered HTML -> plain text, with simple maths written out."""

    def math_text(match: re.Match) -> str:
        source = html.unescape(match.group(1)).strip()
        for opener, closer in (("\\(", "\\)"), ("\\[", "\\]")):
            if source.startswith(opener) and source.endswith(closer):
                source = source[len(opener):-len(closer)]
        try:
            return latex_to_text(source)
        except Hard:
            return " "

    text = MATH_SPAN.sub(math_text, fragment)
    text = ANY_TAG.sub(" ", text)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def answer_fragment(text: str) -> str | None:
    """The page's folded worked answer, as HTML, if it carries one."""
    main = re.search(r"<main[^>]*>(.*?)</main>", text, re.S)
    body = main.group(1) if main else text
    worked = worked_answer_fragment(body)
    if worked:
        return worked
    blocks = DETAILS.findall(body)
    if blocks:
        block = max(blocks, key=len)
        return re.sub(r"<summary[^>]*>.*?</summary>", "", block, flags=re.S)
    heading = ANSWER_HEADING.search(body)
    if heading:
        rest = body[heading.end():]
        stop = re.search(r"<h[12][^>]*>", rest)
        return rest[: stop.start()] if stop else rest
    return None


def question_data(text: str, rel: str, title: str, description: str, canonical: str) -> dict | None:
    """Education Q&A data for one question page (STA-869).

    A page that folds its worked answer into the page gets QAPage markup
    with that answer; a page without one gets a Quiz flashcard naming its
    topic, the other form the issue allows.
    """
    parser = Opening()
    parser.feed(text)
    hatnote = QUESTION_HATNOTE.match(parser.hatnote or "")
    topic = hatnote["topic"] if hatnote else None
    level = hatnote["level"] if hatnote else None
    fragment = answer_fragment(text)
    answer = plain_fragment(fragment) if fragment else ""
    answer = re.sub(r"^Worked answer\s+", "", answer)
    if len(answer) >= 40:
        # The opening paragraphs are the question itself: the reader of the
        # page never sees the folded answer in them, and hard maths is
        # marked HARD and dropped rather than written wrongly.
        asked = " ".join(clean(p) for p in parser.paragraphs)
        asked = re.sub(r"\s+", " ", asked.replace(HARD, " ")).strip()
        question_text = asked[:4000] if len(asked) >= SHORTEST else description
        data = {
            "@context": "https://schema.org",
            "@type": "QAPage",
            "mainEntity": {
                "@type": "Question",
                "name": title.removesuffix(" · Practice question"),
                "text": question_text,
                "answerCount": 1,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": answer[:4000],
                    "url": canonical,
                },
            },
        }
        if level:
            data["mainEntity"]["educationalLevel"] = level
        return data
    data = {
        "@context": "https://schema.org",
        "@type": "Quiz",
        "name": title.removesuffix(" · Practice question"),
        "eduQuestionType": "Flashcard",
        "learningResourceType": "Flashcard",
        "url": canonical,
    }
    if topic:
        data["about"] = {"@type": "Thing", "name": topic}
    if level:
        data["educationalLevel"] = level
    return data


def home_page(text: str) -> str:
    text = re.sub(r"<title>.*?</title>", f"<title>{html.escape(HOME_TITLE)}</title>", text, count=1, flags=re.S)
    text = with_description(text, DESCRIPTION)
    text = re.sub(r'<script type="application/ld\+json" id="website-data">.*?</script>\n?', "", text, flags=re.S)
    return text.replace("</head>", website_data() + "\n</head>", 1)


EDIT_HREF = re.compile(r'href="' + REPO_URL + r'/edit/main/[^"]+"' + r"")
EDIT_TEXT = re.compile(
    r'(<a [^>]*href="[^"]*(?:/edit/main/|issues/new\?)[^"]*"[^>]*>(?:<i[^>]*></i>)?)Edit this page')


def fix_edit_link(text: str, rel: str, title: str, canonical: str,
                  chapters: dict[str, str], anchors: dict[str, str]) -> str:
    """Point the page's edit action at its tracked source (STA-867).

    Quarto builds the edit link from the generated .qmd path, which is not
    in the repository. A page with a tracked source links to that file; a
    page without one links to a pre-filled suggestion form, and its link
    text says so. The separate issue action is not matched and keeps
    working unchanged.
    """
    target = edit_target(rel, chapters, anchors)
    if target:
        return EDIT_HREF.sub(lambda _: f'href="{EDIT_BASE}{target}"', text)
    query = urllib.parse.urlencode({
        "title": f"Suggestion: {title}",
        "body": f"Page: {canonical}\n\nSuggested change:\n",
    })
    fallback = html.escape(f"{ISSUE_BASE}?{query}", quote=True)
    text = EDIT_HREF.sub(lambda _: f'href="{fallback}"', text)
    return EDIT_TEXT.sub(r"\1Suggest an edit", text)


SKIP_LINK_PREFIX = re.compile(r"^\s*Skip to main content(?:\n\s*|\Z)")


def strip_skip_link_text(text: str) -> str:
    """Drop the leading skip-link label Quarto copies from _theme-body.html."""
    return SKIP_LINK_PREFIX.sub("", text, count=1)


def clean_search_index(site_dir: Path) -> int:
    path = site_dir / "search.json"
    if not path.is_file():
        raise SystemExit("Missing search.json")
    raw = path.read_text(encoding="utf-8")
    rows = json.loads(raw)
    if not isinstance(rows, list):
        raise SystemExit("search.json must contain a JSON array")
    base_counts: dict[str, int] = {}
    for row in rows:
        if isinstance(row, dict):
            base = str(row.get("href") or "").split("#", 1)[0]
            if base:
                base_counts[base] = base_counts.get(base, 0) + 1
    changed = 0
    kept: list = []
    for row in rows:
        if not isinstance(row, dict):
            kept.append(row)
            continue
        text = row.get("text")
        if isinstance(text, str):
            cleaned = strip_skip_link_text(text)
            if cleaned != text:
                changed += 1
                href = str(row.get("href") or "")
                base = href.split("#", 1)[0]
                if not cleaned.strip() and not row.get("section") and "#" not in href and base_counts.get(base, 0) > 1:
                    base_counts[base] -= 1
                    continue
                row = {**row, "text": cleaned}
            if SKIP_LINK_PREFIX.match(row["text"]):
                raise SystemExit(f"search.json still begins with skip-link text: {row.get('href')}")
        kept.append(row)
    # Always leave search.json in the canonical serialisation shared with
    # tools/incremental_render.py's canonicalize_search_and_sitemap —
    # json.dumps(indent=2) with no trailing newline, matching Quarto's Deno
    # JSON.stringify writer — even when no record changed in this pass.
    # Writing only on change (or in any other form) leaves warm and clean
    # renders of the same records differing byte-for-byte, because the two
    # writers run last in opposite render modes.
    canonical = json.dumps(kept, ensure_ascii=False, indent=2)
    if raw != canonical:
        path.write_text(canonical, encoding="utf-8", newline="\n")
    return changed


SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


def fix_sitemap(site_dir: Path, chapters: dict[str, str], anchors: dict[str, str],
                dates: dict[str, str]) -> None:
    """Canonical locs only, each with its source's last-commit date.

    An entry stays only if the page it names calls that URL its canonical
    address; an alias redirect names another page, whose own entry covers
    it. The home page is listed at the site root, not at index.html. An
    entry whose source has no commit date is stamped from its .qmd
    file's mtime, in Quarto's format: the value is a function of the
    source tree, never of when the render ran, and an entry must carry
    some <lastmod> — Quarto's incremental sitemap update drops entries
    that have none, which would remove the page from the sitemap on the
    next warm render.

    The file is written by hand in the canonical byte format that
    tools/incremental_render.py's canonicalize_search_and_sitemap()
    produces (XML declaration, two-space <url>, four-space children, one
    trailing newline), so a clean render and a warm render leave
    byte-identical sitemaps; ElementTree's serialisation does not match
    that format.
    """
    import xml.etree.ElementTree as ET

    path = site_dir / "sitemap.xml"
    if not path.is_file():
        raise SystemExit("Missing sitemap.xml")
    root = ET.parse(path).getroot()

    def bare(url: str) -> str:
        return url.removesuffix("index.html")

    entries: list[list[tuple[str, str]]] = []
    home_listed = False
    for url in root.findall(f"{SITEMAP_NS}url"):
        children = [
            (child.tag.removeprefix(SITEMAP_NS), (child.text or "").strip())
            for child in url
        ]
        loc = url.find(f"{SITEMAP_NS}loc")
        if loc is None or not (loc.text or "").strip():
            entries.append(children)
            continue
        href = loc.text.strip()
        if href == f"{SITE}index.html":
            href = SITE
        if not href.startswith(SITE):
            entries.append(children)
            continue
        rel = href[len(SITE):] or "index.html"
        if rel.endswith("/"):
            rel += "index.html"
        page = site_dir / rel
        if not page.is_file():
            entries.append(children)
            continue
        canonical = canonical_of(page.read_text(encoding="utf-8"), rel)
        if bare(canonical) != bare(href):
            continue
        if rel == "index.html":
            home_listed = True
        entry = [("loc", SITE if rel == "index.html" else canonical)]
        source = tracked_source(rel, chapters, anchors)
        date = dates.get(source) if source else None
        if not date:
            qmd = ROOT / (rel.removesuffix(".html") + ".qmd")
            if qmd.is_file():
                date = file_iso_lastmod(qmd)
            else:
                stamped = url.find(f"{SITEMAP_NS}lastmod")
                date = (stamped.text or "").strip() if stamped is not None else None
        if date:
            entry.append(("lastmod", date))
        entries.append(entry)
    if not home_listed:
        raise SystemExit("sitemap.xml does not list the home page")
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for entry in entries:
        lines.append("  <url>")
        for tag, text in entry:
            lines.append(f"    <{tag}>{html.escape(text, quote=False)}</{tag}>")
        lines.append("  </url>")
    lines.append("</urlset>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


DESCRIPTION_OVERRIDES = {
    "articles/expected-duration-of-a-random-walk.html": (
        "For a random walk absorbed at either end of a finite interval, "
        "the mean number of steps to absorption follows from a first-step equation."
    ),
    "articles/wishart-distribution.html": (
        "The Wishart distribution is the law of a scatter matrix built from "
        "independent zero-mean normal vectors: a matrix analogue of a chi-squared variable."
    ),
    "questions/ex-prob-hazard-survival.html": (
        "Given a lifetime's density, survival function and hazard, "
        "this question shows how the survival function is recovered from the hazard rate alone."
    ),
    "notes/sl-01-multivariate-normal.html": (
        "Covariance algebra for a random vector is developed, together with "
        "the multivariate normal, whose law is fixed by a mean vector and a covariance matrix."
    ),
}


def describe(rel: str, text: str) -> str:
    """The description a page should carry."""
    if rel == "search.html":
        return f"Search {SITE_NAME}: every chapter, topic page and practice question, ranked by how well each matches."
    if rel in DESCRIPTION_OVERRIDES:
        return DESCRIPTION_OVERRIDES[rel]
    parser = Opening()
    parser.feed(text)
    found = opening_description(parser.paragraphs)
    return found or fallback(rel, title_of(text), parser.hatnote)


def main(site_dir: Path = SITE_DIR) -> None:
    if not site_dir.is_dir():
        raise SystemExit(f"Missing site: {site_dir}")
    pages = [p for p in sorted(site_dir.rglob("*.html")) if "site_libs" not in p.parts]
    texts: dict[Path, str] = {}
    chosen: dict[Path, str] = {}
    own: dict[str, int] = {}
    for path in pages:
        text = path.read_text(encoding="utf-8")
        if "<title>Redirect</title>" in text and "var redirects" in text:
            continue
        texts[path] = text
        mine = existing_description(text)
        if mine:
            own[mine] = own.get(mine, 0) + 1
    for path, text in texts.items():
        rel = path.relative_to(site_dir).as_posix()
        if rel == "index.html":
            continue
        if rel in DESCRIPTION_OVERRIDES:
            chosen[path] = DESCRIPTION_OVERRIDES[rel]
            continue
        mine = existing_description(text)
        # Keep a written description when it is specific to this page.
        if mine and own[mine] == 1 and len(mine) >= SHORTEST and not BANNED.search(mine) and mine != DESCRIPTION:
            chosen[path] = mine
        else:
            chosen[path] = describe(rel, text)

    seen: dict[str, list[Path]] = {}
    for path, description in chosen.items():
        seen.setdefault(description, []).append(path)
    for description, paths in seen.items():
        if len(paths) > 1:
            for path in paths:
                title = title_of(texts[path])
                chosen[path] = f"{title}: {description}" if len(title) + len(description) + 2 <= LIMIT else fallback(
                    path.relative_to(site_dir).as_posix(), title)
    repeats = [d for d, n in _counts(chosen.values()).items() if n > 1]
    if repeats:
        # Worth fixing in the pages, but not worth stopping a publish for.
        print(f"Warning: {len(repeats)} descriptions are shared by more than one page, e.g. {repeats[0]!r}")

    chapters = chapter_files()
    anchors = anchor_files()
    chapter_paths = set(chapters.values())
    canonicals = {
        path.relative_to(site_dir).as_posix(): canonical_of(text, path.relative_to(site_dir).as_posix())
        for path, text in texts.items()
    }

    updated: dict[Path, str] = {}
    terms: list[tuple[str, str]] = []
    for path, text in texts.items():
        rel = path.relative_to(site_dir).as_posix()
        if path == site_dir / "index.html":
            new = home_page(text)
            updated[path] = fix_edit_link(new, rel, HOME_TITLE, canonicals[rel], chapters, anchors)
            continue
        new = with_description(text, chosen[path])
        new = fix_title(new, rel)
        title = base_title(new)
        canonical = canonicals[rel]
        new = fix_edit_link(new, rel, title, canonical, chapters, anchors)
        blocks: list[dict] = []
        crumb = breadcrumb_data(rel, title, canonical, canonicals)
        if crumb:
            blocks.append(crumb)
        stem = rel.split("/")[-1].removesuffix(".html")
        if rel.startswith("articles/"):
            blocks.append(article_data(title, chosen[path], canonical))
            terms.append((title, canonical))
        elif rel.startswith("notes/") and tracked_source(rel, chapters, anchors) in chapter_paths:
            blocks.append(learning_resource_data(title, chosen[path], canonical, "Chapter"))
        elif rel.startswith("labs/") and stem != "index":
            blocks.append(learning_resource_data(title, chosen[path], canonical, "Lab"))
        elif rel.startswith("questions/") and stem not in QUESTION_LIST_PAGES:
            question = question_data(new, rel, title, chosen[path], canonical)
            if question:
                blocks.append(question)
        if blocks:
            new = with_json_ld(new, blocks[0] if len(blocks) == 1 else blocks)
        updated[path] = new

    glossary = site_dir / "reference" / "glossary.html"
    if glossary in updated and terms:
        terms.sort(key=lambda term: term[0].lower())
        updated[glossary] = with_json_ld(updated[glossary], term_set_data(terms), "term-set-data")

    for path, new in updated.items():
        if new != texts[path]:
            path.write_text(new, encoding="utf-8")

    sources = {
        source
        for rel in canonicals
        if (source := tracked_source(rel, chapters, anchors)) is not None
    }
    fix_sitemap(site_dir, chapters, anchors, git_lastmods(sources))
    stripped = clean_search_index(site_dir)
    print(f"Descriptions on {len(chosen) + 1} pages; stripped skip-link prefix from {stripped} search records")


def _counts(values) -> dict[str, int]:
    counts: dict[str, int] = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    return counts


if __name__ == "__main__":
    sys.exit(main() or 0)
