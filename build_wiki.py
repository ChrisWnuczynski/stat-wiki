"""Build the stat wiki from the course book, final booklet, practice set, and probability notes.

Run from this folder: python build_wiki.py
Then: quarto preview

The course files are copies in sources/. The publish workflow runs the same
two steps (build, then quarto render) on every push and publishes the result.
"""

from __future__ import annotations

import json
import os
from collections import Counter
from datetime import datetime, timezone
from html import escape as html_escape
from zoneinfo import ZoneInfo

import chapter_guides
import figure_alts
import tex_math
import theorem_depth
from tools import connection_links
import re
import struct
import unicodedata
import shutil
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

WIKI = Path(__file__).resolve().parent
SOURCES = WIKI / "sources"
BOOK = SOURCES / "book"  # the lecture book (index, chapters, figures)
PREP = SOURCES / "prep"  # the final-exam booklet (index, chapters, figures)
PRACTICE_TEX = SOURCES / "practice" / "stat3500_final_practice.tex"
DEPTH_QUESTIONS = SOURCES / "depth-questions.json"
PROBABILITY = SOURCES / "stat2003"  # probability notes (chapters and worked solutions)
INFERENCE = SOURCES / "stat2004"  # inference notes; the probability part is not copied
DATA = SOURCES / "stat1301"  # studies, description, and examples that point at inference
USING = SOURCES / "using-r"  # the Using R section; the language chapter stays in DATA
STOCHASTIC = SOURCES / "stat3004"  # stochastic processes, then measure and convergence
LEARNING = SOURCES / "stat3006"  # statistical learning, including the R calculations

PARTS = [
    (
        "Probability",
        [
            ("prob-01-experiments.qmd", "notes"),
            ("prob-02-random-variables.qmd", "notes"),
            ("prob-03-simulation.qmd", "notes"),
            ("prob-04-joint-distributions.qmd", "notes"),
            ("prob-05-transforms-and-limits.qmd", "notes"),
            ("prob-06-markov-chains.qmd", "notes"),
            ("prob-07-reliability.qmd", "notes"),
        ],
    ),
    (
        "Stochastic processes",
        [
            ("sp-01-stochastic-processes.qmd", "notes"),
            ("sp-02-branching.qmd", "notes"),
            ("sp-03-random-walks.qmd", "notes"),
            ("sp-04-discrete-markov.qmd", "notes"),
            ("sp-05-classes-and-reversibility.qmd", "notes"),
            ("sp-06-poisson-processes.qmd", "notes"),
            ("sp-07-continuous-markov.qmd", "notes"),
            ("sp-08-queues.qmd", "notes"),
            ("sp-09-probability-spaces.qmd", "notes"),
            ("sp-10-random-variables.qmd", "notes"),
            ("sp-11-convergence.qmd", "notes"),
            ("sp-12-extremes.qmd", "notes"),
        ],
    ),
    (
        "Statistical inference",
        [
            ("inf-01-statistical-inference.qmd", "notes"),
            ("inf-02-estimation.qmd", "notes"),
            ("inf-08-information-and-bounds.qmd", "notes"),
            ("inf-09-rao-blackwell.qmd", "notes"),
            ("inf-10-large-sample-estimation.qmd", "notes"),
            ("inf-03-confidence-intervals.qmd", "notes"),
            ("inf-04-hypothesis-tests.qmd", "notes"),
            ("inf-11-most-powerful-tests.qmd", "notes"),
            ("inf-12-generalised-likelihood-ratio.qmd", "notes"),
            ("inf-05-chi-square.qmd", "notes"),
            ("inf-13-exact-tests.qmd", "notes"),
            ("inf-06-regression.qmd", "notes"),
            ("inf-07-anova.qmd", "notes"),
            ("inf-14-linear-hypotheses.qmd", "notes"),
            ("inf-15-two-factor-anova.qmd", "notes"),
            ("inf-16-predictive-values.qmd", "notes"),
        ],
    ),
    (
        "Data analysis",
        [
            ("da-01-studies-and-data.qmd", "notes"),
            ("da-02-descriptive-statistics.qmd", "notes"),
            ("da-04-estimation-examples.qmd", "notes"),
            ("da-05-testing-examples.qmd", "notes"),
            ("da-06-anova-examples.qmd", "notes"),
            ("da-07-regression-examples.qmd", "notes"),
            ("da-08-linear-model-examples.qmd", "notes"),
            ("da-09-chi-square-examples.qmd", "notes"),
        ],
    ),
    (
        "Using R",
        [
            ("da-03-using-r.qmd", "notes"),
            ("ur-01-exploratory-data-analysis.qmd", "notes"),
            ("ur-02-probability-and-simulation.qmd", "notes"),
            ("ur-03-bootstrap-and-numerical.qmd", "notes"),
            ("ur-04-mixtures-and-clustering.qmd", "notes"),
            ("ur-05-bayesian-computation.qmd", "notes"),
            ("ur-06-model-objects.qmd", "notes"),
            ("ur-07-glms-in-r.qmd", "notes"),
            ("ur-08-additive-models.qmd", "notes"),
            ("ur-09-repeated-measures.qmd", "notes"),
            ("ur-10-time-series.qmd", "notes"),
            ("ur-11-checking-a-fit.qmd", "notes"),
        ],
    ),
    (
        "Bayesian statistics",
        [
            ("bayes-01-foundations.qmd", "notes"),
            ("bayes-02-beta-binomial.qmd", "notes"),
            ("bayes-03-normal-models.qmd", "notes"),
            ("bayes-04-mcmc.qmd", "notes"),
            ("bayes-05-categorical.qmd", "notes"),
            ("bayes-06-testing.qmd", "notes"),
            ("bayes-07-exponential-families.qmd", "notes"),
            ("bayes-08-hierarchy.qmd", "notes"),
            ("bayes-09-linear-regression.qmd", "notes"),
            ("bayes-10-reference.qmd", "reference"),
        ],
    ),
    (
        "Generalised linear models",
        [
            ("01-introduction-to-glms.qmd", "notes"),
            ("02-inference-and-counts.qmd", "notes"),
            ("03-gamma-and-quasi.qmd", "notes"),
            ("04-categorical-responses.qmd", "notes"),
            ("05-comparisons-and-deviance.qmd", "notes"),
            ("06-pit-residuals.qmd", "notes"),
        ],
    ),
    (
        "Smoothing",
        [
            ("06-smooth-means.qmd", "notes"),
            ("07-additive-and-mixed.qmd", "notes"),
        ],
    ),
    (
        "Statistical learning",
        [
            ("sl-01-multivariate-normal.qmd", "notes"),
            ("sl-02-normal-inference.qmd", "notes"),
            ("sl-03-principal-components.qmd", "notes"),
            ("sl-04-kmeans.qmd", "notes"),
            ("sl-05-mixtures-em.qmd", "notes"),
            ("sl-06-model-selection.qmd", "notes"),
            ("sl-07-linkage-and-density.qmd", "notes"),
            ("sl-08-discriminant-analysis.qmd", "notes"),
            ("sl-09-error-rates.qmd", "notes"),
            ("sl-10-logistic-regression.qmd", "notes"),
            ("sl-11-nearest-neighbours.qmd", "notes"),
            ("sl-12-classification-trees.qmd", "notes"),
            ("sl-13-ensembles.qmd", "notes"),
            ("sl-14-neural-units.qmd", "notes"),
            ("sl-15-backpropagation.qmd", "notes"),
            ("sl-16-networks-in-practice.qmd", "notes"),
            ("sl-17-support-vectors.qmd", "notes"),
            ("sl-18-high-dimensional.qmd", "notes"),
            ("sl-19-graphical-models.qmd", "notes"),
        ],
    ),
    (
        "Correlated data",
        [
            ("08-random-intercepts.qmd", "notes"),
            ("08-slopes-and-glmms.qmd", "notes"),
            ("09-marginal-models.qmd", "notes"),
            ("10-plants-and-series.qmd", "notes"),
        ],
    ),
    (
        "Time series",
        [
            ("12-time-series.qmd", "notes"),
            ("11-forecasting.qmd", "notes"),
        ],
    ),
]

ZERO_ARG = {
    "ind": r"\stackrel{\mathrm{ind}}{\sim}",
    "given": r"\mid",
    "dd": r"\,\mathrm{d}",
    "R": r"\mathbb{R}",
    "Pr": r"\mathbb{P}",
    "E": r"\mathbb{E}",
    "Var": r"\operatorname{Var}",
    "Cov": r"\operatorname{Cov}",
    "Normal": r"\operatorname{N}",
    "Bin": r"\operatorname{Bin}",
    "Bern": r"\operatorname{Bern}",
    "BetaDist": r"\operatorname{Beta}",
    "GammaDist": r"\operatorname{Gamma}",
    "InvGamma": r"\operatorname{InvGamma}",
    "Poisson": r"\operatorname{Poisson}",
    "Dir": r"\operatorname{Dirichlet}",
    "Mult": r"\operatorname{Multinomial}",
    "Exp": r"\operatorname{Exp}",
    "Geom": r"\operatorname{Geom}",
    "Po": r"\operatorname{Po}",
    "Weibull": r"\operatorname{Weibull}",
    "argmax": r"\operatorname*{arg\,max}",
    "argmin": r"\operatorname*{arg\,min}",
    "BF": r"\operatorname{BF}",
    # Bold symbols are wrapped in braces so that an accent such as
    # \widehat\pvec still receives a single group.
    "pvec": r"{\boldsymbol{p}}",
    "xvec": r"{\boldsymbol{x}}",
    "Xvec": r"{\boldsymbol{X}}",
    "yvec": r"{\boldsymbol{y}}",
    "Yvec": r"{\boldsymbol{Y}}",
    "betavec": r"{\boldsymbol{\beta}}",
    "thetavec": r"{\boldsymbol{\theta}}",
}

ONE_ARG = {
    "vect": lambda arg: rf"{{\boldsymbol{{{arg}}}}}",
    "mat": lambda arg: rf"{{\color{{blue}}\boldsymbol{{{arg}}}}}",
}

FIGURE_PAGES: dict[str, list[str]] = {}
FIGURE_FILES: dict[str, dict] = {}  # PNG name -> the PDF, source and how it was drawn

EX_OPEN = re.compile(r"^::: \{#([\w:-]+)\s+\.exercise\}\s*$")
ANY_OPEN = re.compile(r"^:::\s*\{")
ANY_CLOSE = re.compile(r"^:::\s*$")
FENCE = re.compile(r"^\s*```")


def read_delim(text: str, j: int, open_c: str, close_c: str) -> tuple[str, int]:
    if j >= len(text) or text[j] != open_c:
        raise ValueError(f"expected {open_c} at {j}")
    depth = 0
    i = j
    while i < len(text):
        if text[i] == "\\" and i + 1 < len(text):
            i += 2
            continue
        if text[i] == open_c:
            depth += 1
        elif text[i] == close_c:
            depth -= 1
            if depth == 0:
                return text[j + 1 : i], i + 1
        i += 1
    raise ValueError(f"unbalanced {open_c}")


def read_macro_argument(text: str, j: int) -> tuple[str, int] | None:
    """Read one LaTeX argument, including an undelimited token such as \\alpha or X."""
    k = j
    while k < len(text) and text[k] in " \t":
        k += 1
    if k >= len(text):
        return None
    if text[k] == "{":
        arg, end = read_delim(text, k, "{", "}")
        return arg, end
    if text[k] == "\\":
        end = k + 1
        if end < len(text) and text[end].isalpha():
            while end < len(text) and text[end].isalpha():
                end += 1
        elif end < len(text):
            end += 1
        else:
            return None
        return text[k:end], end
    return text[k], k + 1


def expand_once(text: str, only: frozenset[str] | None = None) -> str:
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        if text[i] != "\\":
            out.append(text[i])
            i += 1
            continue
        if i + 1 < n and not text[i + 1].isalpha():
            out.append(text[i : i + 2])
            i += 2
            continue
        j = i + 1
        while j < n and text[j].isalpha():
            j += 1
        name = text[i + 1 : j]
        if name in ONE_ARG and (only is None or name in only):
            arg = read_macro_argument(text, j)
            if arg is not None:
                body, k = arg
                out.append(ONE_ARG[name](body))
                i = k
                continue
        if name in ZERO_ARG and (only is None or name in only):
            out.append(ZERO_ARG[name])
            i = j
            continue
        out.append(text[i:j])
        i = j
    return "".join(out)


def protect_code(text: str, fn) -> str:
    pieces = re.split(r"(```.*?```)", text, flags=re.S)
    built: list[str] = []
    for piece in pieces:
        if piece.startswith("```"):
            built.append(piece)
            continue
        bits = re.split(r"(`[^`\n]*`)", piece)
        for bit in bits:
            built.append(bit if bit.startswith("`") else fn(bit))
    return "".join(built)


def expand_macros(text: str, only: frozenset[str] | None = None) -> str:
    def run(segment: str) -> str:
        for _ in range(8):
            nxt = expand_once(segment, only)
            if nxt == segment:
                return segment
            segment = nxt
        return segment

    return protect_code(text, run)


# KaTeX 0.16 already paints these. Passing the site expansion would replace
# them: \Pr would become \mathbb{P}, and the beta-binomial laboratory uses the
# native operator. The checker probes the vendored KaTeX so this set cannot
# silently drift.
KATEX_NATIVE = frozenset({"R", "Pr", "argmax", "argmin"})
KATEX_MACRO_HEADER = "_katex-macros.html"
KATEX_MACROS_JSON = "katex_macros.json"


def katex_macro_definitions() -> dict[str, str]:
    """Site shorthand KaTeX does not already implement, for laboratory pages.

    Articles are rewritten by expand_macros before Quarto runs. Laboratories
    are authored qmd that Quarto hands to KaTeX unchanged, so the same
    ZERO_ARG and ONE_ARG definitions are supplied as KaTeX macros. Commands
    in KATEX_NATIVE are omitted.
    """
    macros = {
        "\\" + name: body
        for name, body in ZERO_ARG.items()
        if name not in KATEX_NATIVE
    }
    macros[r"\vect"] = r"{\boldsymbol{#1}}"
    macros[r"\mat"] = r"{\color{blue}\boldsymbol{#1}}"
    return macros


def katex_macro_header() -> str:
    """Header script that merges the shared shorthand into every katex.render."""
    payload = json.dumps(katex_macro_definitions(), ensure_ascii=False, sort_keys=True)
    return f"""<script>
/* Laboratories skip expand_macros, so KaTeX has to know the site shorthand.
   The object is generated from ZERO_ARG and ONE_ARG. A caller's own macros
   win, which keeps a later explicit table intact. Capture runs before
   Quarto's DOMContentLoaded renderer. */
document.addEventListener("DOMContentLoaded", function () {{
  if (!window.katex || window.katex.__statwikiMacros) return;
  var extra = {payload};
  function withMacros(opts) {{
    var next = Object.assign({{}}, opts || {{}});
    var macros = next.macros;
    if (!macros || typeof macros !== "object" || Array.isArray(macros)) macros = {{}};
    next.macros = Object.assign({{}}, extra, macros);
    return next;
  }}
  var render = window.katex.render.bind(window.katex);
  window.katex.render = function (tex, el, opts) {{
    return render(tex, el, withMacros(opts));
  }};
  if (typeof window.katex.renderToString === "function") {{
    var toString = window.katex.renderToString.bind(window.katex);
    window.katex.renderToString = function (tex, opts) {{
      return toString(tex, withMacros(opts));
    }};
  }}
  window.katex.__statwikiMacros = true;
}}, true);
</script>
"""


def write_katex_macro_header() -> None:
    definitions = katex_macro_definitions()
    if definitions.get(r"\E") != r"\mathbb{E}":
        raise SystemExit("The shared KaTeX table must define \\E as \\mathbb{E}")
    if r"\Pr" in definitions:
        raise SystemExit("The shared KaTeX table must leave the native \\Pr operator alone")
    text = katex_macro_header()
    for key, body in definitions.items():
        if json.dumps(key) not in text or json.dumps(body) not in text:
            raise SystemExit(f"The KaTeX header dropped {key}")
    (WIKI / KATEX_MACRO_HEADER).write_text(text, encoding="utf-8")
    # The pre-render and the Ask reader load this file. It is the same table.
    (WIKI / KATEX_MACROS_JSON).write_text(katex_macros_json_text(), encoding="utf-8")


def _unprotected_regions(text: str) -> list[tuple[int, int]]:
    """Spans outside fenced and inline code, which KaTeX never sees."""
    covered = [match.span() for match in re.finditer(r"```.*?```|`[^`\n]*`", text, flags=re.S)]
    regions: list[tuple[int, int]] = []
    cursor = 0
    for start, end in covered:
        if cursor < start:
            regions.append((cursor, start))
        cursor = end
    if cursor < len(text):
        regions.append((cursor, len(text)))
    return regions


def shorthand_pattern() -> re.Pattern[str]:
    names = sorted(set(ZERO_ARG) | set(ONE_ARG), key=len, reverse=True)
    return re.compile(r"\\(" + "|".join(names) + r")(?![A-Za-z])")


def unhandled_lab_shorthand(
    text: str,
    macros: dict[str, str],
    native: frozenset[str],
    *,
    code_aware: bool = True,
) -> list[tuple[int, str]]:
    """Shorthand uses KaTeX would paint in red: not native, and not in macros."""
    pattern = shorthand_pattern()
    native_tokens = {"\\" + name for name in native}
    hits: list[tuple[int, str]] = []
    regions = _unprotected_regions(text) if code_aware else [(0, len(text))]
    for start, end in regions:
        for match in pattern.finditer(text, start, end):
            token = "\\" + match.group(1)
            if token in macros or token in native_tokens:
                continue
            hits.append((text.count("\n", 0, match.start()) + 1, token))
    return hits


def lab_shorthand_problems(root: Path | None = None) -> list[str]:
    """Lab sources that still send KaTeX a shorthand it cannot render."""
    root = root or WIKI
    macros = katex_macro_definitions()
    problems: list[str] = []
    labs = root / "labs"
    paths = sorted(labs.glob("*.qmd")) + sorted(labs.glob("*.js"))
    for path in paths:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        code_aware = path.suffix == ".qmd"
        for line, token in unhandled_lab_shorthand(text, macros, KATEX_NATIVE, code_aware=code_aware):
            problems.append(f"{path.relative_to(root)}:{line}: {token} is not a KaTeX command and is not in the shared macro table")
    return problems


def convert_enumerates(text: str) -> str:
    begin = r"\begin{enumerate}"
    out: list[str] = []
    i = 0
    while True:
        j = text.find(begin, i)
        if j < 0:
            out.append(text[i:])
            break
        out.append(text[i:j])
        k = j + len(begin)
        while k < len(text) and text[k].isspace():
            k += 1
        kind = "num"
        if k < len(text) and text[k] == "[":
            opt, k = read_delim(text, k, "[", "]")
            if "alph" in opt:
                kind = "alph"
            elif "roman" in opt:
                kind = "roman"
        body, k = read_environment_body(text, k, "enumerate")
        out.append(render_enumerate(body, kind))
        i = k
    return "".join(out)


def read_environment_body(text: str, k: int, name: str) -> tuple[str, int]:
    begin = r"\begin{" + name + "}"
    end = r"\end{" + name + "}"
    depth = 1
    i = k
    while i < len(text):
        next_b = text.find(begin, i)
        next_e = text.find(end, i)
        if next_e < 0:
            raise ValueError(f"unclosed {name} environment")
        if next_b != -1 and next_b < next_e:
            depth += 1
            i = next_b + len(begin)
            continue
        depth -= 1
        if depth == 0:
            return text[k:next_e], next_e + len(end)
        i = next_e + len(end)
    raise ValueError(f"unclosed {name} environment")


def to_roman(n: int) -> str:
    vals = (
        (10, "x"),
        (9, "ix"),
        (5, "v"),
        (4, "iv"),
        (1, "i"),
    )
    out = []
    for value, glyph in vals:
        while n >= value:
            out.append(glyph)
            n -= value
    return "".join(out)


def enum_label(kind: str, n: int) -> str:
    # Bold labels, as in the final booklet. A bare "(i)" after "(c)" would be
    # read as the next item of an automatic list and shown as "d.".
    if kind == "alph":
        return rf"\textbf{{({chr(ord('a') + n - 1)})}}"
    if kind == "roman":
        return rf"\textbf{{({to_roman(n)})}}"
    return rf"\textbf{{{n}.}}"


def render_enumerate(body: str, kind: str) -> str:
    body = convert_enumerates(body)
    parts = re.split(r"\\item\b", body)
    chunks = []
    if parts[0].strip():
        chunks.append(parts[0].strip() + "\n\n")
    for n, part in enumerate(parts[1:], 1):
        chunks.append(f"\n\n{enum_label(kind, n)} {part.strip()}\n\n")
    return "".join(chunks)


def find_commands(text: str, name: str, nargs: int) -> list[tuple[int, int, list[str]]]:
    token = "\\" + name
    found = []
    i = 0
    while True:
        j = text.find(token, i)
        if j < 0:
            break
        k = j + len(token)
        if k < len(text) and text[k].isalpha():
            i = k
            continue
        pos = k
        args = []
        ok = True
        for _ in range(nargs):
            while pos < len(text) and text[pos].isspace():
                pos += 1
            if pos >= len(text) or text[pos] != "{":
                ok = False
                break
            arg, pos = read_delim(text, pos, "{", "}")
            args.append(arg)
        if ok:
            found.append((j, pos, args))
            i = pos
        else:
            i = k
    return found


def replace_command(text: str, name: str, nargs: int, fn) -> str:
    matches = find_commands(text, name, nargs)
    if not matches:
        return text
    out = []
    last = 0
    for start, end, args in matches:
        out.append(text[last:start])
        out.append(fn(args))
        last = end
    out.append(text[last:])
    return "".join(out)


def strip_latex_comments(text: str) -> str:
    out: list[str] = []
    i = 0
    while i < len(text):
        if text[i] == "\\" and i + 1 < len(text):
            out.append(text[i : i + 2])
            i += 2
            continue
        if text[i] == "%":
            while i < len(text) and text[i] != "\n":
                i += 1
            continue
        out.append(text[i])
        i += 1
    return "".join(out)


def preprocess_practice_latex(text: str) -> str:
    text = strip_latex_comments(text)
    text = convert_enumerates(text)
    text = text.replace(r"\begin{keyresult}", "\n\\begin{quote}\\textbf{Key result.} ")
    text = text.replace(r"\end{keyresult}", " \\end{quote}\n")
    text = replace_command(text, "studyheading", 1, lambda a: rf"\textbf{{{a[0]}.}}")
    text = replace_command(text, "partmarks", 1, lambda a: rf" \textbf{{[{a[0]}]}}")
    text = replace_command(text, "answernav", 1, lambda a: "")
    text = replace_command(text, "textcolor", 2, lambda a: a[1])
    text = re.sub(r"\\hyperref\[[^\]]*\]", "", text)
    text = replace_command(text, "hyperlink", 2, lambda a: a[1])
    text = text.replace(r"\clearpage", "\n")
    text = text.replace(r"\newpage", "\n")
    text = re.sub(r"\\renewcommand\{\\arraystretch\}\{[^{}]*\}", "", text)
    return text


def assert_no_tex_delimiters_in_text(text: str, label: str) -> None:
    """Fail the build when content still uses \\( or \\[ outside code and dollars."""
    hits = tex_math.tex_delimiter_offenders(text)
    if hits:
        raise SystemExit(f"{label} still uses \\\\( or \\\\[ ({hits[0]})")


def assert_research_math_delimiters() -> None:
    """Content inputs must use $ and $$ so Pandoc renders the maths."""
    offenders: list[str] = []
    for path in sorted((WIKI / "research" / "content").glob("*.md")):
        hits = tex_math.tex_delimiter_offenders(path.read_text(encoding="utf-8"))
        if hits:
            offenders.append(f"{path.relative_to(WIKI)}: {hits[0]}")
    for path, fields in (
        (WIKI / "research" / "self-checks.json", ("prompt", "answer", "title")),
        (WIKI / "sources" / "depth-questions.json", ("body", "answer", "title")),
    ):
        if not path.is_file():
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        rows = payload.values() if isinstance(payload, dict) else payload
        blobs: list[str] = []
        for row in rows:
            items = row if isinstance(row, list) else [row]
            for item in items:
                if isinstance(item, dict):
                    blobs.extend(str(item.get(field) or "") for field in fields)
                elif isinstance(item, str):
                    blobs.append(item)
        hits = tex_math.tex_delimiter_offenders("\n".join(blobs))
        if hits:
            offenders.append(f"{path.relative_to(WIKI)}: {hits[0]}")
    if offenders:
        raise SystemExit(
            "Content inputs still use \\\\( or \\\\[. Write $...$ or $$...$$ instead:\n  "
            + "\n  ".join(offenders[:20])
        )


def yaml_quote(value: str) -> str:
    value = " ".join(value.replace("\n", " ").split())
    value = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{value}"'


def href(from_qmd: Path, to_qmd: Path) -> str:
    return Path(os.path.relpath(to_qmd, start=from_qmd.parent)).as_posix()


def markdown_alt(text: str) -> str:
    """Plain alt text that cannot open a markdown link or break a quoted attribute."""
    text = text.replace("[", "(").replace("]", ")")
    return text.replace("\\", "\\\\").replace('"', '\\"')


def _with_fig_alt(attrs: str, png_name: str) -> str:
    alt = figure_alts.alt_for(png_name)
    escaped = markdown_alt(alt)
    attrs = (attrs or "").strip()
    if attrs and re.search(r'\bfig-alt\s*=', attrs):
        return attrs
    if attrs.startswith("{") and attrs.endswith("}"):
        inner = attrs[1:-1].strip()
        return f'{{{inner} fig-alt="{escaped}"}}' if inner else f'{{fig-alt="{escaped}"}}'
    return f'{{fig-alt="{escaped}"}}'


def rewrite_images(text: str, prefix: str) -> str:
    pattern = re.compile(
        r"!\[((?:[^\[\]]|\[[^\]]*\])*)\]\((?:\.\./)*figures/([^)/\s]+)\.pdf\)(\{[^}]*\})?"
    )
    png_pattern = re.compile(
        r"!\[((?:[^\[\]]|\[[^\]]*\])*)\]\(((?:\.\./)*figures/([^)/\s]+\.png))\)(\{[^}]*\})?"
    )

    def repl(match: re.Match) -> str:
        alt, stem, attrs = match.group(1), match.group(2), match.group(3) or ""
        pages = FIGURE_PAGES.get(stem)
        if not pages:
            return match.group(0)
        first = f"![{alt}]({prefix}/{pages[0]}){_with_fig_alt(attrs, pages[0])}"
        extra = "".join(f"\n\n![{alt}]({prefix}/{page}){_with_fig_alt('', page)}" for page in pages[1:])
        return first + extra

    def repl_png(match: re.Match) -> str:
        alt, _src, png_name, attrs = match.groups()
        return f"![{alt}]({prefix}/{png_name}){_with_fig_alt(attrs or '', png_name)}"

    text = pattern.sub(repl, text)
    return png_pattern.sub(repl_png, text)


XREF_NOUNS = (
    r"Equations?|Theorems?|Lemmas?|Propositions?|Corollar(?:y|ies)"
    r"|Definitions?|Examples?|Figures?|Tables?|Sections?|Chapters?"
)
DOUBLED_XREF = re.compile(
    rf"\b(?:{XREF_NOUNS})\s+(?=@(?:eq|thm|lem|prp|cor|def|exm|fig|tbl|sec|rem|exr|ex)-[A-Za-z0-9_:-]+)",
    re.I,
)


def strip_doubled_xref_nouns(text: str) -> str:
    """Drop a redundant noun immediately before a Quarto @-reference, outside code."""
    return protect_code(text, lambda segment: DOUBLED_XREF.sub("", segment))


def localize_refs(text: str, notes_href: str) -> str:
    text = strip_doubled_xref_nouns(text)

    def at_ref(match: re.Match) -> str:
        kind, rest = match.group(1), match.group(2)
        nice = {
            "fig": "Figure",
            "eq": "Equation",
            "tbl": "Table",
            "sec": "Section",
        }.get(kind, "Note")
        return f"[{nice}]({notes_href}#{kind}-{rest})"

    # Equation references are resolved later, by resolve_links, with their numbers.
    text = re.sub(
        r"@(fig|tbl|thm|def|prp|exm|rem|exr|ex|sec)-([A-Za-z0-9_:-]+)",
        at_ref,
        text,
    )
    return text


def prepare(text: str, fig_prefix: str, notes_href: str | None = None, page: Path | None = None) -> str:
    text = tex_math.convert_tex_delimiters(text)
    text = re.sub(r"```\{=latex\}.*?```\n?", "", text, flags=re.S)
    if notes_href:
        text = localize_refs(text, notes_href)
    text = rewrite_images(text, fig_prefix)
    text = expand_macros(text)
    if page is not None:
        text = convert_equations(text, page)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# ---------------------------------------------------------------------------
# Equations and links between pages
#
# The book numbers equations with LaTeX \label and cites them with \eqref.
# Pandoc drops an \eqref written in prose, and KaTeX numbers each page on its
# own, so a citation from another page cannot work. Labelled equations become
# Quarto equations ($$ ... $$ {#eq-...}); citations become Quarto references on
# the same page and numbered links across pages.
# ---------------------------------------------------------------------------

EQ_LABELS: dict[str, tuple[str, Path]] = {}  # LaTeX label -> (Quarto id, page)
EQ_PAGES: dict[str, Path] = {}  # Quarto id -> page
EQ_NUMBERS: dict[str, int] = {}  # Quarto id -> number on its page
PAGE_TITLES: dict[Path, str] = {}
ANCHOR_PAGES: dict[str, str] = {}  # ex-/sol- id -> page path, with an optional #fragment

EQ_ENV = re.compile(r"\\begin\{(equation|align)(\*?)\}(.*?)\\end\{\1\2\}", re.S)
LABEL = re.compile(r"\\label\{([^{}]+)\}")
QUARTO_EQ = re.compile(r"\$\$\s*\{#(eq-[A-Za-z0-9_-]+)\}")
MATH_SPAN = re.compile(
    r"\$\$.*?\$\$|\$(?:\\.|[^$\\\n])+\$|\\begin\{(align\*?|equation\*?|gather\*?|multline\*?)\}.*?\\end\{\1\}",
    re.S,
)


def eq_id(label: str) -> str:
    stem = label[3:] if label.startswith("eq:") else label
    return "eq-" + re.sub(r"[^A-Za-z0-9-]+", "-", stem).strip("-")


def convert_equations(text: str, page: Path) -> str:
    def repl(match: re.Match) -> str:
        env, _star, body = match.groups()
        labels = LABEL.findall(body)
        if not labels:
            return match.group(0)
        ident = eq_id(labels[0])
        for label in labels:
            EQ_LABELS[label] = (ident, page)
        body = LABEL.sub("", body)
        body = re.sub(r"\\(?:nonumber|notag)\b", "", body)
        body = "\n".join(line for line in body.strip().splitlines() if line.strip())
        if env == "align":
            body = "\\begin{aligned}\n" + body + "\n\\end{aligned}"
        # Keep the equation inside its paragraph, as the source has it.
        return f"\n$$\n{body}\n$$ {{#{ident}}}\n"

    return protect_code(text, lambda segment: EQ_ENV.sub(repl, segment))


def number_equations(path: Path, text: str) -> None:
    for n, match in enumerate(QUARTO_EQ.finditer(text), 1):
        EQ_PAGES.setdefault(match.group(1), path)
        if EQ_PAGES[match.group(1)] == path:
            EQ_NUMBERS[match.group(1)] = n


def resolve_links(text: str, page: Path) -> str:
    def eq_target(label_or_id: str) -> str | None:
        if label_or_id in EQ_LABELS:
            return EQ_LABELS[label_or_id][0]
        return label_or_id if label_or_id in EQ_PAGES else None

    def cite(ident: str, in_math: bool) -> str:
        number = EQ_NUMBERS.get(ident, "?")
        target = EQ_PAGES[ident]
        if in_math:
            return f"({number})"
        if target == page:
            return f"@{ident}"
        title = PAGE_TITLES.get(target, "another chapter")
        return f"[Equation ({number}) in *{title}*]({href(page, target)}#{ident})"

    def in_math(segment: str) -> str:
        def repl(match: re.Match) -> str:
            ident = eq_target(match.group(1))
            return cite(ident, True) if ident else "(?)"

        return re.sub(r"\\eqref\{([^{}]+)\}", repl, segment)

    def in_prose(segment: str) -> str:
        # "equations \eqref{a}--\eqref{b}" where both labels name one numbered
        # equation is a single reference, and the cite already says "Equation".
        def same_range(match: re.Match) -> str:
            a, b = eq_target(match.group(1)), eq_target(match.group(2))
            return f"\\eqref{{{match.group(1)}}}" if a and a == b else match.group(0)

        segment = re.sub(r"\\eqref\{([^{}]+)\}\s*(?:--|–|-|and)\s*\\eqref\{([^{}]+)\}", same_range, segment)
        segment = re.sub(r"\b[Ee]quations?\s+(?=\\eqref\{)", "", segment)
        segment = DOUBLED_XREF.sub("", segment)

        def eqref(match: re.Match) -> str:
            ident = eq_target(match.group(1))
            return cite(ident, False) if ident else "the equation above"

        segment = re.sub(r"\\eqref\{([^{}]+)\}", eqref, segment)

        def at_eq(match: re.Match) -> str:
            ident = match.group(1)
            if ident in EQ_PAGES and EQ_PAGES[ident] != page:
                return cite(ident, False)
            return match.group(0)

        segment = re.sub(r"(?<![\w@])@(eq-[A-Za-z0-9_-]+)", at_eq, segment)

        def anchor(match: re.Match) -> str:
            target = ANCHOR_PAGES.get(match.group(1))
            if not target:
                return match.group(0)
            path, _, fragment = target.partition("#")
            link = href(page, Path(path))
            return f"]({link}{'#' + fragment if fragment else ''})"

        return re.sub(r"\]\(#((?:ex|exr|sol)-[\w-]+)\)", anchor, segment)

    def run(segment: str) -> str:
        out, last = [], 0
        for match in MATH_SPAN.finditer(segment):
            out.append(in_prose(segment[last : match.start()]))
            out.append(in_math(match.group(0)))
            last = match.end()
        out.append(in_prose(segment[last:]))
        return "".join(out)

    return protect_code(text, run)


def strip_first_heading(text: str) -> str:
    return re.sub(r"\A#\s+[^\n]*\n+", "", text.lstrip("\ufeff"), count=1)


_DIV_LINE = re.compile(r"^(:{3,})(.*)$")


def split_prose_blocks(text: str) -> list[str]:
    """Paragraphs separated by a blank line. Divs, code fences, and display maths stay whole."""
    blocks: list[list[str]] = []
    current: list[str] = []
    div_depth = 0
    code = False
    display = False
    for line in text.split("\n"):
        stripped = line.strip()
        if not code and not display and div_depth == 0 and stripped == "":
            if any(part.strip() for part in current):
                blocks.append(current)
            current = []
            continue
        if not display and div_depth == 0 and stripped.startswith("```"):
            code = not code
        elif not code and div_depth == 0 and (stripped == "$$" or (stripped.startswith("$$") and stripped.count("$$") == 1)):
            display = not display
        elif not code and not display:
            mark = _DIV_LINE.match(stripped)
            if mark:
                if mark.group(2).strip() == "" and div_depth:
                    div_depth -= 1
                else:
                    div_depth += 1
        current.append(line)
    if any(part.strip() for part in current):
        blocks.append(current)
    return ["\n".join(block) for block in blocks]


def chapter_prose_around_infobox(prose: str) -> tuple[str, str]:
    """Text before the infobox, then the text after it.

    A chapter that opens with a paragraph keeps that paragraph first. A chapter
    that opens with a heading keeps the infobox above the heading. Leading
    divs and callouts stay ahead of both.
    """
    blocks = split_prose_blocks(prose)
    preamble: list[str] = []
    for index, block in enumerate(blocks):
        stripped = block.lstrip()
        if stripped.startswith(":::") or stripped.startswith("<div") or stripped.startswith("</div"):
            preamble.append(block)
            continue
        if stripped.startswith("#"):
            before = "\n\n".join(preamble)
            after = "\n\n".join(blocks[index:])
            if before:
                before += "\n\n"
            return before, after
        before = "\n\n".join(preamble + [block])
        after = "\n\n".join(blocks[index + 1 :])
        if before:
            before += "\n\n"
        return before, after
    return prose, ""


def first_heading(text: str) -> str:
    match = re.search(r"^#\s+(.+?)\s*$", text, flags=re.M)
    if not match:
        raise ValueError("chapter has no title")
    title = re.sub(r"\s*\{#.*$", "", match.group(1)).strip()
    title = re.sub(r"\s*\{\.[^}]*\}\s*$", "", title).strip()
    return title


def write_qmd(path: Path, title: str, body: str, description: str | None = None, categories: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["---", f"title: {yaml_quote(title)}"]
    if description:
        lines.append(f"description: {yaml_quote(description)}")
    if categories:
        lines.append("categories: [" + ", ".join(yaml_quote(c) for c in categories) + "]")
    lines.extend(["---", "", body.strip(), ""])
    path.write_text("\n".join(lines), encoding="utf-8")


def pager(*parts: str) -> str:
    bits = [part for part in parts if part]
    return "::: {.pager}\n" + " · ".join(bits) + "\n:::\n"


def extract_exercises(text: str) -> tuple[str, list[tuple[str, str, str]]]:
    """Return prose before the exercises, and (lead, id, body) tuples."""
    lines = text.splitlines()
    split_at = None
    for i, line in enumerate(lines):
        if line.strip() == "## Exercises":
            split_at = i
            break
    if split_at is None:
        return text, []
    prose = "\n".join(lines[:split_at]).rstrip() + "\n"
    region = lines[split_at + 1 :]
    exercises = []
    lead: list[str] = []
    i = 0
    in_code = False
    while i < len(region):
        line = region[i]
        if FENCE.match(line):
            in_code = not in_code
            lead.append(line)
            i += 1
            continue
        if not in_code and EX_OPEN.match(line):
            ex_id = EX_OPEN.match(line).group(1)
            body_lines = []
            depth = 1
            i += 1
            while i < len(region):
                current = region[i]
                if FENCE.match(current):
                    in_code = not in_code
                    body_lines.append(current)
                    i += 1
                    continue
                if not in_code and ANY_OPEN.match(current):
                    depth += 1
                    body_lines.append(current)
                    i += 1
                    continue
                if not in_code and ANY_CLOSE.match(current):
                    depth -= 1
                    if depth == 0:
                        i += 1
                        break
                    body_lines.append(current)
                    i += 1
                    continue
                body_lines.append(current)
                i += 1
            lead_text = "\n".join(lead).strip()
            lead = []
            exercises.append((lead_text, ex_id, "\n".join(body_lines).strip()))
            continue
        lead.append(line)
        i += 1
    trailing = "\n".join(lead).strip()
    if trailing:
        prose += "\n\n" + trailing + "\n"
    return prose, exercises


def exercise_title(body: str) -> str:
    match = re.search(r"^##\s+(.+?)\s*$", body, flags=re.M)
    if not match:
        raise ValueError("exercise has no heading")
    return match.group(1).strip()


def without_title(body: str) -> str:
    return re.sub(r"^##\s+.+?\n+", "", body, count=1, flags=re.M).strip()


def solution_link(body: str) -> str | None:
    match = re.search(r"\[Solution\]\(#(sol-[\w-]+)\)", body)
    return match.group(1) if match else None


def exercise_list(items: list[tuple[str, str]], link_for) -> str:
    blocks = ["## Exercises", "", "Each question is on its own page. Worked answers, where the source has them, are separate.", ""]
    for lead, target in items:
        if lead:
            blocks.extend([lead, ""])
        blocks.append(f"- [{target[0]}]({link_for(target[1])})")
    return "\n".join(blocks)


def convert_figures() -> None:
    dest = WIKI / "figures"
    dest.mkdir(parents=True, exist_ok=True)
    # Sorted, so Windows and Linux builds list the figures in the same order.
    sources = sorted((BOOK / "figures").glob("*.pdf"))
    sources += sorted((PREP / "figures").glob("*.pdf"))
    # Figures drawn by make_figures.py in each notes folder.
    for notes in (PROBABILITY, INFERENCE, DATA):
        sources += sorted((notes / "figures").glob("*.pdf"))
    print(f"Converting {len(sources)} figures")
    scripts_copied: set[Path] = set()
    for src in sources:
        if src.stem in FIGURE_PAGES:
            raise SystemExit(f"Two figures share the name {src.stem}")
        info = subprocess.run(
            ["pdfinfo", str(src)],
            capture_output=True,
            text=True,
            check=True,
        )
        match = re.search(r"^Pages:\s+(\d+)", info.stdout, flags=re.M)
        pages = int(match.group(1)) if match else 1
        if pages == 1:
            png = dest / f"{src.stem}.png"
            if not png.exists():
                subprocess.run(
                    ["pdftocairo", "-png", "-r", "130", "-singlefile", str(src), str(dest / src.stem)],
                    check=True,
                    capture_output=True,
                )
            FIGURE_PAGES[src.stem] = [f"{src.stem}.png"]
        else:
            subprocess.run(
                ["pdftocairo", "-png", "-r", "130", str(src), str(dest / src.stem)],
                check=True,
                capture_output=True,
            )
            FIGURE_PAGES[src.stem] = [f"{src.stem}-{i}.png" for i in range(1, pages + 1)]
        # The file page offers the original PDF and whatever drew it.
        shutil.copy2(src, dest / src.name)
        tex, script = src.with_suffix(".tex"), src.parent / "make_figures.py"
        if tex.exists():
            shutil.copy2(tex, dest / tex.name)
            made = {"source": tex.name, "how": "Drawn in TikZ. The source is a standalone LaTeX file."}
        elif script.exists():
            published = {
                "stat2003": "probability-make_figures.py",
                "stat2004": "inference-make_figures.py",
                "stat1301": "data-analysis-make_figures.py",
            }.get(src.parent.parent.name, "make_figures.py")
            if script not in scripts_copied:
                shutil.copy2(script, dest / published)
                scripts_copied.add(script)
            made = {"source": published, "how": "Drawn with Python and matplotlib from the example data. One script draws every figure in its section."}
        else:
            made = {"source": "", "how": "A figure from the course chapter."}
        # A high-resolution copy for the file page, as Wikipedia offers the original.
        full = f"{src.stem}-full.png"
        if pages == 1 and not (dest / full).exists():
            subprocess.run(
                ["pdftocairo", "-png", "-r", "300", "-singlefile", str(src), str(dest / Path(full).stem)],
                check=True,
                capture_output=True,
            )
        for png in FIGURE_PAGES[src.stem]:
            FIGURE_FILES[png] = {"pdf": src.name, "pages": pages, "full": full if pages == 1 else "", **made}


def pandoc_many(fragments: dict[str, str]) -> dict[str, str]:
    if not fragments:
        return {}
    chunks = ["\\documentclass{article}", "\\usepackage{amsmath,amssymb,mathtools,booktabs}", "\\begin{document}"]
    for key, body in fragments.items():
        chunks.append(f"\nWIKISPLIT-{key}-END\n")
        chunks.append(body)
    chunks.append("\nWIKISPLIT-ENDALL-END\n\\end{document}\n")
    tex = "\n".join(chunks)
    build = WIKI / "_build"
    build.mkdir(exist_ok=True)
    (build / "practice-fragments.tex").write_text(tex, encoding="utf-8")
    result = subprocess.run(
        ["quarto", "pandoc", "-f", "latex", "-t", "markdown", "--wrap=none", "--markdown-headings=atx"],
        input=tex.encode("utf-8"),
        capture_output=True,
    )
    if result.returncode != 0:
        (build / "pandoc-error.txt").write_bytes(result.stderr)
        raise SystemExit(result.stderr.decode("utf-8", errors="replace")[:4000])
    # Pandoc writes Windows line endings here, which the patterns below do not expect.
    md = result.stdout.decode("utf-8").replace("\r\n", "\n")
    (build / "practice-fragments.md").write_text(md, encoding="utf-8")
    parts = re.split(r"WIKISPLIT-([A-Za-z0-9]+)-END", md)
    parsed: dict[str, str] = {}
    # parts[0] is preamble, then key, body, key, body...
    i = 1
    while i + 1 < len(parts):
        parsed[parts[i]] = parts[i + 1].strip()
        i += 2
    missing = [key for key in fragments if key not in parsed]
    if missing:
        raise SystemExit(f"Pandoc dropped fragments: {missing[:8]}")
    parsed = move_footnotes(parsed)
    return {key: unescape_markdown(value) for key, value in parsed.items()}


FOOTNOTE_DEF = re.compile(r"^\[\^([^\]]+)\]:[^\n]*(?:\n(?:    |\t)[^\n]*)*", re.M)


def move_footnotes(parsed: dict[str, str]) -> dict[str, str]:
    """Pandoc puts every footnote at the end of the one document it converts.

    Give each footnote back to the fragment that cites it.
    """
    notes: dict[str, str] = {}
    for key, value in parsed.items():
        for match in FOOTNOTE_DEF.finditer(value):
            notes[match.group(1)] = match.group(0)
        parsed[key] = FOOTNOTE_DEF.sub("", value).rstrip()
    for key, value in parsed.items():
        cited = re.findall(r"\[\^([^\]]+)\](?!:)", value)
        extra = [notes[name] for name in dict.fromkeys(cited) if name in notes]
        if extra:
            parsed[key] = value + "\n\n" + "\n\n".join(extra)
    return parsed


def unescape_markdown(text: str) -> str:
    """Pandoc escapes brackets. Quarto would read \\( and \\[ as math."""
    text = re.sub(r"(?<!\\)\\([()\[\]])", r"\1", text)

    def unwrap_center(match: re.Match) -> str:
        import textwrap

        # Strip blank lines only: leading spaces mark an empty header cell.
        return "\n" + textwrap.dedent(match.group(1)).strip("\n") + "\n\n"

    # A centred block may also end the fragment, with no newline after it.
    text = re.sub(r"::: center\n(.*?)\n:::(?:\n|$)", unwrap_center, text, flags=re.S)
    return text.strip()


def load_practice() -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    raw = PRACTICE_TEX.read_text(encoding="utf-8")
    q_region = raw.split("% BEGIN CONCEPT QUESTIONS", 1)[1].split("% END CONCEPT QUESTIONS", 1)[0]
    topics = [(m.start(), m.group(1).strip()) for m in re.finditer(r"\\concepttopic\{([^{}]*)\}", q_region)]
    concept_qs = []
    for start, end, args in find_commands(q_region, "conceptquestion", 3):
        topic = ""
        for pos, name in topics:
            if pos < start:
                topic = name
        concept_qs.append({"n": int(args[0]), "text": args[1].strip(), "topic": topic, "label": args[2].strip()})

    a_region = raw.split("% END CONCEPT QUESTIONS", 1)[1]
    concept_as = []
    answer_topics = [(m.start(), m.group(1).strip()) for m in re.finditer(r"\\concepttopic\{([^{}]*)\}", a_region)]
    cursor_base = 0
    for match in re.finditer(r"\\begin\{conceptanswer\}", a_region):
        k = match.end()
        while k < len(a_region) and a_region[k].isspace():
            k += 1
        n_arg, k = read_delim(a_region, k, "{", "}")
        while k < len(a_region) and a_region[k].isspace():
            k += 1
        title, k = read_delim(a_region, k, "{", "}")
        body, k = read_environment_body(a_region, k, "conceptanswer")
        topic = ""
        for pos, name in answer_topics:
            if pos < match.start():
                topic = name
        concept_as.append({"n": int(n_arg), "title": title.strip(), "topic": topic, "body": body.strip()})
        cursor_base = k

    exam_qs = []
    for match in re.finditer(r"\\begin\{examquestion\}", raw):
        k = match.end()
        while k < len(raw) and raw[k].isspace():
            k += 1
        title, k = read_delim(raw, k, "{", "}")
        while k < len(raw) and raw[k].isspace():
            k += 1
        label, k = read_delim(raw, k, "{", "}")
        body, k = read_environment_body(raw, k, "examquestion")
        exam_qs.append({"title": title.strip(), "label": label.strip(), "body": body.strip()})

    ans_start = raw.find(r"\subsection{Answer 1:")
    ans_region = raw[ans_start:]
    marks = list(re.finditer(r"\\subsection\{Answer (\d+):\s*([^{}]*)\}", ans_region))
    exam_as = []
    for i, mark in enumerate(marks):
        body_start = mark.end()
        body_end = marks[i + 1].start() if i + 1 < len(marks) else len(ans_region)
        exam_as.append(
            {
                "n": int(mark.group(1)),
                "title": mark.group(2).strip(),
                "body": ans_region[body_start:body_end].strip(),
            }
        )
    return concept_qs, concept_as, exam_qs, exam_as


def assert_no_bare_tex() -> None:
    """A TeX command outside $...$, $$...$$, \\(...\\) and \\[...\\] is dropped on the page."""
    hits: list[str] = []
    for path in sorted((WIKI / "research" / "content").glob("*.md")):
        for snippet in tex_math.bare_tex_offenders(path.read_text(encoding="utf-8")):
            hits.append(f"{path.relative_to(WIKI)}: {snippet}")
    if hits:
        raise SystemExit("TeX command outside maths delimiters:\n  " + "\n  ".join(hits[:12]))


def assert_no_unconverted_math_delimiters() -> None:
    """Generated pages must not still contain \\( or \\[ for Pandoc to drop."""
    hits: list[str] = []
    for folder in ("notes", "questions", "articles", "reference", "labs"):
        directory = WIKI / folder
        if not directory.is_dir():
            continue
        for path in sorted(directory.rglob("*.qmd")):
            offenders = tex_math.tex_delimiter_offenders(path.read_text(encoding="utf-8"))
            hits.extend(f"{path.relative_to(WIKI)}: {snippet}" for snippet in offenders[:2])
            if len(hits) > 12:
                break
    overview = WIKI / "overview.qmd"
    if overview.is_file():
        hits.extend(
            f"overview.qmd: {snippet}"
            for snippet in tex_math.tex_delimiter_offenders(overview.read_text(encoding="utf-8"))[:2]
        )
    history = WIKI / "history.qmd"
    if history.is_file():
        hits.extend(
            f"history.qmd: {snippet}"
            for snippet in tex_math.tex_delimiter_offenders(history.read_text(encoding="utf-8"))[:2]
        )
    if hits:
        raise SystemExit("Unconverted maths delimiters:\n  " + "\n  ".join(hits[:12]))


def self_test() -> None:
    assert expand_macros(r"$\xvec\given\theta$") == r"${\boldsymbol{x}}\mid\theta$"
    assert expand_macros(r"\vect{\hat{\beta}}") == r"{\boldsymbol{\hat{\beta}}}"
    assert expand_macros(r"\widehat\vect{p}") == r"\widehat{\boldsymbol{p}}"
    assert expand_macros(r"\mat{X}") == r"{\color{blue}\boldsymbol{X}}"
    assert expand_macros(r"\mat X") == r"{\color{blue}\boldsymbol{X}}"
    assert expand_macros(r"\vect\alpha") == r"{\boldsymbol{\alpha}}"
    assert expand_macros(r"\vect 0") == r"{\boldsymbol{0}}"
    eq = convert_equations("a \\begin{equation}\n x=1\n \\label{eq:one}\n\\end{equation} b", Path("p.qmd"))
    assert "$$ {#eq-one}" in eq and "\\label" not in eq, eq
    assert EQ_LABELS.pop("eq:one") == ("eq-one", Path("p.qmd"))
    fixed = unescape_markdown("::: center\n  a   b\n  --- ---\n  1   2\n:::")
    assert ":::" not in fixed and fixed.startswith("a   b"), fixed
    code = "Fit:\n\n    glm(y ~ x, family = binomial(link = \"probit\"))\n\nThen\n\n  a     b\n  ---   ---\n  probit 1\n"
    assert layout_blocks(code) and len(layout_blocks(code)) == 2, layout_blocks(code)
    listed = "-   An item\n\n    a continuation about probit\n"
    assert layout_blocks(listed) == [], layout_blocks(listed)
    fixed = unescape_markdown("Table:\n::: center\n       x   y\n  --- --- ---\n  r   1   2\n:::\nAfter")
    assert "\n     x   y\n" in fixed and ":::" not in fixed, fixed
    fenced = "```\n\\xvec\n```"
    assert expand_macros(fenced) == fenced
    assert katex_macro_definitions()[r"\E"] == r"\mathbb{E}"
    assert katex_macro_definitions()[r"\Var"] == r"\operatorname{Var}"
    assert katex_macro_definitions()[r"\vect"] == r"{\boldsymbol{#1}}"
    assert r"\Pr" not in katex_macro_definitions()
    assert unhandled_lab_shorthand(r"$$\E[X]$$", {}, KATEX_NATIVE) == [(1, r"\E")]
    assert unhandled_lab_shorthand(r"$$\Pr(A)$$", {}, KATEX_NATIVE) == []
    assert unhandled_lab_shorthand("```\n\\E\n```", {}, frozenset()) == []
    sample = (
        r"\begin{enumerate}[label=(\alph*)]"
        r"\item First"
        r"\item Second"
        r"\begin{enumerate}[label=(\roman*)]\item inner\end{enumerate}"
        r"\end{enumerate}"
    )
    rendered = convert_enumerates(sample)
    assert "(a)" in rendered and "(b)" in rendered and "(i)" in rendered
    assert r"\item" not in rendered
    assert plain_question_title("Q22. Overdispersion") == "Overdispersion"
    assert plain_question_title("C37. Exchangeable correlation") == "Exchangeable correlation"
    assert plain_question_title("Question 6. Geometric--beta Gibbs sampler") == "Geometric--beta Gibbs sampler"
    chapter_guides.validate([name for _, files in PARTS for name, kind in files if kind == "notes"])
    assert_no_bare_tex()


def clean_output() -> None:
    for name in ("notes", "questions", "answers", "reference", "articles", "files"):
        path = WIKI / name
        if not path.exists():
            continue
        for child in path.rglob("*"):
            if child.is_file():
                child.unlink()
        for child in sorted(path.rglob("*"), key=lambda item: len(item.parts), reverse=True):
            if child.is_dir():
                try:
                    child.rmdir()
                except OSError:
                    pass
        try:
            path.rmdir()
        except OSError:
            pass


# ---------------------------------------------------------------------------
# Topics
#
# Every question is filed under one chapter, so a chapter page can list all of
# the questions on it, whatever booklet they came from. Book exercises already
# belong to a chapter. The practice set, the final booklet and the concept
# checks are filed by hand below.
# ---------------------------------------------------------------------------

CHAPTER_CODES = {
    "P1": "prob-01-experiments.qmd",
    "P2": "prob-02-random-variables.qmd",
    "P3": "prob-03-simulation.qmd",
    "P4": "prob-04-joint-distributions.qmd",
    "P5": "prob-05-transforms-and-limits.qmd",
    "P6": "prob-06-markov-chains.qmd",
    "P7": "prob-07-reliability.qmd",
    "I1": "inf-01-statistical-inference.qmd",
    "I2": "inf-02-estimation.qmd",
    "I8": "inf-08-information-and-bounds.qmd",
    "I9": "inf-09-rao-blackwell.qmd",
    "I10": "inf-10-large-sample-estimation.qmd",
    "I3": "inf-03-confidence-intervals.qmd",
    "I4": "inf-04-hypothesis-tests.qmd",
    "I11": "inf-11-most-powerful-tests.qmd",
    "I12": "inf-12-generalised-likelihood-ratio.qmd",
    "I5": "inf-05-chi-square.qmd",
    "I13": "inf-13-exact-tests.qmd",
    "I6": "inf-06-regression.qmd",
    "I7": "inf-07-anova.qmd",
    "I14": "inf-14-linear-hypotheses.qmd",
    "I15": "inf-15-two-factor-anova.qmd",
    "I16": "inf-16-predictive-values.qmd",
    "D1": "da-01-studies-and-data.qmd",
    "D2": "da-02-descriptive-statistics.qmd",
    "D3": "da-03-using-r.qmd",
    "D4": "da-04-estimation-examples.qmd",
    "D5": "da-05-testing-examples.qmd",
    "D6": "da-06-anova-examples.qmd",
    "D7": "da-07-regression-examples.qmd",
    "D8": "da-08-linear-model-examples.qmd",
    "D9": "da-09-chi-square-examples.qmd",
    "B1": "bayes-01-foundations.qmd",
    "B2": "bayes-02-beta-binomial.qmd",
    "B3": "bayes-03-normal-models.qmd",
    "B4": "bayes-04-mcmc.qmd",
    "B5": "bayes-05-categorical.qmd",
    "B6": "bayes-06-testing.qmd",
    "B7": "bayes-07-exponential-families.qmd",
    "B8": "bayes-08-hierarchy.qmd",
    "B9": "bayes-09-linear-regression.qmd",
    "G1": "01-introduction-to-glms.qmd",
    "G2": "02-inference-and-counts.qmd",
    "G3": "03-gamma-and-quasi.qmd",
    "G4": "04-categorical-responses.qmd",
    "G5": "05-comparisons-and-deviance.qmd",
    "G6": "06-pit-residuals.qmd",
    "S1": "06-smooth-means.qmd",
    "S2": "07-additive-and-mixed.qmd",
    "C1": "08-random-intercepts.qmd",
    "C2": "08-slopes-and-glmms.qmd",
    "C3": "09-marginal-models.qmd",
    "C4": "10-plants-and-series.qmd",
    "T1": "12-time-series.qmd",
    "T2": "11-forecasting.qmd",
    "SP1": "sp-01-stochastic-processes.qmd",
    "SP2": "sp-02-branching.qmd",
    "SP3": "sp-03-random-walks.qmd",
    "SP4": "sp-04-discrete-markov.qmd",
    "SP5": "sp-05-classes-and-reversibility.qmd",
    "SP6": "sp-06-poisson-processes.qmd",
    "SP7": "sp-07-continuous-markov.qmd",
    "SP8": "sp-08-queues.qmd",
    "SP9": "sp-09-probability-spaces.qmd",
    "SP10": "sp-10-random-variables.qmd",
    "SP11": "sp-11-convergence.qmd",
    "SP12": "sp-12-extremes.qmd",
    "L1": "sl-01-multivariate-normal.qmd",
    "L2": "sl-02-normal-inference.qmd",
    "L3": "sl-03-principal-components.qmd",
    "L4": "sl-04-kmeans.qmd",
    "L5": "sl-05-mixtures-em.qmd",
    "L6": "sl-06-model-selection.qmd",
    "L7": "sl-07-linkage-and-density.qmd",
    "L8": "sl-08-discriminant-analysis.qmd",
    "L9": "sl-09-error-rates.qmd",
    "L10": "sl-10-logistic-regression.qmd",
    "L11": "sl-11-nearest-neighbours.qmd",
    "L12": "sl-12-classification-trees.qmd",
    "L13": "sl-13-ensembles.qmd",
    "L14": "sl-14-neural-units.qmd",
    "L15": "sl-15-backpropagation.qmd",
    "L16": "sl-16-networks-in-practice.qmd",
    "L17": "sl-17-support-vectors.qmd",
    "L18": "sl-18-high-dimensional.qmd",
    "L19": "sl-19-graphical-models.qmd",
}

# Practice questions 1-59, in order.
PRACTICE_TOPICS = (
    "B7 B7 B1 B4 B4 B2 B3 B1 B4 B4 "
    "B6 B7 B1 B4 B1 B1 B2 B4 B4 B3 "
    "B6 B5 B8 B9 B4 B4 B7 B3 B6 G2 "
    "G2 G2 G1 G5 G1 S1 S2 S1 C2 C2 "
    "C2 B2 B3 B6 G3 G4 G3 B7 B3 B4 "
    "B4 B4 B6 G2 G3 G1 G1 B3 B4"
).split()

# Concept checks C1-C50, in order.
CONCEPT_TOPICS = (
    "B1 B2 B7 B7 B1 B1 B1 B6 B8 B3 "
    "B4 B4 B4 B4 B4 G1 G1 G1 G1 G1 "
    "G2 G2 G3 G4 G4 G5 G3 G3 G5 G5 "
    "S1 S1 S2 C1 C2 C3 C3 C3 C3 C3 "
    "C3 T1 T1 T1 T1 T1 T2 T1 T2 T1"
).split()

FINAL_TOPICS = {
    "ex-norm-mean": "B3",
    "ex-norm-var": "B3",
    "ex-norm-both": "B3",
    "ex-norm-nig": "B3",
    "ex-reg-nichisq": "B9",
    "ex-gibbs-geom": "B4",
    "ex-lognormal-var": "B3",
    "ex-device-bf": "B6",
    "ex-gibbs-mh": "B4",
    "ex-downtime": "B7",
    "ex-geom-beta": "B7",
    "ex-improper-normal": "B3",
    "ex-binom-beta-joint": "B4",
    "ex-mammal-ig": "B7",
    "ex-battery-bf": "B6",
    "ex-mixed-gibbs": "B4",
    "ex-pois-hier": "B8",
    "ex-model-selection": "B6",
    "ex-fish-poisson": "G2",
    "ex-toenail-glmm": "C2",
    "ex-cholesterol-gam": "S1",
    "ex-orthodont-lmm": "C2",
}

SOURCE_ORDER = ["book", "practice", "final", "concepts", "depth"]


def assign_topics(questions: list[dict]) -> None:
    if len(PRACTICE_TOPICS) != 59 or len(CONCEPT_TOPICS) != 50:
        raise SystemExit("Topic tables have the wrong length")
    for q in questions:
        if q["group"] == "book":
            q["topic"] = q["chapter_file"]
        elif q["group"] == "practice":
            q["topic"] = CHAPTER_CODES[PRACTICE_TOPICS[q["n"] - 1]]
        elif q["group"] == "concepts":
            q["topic"] = CHAPTER_CODES[CONCEPT_TOPICS[q["n"] - 1]]
        elif q["group"] == "depth":
            q["topic"] = CHAPTER_CODES[q["topic_code"]]
        else:
            code = FINAL_TOPICS.get(q["id"])
            if not code:
                raise SystemExit(f"Final question {q['id']} has no topic")
            q["topic"] = CHAPTER_CODES[code]


def plain_question_title(title: str) -> str:
    """Drop a positional label such as Q22, C37, or Question 6."""
    cleaned = re.sub(r"^(?:Q|C)\s*\d+\.\s*", "", title.strip())
    cleaned = re.sub(r"^Question\s+\d+\s*[.:]\s*", "", cleaned).strip()
    if not cleaned:
        raise SystemExit(f"Question title is only a number label: {title!r}")
    return cleaned


def short_label(q: dict) -> str:
    """The question's title, for lists that used to show Q22 or C37."""
    return q["title"]


def cell(text: str) -> str:
    return text.replace("|", "\\|")


def question_table(questions: list[dict], page: Path, with_topic: bool = False) -> str:
    head = ["Question", "Level"]
    if with_topic:
        head.append("Topic")
    head.append("Answer")
    aligns = [":--", ":-:"] + ([":--"] if with_topic else []) + [":-:"]
    rows = ["| " + " | ".join(head) + " |", "|" + "|".join(aligns) + "|"]
    for q in questions:
        bits = [f"[{cell(q['title'])}]({href(page, q['path'])})", cell(q["level"].capitalize())]
        if with_topic:
            topic = q["topic_note"]
            bits.append(f"[{cell(topic['title'])}]({href(page, topic['path'])})")
        bits.append("✓" if q.get("answer") else "–")
        rows.append("| " + " | ".join(bits) + " |")
    return "::: {.qtable}\n" + "\n".join(rows) + "\n:::\n"


def qcount_marker(n: int) -> str:
    noun = "question" if n == 1 else "questions"
    return f"<!-- qcount:{n} -->\n{n} {noun}.\n\n"


def check_qcounts(text: str, where: str) -> None:
    """The number written above a question table matches the rows in that table."""
    for part in text.split("<!-- qcount:")[1:]:
        n_str, rest = part.split("-->", 1)
        rows = len(re.findall(r"^\| \[", rest, re.M))
        if rows != int(n_str):
            raise SystemExit(f"{where}: stated {n_str} questions but listed {rows}")


def join_and(items: list[str]) -> str:
    if len(items) <= 1:
        return items[0] if items else ""
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + ", and " + items[-1]


def chapter_guide_md(filename: str, page: Path, notes: dict) -> str:
    guide = chapter_guides.GUIDES[filename]
    lines = [f"[{guide['level'].capitalize()}]{{.level}}", "", guide["summary"], "", "**What you need first.** "]
    if guide["needs"]:
        links = [f"[{notes[name]['title']}]({href(page, notes[name]['path'])})" for name in guide["needs"]]
        sentence = "Read " + join_and(links) + "."
        if guide["note"]:
            sentence += " " + guide["note"]
        lines.append(sentence)
    else:
        lines.append(guide["note"])
    return "::: {.chapter-guide}\n" + "\n".join(lines) + "\n:::\n\n"


def filter_box(placeholder: str) -> str:
    return f"""```{{=html}}
<div class="qfilter"><input type="search" placeholder="{placeholder}" aria-label="{placeholder}" oninput="wikiFilter(this.value)"><span class="qfilter-count"></span></div>
```
"""


RANDOM_AND_FILTER_JS = """<script>
(function () {
  var meta = document.querySelector('meta[name="quarto:offset"]');
  var offset = meta ? meta.getAttribute("content") : "./";
  var mod = document.createElement("script");
  mod.type = "module";
  mod.src = new URL(offset + "search-rank.js", location.href).href;
  document.head.appendChild(mod);
  if (location.hash === "#random" && !/\\/questions\\/random\\.html$/.test(location.pathname)) {
    location.replace(offset + "questions/random.html");
  }
  document.addEventListener("click", function (event) {
    var link = event.target.closest ? event.target.closest("a") : null;
    if (!link) return;
    var target = link.getAttribute("href") || "";
    if (target.slice(-7) !== "#random") return;
    event.preventDefault();
    window.location.href = offset + "questions/random.html";
  });
  var aliasMeta = null;
  var aliasPromise = null;
  var allSearchDocs = [];
  var arrowMoved = false;
  var rankModPromise = import(new URL(offset + "search-rank.js", location.href).href).catch(function () { return null; });
  var searchDataPromise = import(new URL(offset + "search-data.js", location.href).href).catch(function () { return null; });
  function loadAliases() {
    if (aliasPromise) return aliasPromise;
    aliasPromise = searchDataPromise.then(function (module) {
      if (module) return module.searchLoader(new URL(offset || "./", location.href)).metadata();
      return fetch(new URL(offset + "search-aliases.json", location.href))
        .then(function (r) { return r.ok ? r.json() : null; });
    }).then(function (data) { aliasMeta = data; return data; })
      .catch(function () { return null; });
    return aliasPromise;
  }
  // Intercept Quarto's Fuse.js instance so live autocomplete queries resolve
  // abbreviations, diacritics, possessives, conversational questions,
  // comparisons, and disambiguations against search-aliases.json + search.json
  // even when Fuse's Bitap threshold (0.1) or minMatchCharLength (2) returns 0 hits.
  if (typeof window.Fuse === "function" && !window.Fuse.__wikiWrapped) {
    var NativeFuse = window.Fuse;
    var activeFuse = null;
    var OrigAdd = NativeFuse.prototype.add;
    NativeFuse.prototype.add = function (doc) {
      if (activeFuse === null) activeFuse = this;
      if (this === activeFuse && doc && doc.href) {
        allSearchDocs.push(doc);
      }
      return OrigAdd.apply(this, arguments);
    };
    var OrigSearch = NativeFuse.prototype.search;
    NativeFuse.prototype.search = function (query, opts) {
      var self = this;
      var rawHits = OrigSearch.call(self, query, opts);
      return Promise.all([loadAliases(), rankModPromise, searchDataPromise]).then(async function (loaded) {
        var metaData = loaded[0] || aliasMeta;
        var rankMod = loaded[1];
        var augment = (rankMod && rankMod.augmentQuartoSearchItems) || window.wikiAugmentQuartoSearchItems;
        if (!augment) return rawHits;
        var fuseDocs = rawHits.map(function (r) { return r.item; });
        var cap = (opts && typeof opts.limit === "number") ? opts.limit : 25;
        var docs = allSearchDocs;
        if (loaded[2]) {
          try {
            var search = await loaded[2].searchLoader(new URL(offset || "./", location.href)).search(
              query, allSearchDocs.length ? { docs: allSearchDocs, meta: metaData } : null
            );
            docs = search.docs;
            metaData = search.meta || metaData;
          } catch (_) {
            // Keep Quarto's own primary matches if an optional asset failed.
          }
        }
        var merged = augment(fuseDocs, query, metaData, docs, cap);
        return merged.map(function (item, idx) {
          return { item: item, refIndex: idx, score: 0 };
        });
      });
    };
    window.Fuse.__wikiWrapped = true;
  }
  function goSearch(event) {
    var input = document.querySelector("#quarto-search input");
    var q = input ? input.value.trim() : "";
    if (!q) return;
    if (arrowMoved) {
      var active = document.querySelector('#quarto-search-results .aa-Item[aria-selected="true"] a[href], .aa-DetachedContainer .aa-Item[aria-selected="true"] a[href]');
      var href = active ? active.getAttribute("href") || "" : "";
      if (href && href.indexOf("0767FDFD-") < 0) {
        event.preventDefault();
        event.stopPropagation();
        window.location.href = active.href;
        return;
      }
    }
    event.preventDefault();
    event.stopPropagation();
    window.location.href = offset + "search.html?query=" + encodeURIComponent(q);
  }
  document.addEventListener("focusin", function (event) {
    if (event.target && event.target.closest && event.target.closest("#quarto-search, .aa-DetachedFormContainer")) {
      loadAliases().then(function () { rankPanel(); });
    }
  });
  document.addEventListener("input", function (event) {
    if (event.target && event.target.closest && event.target.closest("#quarto-search, .aa-DetachedFormContainer")) {
      arrowMoved = false;
      loadAliases().then(function () { rankPanel(); });
    }
  });
  document.addEventListener("keydown", function (event) {
    if (!event.target.closest || !event.target.closest("#quarto-search, .aa-DetachedFormContainer")) return;
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      arrowMoved = true;
      return;
    }
    if (event.key !== "Enter") return;
    goSearch(event);
  }, true);
  document.addEventListener("submit", function (event) {
    if (!event.target.closest || !event.target.closest("#quarto-search, .aa-DetachedFormContainer")) return;
    goSearch(event);
  }, true);
  function tierOf(href) {
    if (window.wikiSearchTier) return window.wikiSearchTier(href);
    var path = String(href || "").split("#")[0].replace(/^\\//, "");
    if (path.indexOf("files/") >= 0) return 3;
    if (path.indexOf("articles/") >= 0) return 0;
    if (path.indexOf("notes/") >= 0 || path.indexOf("reference/") >= 0) return 1;
    return 2;
  }
  function normHrefKey(href) {
    return String(href || "").split("?")[0].split("#")[0].replace(/^(\\.\\.\\/|\\.\\/|\\/)+/, "");
  }
  function toSiteHref(rel) {
    return new URL(offset + String(rel || "").replace(/^\\/+/, ""), location.href).href;
  }
  function rankPanel() {
    var input = document.querySelector(".aa-DetachedFormContainer .aa-Input") || document.querySelector("#quarto-search input");
    var q = input ? input.value.trim() : "";
    var disambig = (q && window.wikiResolveDisambiguation) ? window.wikiResolveDisambiguation(q, aliasMeta) : null;
    var comparison = (!disambig && q && window.wikiResolveComparison) ? window.wikiResolveComparison(q, aliasMeta, allSearchDocs) : null;
    var exact = (!disambig && !comparison && q && window.wikiResolveExactMatch) ? window.wikiResolveExactMatch(q, aliasMeta, allSearchDocs) : null;
    var exactKey = exact ? normHrefKey(exact.href) : "";
    document.querySelectorAll(".aa-Panel").forEach(function (panel) {
      var prevBanner = panel.querySelector(".aa-DirectMatch");
      if (!disambig && !comparison && !exact) {
        if (prevBanner) prevBanner.remove();
        return;
      }
      if (!prevBanner) {
        prevBanner = document.createElement("div");
        prevBanner.className = "aa-DirectMatch";
        panel.insertBefore(prevBanner, panel.firstChild);
      }
      prevBanner.textContent = "";
      if (disambig) {
        var head = document.createElement("div");
        head.className = "aa-DisambigHead";
        head.textContent = disambig.term + " — choose intended topic:";
        prevBanner.appendChild(head);
        var ul = document.createElement("ul");
        ul.className = "aa-DisambigList";
        disambig.options.forEach(function (opt) {
          var li = document.createElement("li");
          var a = document.createElement("a");
          a.href = toSiteHref(opt.href);
          a.textContent = opt.label;
          li.appendChild(a);
          if (opt.description) {
            var span = document.createElement("span");
            span.className = "aa-DisambigDesc";
            span.textContent = " — " + opt.description;
            li.appendChild(span);
          }
          ul.appendChild(li);
        });
        prevBanner.appendChild(ul);
      } else if (comparison) {
        var cHead = document.createElement("div");
        cHead.className = "aa-DisambigHead";
        cHead.textContent = "Comparing topics:";
        prevBanner.appendChild(cHead);
        var cList = document.createElement("ul");
        cList.className = "aa-DisambigList";
        comparison.targets.forEach(function (t) {
          var li = document.createElement("li");
          var a = document.createElement("a");
          a.href = toSiteHref(t.href);
          a.textContent = t.title;
          li.appendChild(a);
          cList.appendChild(li);
        });
        prevBanner.appendChild(cList);
      } else if (exact) {
        var targetUrl = toSiteHref(exact.href);
        var prefix = document.createTextNode("Direct match: ");
        var anchor = document.createElement("a");
        anchor.href = targetUrl;
        anchor.textContent = exact.title;
        prevBanner.appendChild(prefix);
        prevBanner.appendChild(anchor);
        if (exact.alias && exact.alias.toLowerCase() !== exact.title.toLowerCase()) {
          prevBanner.appendChild(document.createTextNode(" (" + exact.alias + ")"));
        }
      }
    });
    document.querySelectorAll(".aa-List").forEach(function (list) {
      var children = Array.prototype.slice.call(list.children);
      if (children.length < 2) return;
      var groups = [];
      children.forEach(function (item) {
        var link = item.querySelector("a");
        var href = link ? link.getAttribute("href") || "" : "";
        var isChild = href.indexOf("0767FDFD-") >= 0 || !!item.querySelector(".search-result-doc-section, .search-result-more");
        if (isChild && groups.length) {
          groups[groups.length - 1].nodes.push(item);
        } else {
          var key = normHrefKey(href);
          groups.push({ key: key, href: href, tier: tierOf(href), isExact: !!(exactKey && key === exactKey), nodes: [item] });
        }
      });
      if (groups.length < 2) return;
      // Preserve rankDocuments ordering when Fuse was augmented; only demote figure files.
      var ranked = groups.slice().sort(function (a, b) {
        var fa = Number(a.tier === 3), fb = Number(b.tier === 3);
        if (fa !== fb) return fa - fb;
        if (a.isExact !== b.isExact) return a.isExact ? -1 : 1;
        return 0;
      });
      var flat = [];
      ranked.forEach(function (g) { g.nodes.forEach(function (n) { flat.push(n); }); });
      var changed = flat.some(function (node, i) { return node !== children[i]; });
      if (!changed) return;
      flat.forEach(function (node) { list.appendChild(node); });
    });
  }
  var rankingPanel = false;
  var searchObserver = new MutationObserver(function () {
    if (rankingPanel) return;
    rankingPanel = true;
    searchObserver.disconnect();
    try { rankPanel(); } finally {
      rankingPanel = false;
      watchSearch();
    }
  });
  function watchSearch() {
    var roots = [
      document.getElementById("quarto-search"),
      document.getElementById("quarto-search-results"),
      document.querySelector(".aa-DetachedContainer"),
    ];
    roots.forEach(function (el) {
      if (el) searchObserver.observe(el, { childList: true, subtree: true });
    });
    if (document.body) searchObserver.observe(document.body, { childList: true });
  }
  watchSearch();
  // Highlight the top-bar section for this page's folder. sidebar_share.py
  // writes the same marks into the page for readers without JavaScript.
  var here = window.location.pathname.replace(/\\\\/g, "/");
  var section = /\\/labs\\//.test(here) ? "labs/index.html"
    : /\\/notes\\/|\\/articles\\//.test(here) ? "notes/index.html"
    : /\\/questions\\//.test(here) ? "questions/index.html"
    : /\\/reference\\/glossary/.test(here) ? "reference/glossary.html"
    : /\\/reference\\//.test(here) ? "reference/index.html"
    : "index.html";
  document.querySelectorAll("#navbarCollapse .nav-link").forEach(function (link) {
    var target = (link.getAttribute("href") || "").replace(/^(\\.\\.\\/|\\.\\/)+/, "");
    var on = target === section;
    link.classList.toggle("active", on);
    if (on) link.setAttribute("aria-current", "page"); else link.removeAttribute("aria-current");
  });
  var menuName = /\\/questions\\//.test(here) ? "Question bank"
    : /\\/labs\\//.test(here) ? "Laboratories"
    : /\\/articles\\//.test(here) ? "Study"
    : /\\/reference\\//.test(here) && !/\\/reference\\/glossary/.test(here) ? "Reference"
    : "";
  if (menuName) {
    document.querySelectorAll("#navbarCollapse .nav-link").forEach(function (link) {
      if ((link.textContent || "").trim().indexOf(menuName) === 0) link.classList.add("active");
    });
  }
  // An article belongs to Topics, in the Study menu. Topics is the current
  // section, not the current page, so it is aria-current="true".
  if (/\\/articles\\//.test(here)) {
    document.querySelectorAll("#navbarCollapse .dropdown-item").forEach(function (link) {
      var target = (link.getAttribute("href") || "").replace(/^(\\.\\.\\/|\\.\\/)+/, "");
      if (target !== "notes/index.html") return;
      link.classList.add("active");
      link.setAttribute("aria-current", "true");
    });
  }
  window.wikiFilter = function (text) {
    var words = text.toLowerCase().split(/\\s+/).filter(Boolean);
    var shown = 0;
    document.querySelectorAll(".qtable tbody tr").forEach(function (row) {
      var hay = row.textContent.toLowerCase();
      var ok = words.every(function (w) { return hay.indexOf(w) >= 0; });
      row.style.display = ok ? "" : "none";
      if (ok) shown += 1;
    });
    document.querySelectorAll("main section.level2, main section.level3").forEach(function (sec) {
      var rows = sec.querySelectorAll(".qtable tbody tr");
      if (!rows.length) return;
      var any = Array.prototype.some.call(rows, function (r) { return r.style.display !== "none"; });
      sec.style.display = any || !words.length ? "" : "none";
    });
    var count = document.querySelector(".qfilter-count");
    if (count) count.textContent = words.length ? shown + " shown" : "";
  };
})();
</script>
"""


# ---------------------------------------------------------------------------
# Anchors, glossary, term links and backlinks
#
# 1. Every top-level heading in a chapter gets a stable id, and every
#    definition, theorem and proposition box is recorded. Those records are
#    the glossary.
# 2. The first mention of a key term on a page links to where the term is
#    defined (TERMS below). The book itself rarely links between chapters, so
#    without this there would be nothing to preview and nothing for
#    "What links here" to list.
# 3. Links in the content of every page are collected, and each chapter lists
#    the pages that link to it.
# ---------------------------------------------------------------------------

HEADING_ANCHORS: dict[tuple[str, str], str] = {}  # (chapter file, heading text) -> id
GLOSSARY: list[dict] = []

DIV_OPEN = re.compile(r"^(:{3,})\s*(\{[^}]*\}|[\w-]+)")
DIV_CLOSE = re.compile(r"^:{3,}\s*$")
BOX_OPEN = re.compile(r"^:{3,}\s*\{#((?:def|thm|prp|cor|rem)-[\w-]+)\s+\.(definition|theorem|proposition|corollary|remark)\}")
HEADING = re.compile(r"^(#{2,3})\s+(.+?)\s*(\{[^}]*\})?\s*$")

# Boxes whose source has no title line.
BOX_TITLES = {
    "def-expfam": "Exponential family",
    "def-glm": "Generalised linear model",
    "def-canonical": "Canonical link",
    "def-quasi": "Quasi-score and quasi-likelihood",
    "def-propodds": "Proportional-odds model",
    "def-multinom": "Baseline-category logit model",
    "def-marginal": "Marginal model",
    "def-definition": "Sufficient statistic",
    "def-definition-2": "Complete statistic",
    "def-sl-09-kfold": "K-fold cross-validation",
    "def-sl-11-knn": "K-nearest neighbours",
    "thm-moments": "Mean and variance of an exponential family",
    "thm-wold": "Wold decomposition",
    "thm-sl-02-hotelling": "Null distribution of Hotelling's T²",
    "thm-sl-02-two-sample": "Two-sample Hotelling F critical value",
}

# Headings that are not topics in their own right.
SKIP_HEADINGS = {"key idea", "exercises", "questions on this topic", "see also", "what links here", "what this chapter does not cover"}

# Index entries that point at another entry.
SEE_ALSO = {
    "GLM": "Generalised linear model",
    "GLMM": "Generalised linear mixed model",
    "GAM": "Sums of smooth functions",
    "GEE": "Generalised estimating equations",
    "MCMC": "Markov chain",
    "HPD interval": "Credible-region constructions",
    "OLS": "Ordinary least squares",
    "ARMA": "Autoregression and moving averages",
    "Bayes factor": "Marginal likelihood and Bayes factor",
    "Sufficiency": "Sufficient statistic",
    "Deviance, analysis of": "Analysis of deviance",
}


def plain(text: str) -> str:
    """Heading text without math, markup or attributes, for ids and sorting."""
    text = re.sub(r"\$[^$]*\$", "", text)
    text = re.sub(r"[*_`\\]", "", text)
    return " ".join(text.replace("--", "–").split())


def box_term(text: str) -> str:
    """Clean display title for a box article, preserving single-symbol inline math like $k$-nearest."""
    text = re.sub(r"\$([A-Za-z0-9]+)\$", r"\1", text)
    return plain(text)


def heading_slug(text: str) -> str:
    return "s-" + (re.sub(r"[^a-z0-9]+", "-", plain(text).lower()).strip("-") or "section")


def _cell_tail(text: str) -> str:
    """Cell text without trailing citation markers, for end-of-cell tests."""
    text = text.rstrip()
    text = re.sub(r"(\s*\{\{cite:[^}]+\}\}(\s*\([^)]*\))?)+\s*$", "", text)
    text = re.sub(r"(\s*\[\d+\])+\s*$", "", text)
    return text.rstrip()


# Words after which a full stop is a locator or an abbreviation, never a
# sentence end: "p. 87", "Ch. 3", "et al." and their kin. Snippets are
# citation-dense, so splitting after one of these cuts a cell in two.
_NO_SPLIT_AFTER = frozenset(
    {
        "p", "pp", "ch", "fig", "tbl", "no", "vol", "eq", "sec",
        "e", "i", "cf", "vs", "approx", "ed", "eds", "al",
        "dr", "mr", "mrs", "ms", "st", "jr", "sr",
    }
)


_CITE_CLUSTER_AT = re.compile(r"(\s*\{\{cite:[^}]+\}\}(\s*\([^)]*\))?)*")


def _split_sentences(text: str) -> list[str]:
    """Split prose into sentences at [.!?] with even $ parity.

    A boundary also needs the next sentence to open with an upper-case
    letter, a digit, a bracket or a formula, so decimals and abbreviations
    such as "e. g." do not split; and the word before the stop must not be
    a citation locator or abbreviation ("p.", "Ch.", "et al."), nor a
    single-letter initial. The final piece is kept even when it has no
    terminal punctuation; callers decide whether an unfinished piece
    is usable.
    """
    pieces, start = [], 0
    for match in re.finditer(r"[.!?]", text):
        if text[: match.start()].count("$") % 2:
            continue
        words = text[: match.start()].rstrip().rsplit(None, 1)
        last = words[-1].strip("({[\"'") if words else ""
        if last.lower() in _NO_SPLIT_AFTER or (len(last) == 1 and last.isalpha()):
            continue
        end = match.end()
        cluster = _CITE_CLUSTER_AT.match(text, end)
        if cluster and cluster.end() > end:
            end = cluster.end()  # citations belong to the sentence they follow
        rest = text[end:]
        if rest and not rest[0].isspace():
            continue  # a decimal point, or a stop inside a word or formula
        nxt = rest.lstrip()[:1]
        if nxt and not (nxt.isupper() or nxt.isdigit() or nxt in "$([\"'"):
            continue
        pieces.append(text[start:end])
        start = end
    pieces.append(text[start:])
    return [p.strip() for p in pieces if p.strip()]


def _is_list_line(text: str) -> bool:
    """A numbered or bulleted list item: procedures are not prose excerpts."""
    return bool(re.match(r"(\d+[.)]|[-*+])\s", text))


def snippet_from(lines: list[str]) -> str:
    """Whole sentences from the top of a block, short enough for a table cell.

    Never cuts mid-sentence and never appends an ellipsis: sentences are
    kept whole up to the length cap, and the result is "" when not even
    one complete sentence is available (callers then fall back to the
    whole block or the reviewed plain lead).
    """
    text = []
    for line in lines:
        if not line.strip():
            if text:
                break
            continue
        if line.lstrip().startswith(("$$", ":::", "#", "|", "!")) or _is_list_line(line.strip()):
            break
        text.append(line.strip())
    kept = ""
    for sentence in _split_sentences(" ".join(text)):
        if not _cell_tail(sentence).endswith((".", "?", "!")):
            break  # the prose runs on unfinished (into an equation, say)
        candidate = f"{kept} {sentence}".strip()
        if kept and len(candidate) > 240:
            break
        kept = candidate
        if len(kept) > 240:
            break
    return kept


# ---------------------------------------------------------------------------
# Articles
#
# Every named object (a definition, theorem, proposition, corollary or remark
# box, or a card on the distribution sheet) gets a short page of its own in
# articles/. The chapter keeps the box and the derivation; the article is the
# lookup page. A box and a card with the same name share one article.
# ---------------------------------------------------------------------------

ARTICLES: dict[str, dict] = {}  # slug -> article
BOX_ARTICLE: dict[str, str] = {}  # box id -> slug
PENDING_MERGED_BOXES: list[tuple[str, dict]] = []  # (target slug, box dict)
MERGED_ARTICLES: dict[str, str] = {}  # retired duplicate article slug -> canonical article slug
ARTICLE_DIR = WIKI / "articles"
DIST_SHEET = WIKI / "reference" / "distributions.qmd"
DISTRIBUTIONS: dict[str, dict[str, str]] = json.loads((WIKI / "distributions.json").read_text(encoding="utf-8"))
DISTRIBUTION_RELATIONSHIPS: list[dict[str, str]] = json.loads((WIKI / "distribution_relationships.json").read_text(encoding="utf-8"))
ARTICLE_LEADS: dict[str, dict[str, str]] = json.loads((WIKI / "article_leads.json").read_text(encoding="utf-8"))
GENERAL_NOTATION: list[dict[str, str]] = json.loads((WIKI / "general_notation.json").read_text(encoding="utf-8"))
DISTRIBUTION_ROW_LABELS = (
    ("notation", "Notation"), ("parameters", "Parameters"), ("support", "Support"),
    ("pmf", "Probability mass function"), ("pdf", "Probability density"),
    ("cdf", "CDF"), ("quantile", "Quantile"), ("mean", "Mean"),
    ("median", "Median"), ("mode", "Mode"), ("variance", "Variance"),
    ("skewness", "Skewness"), ("excess_kurtosis", "Excess kurtosis"),
    ("entropy", "Entropy"), ("mgf", "MGF"),
    ("characteristic_function", "Characteristic function"),
    ("fisher_information", "Fisher information"),
    ("conjugate_prior_for", "Conjugate prior for"),
    ("conjugate_prior", "Conjugate prior"),
)

BOX_SLUG_OVERRIDES = {
    "def-sl-09-kfold": "fold-cross-validation",
    "def-sl-11-knn": "nearest-neighbours",
    "thm-sl-02-hotelling": "null-distribution-of-hotelling-s",
    "thm-sl-02-two-sample": "two-sample-hotelling-test",
}
KIND_HEADINGS = {
    "definition": "Definition",
    "theorem": "Statement",
    "proposition": "Statement",
    "corollary": "Statement",
    "remark": "Remark",
}


def new_article(slug_: str, term: str) -> dict:
    article = {
        "slug": slug_,
        "path": ARTICLE_DIR / f"{slug_}.qmd",
        "term": term,
        "box": None,
        "card": None,
        "aliases": [],
        "extra_boxes": [],
        "extra_sections": [],
    }
    ARTICLES[slug_] = article
    return article


def register_box_article(note, part, ident, kind, term, lines, snippet, slug_hint: str | None = None) -> dict:
    box_dict = {
        "chapter": note["path"],
        "chapter_title": note["title"],
        "part": part,
        "anchor": ident,
        "kind": kind,
        "lines": list(lines),
        "snippet": snippet,
    }
    same = getattr(topics, "BOX_SAME_AS", {}).get(ident)
    if same:
        target_slug, old_slug = same
        MERGED_ARTICLES[old_slug] = target_slug
        BOX_ARTICLE[ident] = target_slug
        PENDING_MERGED_BOXES.append((target_slug, box_dict))
        return {"slug": target_slug, "path": ARTICLE_DIR / f"{target_slug}.qmd", "term": term}
    s = BOX_SLUG_OVERRIDES.get(ident) or slug_hint or slug(term)
    if s in ARTICLES and ARTICLES[s]["box"] is not None:
        s = f"{s}-{note['path'].stem}"  # two boxes with one name in different chapters
    article = ARTICLES.get(s) or new_article(s, term)
    article["term"] = term
    article["box"] = box_dict
    BOX_ARTICLE[ident] = s
    return article


def dist_anchor(name: str) -> str:
    return "dist-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def distribution_cards() -> list[tuple[str, str]]:
    """(name, card body) for each card on the distribution sheet."""
    return [
        (m.group(1).strip(), m.group(2).strip())
        for m in re.finditer(r"::: \{\.dist-card\}\n### (.+?)\n(.*?)\n:::", distributions_body(), flags=re.S)
    ]


def register_card_articles() -> None:
    for name, body in distribution_cards():
        term = f"{name} distribution"
        article = ARTICLES.get(slug(term)) or new_article(slug(term), term)
        article["card"] = {"name": name, "anchor": dist_anchor(name), "body": body}


def register_standalone_articles() -> None:
    """Fundamentals pages whose text is research/content, not a chapter excerpt."""
    for row in topic_hubs.STANDALONE:
        if row["slug"] in ARTICLES:
            raise SystemExit(f"Standalone article {row['slug']} already exists")
        article = new_article(row["slug"], row["term"])
        article["standalone"] = row.get("topic", "Fundamentals")
        article["term"] = row["term"]


_STANDALONE_TARGET_CACHE: dict[str, tuple[Path, str]] = {}
_ARTICLE_HOME_CACHE: dict[tuple, tuple[Path, str]] = {}


def standalone_topic_target(topic_name: str) -> tuple[Path, str]:
    """Hub page and optional fragment for a standalone article's topic."""
    cached = _STANDALONE_TARGET_CACHE.get(topic_name)
    if cached is not None:
        return cached
    if topic_name == "Fundamentals":
        target = WIKI / "notes" / "fundamentals.qmd", ""
    elif topic_name == "Probability distributions":
        target = WIKI / "notes" / "probability-distributions.qmd", ""
    elif topic_name == "Applications":
        target = WIKI / "notes" / "applications.qmd", ""
    elif topic_name == "History":
        target = WIKI / "history.qmd", ""
    else:
        target = WIKI / "notes" / "index.qmd", slug(topic_name)
    _STANDALONE_TARGET_CACHE[topic_name] = target
    return target


def _article_home_entry(article: dict) -> tuple[Path, str]:
    box = article.get("box")
    topic_name = article.get("standalone")
    key = (article.get("slug"), topic_name, id(box) if box is not None else 0)
    cached = _ARTICLE_HOME_CACHE.get(key)
    if cached is not None:
        return cached
    if topic_name:
        home = standalone_topic_target(topic_name)[0]
    else:
        home = box["chapter"] if box else DIST_SHEET
    entry = (home, str(home))
    _ARTICLE_HOME_CACHE[key] = entry
    return entry


def article_home(article: dict) -> Path:
    return _article_home_entry(article)[0]


def article_home_str(article: dict) -> str:
    return _article_home_entry(article)[1]


MD_LINK_TARGET = re.compile(r"(!?\[(?:[^\[\]]|\[[^\]]*\])*\]\()([^)\s]+)((?:\s+\"[^\"]*\")?\))")


def rebase_links(text: str, source: Path, target: Path) -> str:
    """Rewrite relative links in text copied from one page to another."""

    def repl(match: re.Match) -> str:
        link = match.group(2)
        if re.match(r"^(?:[a-z]+:|/)", link):
            return match.group(0)
        path, _, fragment = link.partition("#")
        if not path and fragment in ANCHOR_PAGES:
            return match.group(0)  # an exercise or answer anchor: resolve_links maps it to its page
        resolved = Path(os.path.normpath(source.parent / path)) if path else source
        new = href(target, resolved) + (f"#{fragment}" if fragment else "")
        return match.group(1) + new + match.group(3)

    return protect_code(text, lambda segment: MD_LINK_TARGET.sub(repl, segment))


def copy_for_article(text: str, source: Path, article_path: Path) -> str:
    """Box or card text, ready to sit on an article page."""
    text = rebase_links(text, source, article_path)
    text = localize_refs(text, href(article_path, source))  # @fig-, @def- and the like point at the chapter
    text = re.sub(r"\$\$\s*\{#eq-[\w-]+\}", "$$", text)  # numbering belongs to the chapter
    text = re.sub(r"\[\^[^\]]+\](?!:)", "", text)  # the chapter's footnotes are not copied
    # A box that opens "Therefore ..." follows a derivation in its chapter; out of
    # that context the connective dangles, so a copy drops it.
    text = re.sub(r"\A\s*(?:Therefore|Hence|Thus|So),?\s+(\w?)", lambda m: m.group(1).upper(), text.lstrip())
    # Heading ids belong to the source page; two copies on one page would clash.
    text = re.sub(r"^(#{1,6} .*?)\s*\{#[\w-]+\s*([^}]*)\}\s*$", lambda m: m.group(1) + (f" {{{m.group(2).strip()}}}" if m.group(2).strip() else ""), text, flags=re.M)
    return text.strip()


HEADING_LINE = re.compile(r"^(#{1,6}) ", flags=re.M)


def lift_headings(text: str, top: int = 2) -> str:
    """Raise every heading by one shared step so the shallowest is level `top`.

    A question page's worked answer sits in a callout whose "## Worked answer"
    becomes the callout title, not a heading. The answer's own sub-parts come
    from \\subsubsection* as level 3, so without this the page would go from
    its h1 straight to h3. Relative levels inside the answer are kept, and code
    is left alone, so a "#" comment in an R block is not a heading.
    """
    levels: list[int] = []

    def collect(segment: str) -> str:
        levels.extend(len(m.group(1)) for m in HEADING_LINE.finditer(segment))
        return segment

    protect_code(text, collect)
    if not levels or min(levels) <= top:
        return text
    shift = min(levels) - top
    return protect_code(text, lambda segment: HEADING_LINE.sub(lambda m: "#" * (len(m.group(1)) - shift) + " ", segment))


def demote_headings(text: str) -> str:
    """One level down, so a copied answer's headings sit under its example's title."""
    return protect_code(text, lambda s: re.sub(r"^(#{2,5}) ", r"#\1 ", s, flags=re.M))


# ---------------------------------------------------------------------------
# Topic pages
#
# A chapter heading that something names (a link phrase, a topic, an other
# name, a See also group, article_extras.py, a hand-written link, a title shared
# across chapters, or topics.PAGES) gets a page of its own in articles/ with the
# section's text on it, unless an article of the same name already exists. Its
# heading gains a "Main article" line. Other headings stay in their chapter
# only, so a chapter's story is not copied onto a page per step; a page such a
# heading used to have becomes a redirect to it. Ideas that a chapter names
# inside a paragraph get pages too, from topics.py, with a short lead and the
# paragraphs that discuss them.
# ---------------------------------------------------------------------------

import topics  # noqa: E402
import topic_hubs  # noqa: E402
from search_meta import DESCRIPTION as SITE_DESCRIPTION, SITE_NAME  # noqa: E402

TOPIC_KINDS = {"section", "topic"}
PAGE_PART: dict[Path, str] = {}  # chapter path -> part
SECTION_PAGE: dict[tuple[str, str], str] = {}  # (chapter file, heading id) -> article slug
TOPIC_TERMS: list[tuple] = []  # term links for named topics, in topics.py order
TOPIC_TERMS_LATE: list[tuple] = []
TOPIC_ERRORS: list[str] = []
TOPIC_EXAMPLES: dict[str, list[str]] = {}  # topic slug -> worked examples (exm- ids) shown on its page
SECTION_TEXT: dict[tuple[str, str], str] = {}  # (chapter file, heading id) -> text below the heading
SECTION_SLICES: dict[tuple[str, str], str] = {}  # (chapter file, heading id) -> slice captured in index_chapter
SECTION_TITLE: dict[tuple[str, str], str] = {}  # (chapter file, heading id) -> the heading as a page title
NO_PAGE: set[tuple[str, str]] = set()  # (chapter file, heading id) of headings left in their chapter only
RETIRED: dict[str, tuple[Path, str]] = {}  # published slug of a heading page no longer made -> (chapter, heading id)
REGISTRY = WIKI / "graph" / "ids.json"

# Inline maths in a heading, written out for a page title.
TITLE_MATH = {
    r"\lambda": "λ", r"\mu": "μ", r"\infty": "∞", r"\times": "×", r"\le": "≤", r"\ge": "≥",
    r"\sigma": "σ", r"\pi": "π", r"\alpha": "α", r"\beta": "β", r"\theta": "θ", r"\Sigma": "Σ",
}
SUPERSCRIPT = str.maketrans("0123456789T", "⁰¹²³⁴⁵⁶⁷⁸⁹ᵀ")
SUBSCRIPT = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def title_text(heading: str) -> str:
    """A heading as a page title: maths written out, markup and a leading "The" dropped."""

    def math(match: re.Match) -> str:
        tex = match.group(1)
        for cmd, char in TITLE_MATH.items():
            tex = re.sub(re.escape(cmd) + r"(?![A-Za-z])", char, tex)
        tex = re.sub(r"\\(?:mathbf|boldsymbol|mathrm|operatorname|text)\{([^{}]*)\}", r"\1", tex)
        tex = re.sub(r"\^\{?([0-9T]+)\}?", lambda m: m.group(1).translate(SUPERSCRIPT), tex)
        tex = re.sub(r"_\{?([0-9]+)\}?", lambda m: m.group(1).translate(SUBSCRIPT), tex)
        tex = tex.replace("{", "").replace("}", "").replace("\\", "")
        tex = re.sub(r"\s*([<>=−-])\s*", lambda m: f" {'−' if m.group(1) == '-' else m.group(1)} ", tex)
        return tex.strip()

    text = re.sub(r"\$([^$]+)\$", math, heading)
    text = re.sub(r"[*_`]", "", text)
    text = " ".join(text.replace("--", "–").split())
    text = re.sub(r"^The\s+(?=\S)", "", text)
    return text[:1].upper() + text[1:]


def chapter_sections(note: dict, prose: str) -> list[dict]:
    """The headings of a chapter outside boxes, each with the text below it."""
    lines = prose.split("\n")
    heads, depth = [], 0
    for i, line in enumerate(lines):
        if DIV_OPEN.match(line):
            depth += 1
            continue
        if DIV_CLOSE.match(line):
            depth = max(0, depth - 1)
            continue
        found = HEADING.match(line)
        if depth == 0 and found:
            hashes, text, attrs = found.groups()
            ident = re.search(r"#([\w-]+)", attrs or "")
            heads.append((i, len(hashes), text, ident.group(1) if ident else None))
    sections = []
    for k, (i, level, text, ident) in enumerate(heads):
        if not ident or plain(text).lower() in SKIP_HEADINGS:
            continue
        end = next((j for j, lv, _, _ in heads[k + 1 :] if lv <= level), len(lines))
        body = FOOTNOTE_DEF.sub("", "\n".join(lines[i + 1 : end])).strip()
        sections.append({"line": i, "level": level, "heading": text, "anchor": ident, "text": body})
    return sections


def paragraph_excerpt(prose: str, phrase: str, where: str) -> str:
    """The paragraph that first mentions phrase, with any display maths and the
    sentence that finishes it."""
    needle = phrase.lower()
    text = first_paragraph(prose, lambda flat: needle in flat.lower())
    if text is None:
        TOPIC_ERRORS.append(f"no paragraph mentions {phrase!r} in {where}")
        return ""
    return text


def naming_excerpt(prose: str, phrases: list[str]) -> str | None:
    """The paragraph that first names a topic by its title or a link phrase, as
    paragraph_excerpt finds it, or None when no paragraph does."""
    found = []
    for pattern in phrases:
        words = split_alternatives(topics.phrase_regex(pattern))
        acro = "|".join(w for w in words if ACRONYMS.match(w))
        rest = "|".join(w for w in words if not ACRONYMS.match(w))
        if rest:
            found.append(re.compile(rf"(?<![\w–-])(?:{rest})(?![\w–-])", re.I))
        if acro:
            found.append(re.compile(rf"(?<![\w–-])(?:{acro})(?![\w–-])"))
    return first_paragraph(prose, lambda flat: any(p.search(flat) for p in found))


def paragraph_blocks(prose: str) -> list[str]:
    """Logical blocks of prose: fenced code and display maths kept whole, div
    fences and box-article pointers dropped, headings separated from their bodies,
    and each prose paragraph joined with any display maths and continuation
    sentence that finishes it."""
    lines = prose.split("\n")
    chunks: list[str] = []
    cur: list[str] = []
    in_code = False
    in_math = False
    math_end = ""
    close_dd = re.compile(r"\$\$(?:\s*\{#[^}]*\})?\s*$")

    def flush() -> None:
        if cur:
            piece = "\n".join(cur).strip()
            if piece:
                chunks.append(piece)
            cur.clear()

    for line in lines:
        if re.match(r"^\s*```", line):
            if not in_code:
                flush()
                in_code = True
                cur.append(line)
            else:
                cur.append(line)
                in_code = False
                flush()
            continue
        if in_code:
            cur.append(line)
            continue
        if in_math:
            cur.append(line)
            if math_end == "$$" and close_dd.search(line.strip()):
                in_math = False
                flush()
            elif math_end != "$$" and math_end in line:
                in_math = False
                flush()
            continue
        stripped = line.strip()
        if stripped.startswith("$$"):
            flush()
            cur.append(line)
            if stripped == "$$" or not close_dd.search(stripped[2:]):
                in_math = True
                math_end = "$$"
            else:
                flush()
            continue
        m_env = re.match(r"^\\begin\{(align\*?|equation\*?|gather\*?)\}", stripped)
        if m_env:
            flush()
            cur.append(line)
            end_tok = rf"\end{{{m_env.group(1)}}}"
            if end_tok not in stripped:
                in_math = True
                math_end = end_tok
            else:
                flush()
            continue
        if re.match(r"^\s*:{3,}", line) or "{.box-article}" in line:
            flush()
            continue
        if re.match(r"^#{1,6}\s+", line):
            flush()
            chunks.append(stripped)
            continue
        if not stripped:
            flush()
            continue
        cur.append(line)
    flush()

    def is_display_math(block: str) -> bool:
        s = block.lstrip()
        return s.startswith(("$$", r"\begin{align", r"\begin{equation", r"\begin{gather"))

    def is_prose(block: str) -> bool:
        s = block.lstrip()
        return not s.startswith(("#", "|", "!", "```")) and not is_display_math(s)

    merged: list[str] = []
    i = 0
    while i < len(chunks):
        block = chunks[i]
        if is_prose(block):
            parts = [block]
            j = i + 1
            while j < len(chunks) and is_display_math(chunks[j]):
                parts.append(chunks[j])
                j += 1
                if j < len(chunks) and is_prose(chunks[j]) and re.match(r"\s*(?:[a-z]|where\b)", chunks[j]):
                    parts.append(chunks[j])
                    j += 1
            merged.append("\n\n".join(parts))
            i = j
        else:
            merged.append(block)
            i += 1
    return merged


def first_paragraph(prose: str, names) -> str | None:
    """The first paragraph whose text, links removed, passes names; with any
    display maths after it and the sentence that finishes that maths."""
    blocks = paragraph_blocks(prose)
    flat = [re.sub(r"\]\([^)]*\)(\{[^}]*\})?", "]", b).replace("[", "") for b in blocks]
    for i, b in enumerate(flat):
        if not b.lstrip().startswith(("#", "|", "!", "```", "$$", r"\begin{")) and names(b):
            return blocks[i]
    for i, b in enumerate(flat):
        if b.lstrip().startswith("#") and names(b):
            for j in range(i + 1, len(blocks)):
                cand = blocks[j].lstrip()
                if cand.startswith("#"):
                    break
                if not cand.startswith(("|", "!", "```")):
                    return blocks[j]
    for i, b in enumerate(flat):
        if b.lstrip().startswith("```") and names(b):
            if i > 0 and not blocks[i - 1].lstrip().startswith(("#", "|", "!", "```")):
                return blocks[i - 1] + "\n\n" + blocks[i]
            return blocks[i]
    return None


def section_title(fname: str, sec: dict) -> str:
    return topics.TITLES.get(f"{fname}#{sec['anchor']}") or title_text(sec["heading"])


def existing_article(title: str) -> str | None:
    """An article from a box or a card with this name, or its singular."""
    s = slug(title)
    for cand in (s, re.sub(r"ies$", "y", s), re.sub(r"s$", "", s), re.sub(r"es$", "", s)):
        a = ARTICLES.get(cand)
        if a and (a["card"] or (a["box"] and a["box"]["kind"] not in TOPIC_KINDS)):
            return cand
    return None


def topic_article(s: str, term: str, kind: str, note: dict, part: str, anchor: str) -> dict:
    article = ARTICLES.get(s) or new_article(s, term)
    if article["box"] is None:
        article["box"] = {
            "chapter": note["path"],
            "chapter_title": note["title"],
            "part": part,
            "anchor": anchor,
            "kind": kind,
            "lines": [],
            "snippet": "",
            "excerpts": [],
            "lead": "",
        }
    return article


def published_slugs() -> set[str]:
    """Article slugs the site has published, from the id registry. A heading
    page that is no longer made keeps its address only if it was published."""
    if not REGISTRY.exists():
        return set()
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    return {i.split(":", 1)[1] for i in [*data.get("ids", {}), *data.get("aliases", {})] if i.startswith("article:")}


def named_pages() -> tuple[set[str], set[tuple[str, str]], set[str]]:
    """The slugs, headings and titles that something names.

    A heading's page is worth having when a reader can arrive at it by name: a
    link phrase, a named topic, an other name or See also group, material in
    article_extras.py, a hand-written link in a source file, a title shared by
    headings in different chapters, or topics.PAGES. Each heading has its text
    in its chapter already.
    """
    slugs: set[str] = set()
    headings: set[tuple[str, str]] = set()
    for row in topics.LINKS + TERMS + topics.LINKS_LAST:
        code, key = row[1], row[2]
        if code == "ART":
            slugs.add(key)
        elif key and not key.startswith(("def-", "thm-", "prp-", "cor-", "rem-")):
            fname = CHAPTER_CODES[code]
            anchor = HEADING_ANCHORS.get((fname, plain(key)))
            if anchor:
                headings.add((fname, anchor))
    slugs |= {slug(spec["term"]) for spec in topics.TOPICS}
    slugs |= set(topics.ALIASES.values()) | {s for group in topics.RELATED for s in group}
    slugs |= set(PROPERTIES) | set(EXAMPLES) | set(FIGURES)
    slugs |= {s for group in PROPERTIES.values() for s in group} | {s for group in BOOK_EXAMPLES.values() for s in group}
    for path in SOURCES.rglob("*.qmd"):
        slugs |= set(re.findall(r"\barticles/([\w-]+)\.qmd", path.read_text(encoding="utf-8")))
    uses = Counter(topics.TITLES.values())
    keys = [k for k, title in topics.TITLES.items() if uses[title] > 1] + list(topics.SLUGS) + sorted(topics.PAGES)
    headings |= {tuple(k.split("#", 1)) for k in keys}
    titles = {t.lower() for t in SEE_ALSO.values()}
    return slugs, headings, titles


def register_topic_pages(prepared: list[tuple[str, dict, str]]) -> None:
    """Make a page for every named heading and every named topic."""
    by_file = {note["path"].name: (part, note, prose) for part, note, prose in prepared}
    for alias, target in topics.SAME_AS.items():
        if target not in ARTICLES:
            raise SystemExit(f"topics.SAME_AS[{alias!r}]: no article {target!r}")
    named_slugs, named_headings, named_titles = named_pages()
    sections: dict[str, list[dict]] = {}
    pending = []
    for part, note, prose in prepared:
        fname = note["path"].name
        sections[fname] = chapter_sections(note, prose)
        for sec in sections[fname]:
            key = f"{fname}#{sec['anchor']}"
            title = section_title(fname, sec)
            SECTION_TITLE[(fname, sec["anchor"])] = title
            target = topics.SAME_AS.get(key) or (None if key in topics.TITLES else existing_article(title))
            if target:
                SECTION_PAGE[(fname, sec["anchor"])] = target
                continue
            s = topics.SLUGS.get(key) or slug(title)
            if s in ARTICLES and ARTICLES[s]["box"] and ARTICLES[s]["box"]["kind"] not in TOPIC_KINDS:
                raise SystemExit(f"Heading {key} would replace the article {s}; give it a title in topics.TITLES")
            pending.append((part, note, sec, title, s))
    for key in sorted(topics.PAGES):
        fname, _, anchor = key.partition("#")
        if not any(sec["anchor"] == anchor for sec in sections.get(fname, [])):
            raise SystemExit(f"topics.PAGES: no heading {key}")
    # Headings with one title share a page, so a page is kept or not as a whole.
    kept = named_slugs | {
        s for _, note, sec, title, s in pending if (note["path"].name, sec["anchor"]) in named_headings or title.lower() in named_titles
    }
    published = published_slugs()
    for part, note, sec, title, s in pending:
        if s in kept:
            topic_article(s, title, "section", note, part, sec["anchor"])
            SECTION_PAGE[(note["path"].name, sec["anchor"])] = s
            continue
        NO_PAGE.add((note["path"].name, sec["anchor"]))
        if s in published:
            RETIRED.setdefault(s, (note["path"], sec["anchor"]))

    for spec in topics.TOPICS:
        s = slug(spec["term"])
        if s in ARTICLES and (ARTICLES[s]["card"] or ARTICLES[s]["box"]["kind"] not in TOPIC_KINDS):
            raise SystemExit(f"Topic {spec['term']!r} is already an article; list it in topics.ALIASES instead")
        homes = [spec["home"]] + spec["also"]
        places = []
        for place in homes:
            fname, _, rest = place.partition("#") if "#" in place else place.partition(":")
            fname = fname.strip()
            if fname not in by_file:
                raise SystemExit(f"Topic {spec['term']!r}: no chapter {fname}")
            part, note, prose = by_file[fname]
            if "#" in place and rest.startswith("exm-"):
                if rest not in BOOK_EXAMPLE_BOXES:
                    raise SystemExit(f"Topic {spec['term']!r}: no example #{rest} in {fname}")
                TOPIC_EXAMPLES.setdefault(s, []).append(rest)
                places.append((part, note, rest, ""))
            elif "#" in place:
                sec = next((x for x in sections[fname] if x["anchor"] == rest), None)
                if not sec:
                    raise SystemExit(f"Topic {spec['term']!r}: no heading #{rest} in {fname}")
                places.append((part, note, rest, None))
            else:
                places.append((part, note, "", rest.strip()))
        part, note, anchor, _ = places[0]
        article = topic_article(s, spec["term"], "topic", note, part, anchor)
        article["term"] = spec["term"]
        box = article["box"]
        box["kind"] = "topic"
        box["lead"] = spec["lead"]
        box["topic"] = spec
        box["places"] = places
        for phrase in spec["links"]:
            entry = (topics.phrase_regex(phrase), "ART", s, spec["scope"], spec["exclude"])
            (TOPIC_TERMS_LATE if spec["late"] else TOPIC_TERMS).append(entry)
    for group in topics.RELATED:
        for r in group:
            if r not in ARTICLES:
                raise SystemExit(f"topics.RELATED: no page {r!r}")


def add_main_article_notes(note: dict, prose: str) -> str:
    """A "Main article" line under each heading that has a page."""
    fname = note["path"].name
    lines = prose.split("\n")
    for sec in reversed(chapter_sections(note, prose)):
        s = SECTION_PAGE.get((fname, sec["anchor"]))
        if not s:
            continue
        a = ARTICLES[s]
        lines[sec["line"] + 1 : sec["line"] + 1] = [
            "",
            f"::: {{.mainarticle}}\nMain article: [{a['term']}]({href(note['path'], a['path'])})\n:::",
        ]
    out = "\n".join(lines)
    for sec in chapter_sections(note, out):
        text = re.sub(r"\A::: \{\.mainarticle\}\n.*?\n:::\s*", "", sec["text"], flags=re.S)
        SECTION_TEXT[(fname, sec["anchor"])] = text
    return out


def strip_paged_subsections(fname: str, text: str) -> str:
    """Remove child H3 subsections that already have their own article page."""
    out: list[str] = []
    skip = False
    depth = 0
    in_code = False
    for line in text.split("\n"):
        if re.match(r"^\s*```", line):
            in_code = not in_code
        if not in_code:
            if DIV_OPEN.match(line):
                depth += 1
            elif DIV_CLOSE.match(line):
                depth = max(0, depth - 1)
            elif depth == 0:
                found_head = HEADING.match(line)
                if found_head and len(found_head.group(1)) == 3:
                    found_id = re.search(r"#([\w-]+)", found_head.group(3) or "")
                    child_id = found_id.group(1) if found_id else ""
                    skip = bool(child_id and SECTION_PAGE.get((fname, child_id)))
        if not skip:
            out.append(line)
    return "\n".join(out).strip()


def fill_topic_pages(prepared: list[tuple[str, dict, str]]) -> None:
    """Copy each heading's text, and each named topic's paragraphs, onto its page."""
    by_file = {note["path"].name: prose for _, note, prose in prepared}
    MERGED_ARTICLES.update(getattr(topics, "MERGED", {}))
    for old_slug, target_slug in sorted(MERGED_ARTICLES.items()):
        if target_slug not in ARTICLES:
            raise SystemExit(f"MERGED[{old_slug!r}]: no canonical article {target_slug!r}")
        if old_slug in ARTICLES:
            raise SystemExit(f"MERGED[{old_slug!r}] was still emitted as an article")
        RETIRED.pop(old_slug, None)
    for target_slug, extra_box in PENDING_MERGED_BOXES:
        if target_slug not in ARTICLES:
            raise SystemExit(f"BOX_SAME_AS target {target_slug!r} was not emitted")
        ARTICLES[target_slug]["extra_boxes"].append(extra_box)
    sec_topic_refs = Counter(
        (note["path"].name, anchor)
        for a in ARTICLES.values()
        if a["box"] and a["box"].get("kind") == "topic"
        for _, note, anchor, phrase in a["box"]["places"]
        if phrase is None
    )
    for (fname, anchor), s in SECTION_PAGE.items():
        box = ARTICLES[s]["box"]
        note = next(n for _, n, _ in prepared if n["path"].name == fname)
        if not box or box["kind"] not in TOPIC_KINDS:
            # A chapter section unified onto a canonical box article via SAME_AS:
            # carry any prose outside the primary box onto the canonical article.
            sec_text = SECTION_TEXT[(fname, anchor)]
            if box and box.get("anchor"):
                own_box_re = re.compile(
                    rf"^:+\s*\{{#{re.escape(box['anchor'])}\s+\.[^}}]+\}}.*?^:+\s*$",
                    re.M | re.S,
                )
                sec_text = own_box_re.sub("", sec_text)
                sec_text = re.sub(r"^\[Article:[^\n]*\]\([^\n]*\)\{\.box-article\}\s*$", "", sec_text, flags=re.M)
            sec_text = sec_text.strip()
            if sec_text and (box is None or note["path"] != box["chapter"] or len(sec_text) > 120):
                ARTICLES[s]["extra_sections"].append(
                    {"chapter": note["path"], "chapter_title": note["title"], "part": PAGE_PART.get(note["path"], ""), "anchor": anchor, "text": sec_text}
                )
            continue
        box["excerpts"].append({"chapter": note["path"], "chapter_title": note["title"], "anchor": anchor, "text": SECTION_TEXT[(fname, anchor)]})
    for a in ARTICLES.values():
        box = a["box"]
        if not box or box.get("kind") != "topic":
            continue
        names = [box["topic"]["term"], *box["topic"]["links"]]
        for idx, (part, note, anchor, phrase) in enumerate(box["places"]):
            if phrase == "":
                continue  # a worked example, or the lead alone
            main = None
            if phrase is None:
                fname = note["path"].name
                text = SECTION_TEXT[(fname, anchor)]
                # A heading that is not this topic's own page is taught in full
                # in its chapter, and perhaps on a page of its own or under other
                # topics too. When the heading was retired and only this topic
                # claims it as its home, keep its text (minus child H3s with
                # pages of their own) instead of slicing off its setup or proof.
                own = SECTION_PAGE.get((fname, anchor))
                if own is None and sec_topic_refs[(fname, anchor)] == 1 and idx == 0:
                    trimmed = strip_paged_subsections(fname, text)
                    if trimmed:
                        text = trimmed
                elif own != a["slug"]:
                    part_text = naming_excerpt(text, names)
                    if part_text is None and own:
                        part_text = ""
                    if part_text is not None and part_text != text:
                        text = part_text
                        main = (ARTICLES[own]["term"], ARTICLES[own]["path"], "") if own else (SECTION_TITLE[(fname, anchor)], note["path"], anchor)
            else:
                text = paragraph_excerpt(by_file[note["path"].name], phrase, note["path"].name)
            if not any(e["chapter"] == note["path"] and e["text"] == text and e.get("main") == main for e in box["excerpts"]):
                box["excerpts"].append({"chapter": note["path"], "chapter_title": note["title"], "anchor": anchor, "text": text, "main": main})
    if TOPIC_ERRORS:
        raise SystemExit("topics.py:\n  " + "\n  ".join(TOPIC_ERRORS))
    for a in ARTICLES.values():
        box = a["box"]
        if box and box["kind"] in TOPIC_KINDS:
            source = box["lead"] or (box["excerpts"][0]["text"] if box["excerpts"] else "")
            source = re.split(r"\\begin\{", source)[0]  # a display environment does not fit a glossary cell
            box["snippet"] = snippet_from(source.split("\n"))


EXAMPLE_OPEN = re.compile(r"^:{3,}\s*\{#(exm-[\w-]+)\s+\.example\}")
FIGURE_MD = re.compile(r"!\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)\s]*figures/([^)\s/]+))\)(\{[^}]*\})?")
BOOK_EXAMPLE_BOXES: dict[str, dict] = {}  # exm- id -> title, lines, chapter
FIGURE_INFO: dict[str, dict] = {}  # figure file -> caption, chapter, id
CHAPTER_FIGURES_SEEN: dict[Path, list[str]] = {}


def box_contents(lines: list[str], i: int) -> tuple[str | None, list[str]]:
    """Title (the box's own "## " line, if any) and content lines of the div opened at line i."""
    j = i + 1
    while j < len(lines) and not lines[j].strip():
        j += 1
    title = None
    if j < len(lines) and lines[j].startswith("## "):
        title, j = lines[j][3:].strip(), j + 1
    out, inner = [], 0
    while j < len(lines):
        if DIV_CLOSE.match(lines[j]) and inner == 0:
            break
        if DIV_OPEN.match(lines[j]):
            inner += 1
        elif DIV_CLOSE.match(lines[j]):
            inner -= 1
        out.append(lines[j])
        j += 1
    return title, out


def index_chapter(note: dict, part: str, body: str) -> str:
    """Give each top-level heading an id and record the glossary entries."""
    fname = note["path"].name
    for match in FIGURE_MD.finditer(body):
        caption, src, file, attrs = match.groups()
        found = re.search(r"#(fig-[\w-]+)", attrs or "")
        FIGURE_INFO.setdefault(
            file,
            {"caption": caption.strip(), "chapter": note["path"], "chapter_title": note["title"], "id": found.group(1) if found else ""},
        )
        CHAPTER_FIGURES_SEEN.setdefault(note["path"], []).append(file)
    lines = body.split("\n")
    for i, line in enumerate(lines):
        example = EXAMPLE_OPEN.match(line)
        if example:
            ident = example.group(1)
            if ident in BOOK_EXAMPLE_BOXES:
                raise SystemExit(f"duplicate example anchor {ident}")
            title, content = box_contents(lines, i)
            BOOK_EXAMPLE_BOXES[ident] = {
                "title": plain(title or ident),
                "lines": content,
                "chapter": note["path"],
                "chapter_title": note["title"],
            }
    out = []
    depth = 0
    in_code = False
    used: set[str] = set()
    heading_marks: list[tuple[int, int, str | None]] = []
    pending: dict[int, str] = {}  # line index of a box's closing fence -> link up to its article
    i = 0
    while i < len(lines):
        line = lines[i]
        if i in pending:
            out.extend(["", pending.pop(i), ""])
        if FENCE.match(line):
            in_code = not in_code
            out.append(line)
            i += 1
            continue
        if in_code:
            out.append(line)
            i += 1
            continue
        box = BOX_OPEN.match(line)
        if box:
            ident, kind = box.groups()
            # The box's own title is the next "## " line inside it, if any.
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            title = BOX_TITLES.get(ident)
            content_start = j
            if j < len(lines) and lines[j].startswith("## "):
                title = title or lines[j][3:].strip()
                if ident in BOX_TITLES:
                    lines[j] = f"## {title}"
                content_start = j + 1
            title = title or ident.split("-", 1)[1].replace("-", " ").capitalize()
            box_lines = []
            k, inner = content_start, 0
            while k < len(lines):
                if DIV_CLOSE.match(lines[k]) and inner == 0:
                    break
                if DIV_OPEN.match(lines[k]):
                    inner += 1
                elif DIV_CLOSE.match(lines[k]):
                    inner -= 1
                box_lines.append(lines[k])
                k += 1
            snippet = snippet_from(box_lines)
            term_title = box_term(title)
            article = register_box_article(note, part, ident, kind, term_title, box_lines, snippet, slug_hint=slug(plain(title)))
            GLOSSARY.append(
                {
                    "term": term_title,
                    "kind": kind,
                    "page": note["path"],
                    "anchor": ident,
                    "where": note["title"],
                    "snippet": snippet,
                    "article": article["slug"],
                }
            )
            HEADING_ANCHORS[(fname, plain(title))] = ident
            HEADING_ANCHORS[(fname, term_title)] = ident
            HEADING_ANCHORS[(fname, ident)] = ident
            # The box stays in the chapter and points up to its article.
            pending[k] = f"[Article: {article['term']} →]({href(note['path'], article['path'])}){{.box-article}}"
        if DIV_OPEN.match(line):
            depth += 1
        elif DIV_CLOSE.match(line):
            depth = max(0, depth - 1)
        heading = HEADING.match(line)
        if heading and depth == 0:
            hashes, text, attrs = heading.groups()
            ident = None
            if plain(text).lower() not in SKIP_HEADINGS:
                if attrs:
                    found = re.search(r"#([\w-]+)", attrs)
                    ident = found.group(1) if found else None
                if not ident:
                    ident = heading_slug(text)
                    while ident in used:
                        ident += "-x"
                    line = f"{hashes} {text} {{#{ident}}}" if not attrs else f"{hashes} {text} {attrs[:-1]} #{ident}}}"
                used.add(ident)
                HEADING_ANCHORS[(fname, plain(text))] = ident
                GLOSSARY.append(
                    {
                        "term": plain(text),
                        "kind": "section",
                        "page": note["path"],
                        "anchor": ident,
                        "where": note["title"],
                        "snippet": "",
                    }
                )
            heading_marks.append((len(out), len(hashes), ident))
        out.append(line)
        i += 1
    for mark, (idx, level, ident) in enumerate(heading_marks):
        if not ident:
            continue
        end = len(out)
        for later, later_level, _later_ident in heading_marks[mark + 1 :]:
            if later_level <= level:
                end = later
                break
        SECTION_SLICES[(fname, ident)] = "\n".join(out[idx + 1 : end]).strip()
    return "\n".join(out)


# Term links: (pattern, chapter code, heading text or box id, parts where it applies).
# Order matters: a longer or more specific phrase must come before a shorter one.
B, G, S, C, T = "Bayesian statistics", "Generalised linear models", "Smoothing", "Correlated data", "Time series"
P = "Probability"
I = "Statistical inference"
D = "Data analysis"
TERMS = [
    # Probability. Scoped so a phrase already owned by a later chapter
    # (Bayes' rule, a named distribution, MCMC) keeps that target.
    (r"conditional probabilit(?:y|ies)", "P1", "def-conditional-probability", {P, I, D}),
    (r"sample spaces?", "P1", "def-sample-space", {P}),
    (r"laws? of total probability", "P1", "thm-total-probability", {P}),
    (r"probability generating functions?", "P2", "def-probability-generating-function", {P}),
    (r"moment generating functions?", "P2", "def-moment-generating-function", {P}),
    (r"hypergeometric distributions?", "P2", "def-hypergeometric-distribution", None),
    (r"uniform distributions?", "P2", "def-uniform-distribution", None),
    (r"inverse[- ]transform methods?", "P3", "def-inverse-transform", None),
    (r"acceptance(?:-|–)rejection methods?", "P3", "def-acceptance-rejection", None),
    (r"covariance matrices|covariances?", "P4", "def-covariance", {P}),
    (r"central limit theorems?|CLT", "P5", "thm-central-limit-theorem", None),
    (r"laws? of large numbers|LLN", "P5", "thm-law-of-large-numbers", None),
    (r"finite[- ]state Markov chains?", "P6", "def-finite-state-markov-chain", None),
    (r"structure functions?", "P7", "def-structure-function", {P}),
    (r"reliability functions?", "P7", "def-reliability-function", {P}),
    (r"hazard rates?|failure rates?", "P7", "def-hazard-rate", None),
    (r"Weibull distributions?", "P7", "def-weibull-distribution", None),
    # Inference. Phrases already owned elsewhere (least squares, deviance, Bayes' rule) keep those targets.
    (r"maximum likelihood (?:estimates?|estimators?)|MLEs?", "I2", "def-maximum-likelihood", None),
    (r"methods? of moments", "I2", "def-method-of-moments", {I}),
    (r"unbiased estimators?", "I2", "def-unbiased-estimator", {I}),
    (r"confidence intervals?", "I3", "def-confidence-interval", None),
    (r"p-values?", "I4", "def-p-value", {I}),
    (r"type I errors?|type II errors?", "I4", "def-type-i-and-type-ii-errors", {I}),
    (r"goodness-of-fit tests?|contingency tables?", "I5", "def-pearson-statistic", {I}),
    (r"analysis of variance|ANOVA", "I7", "def-one-way-anova", None),
    (r"random samples?", "I1", "def-random-sample", {P, I, D}),
    (r"chi-squared distributions?|chi-square distributions?", "I1", "def-chi-squared-distribution", None),
    (r"Student(?:'s)? t[- ]distributions?|t[- ]distributions?", "I1", "def-student-t-distribution", None),
    (r"F[- ]distributions?", "I1", "def-f-distribution", None),
    (r"normal sample theorem", "I1", "thm-normal-sample-theorem", None),
    (r"likelihood functions?", "I2", "def-likelihood-function", {P, I, D}),
    (r"invariance of (?:the )?maximum likelihood(?: estimators?)?", "I2", "prp-invariance-of-maximum-likelihood", None),
    (r"mean squared errors?", "I2", "def-mean-squared-error", None),
    (r"consistent estimators?", "I2", "def-consistent-estimator", None),
    (r"sample correlations?(?: coefficients?)?", "I2", "def-sample-correlation-coefficient", None),
    (r"pivots?|pivotal quantit(?:y|ies)", "I3", "def-pivot", {I, D}),
    (r"pooled (?:sample )?variances?", "I3", "def-pooled-variance", None),
    (r"Wald intervals?", "I3", "def-wald-interval", {I, D}),
    (r"null hypothes[ie]s|alternative hypothes[ie]s", "I4", "def-null-and-alternative-hypotheses", {P, I, D}),
    (r"critical regions?|rejection regions?", "I4", "def-critical-region", None),
    (r"power functions?|power curves?", "I4", "def-power-function", None),
    (r"Neyman(?:--|–|-)Pearson lemma", "I11", "Neyman–Pearson lemma", None),
    (r"Neyman(?:--|–|-)Pearson(?: approach)?", "I4", "def-neyman-pearson-approach", None),
    (r"one-sample t[- ]tests?", "I4", "def-one-sample-t-test", None),
    (r"two-sample t[- ]tests?", "I4", "def-two-sample-t-test", None),
    (r"paired t[- ]tests?|paired samples?", "I4", "Paired samples", None),
    (r"F[- ]tests? for (?:equal|the equality of) variances", "I4", "def-f-test-for-equal-variances", None),
    (r"binomial tests?", "I4", "def-binomial-test", None),
    (r"two-proportion z[- ]tests?|tests? for (?:two )?proportions", "I4", "def-two-proportion-z-test", None),
    (r"sign tests?", "I4", "def-sign-test", None),
    (r"chi-squared tests? of independence|tests? of independence", "I5", "def-chi-squared-test-of-independence", None),
    (r"least-squares lines?|lines? of best fit", "I6", "def-least-squares-line", None),
    (r"coefficients? of determination", "I6", "def-coefficient-of-determination", None),
    (r"prediction intervals?", "I6", "def-prediction-interval", {I, D}),
    (r"regression effect|regression (?:towards?|to) (?:the mean|mediocrity)", "I6", "The regression effect", None),
    (r"contrasts?", "I7", "def-contrast", {I, D}),
    (r"Tukey(?:'s)? (?:intervals?|method|comparisons?)", "I7", "def-tukey-intervals", None),
    (r"randomi[sz]ed block designs?|block designs?", "I7", "def-randomised-block-design", None),
    # Probability terms that are more general than the inference phrases above.
    (r"joint (?:probability )?mass functions?", "P4", "def-joint-pmf", None),
    (r"joint (?:probability )?densit(?:y|ies)|joint density functions?", "P4", "def-joint-density", None),
    (r"independent random variables", "P4", "def-independent-random-variables", None),
    (r"independent events", "P1", "def-independent-events", None),
    (r"probability measures?", "P1", "def-probability-measure", {P}),
    (r"product rule", "P1", "thm-product-rule", {P, I, D}),
    (r"equally likely outcomes", "P1", "thm-equilikely", {P}),
    (r"random variables?", "P2", "def-random-variable", {P, I, D}),
    (r"cumulative distribution functions?|distribution functions?|cdfs?", "P2", "def-cdf", {P, I, D}),
    (r"probability mass functions?|mass functions?|pmfs?", "P2", "def-discrete-distribution", {P, I, D}),
    (r"probability density functions?|density functions?|pdfs?", "P2", "def-continuous-distribution", {P, I, D}),
    (r"expectations?|expected values?", "P2", "def-expectation", {P, I, D}),
    (r"Bernoulli (?:trials?|distributions?|variables?)", "P2", "def-bernoulli-distribution", None),
    (r"Poisson (?:limit|approximation)s?", "P2", "thm-poisson-limit-of-the-binomial", None),
    (r"memoryless(?: property)?|lack of memory", "P2", "thm-memoryless", None),
    (r"linear congruential generators?|pseudorandom numbers?|random number generators?", "P3", "def-linear-congruential-generator", None),
    (r"Box(?:--|–|-)Muller(?: method| transform)?", "P3", "Draws from the usual families", None),
    (r"expectation vectors?", "P4", "def-covariance-matrix", None),
    (r"conditional distributions?|conditional densit(?:y|ies)", "P4", "def-conditional-distribution", {P, I, D}),
    (r"tower property|law of (?:total|iterated) expectation", "P4", "thm-tower-property", None),
    (r"transformation rule|Jacobians?", "P5", "thm-transformation-rule", {P, I, D}),
    (r"convolutions?", "P5", "One variable, and a sum", None),
    (r"multivariate normal(?: distributions?)?|bivariate normal(?: distributions?)?|jointly normal", "P5", "def-multivariate-normal", None),
    (r"continuity corrections?", "P5", "Limit theorems", None),
    (r"limiting distributions?", "P6", "thm-limiting-distribution", None),
    (r"transition matri(?:x|ces)", "P6", "def-finite-state-markov-chain", None),
    (r"survival functions?|mean time to failure|MTTF", "P7", "def-survival", None),
    # Data analysis.
    (r"randomi[sz]ed controlled trials?|RCTs?", "D1", "def-randomised-controlled-trial", None),
    (r"confound(?:ing|ers?|ed)(?: variables?)?", "D1", "def-confounding-variable", None),
    (r"double-blind|blind(?:ed)? (?:experiments?|trials?)|placebos?", "D1", "def-blinding-and-placebo", None),
    (r"simple random samples?", "D1", "def-simple-random-sample", None),
    (r"stratified sampl(?:e|es|ing)|cluster sampl(?:e|es|ing)", "D1", "def-stratified-and-cluster-sampling", None),
    (r"sample quantiles?|percentiles?|quartiles?", "D2", "def-sample-quantile", {P, I, D}),
    (r"sample variances?|sample standard deviations?", "D2", "def-sample-variance-and-standard-deviation", {D}),
    (r"five-number summar(?:y|ies)|box ?plots?", "D2", "def-five-number-summary-and-boxplot", None),
    (r"normal quantile plots?|Q-Q plots?|QQ plots?", "D2", "def-normal-quantile-plot", None),
    (r"margins? of error", "D4", "def-margin-of-error", None),
    (r"Welch(?:'s)? (?:intervals?|t[- ]tests?|tests?)|Welch(?:--|–|-)Satterthwaite", "D4", "def-welch-interval", None),
    (r"Bonferroni(?: corrections?| methods?)?", "D6", "def-bonferroni-correction", None),
    (r"interactions?", "D6", "def-interaction", {D, I}),
    (r"multiple (?:linear )?regressions?", "D7", "def-multiple-linear-regression", {D, I}),
    (r"adjusted R-squared|adjusted \$R\^2\$", "D7", "def-adjusted-r-squared", None),
    (r"dummy variables?|indicator variables?|reference levels?", "D8", "def-dummy-variable-coding", {D, I}),
    (r"series systems?|parallel systems?|k-out-of-n systems?|minimal (?:path|cut) sets?", "P7", "def-structure-function", {P}),
    (r"observational studies?", "D1", "def-observational-study", None),
    (r"designed experiments?|randomised experiments?|randomized experiments?", "D1", "def-designed-experiment", None),
    (r"interquartile ranges?|IQRs?", "D2", "def-interquartile-range", None),
    # Bayesian foundations
    (r"highest[- ](?:posterior[- ])?density (?:intervals?|regions?)|HPD (?:intervals?|regions?)", "B1", "def-credible-region-constructions", None),
    (r"equal-tailed (?:credible )?intervals?", "B1", "def-credible-region-constructions", None),
    (r"credible intervals?", "B1", "def-bayesian-credible-interval", None),
    (r"(?:prior|posterior) predictive distributions?", "B1", "def-prior-and-posterior-predictive-distributions", None),
    (r"improper priors?", "B1", "def-proper-prior-and-proper-posterior", None),
    (r"Bayes'? (?:rule|theorem)", "B1", "thm-bayes-rule", None),
    (r"MAP estimates?|posterior mode", "B1", "def-posterior-point-summaries", None),
    (r"Monte Carlo (?:standard )?errors?", "B1", "prp-posterior-summaries-from-draws", None),
    # Beta-Binomial and normal models
    (r"Beta(?:--|–|-)Binomial", "B2", "prp-beta-binomial-conjugacy", None),
    (r"Beta distributions?|Beta priors?", "B2", "def-beta-distribution", None),
    # Distribution-sheet articles. "ART" names an article by its slug.
    (r"Binomial distributions?", "ART", "binomial-distribution", None),
    (r"Geometric distributions?", "ART", "geometric-distribution", None),
    (r"Multinomial distributions?", "ART", "multinomial-distribution", None),
    (r"Poisson distributions?", "ART", "poisson-distribution", None),
    (r"Exponential distributions?", "ART", "exponential-distribution", None),
    (r"(?<!inverse )(?<!inverse-)Gamma distributions?", "ART", "gamma-distribution", None),
    (r"Normal distributions?", "ART", "normal-distribution", None),
    (r"pseudo-counts?", "B2", "Pseudo-counts and sequential updating", None),
    (r"Normal(?:--|–|-)Normal", "B3", "def-normal-normal-model", None),
    (r"Normal(?:--|–|-)inverse(?:--|–|-| )Gamma", "B9", "thm-normal-inverse-gamma-conjugacy", None),
    (r"inverse[- ]Gamma(?: distributions?| priors?)?", "B3", "def-inverse-gamma-distribution", None),
    (r"precision[- ]weight(?:ing|ed)", "B3", "rem-precision-weighting", None),
    # On the stochastic-process pages the stationary law and detailed balance are
    # developed for the process. The same phrases elsewhere stay with the sampler.
    (r"stationary distributions?", "SP4", "def-sp-stationary-distribution", {"Stochastic processes"}),
    (r"detailed balance", "SP5", "def-sp-detailed-balance", {"Stochastic processes"}),
    (r"Poisson processes?", "SP6", "def-sp-poisson-process", {"Stochastic processes"}),
    (r"Borel(?:--|–|-)Cantelli(?: lemmas?)?", "SP9", "thm-sp-borel-cantelli", {"Stochastic processes"}),
    (r"uniform integrability", "SP11", "def-sp-uniform-integrability", {"Stochastic processes"}),
    # MCMC
    # "Markov chain" on a probability page points at the finite-state chapter.
    # Elsewhere it stays with the Monte Carlo chapter. "MCMC" always does.
    (r"Markov chains?", "P6", "def-finite-state-markov-chain", {P, "Stochastic processes"}),
    (r"Markov chains?|MCMC", "B4", "def-markov-chain", {B, G, S, C, T, "Final preparation"}),
    (r"detailed balance", "B4", "def-stationarity-and-detailed-balance", None),
    (r"stationary distributions?", "B4", "def-stationarity-and-detailed-balance", None),
    (r"full conditionals?(?: distributions?)?|Gibbs sampl(?:ers?|ing)", "B4", "def-systematic-scan-gibbs-sampler", None),
    (r"Metropolis(?:--|–|-)Hastings|random-walk Metropolis|acceptance probabilit(?:y|ies)", "B4", "def-metropolis-hastings-update", None),
    (r"warm-up|burn-in", "B4", "rem-warm-up-is-not-a-convergence-proof", None),
    # Dirichlet, testing
    (r"Dirichlet(?:--|–|-)Multinomial", "B5", "thm-dirichlet-multinomial-conjugacy", None),
    (r"Dirichlet(?: distributions?| priors?)?", "B5", "def-dirichlet-distribution", None),
    (r"Bayes factors?|marginal likelihoods?", "B6", "def-marginal-likelihood-and-bayes-factor", None),
    (r"posterior odds|prior odds", "B6", "thm-posterior-odds-factorisation", None),
    (r"posterior (?:model|hypothesis) probabilit(?:y|ies)", "B6", "def-posterior-hypothesis-probability", None),
    # Exponential families
    (r"minimal sufficien(?:t|cy)", "B7", "def-minimal-sufficiency", None),
    (r"Fisher(?:--|–|-)Neyman(?: factori[sz]ation)?|factori[sz]ation theorem", "B7", "thm-fisher-neyman-factorisation", None),
    (r"sufficient statistics?|sufficiency", "B7", "def-definition", None),
    (r"complete statistics?|completeness", "B7", "def-definition-2", None),
    (r"ancillary statistics?|ancillarity", "B7", "def-ancillary-statistic", None),
    (r"Basu'?s theorem", "B7", "thm-basu-s-theorem", None),
    (r"natural exponential famil(?:y|ies)", "B7", "def-natural-exponential-family", None),
    (r"conjugate priors?|conjugacy", "B7", "prp-generic-exponential-family-conjugate-update", None),
    # Hierarchies and regression
    (r"hierarchical (?:Bayes(?:ian)? )?models?|hierarchical Bayes", "B8", "def-hierarchical-bayesian-model", None),
    (r"hyperparameters?|hyperpriors?", "B8", "def-hyperparameter", None),
    (r"exchangeab(?:le|ility)", "B8", "def-exchangeability", None),
    (r"empirical Bayes", "B8", "def-empirical-bayes", None),
    (r"shrinkage", "B8", "prp-normal-hierarchical-shrinkage", None),
    (r"Gaussian linear models?", "B9", "def-gaussian-linear-model", None),
    (r"ordinary least squares|least[- ]squares estimat(?:es?|ors?)|OLS", "B9", "prp-ordinary-least-squares", None),
    (r"reference priors?", "B9", "Likelihood and reference prior", None),
    # GLMs
    (r"generali[sz]ed linear mixed models?|GLMMs?", "C2", "A Bernoulli response", None),
    (r"generali[sz]ed linear models?|GLMs?", "G1", "def-glm", None),
    (r"generali[sz]ed estimating equations?|GEEs?", "C3", "def-marginal", None),
    (r"generali[sz]ed additive models?|GAMs?", "S2", "Sums of smooth functions", None),
    (r"exponential famil(?:y|ies)", "G1", "def-expfam", None),
    (r"natural parameters?", "G1", "def-expfam", {G, S, C}),
    (r"natural parameters?", "B7", "def-natural-exponential-family", {B}),
    (r"canonical links?", "G1", "def-canonical", None),
    (r"link functions?|linear predictors?", "G1", "The three components of a GLM", None),
    (r"Fisher scoring|IRLS|iteratively reweighted least squares", "G1", "Fisher scoring", None),
    (r"Fisher information|score (?:functions?|vectors?|equations?)", "G1", "Maximum likelihood and Fisher scoring", None),
    (r"logistic regressions?|logit links?", "G1", "Interpreting a logistic regression", None),
    (r"probit", "G1", "Three links", None),
    (r"quasi-Poisson", "G2", "Quasi-Poisson", None),
    (r"over-?dispers(?:ion|ed)", "G2", "Quasi-Poisson", None),
    (r"negative[- ]binomial", "G2", "Two models with a real distribution", None),
    (r"Poisson regressions?|log-linear (?:models?|coefficients?)", "G2", "Reading a log-linear coefficient", None),
    (r"quasi-likelihood|quasi-score", "G3", "def-quasi", None),
    (r"under-?dispers(?:ion|ed)", "G3", "Takeover bids", None),
    (r"Gamma (?:GLMs?|regressions?)", "G3", "Positive continuous responses", None),
    (r"proportional[- ]odds", "G4", "def-propodds", None),
    (r"baseline[- ]category(?: logits?)?|multinomial logit|multinomial logistic(?: regression)?", "G4", "def-multinom", None),
    (r"Bradley(?:--|–|-)Terry", "G5", "Bradley–Terry", None),
    (r"analysis of deviance", "G5", "Analysis of deviance", None),
    (r"saturated models?|residual deviance|null deviance|deviance", "G5", "Deviance", None),
    (r"PIT residuals?|probability-integral(?:[- ]transform)? residuals?|randomi[sz]ed quantile residuals?", "G6", "", None),
    # Smoothing
    (r"roughness penalty|smoothing parameters?|penali[sz]ed (?:regression )?splines?|cubic splines?|regression splines?|splines?", "S1", "A roughness penalty", None),
    # "Additive model" also means "no interaction" in an analysis of variance, and
    # Welch's test has effective degrees of freedom too, so this stays with smoothing.
    (r"effective degrees of freedom|additive models?", "S2", "Sums of smooth functions", {S, G, C, T}),
    # Correlated data
    (r"random intercepts?|linear mixed models?|mixed models?", "C1", "A random intercept", None),
    (r"fixed effects?|random effects?", "C1", "What is fixed, and what is random", None),
    (r"random slopes?", "C2", "A slope that belongs to the block", None),
    (r"marginal models?|population-averaged|working correlations?|sandwich (?:estimators?|variances?|standard errors?)|robust standard errors?", "C3", "def-marginal", None),
    # Time series
    (r"Wold(?:'s)? (?:decomposition|theorem)", "T1", "thm-wold", None),
    (r"autoregressi(?:ve|on)|moving[- ]averages?|ARMA|white noise", "T1", "Autoregression and moving averages", None),
    (r"(?:weak(?:ly)?|strict(?:ly)?|second-order) stationar(?:y|ity)", "T1", "Stationarity", None),
    (r"stationar(?:y|ity)", "T1", "Stationarity", {T}),
    (r"partial autocorrelations?|autocorrelation functions?|ACF|PACF", "T1", "", None),
    (r"ARIMA|forecasting", "T2", "", None),
]

# An alternative that starts with two capitals (GLM, MAP, ACF) matches in
# capitals only, so "MAP" never links the word "map". Others ignore case.
ACRONYMS = re.compile(r"^[A-Z]{2,}")


def split_alternatives(pattern: str) -> list[str]:
    """Split a regex on its top-level | only."""
    parts, depth, current, i = [], 0, [], 0
    while i < len(pattern):
        ch = pattern[i]
        if ch == "\\":
            current.append(pattern[i : i + 2])
            i += 2
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "|" and depth == 0:
            parts.append("".join(current))
            current = []
        else:
            current.append(ch)
        i += 1
    parts.append("".join(current))
    return parts

_COMPILED: list[tuple] = []  # (loose, strict, target page, anchor, scope, home chapter, pages excluded)

PROTECT = re.compile(
    r"```.*?```"  # fenced code
    r"|`[^`\n]*`"  # inline code
    r"|\$\$.*?\$\$|\$(?:\\.|[^$\\\n])+\$"  # math
    r"|\\begin\{(?P<env>[a-z*]+)\}.*?\\end\{(?P=env)\}"  # raw LaTeX math environments
    r"|!?\[(?:[^\[\]\n]|\[[^\]\n]*\])*\]\([^)\n]*\)(?:\{[^}\n]*\})?"  # links and images
    r"|\[[^\]\n]*\]\{[^}\n]*\}"  # spans
    r"|^#{1,6} [^\n]*$"  # headings
    r"|^:{3,}[^\n]*$"  # div fences
    r"|\{[#.][^}\n]*\}"  # attributes
    r"|<[^>\n]+>"  # html tags
    r"|https?://\S+"  # bare urls
    r"|\[\^[^\]\n]+\]"  # footnote markers
    r"|\{\{cite:[a-z0-9_,\s]+\}\}",  # explicit citation markers
    re.S | re.M,
)


def compile_terms(notes: dict) -> None:
    """Resolve TERMS. A term whose target is a named box links to its article."""
    missing = []
    entries = [tuple(t) + (set(),) * (5 - len(t)) for t in topics.LINKS + TOPIC_TERMS + TERMS + TOPIC_TERMS_LATE + topics.LINKS_LAST]
    for pattern, code, key, scope, exclude in entries:
        if code == "ART":
            article = ARTICLES.get(key)
            if not article:
                missing.append(f"article {key}")
                continue
            page, anchor, home = article["path"], "", article_home(article)
            if article["box"] and article["box"]["kind"] in TOPIC_KINDS:
                home = page  # a topic's own chapter links to it too
        else:
            fname = CHAPTER_CODES[code]
            page = home = notes[fname]["path"]
            if key == "":
                anchor = ""
            elif key.startswith(("def-", "thm-", "prp-", "cor-", "rem-")):
                anchor = HEADING_ANCHORS.get((fname, key), "")
                if not anchor:
                    missing.append(f"{code} {key}")
                if key in BOX_ARTICLE:
                    page, anchor = ARTICLES[BOX_ARTICLE[key]]["path"], ""
            else:
                anchor = HEADING_ANCHORS.get((fname, plain(key)), "")
                if not anchor:
                    missing.append(f"{code} {key}")
                elif (fname, anchor) in SECTION_PAGE:
                    page = home = ARTICLES[SECTION_PAGE[(fname, anchor)]]["path"]
                    anchor = ""
        words = split_alternatives(pattern)
        acro = "|".join(w for w in words if ACRONYMS.match(w))
        rest = "|".join(w for w in words if not ACRONYMS.match(w))
        # An en dash joins names too: "Beta–Binomial distribution" is not a binomial distribution.
        loose = re.compile(rf"(?<![\w–-])(?:{rest})(?![\w–-])", re.I) if rest else None
        strict = re.compile(rf"(?<![\w–-])(?:{acro})(?![\w–-])") if acro else None
        _COMPILED.append((loose, strict, page, anchor, scope, home, exclude))
    if missing:
        raise SystemExit("Term links point at missing anchors: " + ", ".join(missing))


LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)]|\(\w+\))\s")
TABLE_RULE = re.compile(r"^\s*(?:-{3,}(?:\s+-{3,})+|\+[-=+:]+\+)\s*$")


def layout_blocks(text: str) -> list[tuple[int, int]]:
    """Spans where inserted text would break the layout.

    These are indented code blocks, and simple or grid tables, whose columns
    line up by spaces. Indented list continuations are left alone.
    """
    spans = []
    blocks = [(m.start(), m.end()) for m in re.finditer(r"(?:^[^\n]*\S[^\n]*(?:\n|$))+", text, flags=re.M)]
    prev_kind = "text"
    for start, end in blocks:
        lines = text[start:end].rstrip("\n").split("\n")
        indented = all(len(l) - len(l.lstrip(" ")) >= 4 for l in lines)
        if any(TABLE_RULE.match(l) for l in lines):
            spans.append((start, end))
            kind = "table"
        elif indented and prev_kind in {"text", "code", "table"}:
            spans.append((start, end))
            kind = "code"
        elif LIST_ITEM.match(lines[0]) or indented:
            kind = "list"
        else:
            kind = "text"
        prev_kind = kind
    return spans


_WORD_TOKEN_RE = re.compile(r"[^\W_]+")
_BOUNDARY_PREFIX = r"(?<![\w–-])(?:"
_BOUNDARY_SUFFIX = r")(?![\w–-])"
_AUTOLINK_INDEX_CACHE: tuple[tuple[int, ...], list[tuple], list[tuple[int, dict[str, list[int]]]], tuple[int, ...]] | None = None


def _extract_alt_prefixes(alt: str) -> list[str] | None:
    """Return lowercase alphanumeric prefixes (len >= 2) one of which must start
    any match of ``alt``, or ``None`` if no guaranteed literal prefix exists."""
    s = alt.strip()
    if not s:
        return None
    if s.startswith("(?:"):
        depth = 0
        close = -1
        i = 0
        while i < len(s):
            if s[i] == "\\":
                i += 2
                continue
            if s[i] == "(":
                depth += 1
            elif s[i] == ")":
                depth -= 1
                if depth == 0:
                    close = i
                    break
            i += 1
        if close > 3:
            if close + 1 < len(s) and s[close + 1] in "?*{":
                return None
            out: list[str] = []
            for sub in split_alternatives(s[3:close]):
                prefs = _extract_alt_prefixes(sub)
                if not prefs:
                    return None
                out.extend(prefs)
            return out
    lit: list[str] = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch.isalnum():
            lit.append(ch)
            i += 1
        else:
            break
    if lit and i < len(s) and s[i] in "?*{":
        lit.pop()
    token = "".join(lit).lower()
    return [token] if len(token) >= 2 else None


def _extract_pattern_prefixes(pattern: re.Pattern | None) -> list[str] | None:
    if pattern is None:
        return []
    raw = pattern.pattern
    if not (raw.startswith(_BOUNDARY_PREFIX) and raw.endswith(_BOUNDARY_SUFFIX)):
        return None
    inner = raw[len(_BOUNDARY_PREFIX) : -len(_BOUNDARY_SUFFIX)]
    out: list[str] = []
    for alt in split_alternatives(inner):
        prefs = _extract_alt_prefixes(alt)
        if not prefs:
            return None
        out.extend(prefs)
    return out


def _get_autolink_index() -> tuple[list[tuple], list[tuple[int, dict[str, list[int]]]], tuple[int, ...]]:
    global _AUTOLINK_INDEX_CACHE
    key = tuple(map(id, _COMPILED))
    if _AUTOLINK_INDEX_CACHE is not None and _AUTOLINK_INDEX_CACHE[0] == key:
        return _AUTOLINK_INDEX_CACHE[1], _AUTOLINK_INDEX_CACHE[2], _AUTOLINK_INDEX_CACHE[3]
    entries: list[tuple] = []
    by_len: dict[int, dict[str, list[int]]] = {}
    always: list[int] = []
    for idx, (loose, strict, target, anchor, scope, home, exclude) in enumerate(_COMPILED):
        entries.append((loose, strict, target, anchor, scope, home, exclude, str(target), str(home)))
        loose_prefs = _extract_pattern_prefixes(loose)
        strict_prefs = _extract_pattern_prefixes(strict)
        if loose_prefs is None or strict_prefs is None:
            always.append(idx)
            continue
        combined = set(loose_prefs) | set(strict_prefs)
        if not combined:
            always.append(idx)
            continue
        for pref in combined:
            by_len.setdefault(len(pref), {}).setdefault(pref, []).append(idx)
    by_len_items = sorted(by_len.items())
    always_tuple = tuple(always)
    _AUTOLINK_INDEX_CACHE = (key, entries, by_len_items, always_tuple)
    return entries, by_len_items, always_tuple


def autolink(text: str, page: Path, part: str | None, linked: set | None = None) -> str:
    """Link the first mention of each term on the page to its definition.

    ``linked`` carries the terms already used on this page. Chapter prose is
    passed as two blocks around the infobox, and both blocks share one set.
    """
    spans = [(m.start(), m.end()) for m in PROTECT.finditer(text)] + layout_blocks(text)
    spans.sort()
    merged: list[list[int]] = []
    for start, end in spans:
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    segments: list[list] = []  # [text, protected]
    last = 0
    for start, end in merged:
        segments.append([text[last:start], False])
        segments.append([text[start:end], True])
        last = end
    segments.append([text[last:], False])
    done: set[tuple[Path, str]] = linked if linked is not None else set()
    entries, by_len_items, always = _get_autolink_index()
    words = {tok.lower() for seg, prot in segments if not prot and seg for tok in _WORD_TOKEN_RE.findall(seg)}
    candidates = set(always)
    for length, table in by_len_items:
        for word in words:
            if len(word) >= length:
                bucket = table.get(word[:length])
                if bucket is not None:
                    candidates.update(bucket)
    page_str = str(page)
    page_stem = page.stem
    probe = "\x00".join(seg for seg, prot in segments if not prot and seg)
    for idx in sorted(candidates):
        loose, strict, target, anchor, scope, _home, exclude, target_str, home_str = entries[idx]
        # No link to the page itself, nor from the chapter that teaches the term.
        if target_str == page_str or home_str == page_str or (target, anchor) in done:
            continue
        if scope is not None and part not in scope:
            continue
        if page_stem in exclude:
            continue
        has_loose = loose is not None and loose.search(probe) is not None
        has_strict = strict is not None and strict.search(probe) is not None
        if not has_loose and not has_strict:
            continue
        for i, (segment, protected) in enumerate(segments):
            if protected or not segment:
                continue
            m_loose = loose.search(segment) if has_loose else None
            m_strict = strict.search(segment) if has_strict else None
            if m_loose is None and m_strict is None:
                continue
            if m_loose is None:
                m = m_strict
            elif m_strict is None:
                m = m_loose
            else:
                m = m_loose if m_loose.start() <= m_strict.start() else m_strict
            link = f"[{m.group(0)}]({href(page, target)}{'#' + anchor if anchor else ''}){{.term}}"
            segments[i : i + 1] = [[segment[: m.start()], False], [link, True], [segment[m.end() :], False]]
            done.add((target, anchor))
            break
    return "".join(segment for segment, _ in segments)


CONTENT_LINK = re.compile(r"\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)\s#]+\.qmd)(?:#[^)\s]*)?(?:\s+\"[^\"]*\")?\)")


def links_in(text: str, page: Path) -> list[tuple[Path, str]]:
    found = []
    for match in CONTENT_LINK.finditer(text):
        target = Path(os.path.normpath(page.parent / match.group(2)))
        if target != page:
            found.append((target, plain(match.group(1))))
    return found


PAGE_ORDER: list[Path] = []
COPIED_LABELS = {"property", "example", "excerpt"}  # article blocks copied from other pages


PREVIEW_JS = r"""<div id="wiki-preview" role="tooltip" hidden></div>
<script>
// Link previews: hover over a link to another page to see what is there.
(function () {
  if (window.matchMedia && !window.matchMedia("(hover: hover)").matches) return;
  var box = document.getElementById("wiki-preview");
  var cache = {}, showTimer = null, hideTimer = null, current = null;
  var meta = document.querySelector('meta[name="quarto:offset"]');
  var offset = meta ? meta.getAttribute("content") : "./";

  function getDoc(url) {
    if (!cache[url]) {
      cache[url] = fetch(url).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        return r.text();
      }).then(function (html) { return new DOMParser().parseFromString(html, "text/html"); });
    }
    return cache[url];
  }

  function ensureKatex() {
    if (window.katex) return Promise.resolve();
    if (!ensureKatex.p) {
      ensureKatex.p = new Promise(function (done) {
        var css = document.createElement("link");
        // Relative to the site root, which may be a subfolder.
        css.rel = "stylesheet"; css.href = offset + "katex/katex.min.css";
        document.head.appendChild(css);
        var js = document.createElement("script");
        js.src = offset + "katex/katex.min.js"; js.onload = done; js.onerror = done;
        document.head.appendChild(js);
      });
    }
    return ensureKatex.p;
  }

  function renderMath(root) {
    root.querySelectorAll("span.math").forEach(function (el) {
      // Build-time rendering already left MathML in the span. Rendering again
      // would parse the MathML text and wipe the accessible copy.
      if (el.querySelector(".katex, math")) return;
      var tex = el.textContent.trim().replace(/^\\[\(\[]/, "").replace(/\\[\)\]]$/, "");
      try {
        window.katex.render(tex, el, {
          displayMode: el.classList.contains("display"),
          throwOnError: false,
          output: "htmlAndMathml",
          strict: "ignore",
          // A new object on every formula. KaTeX writes \gdef into the table it is given.
          macros: /*__KATEX_MACROS__*/{}
        });
      } catch (e) {}
    });
  }

  // Up to `limit` characters of blocks from a list of elements.
  function excerpt(nodes, limit) {
    var out = document.createElement("div"), used = 0;
    for (var i = 0; i < nodes.length && used < limit; i++) {
      var n = nodes[i];
      if (n.nodeType !== 1) continue;
      if (n.matches(".hatnote, .callout, .statwiki-generated-check-answer, .statwiki-answer-disclosure, #worked-answer, .qtable, .infobox, .mainarticle, .topic-navbox, .wiki-categories, .cite-this-page, script, nav, details, h1, h2, h3, header, .quarto-title-block, #title-block-header, .glossary-jump, .qfilter")) continue;
      if (!n.textContent.trim() && !n.querySelector("img, .math")) continue;
      out.appendChild(n.cloneNode(true));
      used += n.textContent.length;
    }
    return out;
  }

  function build(doc, url, hash) {
    var wrap = document.createElement("div");
    var titleEl = doc.querySelector("h1.title");
    var title = titleEl ? titleEl.textContent.trim() : doc.title;
    var head = document.createElement("div");
    head.className = "wp-title";
    var body = null;
    if (hash === "worked-answer") {
      head.textContent = title;
      body = document.createElement("p");
      body.className = "wp-note";
      body.textContent = "Worked answer, folded away on the question page. Open the page to reveal it.";
    } else if (hash) {
      var el = doc.getElementById(hash);
      if (el && /^(eq-)/.test(hash)) {
        head.textContent = "Equation in " + title;
        body = document.createElement("div");
        body.appendChild(el.cloneNode(true));
      } else if (el && el.tagName === "SECTION") {
        var h = el.querySelector("h2, h3, h4");
        head.textContent = (h ? h.textContent.trim() : hash) + " — " + title;
        body = excerpt(Array.prototype.slice.call(el.children), 700);
      } else if (el) {
        body = el.cloneNode(true);
        var label = body.querySelector(".theorem-title, .proof-title");
        if (label) {
          // "Definition 1 (Beta distribution)" -> heading "Beta distribution",
          // with "Definition in <chapter>" beneath. Numbers belong to the other page.
          var m = label.textContent.trim().match(/^(\w+)\s*[\d.]*\s*(?:\((.*)\))?\.?$/);
          head.textContent = m ? (m[2] || m[1]) : label.textContent.trim();
          var sub = document.createElement("div");
          sub.className = "wp-note";
          sub.textContent = (m ? m[1] : "Box") + " in " + title;
          head.appendChild(sub);
          label.remove();
        } else {
          var inner = body.querySelector("h2, h3");
          head.textContent = inner ? inner.textContent.trim() : title;
          if (inner) inner.remove();
        }
      }
    }
    if (!body) {
      head.textContent = title;
      var main = doc.querySelector("main#quarto-document-content") || doc.querySelector("main");
      var hat = main && main.querySelector(".hatnote");
      body = document.createElement("div");
      if (hat && /\/questions\//.test(url)) {
        var line = hat.cloneNode(true);
        line.querySelectorAll(".qnav").forEach(function (a) { a.remove(); });
        line.className = "wp-hat";
        body.appendChild(line);
      }
      var kids = main ? Array.prototype.slice.call(main.children) : [];
      var flat = [];
      kids.forEach(function (k) {
        if (k.tagName === "SECTION") flat = flat.concat(Array.prototype.slice.call(k.children));
        else flat.push(k);
      });
      // The infobox picture, if there is one, rides along as a thumbnail.
      var pic = main && main.querySelector(".infobox img");
      if (pic) {
        var thumb = document.createElement("img");
        thumb.className = "wp-thumb";
        thumb.alt = pic.getAttribute("alt") || "";
        thumb.src = pic.getAttribute("src");
        body.appendChild(thumb);
      }
      body.appendChild(excerpt(flat, 600));
    }
    // Fix relative links and images, and strip ids so nothing clashes with this page.
    body.querySelectorAll("[id]").forEach(function (n) { n.removeAttribute("id"); });
    body.querySelectorAll("img").forEach(function (img) { img.src = new URL(img.getAttribute("src"), url).href; });
    body.querySelectorAll("a[href]").forEach(function (a) { a.href = new URL(a.getAttribute("href"), url).href; });
    body.querySelectorAll(".footnote-ref, sup").forEach(function (n) { n.remove(); });
    wrap.appendChild(head);
    body.classList.add("wp-body");
    wrap.appendChild(body);
    return wrap;
  }

  function place(link) {
    var r = link.getBoundingClientRect();
    box.style.left = "0px"; box.style.top = "0px";
    box.hidden = false;
    var w = box.offsetWidth, h = box.offsetHeight;
    var left = Math.min(Math.max(8, r.left), window.innerWidth - w - 12);
    var top = r.bottom + 8;
    if (top + h > window.innerHeight - 8 && r.top - h - 8 > 8) top = r.top - h - 8;
    // Neither side may have room for the whole card (a short viewport, or
    // a link mid-page): clamp it inside the viewport instead of letting
    // the tail run off the bottom. The body scrolls for the rest.
    top = Math.min(Math.max(8, top), Math.max(8, window.innerHeight - h - 8));
    box.style.left = left + "px";
    box.style.top = top + "px";
  }

  function show(link) {
    var u = new URL(link.href, location.href);
    var page = u.origin + u.pathname;
    var hash = decodeURIComponent(u.hash.slice(1));
    current = link;
    Promise.all([getDoc(page), ensureKatex()]).then(function (res) {
      if (current !== link) return;
      box.innerHTML = "";
      box.appendChild(build(res[0], page, hash));
      renderMath(box);
      place(link);
    }).catch(function () {});
  }

  function hide() {
    current = null;
    box.hidden = true;
  }

  function previewable(a) {
    if (!a || !a.href || a.closest("#wiki-preview, .sidebar, nav, #TOC, .navbar, .pagination-link, .glossary-jump")) return false;
    var u = new URL(a.href, location.href);
    if (u.origin !== location.origin || u.hash === "#random") return false;
    if (u.pathname === location.pathname) return false;
    if (!/\.html$/.test(u.pathname)) return false;
    return !/(\/index|by-source|glossary)\.html$/.test(u.pathname);
  }

  document.addEventListener("mouseover", function (e) {
    var a = e.target.closest ? e.target.closest("a") : null;
    if (e.target.closest && e.target.closest("#wiki-preview")) { clearTimeout(hideTimer); return; }
    if (!previewable(a)) return;
    clearTimeout(hideTimer);
    clearTimeout(showTimer);
    showTimer = setTimeout(function () { show(a); }, 350);
  });
  document.addEventListener("mouseout", function (e) {
    var a = e.target.closest ? e.target.closest("a, #wiki-preview") : null;
    if (!a) return;
    clearTimeout(showTimer);
    hideTimer = setTimeout(hide, 250);
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") hide(); });
  window.addEventListener("scroll", hide, { passive: true });
})();
</script>
"""


def with_kde_lab(note: dict, prose: str) -> str:
    """Mount the shared KDE figure on the chapter only.

    Article pages copy each section before this runs, so the bandwidth
    article keeps the link and does not grow a second copy of the script.
    """
    if note["path"].name != "sl-07-linkage-and-density.qmd":
        return prose
    marker = (
        "The [kernel density laboratory](../labs/kernel-density.qmd) draws this "
        "one-dimensional estimate from a known density. The sample stays fixed "
        "while the bandwidth moves. The figure reports that sample's integrated squared error "
        "and the mean integrated squared error."
    )
    if marker not in prose:
        raise SystemExit("sl-07 is missing the kernel density laboratory sentence; the figure has nowhere to go.")
    figure = (WIKI / "labs" / "_kde-figure.qmd").read_text(encoding="utf-8").strip()
    return prose.replace(marker, marker + "\n\n" + figure, 1)


HISTORY_SOURCE = WIKI / "research" / "content" / "history-of-statistics.md"
_HISTORY_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)")


def history_word_count(text: str) -> int:
    """Words of the history source, with citation markers removed and link text kept."""
    plain = re.sub(r"\{\{cite:[^}]+\}\}", " ", text)
    plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", plain)
    plain = re.sub(r"`[^`]*`", " ", plain)
    return len(re.findall(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", plain))


def validate_history_links(text: str) -> None:
    """Every local link in the history source must name a real article, chapter, or site page."""
    note_names = {filename for _, files in PARTS for filename, _kind in files}
    note_names.update(("final-preparation.qmd", "final-bayesian.qmd", "final-applied.qmd"))
    problems = []
    for match in _HISTORY_LINK.finditer(text):
        dest = match.group(1)
        if dest.startswith(("http://", "https://", "mailto:", "#")):
            continue
        path, _, _fragment = dest.partition("#")
        if path.startswith("articles/"):
            if Path(path).stem not in ARTICLE_LEADS:
                problems.append(dest)
        elif path.startswith("notes/"):
            if Path(path).name not in note_names:
                problems.append(dest)
        elif path not in {"overview.qmd", "history.qmd", "index.qmd"}:
            problems.append(dest)
    if problems:
        raise SystemExit("History links do not resolve: " + ", ".join(problems[:12]))


def history_markdown() -> str:
    """The history page is generated from this source. It is not written by hand into articles/."""
    if not HISTORY_SOURCE.is_file():
        raise SystemExit(f"Missing {HISTORY_SOURCE.relative_to(WIKI)}")
    text = HISTORY_SOURCE.read_text(encoding="utf-8").strip()
    validate_history_links(text)
    keys = set(re.findall(r"\{\{cite:([^}]+)\}\}", text))
    if len(re.findall(r"\{\{cite:", text)) < 5 or len(keys) < 2:
        raise SystemExit("History source needs at least 5 citations from 2 sources")
    if history_word_count(text) < 2500:
        raise SystemExit(f"History source is {history_word_count(text)} words; need at least 2500")
    for heading in (
        "Early probability",
        "Bayes and Laplace",
        "Least squares and the normal law",
        "Quetelet, Galton, and Pearson",
        "Gosset, Fisher, Neyman, and Pearson",
        "Kolmogorov",
        "mid-twentieth century",
        "Computation and machine learning",
    ):
        if heading not in text:
            raise SystemExit(f"History source is missing the section {heading}")
    return tex_math.convert_tex_delimiters(text)


def write_pages(notes: dict, questions: list[dict], answers: list[dict]) -> None:
    """Write every page: chapters as articles, questions with their answers folded in."""
    PROVED_RESULT_SLUGS.clear()
    CHECK_GAPS.clear()
    DROPPED_CONNECTIONS.clear()
    _CHAPTER_ORDER.clear()
    for question in questions:
        question["body"] = keep_display_math_in_list(question["body"])
    for answer in answers:
        answer["body"] = keep_display_math_in_list(answer["body"])
    ids = [q["id"] for q in questions]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        raise SystemExit(f"Question ids collide: {dupes}")
    chapters = [(part, notes[name]) for part, files in PARTS for name, kind in files if kind == "notes"]
    final_notes = [notes[name] for name in ("final-preparation.qmd", "final-bayesian.qmd", "final-applied.qmd")]

    # Pair each question with its answer. Answers no longer get pages of their own.
    answers_by_id: dict[str, dict[str, dict]] = {}
    for answer in answers:
        answers_by_id.setdefault(answer["group"], {})[answer["id"]] = answer
    for q in questions:
        q["answer"] = answers_by_id.get(q["group"], {}).get(q.get("answer_id") or "")
        ANCHOR_PAGES[q["id"]] = q["path"].as_posix()
        if q["answer"]:
            ANCHOR_PAGES[q["answer"]["id"]] = q["path"].as_posix() + "#worked-answer"

    assign_topics(questions)
    chapter_guides.validate([name for _, files in PARTS for name, kind in files if kind == "notes"])
    for q in questions:
        if q["topic"] not in chapter_guides.GUIDES:
            raise SystemExit(f"Question {q['id']} is filed under {q['topic']}, which has no level")
        q["level"] = chapter_guides.GUIDES[q["topic"]]["level"]
        q["topic_note"] = notes[q["topic"]] if q["topic"] in notes else notes["index.qmd"]

    # Order inside each source, used for previous/next links and the source lists.
    by_source: dict[str, list[dict]] = {g: [] for g in SOURCE_ORDER}
    for q in questions:
        by_source[q["group"]].append(q)
    by_source["practice"].sort(key=lambda q: q["n"])
    by_source["concepts"].sort(key=lambda q: q["n"])
    by_source["final"].sort(key=lambda q: q["n"])
    chapter_rank = {note["path"]: i for i, (_, note) in enumerate(chapters)}
    for i, q in enumerate(by_source["book"]):
        q["book_rank"] = i
    by_source["book"].sort(key=lambda q: (chapter_rank.get(q["notes_path"], 99), q["book_rank"]))

    by_topic: dict[str, list[dict]] = {}
    for group in SOURCE_ORDER:
        for q in by_source[group]:
            by_topic.setdefault(q["topic"], []).append(q)

    for note in notes.values():
        PAGE_TITLES[note["path"]] = note["title"]
    for q in questions:
        PAGE_TITLES[q["path"]] = q["title"]

    PAGE_ORDER[:] = [note["path"] for _, note in chapters] + [n["path"] for n in final_notes] + [
        n["path"] for n in notes.values() if n["kind"] == "reference"
    ]

    # Each page is a list of blocks: (is_content, label, text). Content is the
    # book's own text; the rest is navigation this script adds. Term links
    # and "What links here" use content only.
    pages: list[dict] = []

    def add_page(path, title, part, kind, blocks, meta=None):
        pages.append({"path": path, "title": title, "part": part, "kind": kind, "blocks": blocks, "meta": meta or {}})

    # Chapters. Every chapter is read first, so that each heading's page can be
    # registered, and linked from its chapter, before any page is written.
    prepared = []
    for part, note in chapters:
        prose = prepare(strip_first_heading(note["prose"]), "../figures", page=note["path"])
        prepared.append((part, note, index_chapter(note, part, prose)))
    for part, note, _ in prepared:
        PAGE_PART[note["path"]] = part
    register_topic_pages(prepared)
    prepared = [(part, note, add_main_article_notes(note, prose)) for part, note, prose in prepared]
    fill_topic_pages(prepared)
    prepared = [(part, note, with_kde_lab(note, prose)) for part, note, prose in prepared]
    for part, note, prose in prepared:
        own = by_topic.get(note["path"].name, [])
        hat = [f"Part of **{part}**"]
        if own:
            noun = "question" if len(own) == 1 else "questions"
            hat.append(f"[{len(own)} {noun} on this topic](#questions-on-this-topic)")
        hat.append("[What links here](#what-links-here)")
        # A paragraph stays before the infobox. A chapter that opens with a
        # heading keeps the infobox above that heading.
        before, after = chapter_prose_around_infobox(prose)
        blocks = [
            (True, "guide", chapter_guide_md(note["path"].name, note["path"], notes)),
            (False, "hatnote", "::: {.hatnote}\n" + " · ".join(hat) + "\n:::\n\n"),
        ]
        if before.strip():
            blocks.append((True, "prose", before if before.endswith("\n") else before + "\n"))
        own_articles = [a for a in ARTICLES.values() if a["box"] and a["box"]["chapter"] == note["path"] and a["box"]["kind"] not in TOPIC_KINDS]
        own_topics = [a for a in ARTICLES.values() if a["box"] and a["box"]["kind"] in TOPIC_KINDS and any(e["chapter"] == note["path"] for e in a["box"]["excerpts"])]
        siblings = [n for p, n in chapters if p == part]
        blocks.append((False, "infobox", chapter_infobox(note, part, siblings, own, own_articles)))
        if after.strip():
            blocks.append((True, "prose", after if after.endswith("\n") else after + "\n"))
        if own:
            blocks.append(
                (
                    False,
                    "questions",
                    "\n\n## Questions on this topic {#questions-on-this-topic}\n\n"
                    "Open a question to attempt it. Its worked answer is folded away at the bottom of the page.\n\n"
                    + qcount_marker(len(own))
                    + question_table(own, note["path"]),
                )
            )
        article_line = (
            "- Articles from this chapter: "
            + " · ".join(f"[{a['term']}]({href(note['path'], a['path'])})" for a in own_articles)
            + "\n"
            if own_articles
            else ""
        )
        if own_topics:
            article_line += "- Topics in this chapter: " + " · ".join(f"[{a['term']}]({href(note['path'], a['path'])})" for a in own_topics) + "\n"
        blocks.append(
            (
                False,
                "see-also",
                "\n\n## See also\n\n"
                + article_line
                + f"- [All {part.lower()} chapters]({href(note['path'], WIKI / 'notes' / 'index.qmd')}#{slug(part)})\n"
                f"- [Glossary and index]({href(note['path'], WIKI / 'reference' / 'glossary.qmd')})\n"
                f"- [Distribution sheet]({href(note['path'], WIKI / 'reference' / 'distributions.qmd')}) and [formula lookup]({href(note['path'], WIKI / 'reference' / 'formulas.qmd')})\n",
            )
        )
        add_page(note["path"], note["title"], part, "chapter", blocks)

    # Reference page built from the book (formula lookup).
    for note in notes.values():
        if note["kind"] == "reference":
            body = prepare(strip_first_heading(note["prose"]), "../figures", page=note["path"])
            add_page(note["path"], note["title"], None, "reference", [(True, "prose", body)])

    # Final-preparation pages: the guide, and the two halves with their question lists.
    for note in final_notes:
        body = prepare(strip_first_heading(note["prose"]), "../figures", page=note["path"])
        own = [q for q in by_source["final"] if q["notes_path"] == note["path"]]
        hat = [f"Part of **[Final preparation]({href(note['path'], WIKI / 'notes' / 'index.qmd')}#final-preparation)**"]
        if own:
            noun = "question" if len(own) == 1 else "questions"
            hat.append(f"[{len(own)} {noun}](#questions)")
        hat.append("[What links here](#what-links-here)")
        blocks = [
            (False, "hatnote", "::: {.hatnote}\n" + " · ".join(hat) + "\n:::\n\n"),
            (True, "prose", body),
        ]
        if own:
            blocks.append((False, "questions", "\n\n## Questions {#questions}\n\n" + qcount_marker(len(own)) + question_table(own, note["path"], with_topic=True)))
        add_page(note["path"], note["title"], "Final preparation", "final", blocks)

    # Questions. Previous and next walk the other questions on the same topic.
    for q in questions:
        group = q["group"]
        notes_href = href(q["path"], q["notes_path"]) if q.get("notes_path") else None
        use_refs = notes_href if group == "book" else None
        body = prepare(q["body"], "../figures", use_refs, page=q["path"])
        body = re.sub(r"\[Solution\]\(#sol-[\w-]+\)", "", body).strip()
        topic = q["topic_note"]
        seq = by_topic[q["topic"]]
        index = next(i for i, item in enumerate(seq) if item is q)
        total = len(seq)

        def pos_link(other: dict, label: str) -> str:
            title = cell(other["title"]).replace('"', "'")
            return f'[{label}]({href(q["path"], other["path"])} "{title}"){{.qnav}}'

        nav = [f'<span class="qpos">{index + 1} of {total}</span>']
        if index:
            nav.insert(0, pos_link(seq[index - 1], f"‹ {index} of {total}"))
        if index + 1 < total:
            nav.append(pos_link(seq[index + 1], f"{index + 2} of {total} ›"))
        more_q_label = "1 question on this topic" if total == 1 else "more questions on this topic"
        hat = (
            "::: {.hatnote}\n"
            f"[{q['level'].capitalize()}]{{.level}}\n\n"
            f"**Topic:** [{topic['title']}]({href(q['path'], topic['path'])}) · "
            f"[{more_q_label}]({href(q['path'], topic['path'])}#questions-on-this-topic)\n\n"
            + " ".join(nav)
            + "\n:::\n\n"
        )
        blocks = [(False, "hatnote", hat), (True, "question", body)]
        q["prepared_body"] = body  # reused when the question is an example on an article
        answer = q["answer"]
        if answer:
            answer_body = prepare(answer["body"], "../figures", page=q["path"])
            q["prepared_answer"] = answer_body
            blocks += [
                (False, "answer-open", "\n\n:::::::: {#worked-answer .callout-tip collapse=\"true\"}\n## Worked answer\n\n"),
                (True, "answer", lift_headings(answer_body)),
                (False, "answer-close", "\n::::::::\n"),
            ]
        elif group == "book":
            blocks.append((False, "no-answer", "\n\n::: {.callout-note appearance=\"minimal\"}\nThis exercise has no worked answer.\n:::\n"))
        add_page(q["path"], q["title"], topic.get("part"), "question", blocks, {"toc": "false"})

    # Articles: one per named box, merged with any distribution card of the same name.
    register_card_articles()
    register_standalone_articles()
    if set(ARTICLE_LEADS) != set(ARTICLES):
        missing = sorted(set(ARTICLES) - set(ARTICLE_LEADS))
        stale = sorted(set(ARTICLE_LEADS) - set(ARTICLES))
        raise SystemExit(f"Article lead metadata is out of date: missing={missing[:10]}, stale={stale[:10]}")
    ambig_slugs = ambiguous_alias_slugs()
    for alias, target in SEE_ALSO.items():
        article = next((a for a in ARTICLES.values() if a["term"].lower() == target.lower()), None)
        if article and slug(alias) not in ambig_slugs:
            article["aliases"].append(f"{slug(alias)}.html")  # a redirect page, made by Quarto
    for alias, target in topics.ALIASES.items():
        if target not in ARTICLES:
            raise SystemExit(f"topics.ALIASES[{alias!r}]: no article {target!r}")
        if slug(alias) in ARTICLES:
            raise SystemExit(f"topics.ALIASES[{alias!r}]: {slug(alias)} is already a page")
        SEE_ALSO[alias] = ARTICLES[target]["term"]
        if slug(alias) not in ambig_slugs:
            ARTICLES[target]["aliases"].append(f"{slug(alias)}.html")
    qmap = {q["id"]: q for q in questions}
    read_formula_tables(notes)
    check_extras(qmap)
    for article in sorted(ARTICLES.values(), key=lambda a: a["term"].lower()):
        PAGE_TITLES[article["path"]] = article["term"]
        blocks = article_blocks(article) + article_sections(article, qmap)
        part_name = article["box"]["part"] if article["box"] else article.get("standalone")
        add_page(article["path"], article["term"], part_name, "article", blocks, {})

    history_path = WIKI / "history.qmd"
    add_page(
        history_path,
        "History of statistics",
        None,
        "history",
        [(True, "prose", prepare(history_markdown(), "figures", page=history_path) + "\n\n")],
        {"description": yaml_quote("A chronological history of probability and statistics.")},
    )

    # Equation numbers first, then links that need them, then term links.
    compile_terms(notes)
    for page in pages:
        number_equations(page["path"], "".join(text for _, _, text in page["blocks"]))
    article_by_path = {a["path"]: a for a in ARTICLES.values()}
    backlinks: dict[Path, list[tuple[dict, str, str]]] = {}
    forward: dict[Path, list[Path]] = {}
    for page in pages:
        blocks = []
        # The two chapter-prose blocks share one set. The guide and every
        # other content block still link their own first mention.
        prose_linked: set[tuple[Path, str]] | None = None
        for is_content, label, text in page["blocks"]:
            if is_content:
                text = resolve_links(text, page["path"])
                if label == "prose":
                    if prose_linked is None:
                        prose_linked = set()
                    text = autolink(text, page["path"], page["part"], prose_linked)
                else:
                    text = autolink(text, page["path"], page["part"])
                if label in COPIED_LABELS:
                    blocks.append((is_content, label, text))
                    continue  # copies of other pages' text are not links from this page
                for target, words in links_in(text, page["path"]):
                    backlinks.setdefault(target, []).append((page, label, words))
                    forward.setdefault(page["path"], []).append(target)
                    # A link to an article is also a link to the chapter that teaches it.
                    article = article_by_path.get(target)
                    if article and article["box"] and page["kind"] != "article":
                        home = article["box"]["chapter"]
                        if page["path"] != home:
                            backlinks.setdefault(home, []).append((page, label, words))
            blocks.append((is_content, label, text))
        page["blocks"] = blocks

    # What links here, on every chapter, final-preparation page, and the formula lookup.
    for page in pages:
        if page["kind"] not in {"chapter", "final", "reference"}:
            continue
        section = what_links_here(page, backlinks.get(page["path"], []), questions)
        at = next((i for i, (_, label, _) in enumerate(page["blocks"]) if label == "see-also"), len(page["blocks"]))
        page["blocks"].insert(at, (False, "what-links-here", section))

    # Infobox, opening term framing, Used in and See also, on every article.
    for page in pages:
        if page["kind"] == "article":
            article = article_by_path[page["path"]]
            links = backlinks.get(page["path"], [])
            box = resolve_links(article_infobox(article, links, by_topic), page["path"])
            page["blocks"].insert(1, (False, "infobox", box))
            page["blocks"] += article_tail(article, links, forward.get(page["path"], []), questions, by_topic)
            if article["card"]:
                page["blocks"] = distribution_article_template(article, page["blocks"])
            elif article["box"] and article["box"]["kind"] in {"theorem", "proposition", "corollary"}:
                page["blocks"] = theorem_article_template(article, page["blocks"])
            else:
                page["blocks"] = concept_article_template(article, page["blocks"])
            if article["slug"] in SELF_CHECKS:
                check = self_check_section(article, qmap)
                # Place the bank questions before History when that section exists,
                # and before Examples otherwise, so the section order stays stable.
                is_result = article["box"] and article["box"]["kind"] in {"theorem", "proposition", "corollary"}
                before = {"history", "examples", "see-also"} if is_result else {"history", "see-also"}
                at = next((i for i, (_, label, _) in enumerate(page["blocks"]) if label in before), len(page["blocks"]))
                page["blocks"].insert(at, (True, "check-yourself", check))
            page["blocks"] = balance_check_yourself(article, page["blocks"], qmap)

    write_check_gaps(CHECK_GAPS)
    if DROPPED_CONNECTIONS:
        print(
            "Connections dropped (no internal links, logged for Editor review): "
            + ", ".join(sorted(set(DROPPED_CONNECTIONS)))
        )

    import citations

    citations.attach_page_references(pages, article_by_path)
    attach_navboxes_and_cite_footers(pages, article_by_path)

    import section_depth

    for page in pages:
        meta_lines = "".join(f"{k}: {v}\n" for k, v in page["meta"].items())
        body = "".join(text for _, _, text in page["blocks"]).strip()
        if page["kind"] == "article":
            body = section_depth.apply_section_depth_tags(body, page["path"].stem)
        page["path"].parent.mkdir(parents=True, exist_ok=True)
        page["path"].write_text(f"---\ntitle: {yaml_quote(page['title'])}\n{meta_lines}---\n\n{body}\n", encoding="utf-8")
        if page["kind"] in {"chapter", "final"}:
            check_qcounts(body, page["path"].name)

    write_indexes(notes, chapters, final_notes, questions, by_source, by_topic)
    todo = [
        {"slug": a["slug"], "title": a["term"], "reason": "A reviewed proof sketch is still needed."}
        for a in sorted(ARTICLES.values(), key=lambda a: a["slug"])
        if a["box"] and a["box"]["kind"] in {"theorem", "proposition", "corollary"}
        and a["slug"] not in PROVED_RESULT_SLUGS
    ]
    for dist_slug in DISTRIBUTIONS:
        body = (ARTICLE_DIR / f"{dist_slug}.qmd").read_text(encoding="utf-8")
        properties = re.split(r"(?m)^## [^\n]*\{#properties\}\n", body, maxsplit=1)[1].split("\n## ", 1)[0]
        research_path = WIKI / "research" / "content" / f"{dist_slug}.md"
        researched_properties = ""
        if research_path.is_file():
            match = re.search(
                r"(?ms)^## Properties(?: — [^\n]*)?\n(.*?)(?=^## |\Z)",
                research_path.read_text(encoding="utf-8"),
            )
            researched_properties = match.group(1) if match else ""
        # A single researched Proof box may establish several linked results.
        # Page reports review its coverage; unresolved exceptions belong in overrides.
        full_researched_proof = '::: {.proof}' in researched_properties
        heads = list(re.finditer(r"^### (.+?) \{#(property-[^}]+)\}", properties, re.M))
        for i, head in enumerate(heads):
            section = properties[head.end():heads[i + 1].start() if i + 1 < len(heads) else None]
            if '::: {.proof}' not in section and not full_researched_proof:
                todo.append({"slug": f"{dist_slug}#{head.group(2)}", "title": head.group(1),
                             "reason": "The distribution page states this result without a reviewed proof sketch."})
    # A page can prove its other results while leaving one stated converse open.
    overrides = WIKI / "research" / "proofs-todo-overrides.json"
    if overrides.is_file():
        override_rows = json.loads(overrides.read_text(encoding="utf-8"))
        by_slug = {row["slug"]: row for row in override_rows}
        merged = []
        used = set()
        for row in todo:
            replacement = by_slug.get(row["slug"])
            if replacement is not None:
                merged.append(replacement)
                used.add(row["slug"])
            else:
                merged.append(row)
        merged.extend(row for row in override_rows if row["slug"] not in used)
        todo = merged
    (WIKI / "proofs-todo.json").write_text(json.dumps(todo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_glossary(questions)
    write_katex_macro_header()
    write_config(chapters, final_notes, questions)
    write_overview()
    citations.write_sheet_and_static_references(WIKI)
    upsert_static_cite_footers(WIKI)


REDIRECT_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Redirect</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="0; url={target}">
<script type="text/javascript">
var redirects = {{"": "{target}"}};
var hash = window.location.hash.startsWith('#') ? window.location.hash.slice(1) : window.location.hash;
var redirect = redirects[hash] || redirects[""] || "/";
window.document.title = 'Redirect to ' + redirect;
window.location.replace(redirect);
</script>
</head>
<body>
<p>This section is in <a href="{target}">{chapter}</a>.</p>
</body>
</html>
"""


def write_retired_pages() -> None:
    """A redirect at the address of each heading page the site published and no
    longer makes, to the heading in its chapter, so outside links keep working.

    They are laid out like Quarto's alias redirects, so canonical_redirects.py
    gives each a canonical link and the other post-render steps pass over them.
    """
    redirects = {slug(alias) for alias in [*topics.ALIASES, *SEE_ALSO]}
    clash = sorted(s for s in RETIRED if s in ARTICLES or s in redirects)
    if clash:
        raise SystemExit(f"Retired heading pages clash with pages or redirects: {clash[:10]}")
    for s, (chapter, anchor) in sorted(RETIRED.items()):
        path = ARTICLE_DIR / f"{s}.html"
        target = f"{href(path, chapter.with_suffix('.html'))}#{anchor}"
        chapter_title = html_escape(PAGE_TITLES.get(chapter, "its chapter"))
        path.write_text(REDIRECT_HTML.format(target=target, chapter=chapter_title), encoding="utf-8")
    for old_slug, target_slug in sorted(MERGED_ARTICLES.items()):
        if old_slug in ARTICLES:
            raise SystemExit(f"Merged article {old_slug} was still written as a page")
        path = ARTICLE_DIR / f"{old_slug}.html"
        target = f"{target_slug}.html"
        dest_title = html_escape(ARTICLES[target_slug]["term"])
        path.write_text(REDIRECT_HTML.format(target=target, chapter=dest_title), encoding="utf-8")


def ambiguous_alias_slugs() -> set[str]:
    """Slugs registered in topics.DISAMBIGUATION that are not themselves real article slugs."""
    out: set[str] = set()
    for raw_key, spec in getattr(topics, "DISAMBIGUATION", {}).items():
        labels = [raw_key, spec.get("term", ""), *(spec.get("aliases") or [])]
        for label in labels:
            for s in {slug(label), canonical_search_key(label)}:
                if s and s not in ARTICLES:
                    out.add(s)
    return out


def write_alias_redirect_pages() -> None:
    """Write canonical_redirects.py-compatible redirect stubs under articles/
    for unambiguous concept aliases, and route genuinely ambiguous alias slugs
    to search.html?query=<term> so readers see all intended meanings."""
    ARTICLE_DIR.mkdir(parents=True, exist_ok=True)
    ambig_terms: dict[str, str] = {}
    for raw_key, spec in getattr(topics, "DISAMBIGUATION", {}).items():
        term_label = str(spec.get("term") or raw_key).strip()
        for label in [raw_key, term_label, *(spec.get("aliases") or [])]:
            for s in {slug(label), canonical_search_key(label)}:
                if s and s not in ARTICLES and s not in RETIRED and s not in MERGED_ARTICLES:
                    ambig_terms.setdefault(s, term_label)

    for s, term_label in sorted(ambig_terms.items()):
        if (ARTICLE_DIR / f"{s}.qmd").exists():
            continue
        path = ARTICLE_DIR / f"{s}.html"
        from urllib.parse import quote
        rel_target = f"../search.html#q={quote(term_label)}"
        path.write_text(
            REDIRECT_HTML.format(target=rel_target, chapter=html_escape(f"Disambiguation: {term_label}")),
            encoding="utf-8",
        )

    for s, (target_href, _label) in sorted(SEARCH_ALIASES.items()):
        if s in ARTICLES or s in RETIRED or s in MERGED_ARTICLES or s in ambig_terms:
            continue
        if (ARTICLE_DIR / f"{s}.qmd").exists():
            continue
        base_target = target_href.split("#", 1)[0]
        target_qmd = (WIKI / base_target).with_suffix(".qmd")
        if not target_qmd.is_file():
            continue
        path = ARTICLE_DIR / f"{s}.html"
        rel_target = href(path, WIKI / base_target)
        if "#" in target_href:
            rel_target += "#" + target_href.split("#", 1)[1]
        dest_title = html_escape(PAGE_TITLES.get(target_qmd, target_qmd.stem.replace("-", " ")))
        path.write_text(REDIRECT_HTML.format(target=rel_target, chapter=dest_title), encoding="utf-8")


def what_links_here(page: dict, links: list[tuple[dict, str, str]], questions: list[dict]) -> str:
    path = page["path"]
    head = "\n\n## What links here {#what-links-here}\n\n"
    if not links:
        return head + "No other page links here yet.\n"
    chapters: dict[Path, dict] = {}
    asked: dict[Path, dict] = {}
    for source, label, words in links:
        if source["kind"] == "question":
            entry = asked.setdefault(source["path"], {"page": source, "in": set()})
            entry["in"].add("answer" if label == "answer" else "question")
        else:
            entry = chapters.setdefault(source["path"], {"page": source, "words": []})
            if words and words.lower() not in (w.lower() for w in entry["words"]):
                entry["words"].append(words)
    # Articles are lookup pages made from the chapters; they are listed under See also.
    chapters = {p: e for p, e in chapters.items() if e["page"]["kind"] != "article"}
    if not chapters and not asked:
        return head + "No other page links here yet.\n"
    out = [head]
    if chapters:
        out.append(f"**{'Page' if len(chapters) == 1 else 'Pages'}** ({len(chapters)})\n\n")
        order = {p: i for i, p in enumerate(PAGE_ORDER)}
        for target in sorted(chapters, key=lambda p: order.get(p, 999)):
            entry = chapters[target]
            words = entry["words"][:4]
            via = (" — via " + ", ".join(f"*{w}*" for w in words)) if words else ""
            out.append(f"- [{entry['page']['title']}]({href(path, target)}){via}\n")
        out.append("\n")
    if asked:
        by_q = {q["path"]: q for q in questions}
        groups: dict[str, list[str]] = {}
        for target in asked:
            q = by_q.get(target)
            if not q:
                continue
            where = asked[target]["in"]
            note = "" if where == {"question"} else " (answer)" if where == {"answer"} else ""
            groups.setdefault(q["group"], []).append((q.get("n", 0), f"[{cell(q['title'])}]({href(path, target)}){note}"))
        total = sum(len(v) for v in groups.values())
        if total == 1:
            only_in = next(iter(asked.values()))["in"]
            q_head = "Question" if only_in == {"question"} else "Question and answer"
        else:
            q_head = "Questions and answers"
        out.append(f"**{q_head}** ({total})\n\n")
        items = []
        for group in SOURCE_ORDER:
            if group in groups:
                items.extend(text for _, text in sorted(groups[group], key=lambda t: t[0]))
        if items:
            out.append("- " + " · ".join(items) + "\n")
    return "".join(out)


def topic_where(article: dict, path: Path) -> list[str]:
    """Links to every chapter place a topic page is taught in, home first."""
    box = article["box"]
    places = [(e["chapter"], e["chapter_title"], e["anchor"]) for e in box["excerpts"]]
    for part, note, anchor, phrase in box.get("places", []):
        places.append((note["path"], note["title"], anchor))
    if not places:
        places.append((box["chapter"], box["chapter_title"], box["anchor"]))
    out = []
    for chapter, title, anchor in places:
        item = f"[{title}]({href(path, chapter)}{'#' + anchor if anchor else ''})"
        if item not in out:
            out.append(item)
    return out


def extra_article_blocks(article: dict) -> list[tuple[bool, str, str]]:
    """Render unified secondary boxes and merged chapter sections on a canonical article."""
    path = article["path"]
    blocks: list[tuple[bool, str, str]] = []
    for extra in article.get("extra_boxes") or []:
        blocks.append((True, "excerpt", copy_for_article("\n".join(extra["lines"]), extra["chapter"], path) + "\n\n"))
    for extra in article.get("extra_sections") or []:
        blocks.append((True, "excerpt", copy_for_article(extra["text"], extra["chapter"], path) + "\n\n"))
    if article["slug"] == "posterior-mean":
        source = BOOK / "chapters" / "bayes-01-foundations.qmd"
        chapter = WIKI / "notes" / "bayes-01-foundations.qmd"
        raw = source.read_text(encoding="utf-8")
        for anchor in ("def-posterior-point-summaries", "def-credible-region-constructions"):
            match = re.search(rf"(?ms)^::: \{{#{anchor} \.definition\}}.*?^:::$", raw)
            if not match:
                raise SystemExit(f"Missing {anchor} in {source}")
            prepared = prepare(match.group(), "../figures", page=chapter)
            blocks.append((True, "excerpt", copy_for_article(prepared, chapter, path) + "\n\n"))
        blocks.append((False, "figure", figure_md("part1-fig-01-credible-regions.png", path) + "\n\n"))
    return blocks


def part_link(part_name: str, from_path: Path) -> str:
    return f"[{part_name}]({href(from_path, WIKI / 'notes' / 'index.qmd')}#{slug(part_name)})"


def disambiguation_note(article: dict) -> str:
    """Hatnote only when another live page uses the same term.

    Prefix overlaps (Kernel vs Kernel density estimator) are different terms and
    get no note. A note appears only when the normalised titles are equal.
    """
    key = _norm_term(article.get("term") or "")
    if len(key) < 3:
        return ""
    others = [
        other
        for other in ARTICLES.values()
        if other["slug"] != article["slug"] and _norm_term(other.get("term") or "") == key
    ]
    if not others:
        return ""
    path = article["path"]
    bits = []
    for other in sorted(others, key=lambda item: item["term"].lower()):
        box = other.get("box") or {}
        chapter = box.get("chapter")
        where = f" in [{box['chapter_title']}]({href(path, chapter)})" if chapter is not None else ""
        bits.append(f"[{other['term']}]({href(path, other['path'])}){where}")
    noun = "another page" if len(bits) == 1 else "other pages"
    return "This term is also on " + noun + ": " + "; ".join(bits) + "."


def _canonical_lead_prefix(term: str) -> str:
    return f"**{term}**" if term.endswith((".", "?", "!")) else f"**{term}.**"


def _norm_term(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def _structural_opening(para: str) -> bool:
    stripped = para.lstrip()
    return (not stripped) or bool(
        re.match(r"^(?:\$\$|\\begin\{|:::|#|\||!|\d+[.)]\s|[-*+]\s|<)", stripped)
    )


def peel_framed_lead(term: str, text: str) -> tuple[str, str]:
    """Pull the first real sentence out as the opening, with the term in that sentence.

    A heading must not be the first thing on the page, and the term must not sit
    alone in the paragraph above that heading.
    """
    body = text.rstrip("\n")
    trail = text[len(body) :]
    parts = body.split("\n\n")
    article = {"term": term, "box": {}}
    for i, part in enumerate(parts):
        if _structural_opening(part):
            continue
        framed = frame_article_lead(article, part + "\n\n").rstrip("\n")
        first, sep, rest = framed.partition("\n\n")
        if sep and re.fullmatch(r"\*\*[^*]+\*\*\.?", first.strip()):
            framed = f"{first.strip()} {rest.lstrip()}"
        remainder = "\n\n".join(p for p in parts[:i] + parts[i + 1 :] if p.strip())
        if remainder:
            remainder += "\n\n"
        return framed + "\n\n", remainder + trail
    return _canonical_lead_prefix(term) + "\n\n", text


def frame_article_lead(article: dict, text: str) -> str:
    """Ensure every concept article clearly bolds its canonical title term in the opening lead."""
    lead_body = text.rstrip("\n")
    trail = text[len(lead_body) :]
    first_para, sep, rest = lead_body.partition("\n\n")
    stripped = first_para.lstrip()
    if not stripped:
        return text
    term = article["term"]
    prefix = _canonical_lead_prefix(term)

    # A heading before the prose used to sit under a paragraph that was only the
    # bold term. Fold the term into the first sentence after that heading.
    if re.match(r"^#", stripped):
        lead, rest = peel_framed_lead(term, text)
        return lead + rest

    # Blocks that open directly with display math, a table, an algorithm list,
    # or a callout receive an explicit bold lead-in paragraph before the block
    # so the page never opens without naming its term.
    if re.match(r"^(?:\$\$|\\begin\{|:::|\||!|\d+[.)]\s|[-*+]\s)", stripped):
        return f"{prefix}\n\n{first_para}{sep}{rest}{trail}"

    # If the paragraph already starts with a bold phrase matching the canonical title, keep it.
    existing_bolds = re.findall(r"\*\*([^*]+)\*\*", first_para)
    if existing_bolds:
        b0 = _norm_term(existing_bolds[0])
        nt = _norm_term(term)
        if b0 == nt or b0 == nt + "s" or nt == b0 + "s":
            return text
        # A synonym or sub-case is bolded inside the paragraph; prepend the canonical
        # bold title so the opening immediately ties the synonym to the page title.
        return f"{prefix} {first_para}{sep}{rest}{trail}"

    # Upgrade an exact italicised occurrence (*term*) to bold (**term**).
    it_pat = (
        re.escape(term.replace("–", " "))
        .replace(r"\ ", "[-– ]+")
        .replace(r"\-", "[-– ]?")
        .replace(r"\'", "['’]?")
    )
    rx_it = re.compile(rf"(?<!\*)\*({it_pat}(?:s|es)?)\*(?!\*)", re.I)
    m_it = rx_it.search(first_para)
    if m_it:
        new_para = f"{first_para[:m_it.start()]}**{m_it.group(1)}**{first_para[m_it.end():]}"
        return f"{new_para}{sep}{rest}{trail}"

    spans = [(m.start(), m.end()) for m in PROTECT.finditer(first_para)]
    segments: list[tuple[str, bool]] = []
    last = 0
    for start, end in spans:
        segments.append((first_para[last:start], False))
        segments.append((first_para[start:end], True))
        last = end
    segments.append((first_para[last:], False))

    if len(term.strip()) >= 2:
        cand = term.strip()
        pat = re.escape(cand.replace("–", " "))
        pat = pat.replace(r"\ ", "[-– ]+").replace(r"\-", "[-– ]?")
        pat = pat.replace(r"\'", "['’]?")
        if not ACRONYMS.match(cand) and cand[-1].isalpha() and not cand.endswith("s"):
            if cand.endswith("y") and len(cand) > 3 and cand[-2] not in "aeiou":
                pat = pat[:-1] + "(?:y|ies)"
            else:
                pat += "(?:s|es)?"
        flags = 0 if ACRONYMS.match(cand) else re.I
        rx = re.compile(rf"(?<![\w$–*-])(?:{pat})(?![\w$–*-])", flags)
        for i, (seg, is_prot) in enumerate(segments):
            if is_prot or not seg:
                continue
            m = rx.search(seg)
            if m:
                framed_seg = f"{seg[:m.start()]}**{m.group(0)}**{seg[m.end():]}"
                new_para = "".join(
                    framed_seg if idx == i else s for idx, (s, _) in enumerate(segments)
                )
                return f"{new_para}{sep}{rest}{trail}"

    # Handle inline-math letter tokens such as "$p$-value", "$K$-means", or "Student $t$ distribution".
    words = term.split()
    for wi, word in enumerate(words):
        if len(word) <= 2 and re.fullmatch(r"[A-Za-z0-9²]+", word):
            alt_words = [re.escape(w) for w in words]
            alt_words[wi] = rf"\${re.escape(word)}\$"
            sep_pat = "[-– ]+".join(alt_words)
            rx_math = re.compile(rf"(?<![\w*])({sep_pat}(?:s|es)?)(?![\w–*-])", re.I)
            m_math = rx_math.search(first_para)
            if m_math:
                new_para = f"{first_para[:m_math.start()]}**{m_math.group(1)}**{first_para[m_math.end():]}"
                return f"{new_para}{sep}{rest}{trail}"

    math_term = re.match(r"^([A-Za-z0-9²]+)[- ](.+)$", term)
    if math_term:
        sym, tail = math_term.groups()
        rx_prefix = re.compile(
            rf"(?<![\w*])(\${re.escape(sym)}\$[- ]{re.escape(tail)}(?:s|es)?)(?![\w–*-])",
            re.I,
        )
        m_prefix = rx_prefix.search(first_para)
        if m_prefix:
            new_para = f"{first_para[:m_prefix.start()]}**{m_prefix.group(1)}**{first_para[m_prefix.end():]}"
            return f"{new_para}{sep}{rest}{trail}"

    return f"{prefix} {first_para}{sep}{rest}{trail}"


def disambiguation_hatnote(article_slug: str) -> str:
    """Concise Wikipedia-style cross-links for articles with sibling meanings."""
    rows = getattr(topics, "HATNOTES", {}).get(article_slug)
    if not rows:
        return ""
    clauses: list[str] = []
    for prefix, target_rel, label in rows:
        base_rel = target_rel.split("#", 1)[0]
        target_file = (ARTICLE_DIR / base_rel).resolve()
        if not target_file.is_file() and not base_rel.endswith(".qmd"):
            raise SystemExit(f"topics.HATNOTES[{article_slug!r}]: invalid target {target_rel!r}")
        if prefix.endswith("see"):
            clauses.append(f"{prefix} [{label}]({target_rel})")
        else:
            clauses.append(f"{prefix}, see [{label}]({target_rel})")
    return "; ".join(clauses) + "."


def topic_blocks(article: dict) -> list[tuple[bool, str, str]]:
    """Hatnote, lead, and the chapter text of a heading's or a named topic's page."""
    path, box = article["path"], article["box"]
    excerpts = box["excerpts"]
    where = [re.sub(r"^\[(.*?)\]", r"[*\1*]", w) for w in topic_where(article, path)]
    for extra in article.get("extra_boxes") or []:
        w = f"[*{extra['chapter_title']}*]({href(path, extra['chapter'])}#{extra['anchor']})"
        if w not in where:
            where.append(w)
    noun = "Section" if box["kind"] == "section" else "Topic"
    p_link = part_link(box["part"], path)
    hat = f"{noun} of {where[0]}, part of {p_link}" if where else f"{noun}, part of {p_link}"
    if len(where) > 1:
        hat += " · Also in " + ", ".join(where[1:])
    card = article.get("card")
    if card:
        # A topic page that is also a distribution card gets the same
        # distribution-sheet clause article_blocks gives the other cards.
        hat += f" · Also on the [distribution sheet]({href(path, DIST_SHEET)}#{card['anchor']})"
    clash = disambiguation_note(article)
    if clash:
        hat += " · " + clash
    dis_note = disambiguation_hatnote(article["slug"])
    if dis_note:
        hat += "\n\n*" + dis_note + "*"
    blocks = [(False, "hatnote", "::: {.hatnote}\n" + hat + "\n:::\n\n")]
    if box["lead"]:
        blocks.append((True, "lead", box["lead"] + "\n\n"))
    single = len(excerpts) == 1 and not box["lead"]
    seen_heads = set()

    def main_link(e: dict) -> str:
        title, target, fragment = e["main"]
        return f"[{title}]({href(path, target)}{'#' + fragment if fragment else ''})"

    # Sections with a page of their own and no paragraph naming the topic are
    # listed together on one line, where the first of them would go.
    pointers = [main_link(e) for e in excerpts if not e["text"]]
    for e in excerpts:
        note = f"Main article: {main_link(e)}" if e.get("main") else ""
        if not e["text"]:
            if pointers:
                label = "Main article" if len(pointers) == 1 else "Main articles"
                blocks.append((False, "excerpt-head", f"::: {{.mainarticle}}\n{label}: {join_and(pointers)}\n:::\n\n"))
                pointers = []
            continue
        if not single:
            head = e["chapter_title"]
            ident = "in-" + slug(e["chapter"].stem + "-" + (e["anchor"] or "text"))
            if head in seen_heads:
                head = f"{head}, continued"
            seen_heads.add(head)
            blocks.append((False, "excerpt-head", f"## In *{head}* {{#{ident}}}\n\n" + (f"::: {{.mainarticle}}\n{note}\n:::\n\n" if note else "")))
        elif e.get("main"):
            blocks.append((False, "excerpt-head", f"::: {{.mainarticle}}\n{note}\n:::\n\n"))
        blocks.append((True, "excerpt", copy_for_article(e["text"], e["chapter"], path) + "\n\n"))
    blocks.extend(extra_article_blocks(article))
    return blocks


def article_blocks(article: dict) -> list[tuple[bool, str, str]]:
    """Hatnote, lead and statement of an article. Used in and See also come later."""
    path, box, card = article["path"], article["box"], article["card"]
    if box and box["kind"] in TOPIC_KINDS:
        return topic_blocks(article)
    hat = []
    if box:
        hat.append(
            f"{box['kind'].capitalize()} taught in "
            f"[*{box['chapter_title']}*]({href(path, box['chapter'])}#{box['anchor']}), part of {part_link(box['part'], path)}"
        )
    also_places: list[str] = []
    for extra in (article.get("extra_boxes") or []) + (article.get("extra_sections") or []):
        w = f"[*{extra['chapter_title']}*]({href(path, extra['chapter'])}#{extra['anchor']})"
        if (not box or extra["chapter"] != box["chapter"]) and w not in also_places:
            also_places.append(w)
    if also_places:
        hat.append("Also in " + ", ".join(also_places))
    if card:
        where = f"[distribution sheet]({href(path, DIST_SHEET)}#{card['anchor']})"
        hat.append(("Also on the " if box else "From the ") + where)
    clash = disambiguation_note(article)
    if clash:
        hat.append(clash)
    hat_body = " · ".join(hat)
    dis_note = disambiguation_hatnote(article["slug"])
    if dis_note:
        hat_body += "\n\n*" + dis_note + "*"
    blocks = [(False, "hatnote", "::: {.hatnote}\n" + hat_body + "\n:::\n\n")]

    if box:
        # The lead is the stored snippet when that is the box's whole first
        # paragraph; the rest of the box follows under its heading. When the
        # snippet stops short (before an equation, say), the whole box is the lead.
        lines = box["lines"]
        start = next((i for i, l in enumerate(lines) if l.strip()), len(lines))
        end = start
        while end < len(lines) and lines[end].strip() and not lines[end].lstrip().startswith(("$$", ":::", "#", "|", "!")):
            end += 1
        first = " ".join(l.strip() for l in lines[start:end])
        snippet = box["snippet"]
        if snippet and " ".join(snippet.split()) == " ".join(first.split()):
            blocks.append((True, "lead", copy_for_article(snippet, box["chapter"], path) + "\n\n"))
            rest = copy_for_article("\n".join(lines[end:]), box["chapter"], path)
            if rest.strip():
                blocks.append((False, "statement-head", f"## {KIND_HEADINGS[box['kind']]} {{#statement}}\n\n"))
                blocks.append((True, "statement", rest + "\n\n"))
        else:
            blocks.append((True, "lead", copy_for_article("\n".join(lines), box["chapter"], path) + "\n\n"))
    elif article.get("standalone"):
        blocks.append((False, "lead", f"The **{article['term']}**.\n\n"))
    else:
        blocks.append(
            (
                False,
                "lead",
                f"The **{card['name'].lower()} distribution**: "
                "parameters, support, probability function, mean and variance.\n\n",
            )
        )
    # The distribution card itself goes in the infobox.
    blocks.extend(extra_article_blocks(article))
    return blocks


def article_tail(article, links, forward, questions, by_topic) -> list[tuple[bool, str, str]]:
    path, box = article["path"], article["box"]
    home = article_home(article)
    by_q = {q["path"]: q for q in questions}
    lines = ["\n\n## Used in {#used-in}\n\n"]

    pages_seen: dict[Path, str] = {}
    asked: dict[Path, set] = {}
    for source, label, _ in links:
        if source["kind"] == "question":
            asked.setdefault(source["path"], set()).add(label)
        elif source["kind"] != "article" and source["path"] != home:
            pages_seen[source["path"]] = source["title"]
    if pages_seen:
        order = {p: i for i, p in enumerate(PAGE_ORDER)}
        items = [f"[{title}]({href(path, p)})" for p, title in sorted(pages_seen.items(), key=lambda kv: order.get(kv[0], 999))]
        lines.append("- **Also used in** " + " · ".join(items) + "\n")
    if asked:
        groups: dict[str, list] = {}
        for qpath, where in asked.items():
            q = by_q.get(qpath)
            if not q:
                continue
            note = " (answer)" if where == {"answer"} else ""
            groups.setdefault(q["group"], []).append((q.get("n", 0), f"[{cell(q['title'])}]({href(path, qpath)}){note}"))
        items = []
        for group in SOURCE_ORDER:
            if group in groups:
                items.extend(t for _, t in sorted(groups[group], key=lambda t: t[0]))
        use_label = "Question that uses it" if len(items) == 1 else "Questions that use it"
        lines.append(f"- **{use_label}** ({len(items)}) — " + " · ".join(items) + "\n")
    if box:
        n = len(by_topic.get(box["chapter"].name, []))
        if n == 1:
            lines.append(f"- [1 question on *{box['chapter_title']}*]({href(path, box['chapter'])}#questions-on-this-topic)\n")
        elif n > 1:
            lines.append(f"- [All {n} questions on *{box['chapter_title']}*]({href(path, box['chapter'])}#questions-on-this-topic)\n")

    # Neighbours: pages on the same idea elsewhere, articles this one links to,
    # articles that link here, then the chapter's other articles.
    article_paths = {a["path"]: a for a in ARTICLES.values()}
    near: list[dict] = [ARTICLES[r] for group in topics.RELATED if article["slug"] in group for r in group if r != article["slug"]]
    for p in forward:
        if p in article_paths and p != path:
            near.append(article_paths[p])
    for source, _, _ in links:
        if source["kind"] == "article" and source["path"] != path:
            near.append(article_paths[source["path"]])
    home_str = article_home_str(article)
    for other in ARTICLES.values():
        if other["path"] != path and article_home_str(other) == home_str:
            near.append(other)
    n_related = len({r for group in topics.RELATED if article["slug"] in group for r in group}) - (1 if any(article["slug"] in g for g in topics.RELATED) else 0)
    unique = list(dict.fromkeys(a["slug"] for a in near))[: max(8, n_related + 4)]
    see = ["\n\n## See also {#see-also}\n\n"]
    if unique:
        see.append(" · ".join(f"[{ARTICLES[s]['term']}]({href(path, ARTICLES[s]['path'])})" for s in unique) + "\n\n")
    see.append(f"[Glossary and index]({href(path, WIKI / 'reference' / 'glossary.qmd')})\n")
    return [(False, "used-in", "".join(lines)), (False, "see-also", "".join(see))]


def read_research_content(path: Path, allowed: set[str]) -> tuple[dict[str, str], dict[str, str]]:
    """Read canonical section keys and optional page-specific display headings.

    A heading such as ``Statistical use — Choosing a hyperparameter`` keeps the
    section's stable anchor and placement while giving readers a useful title.
    """
    researched: dict[str, str] = {}
    display_titles: dict[str, str] = {}
    raw = path.read_text(encoding="utf-8")
    for match in re.finditer(r"(?ms)^## ([^\n]+)\n(.*?)(?=^## |\Z)", raw):
        heading_spec, prose = match.group(1), tex_math.convert_tex_delimiters(match.group(2).strip())
        key, separator, title = heading_spec.partition(" — ")
        if key not in allowed or key in researched or not prose or (separator and not title.strip()):
            raise ValueError(f"{path}: unknown, repeated or empty section {heading_spec!r}")
        # \E, \Var, and \Cov are not KaTeX commands, so a raw copy is painted red.
        # The rest of the shorthand stays: \Pr is already a KaTeX operator, and
        # the page checks still look for the command as it was written.
        researched[key] = expand_macros(prose, only=frozenset({"E", "Var", "Cov"}))
        if separator:
            display_titles[key] = expand_macros(
                tex_math.convert_tex_delimiters(title.strip()),
                only=frozenset({"E", "Var", "Cov"}),
            )
    if not researched:
        raise ValueError(f"{path}: no sections")
    return researched, display_titles


_LEVEL_RANK = {"beginner": 0, "intermediate": 1, "advanced": 2}
_CHAPTER_ORDER: dict[Path, list[str]] = {}


def _primary_chapter(article: dict | None) -> Path | None:
    if not article:
        return None
    chapter = (article.get("box") or {}).get("chapter")
    if isinstance(chapter, Path):
        return chapter
    for extra in (article.get("extra_boxes") or []) + (article.get("extra_sections") or []):
        chapter = extra.get("chapter")
        if isinstance(chapter, Path):
            return chapter
    return None


DETEMPLATE_CHAPTERS = frozenset({"bayes-08-hierarchy", "bayes-09-linear-regression"})
DROPPED_CONNECTIONS: list[str] = []


def is_detemplated_article(article: dict | None) -> bool:
    chapter = _primary_chapter(article)
    return chapter is not None and chapter.stem in DETEMPLATE_CHAPTERS


def _connection_leads() -> dict[str, str]:
    leads: dict[str, str] = {}
    for slug_, info in ARTICLE_LEADS.items():
        desc = str(info.get("description") or "").strip().rstrip(".")
        if not desc:
            continue
        clause = desc[:1].upper() + desc[1:] + "."
        leads[f"{slug_}.qmd"] = clause
        leads[f"../articles/{slug_}.qmd"] = clause
    return leads


def _book_example_home_article(exm: str) -> dict | None:
    pattern = re.compile(rf"\{{#{re.escape(exm)}\b")
    for candidate in ARTICLES.values():
        box = candidate.get("box") or {}
        if box.get("anchor") == exm:
            return candidate
        for piece in box.get("excerpts") or []:
            if pattern.search(piece.get("text") or ""):
                return candidate
    return None


def _article_lead_with_citations(article: dict) -> str:
    box = article.get("box") or {}
    chunks = ["\n".join(box.get("lines") or [])]
    if not chunks[0].strip():
        chunks.extend(piece.get("text") or "" for piece in (box.get("excerpts") or []))
    seen_keys: set[str] = set()
    markers: list[str] = []
    cite_re = re.compile(
        r"\{\{cite:([a-z0-9_]+)\}\}\s*\((?:Ch\.|§|Thm\.|Prop\.|Def\.|p\.|pp\.|Glossary|Ex\.|Summary)[^)\n]*\)"
    )
    for chunk in chunks:
        for match in cite_re.finditer(chunk):
            key = match.group(1)
            if key not in seen_keys:
                seen_keys.add(key)
                markers.append(match.group(0))
    return article_lead(article) + "".join(markers)


def _teaching_chapters(article: dict) -> list[Path]:
    found: list[Path] = []
    primary = _primary_chapter(article)
    if primary is not None:
        found.append(primary)
    for extra in (article.get("extra_boxes") or []) + (article.get("extra_sections") or []):
        chapter = extra.get("chapter")
        if isinstance(chapter, Path) and chapter not in found:
            found.append(chapter)
    return found


def article_level(article: dict) -> str:
    """The level of the chapter that teaches the page, or the hub the page belongs to."""
    levels = []
    for chapter in _teaching_chapters(article):
        guide = chapter_guides.GUIDES.get(chapter.name)
        if guide:
            levels.append(guide["level"])
    if levels:
        return max(levels, key=lambda level: _LEVEL_RANK[level])
    if article["slug"] in topic_hubs.FUNDAMENTALS_ORDER or article.get("standalone") in {"Fundamentals", "History"}:
        return "beginner"
    return "intermediate"


def _articles_in_chapter(chapter: Path) -> list[str]:
    cached = _CHAPTER_ORDER.get(chapter)
    if cached is not None:
        return cached
    members = [slug_ for slug_, article in ARTICLES.items() if _primary_chapter(article) == chapter]
    text = ""
    try:
        source = chapter_source(chapter.name)
    except SystemExit:
        source = chapter if chapter.is_file() else None
    if source is not None and Path(source).is_file():
        text = Path(source).read_text(encoding="utf-8")

    def position(slug_: str) -> int:
        anchor = str((ARTICLES[slug_].get("box") or {}).get("anchor") or "")
        if not anchor or not text:
            return 10**9
        found = text.find(anchor)
        return found if found >= 0 else 10**9

    members.sort(key=lambda slug_: (position(slug_), ARTICLES[slug_]["term"].lower()))
    _CHAPTER_ORDER[chapter] = members
    return members


def study_sequence(slug_: str) -> list[str]:
    """Reading order already recorded for this page: the fundamentals path,
    otherwise its distribution group for a distribution page, otherwise the
    other articles in its chapter, otherwise its distribution group."""
    if slug_ in topic_hubs.FUNDAMENTALS_ORDER:
        return [slug for slug in topic_hubs.FUNDAMENTALS_ORDER if slug in ARTICLES]
    if topic_hubs.is_distribution_page(slug_, DISTRIBUTIONS):
        # A distribution page's primary listing is the Probability
        # distributions topic (see topic_hubs), so its reading order is its
        # distribution group — the same order the sidebar and the bottom
        # page navigation use — not the chapter that derives it.
        for _title, members in topic_hubs.distribution_groups(list(DISTRIBUTIONS.items())):
            if slug_ in members:
                return [slug for slug in members if slug in ARTICLES]
    article = ARTICLES.get(slug_)
    chapter = _primary_chapter(article)
    if chapter is not None:
        members = _articles_in_chapter(chapter)
        if len(members) > 1:
            return members
    for _title, members in topic_hubs.distribution_groups(list(DISTRIBUTIONS.items())):
        if slug_ in members:
            return [slug for slug in members if slug in ARTICLES]
    return [slug_] if slug_ in ARTICLES else []


def article_study_guide(article: dict) -> str:
    """Level, prerequisites, and previous/next, from the chapter guides and the existing orders."""
    path = article["path"]
    slug_ = article["slug"]
    lines = [f"[{article_level(article).capitalize()}]{{.level}}", "", "**What you need first.** "]
    need_links: list[str] = []
    if slug_ in topic_hubs.FUNDAMENTALS_ORDER:
        order = [slug for slug in topic_hubs.FUNDAMENTALS_ORDER if slug in ARTICLES]
        if slug_ in order and order.index(slug_):
            prev = ARTICLES[order[order.index(slug_) - 1]]
            need_links.append(f"[{prev['term']}]({href(path, prev['path'])})")
    chapters = _teaching_chapters(article)
    primary = chapters[0] if chapters else None
    if primary is not None and primary.name in chapter_guides.GUIDES:
        for name in chapter_guides.GUIDES[primary.name]["needs"]:
            target = WIKI / "notes" / name
            title = PAGE_TITLES.get(target) or name.removesuffix(".qmd").replace("-", " ")
            need_links.append(f"[{title}]({href(path, target)})")
    unique: list[str] = []
    for link in need_links:
        if link not in unique:
            unique.append(link)
    if unique:
        sentence = "Read " + join_and(unique) + "."
    else:
        sentence = "Nothing else on this path comes first."
    if topic_hubs.is_distribution_page(slug_, DISTRIBUTIONS):
        # The primary listing of a distribution page is the Probability
        # distributions topic; the chapter that derives it is named as
        # teaching context instead of as the page's home.
        topic_page = WIKI / "notes" / "probability-distributions.qmd"
        sentence += f" This page sits in [Probability distributions]({href(path, topic_page)})."
        taught: list[str] = []
        for chapter in chapters:
            title = PAGE_TITLES.get(chapter) or chapter.stem.replace("-", " ")
            link = f"[{title}]({href(path, chapter)})"
            if link not in taught:
                taught.append(link)
        if taught:
            sentence += f" It is taught in {join_and(taught)}."
    elif primary is not None:
        title = PAGE_TITLES.get(primary) or primary.stem.replace("-", " ")
        sentence += f" This page sits in [{title}]({href(path, primary)})."
    elif article.get("standalone"):
        target, frag = standalone_topic_target(article["standalone"])
        href_target = href(path, target) + (f"#{frag}" if frag else "")
        sentence += f" This page is part of [{article['standalone']}]({href_target})."
    lines.append(sentence)
    seq = study_sequence(slug_)
    if slug_ in seq and len(seq) > 1:
        index = seq.index(slug_)
        nav = []
        if index:
            other = ARTICLES[seq[index - 1]]
            nav.append(f"[‹ {other['term']}]({href(path, other['path'])}){{.qnav}}")
        if index + 1 < len(seq):
            other = ARTICLES[seq[index + 1]]
            nav.append(f"[{other['term']} ›]({href(path, other['path'])}){{.qnav}}")
        if nav:
            lines.extend(["", " ".join(nav)])
    return "::: {.chapter-guide}\n" + "\n".join(lines) + "\n:::\n\n"


def distribution_article_template(article: dict, blocks: list[tuple[bool, str, str]]) -> list[tuple[bool, str, str]]:
    """Apply the fixed distribution section order to copied source material."""
    facts = DISTRIBUTIONS[article["slug"]]
    path = article["path"]
    if article["slug"] == "poisson-distribution":
        blocks = [(is_content, label, body.replace(r"\theta", r"\lambda").replace("θ", "λ"))
                  for is_content, label, body in blocks]
    by_label: dict[str, list[str]] = {}
    for _, label, content in blocks:
        by_label.setdefault(label, []).append(content)

    def content(*labels: str) -> str:
        pieces = []
        for _, label, body in blocks:
            if label not in labels:
                continue
            if label == "excerpt-head":
                body = re.sub(r"\A## In [^\n]*\n(?:[ \t]*\n)?", "", body, count=1)
            elif label in {"statement-head", "properties-head", "examples-head", "figures-head", "see-also", "used-in"}:
                body = re.sub(r"^\s*## [^\n]+\n+", "", body)
            if label != "example-answer-open":
                body = re.sub(r"^## (?!#)", "### ", body, flags=re.M)
            if body.strip():
                pieces.append(body.strip())
        return "\n\n".join(pieces)

    out = [(False, "guide", article_study_guide(article)),
           (False, "hatnote", "".join(by_label.get("hatnote", [])))]
    research_file = WIKI / "research" / "content" / f"{article['slug']}.md"
    researched: dict[str, str] = {}
    display_titles: dict[str, str] = {}
    if research_file.is_file():
        allowed = {"Lead context", "Motivating example", "Intuition", "Definition", "Properties",
                   "Related distributions", "Statistical inference", "Generating random samples",
                   "Worked example", "Examples", "Common misconceptions", "Assumptions and limits",
                   "Connections", "History"}
        researched, display_titles = read_research_content(research_file, allowed)
    lead = article_lead(article) + source_lead_citations(blocks, include_math=True)
    if facts.get("lead_context"):
        lead += " " + facts["lead_context"]
    if researched.get("Lead context"):
        lead += " " + researched["Lead context"]
    out.append((True, "lead", lead + "\n\n"))
    out.append((False, "infobox", "".join(by_label.get("infobox", []))))
    probability = facts["pmf"] or facts["pdf"]
    if facts.get("definition_from_source"):
        definition = source_math_definition(article, blocks)
    elif probability:
        definition = (f"The {'probability mass function' if facts['pmf'] else 'probability density'} "
                      f"is {probability}, {facts['symbols']}.")
    else:
        definition = facts["symbols"].capitalize() + "."
    if facts.get("definition_note"):
        definition += "\n\n" + facts["definition_note"]
    copied = content("statement-head", "statement", "excerpt-head", "excerpt", "explanation")
    if copied:
        definition += "\n\n" + copied
    if researched.get("Definition"):
        definition += "\n\n" + researched["Definition"]
    relationships = []
    for relation in DISTRIBUTION_RELATIONSHIPS:
        if article["slug"] == relation["a"]:
            target, prose = relation["b"], relation["a_text"]
        elif article["slug"] == relation["b"]:
            target, prose = relation["a"], relation["b_text"]
        else:
            continue
        link = f"[{DISTRIBUTIONS[target]['name']} distribution]({href(path, ARTICLE_DIR / f'{target}.qmd')})"
        if facts.get("relationship_citation"):
            prose = re.sub(r"\{\{cite:[^}]+\}\}", facts["relationship_citation"], prose)
        relationships.append(prose.replace("{target}", link))
    result = facts.get("key_result", {})
    key_result = ""
    if result:
        key_result = f"### {result['title']}\n\n{result['statement']}\n\n{result['meaning']}"
        if result.get("proof") and 'title="Proof"' not in researched.get("Properties", ""):
            key_result += ('\n\n::: {.callout-note collapse="true" title="Proof"}\n::: {.proof}\n'
                           f"{result['proof']}\n:::\n:::")
    examples = "\n\n".join(filter(None, [try_it_callout(article), content("example-head", "example", "example-answer-open", "example-answer-close"), facts.get("worked_example", ""), researched.get("Examples", "")]))
    sections = (
        ("Motivating example", "motivating-example", researched.get("Motivating example", "")),
        ("Intuition", "intuition", researched.get("Intuition", "")),
        ("Definition", "definition", definition),
        ("Properties", "properties", "\n\n".join(filter(None, [key_result, facts.get("mode_explanation", ""), content("property-head", "property", "figures-head", "figure"), researched.get("Properties", "")]))),
        ("Related distributions", "related-distributions", "\n\n".join(filter(None, [*relationships, researched.get("Related distributions", "")]))),
        ("Statistical inference", "used-in", "\n\n".join(filter(None, [facts.get("statistical_use", ""), researched.get("Statistical inference", ""), content("used-in")]))),
        ("Generating random samples", "generating-random-samples", "\n\n".join(filter(None, [facts["sampling"], researched.get("Generating random samples", "")]))),
        ("Worked example", "worked-example", researched.get("Worked example", "")),
        ("Examples", "examples", examples),
        ("Common misconceptions", "common-misconceptions", researched.get("Common misconceptions", "")),
        ("Assumptions and limits", "assumptions-and-limits", researched.get("Assumptions and limits", "")),
        ("Connections", "connections", researched.get("Connections", "")),
        ("History", "history", "\n\n".join(filter(None, [facts["history"], researched.get("History", "")]))),
        ("See also", "see-also", content("see-also")),
    )
    for title, ident, body in sections:
        if body.strip():
            out.append((True, ident, f"\n\n## {display_titles.get(title, title)} {{#{ident}}}\n\n{body.strip()}\n\n"))
    return out


PROVED_RESULT_SLUGS: set[str] = set()


def try_it_callout(article: dict) -> str:
    spec = topics.LAB_FOR_TOPIC.get(article["slug"])
    if not spec:
        return ""
    lab_name, label, action = spec
    target = WIKI / "labs" / lab_name
    return f'::: {{.callout-tip title="Try it"}}\n[Open the {label} laboratory]({href(article["path"], target)}) to {action}.\n:::'


def article_lead(article: dict) -> str:
    """Use reviewed subject, agreement, field and gloss stored for this article."""
    info = ARTICLE_LEADS[article["slug"]]
    subject = f"{info['article']} " if info["article"] else ""
    return f"In {info['field']}, {subject}**{info['term']}** {info['verb']} {info['description'].strip(' .')}."


def glossary_keep_case(term: str) -> str:
    """Keep a leading k- name in its written case (k-anonymity, k-means)."""
    if re.match(r"^[Kk]-(?:anonymity|means)\b", term):
        return "k" + term[1:]
    return term


def glossary_plain_lead(article: dict) -> str:
    """One definitional sentence for a glossary cell, without the field wrapper."""
    info = ARTICLE_LEADS[article["slug"]]
    custom = str(info.get("glossary") or "").strip()
    if custom:
        return custom
    article_word = str(info.get("article") or "").strip()
    term = str(info["term"]).strip()
    verb = str(info["verb"]).strip()
    description = str(info["description"]).strip().rstrip(".")
    term = glossary_keep_case(term)
    if article_word:
        subject = article_word[:1].upper() + article_word[1:] + " " + term
    elif re.match(r"^k-", term):
        subject = term
    else:
        subject = term[:1].upper() + term[1:]
    return f"{subject} {verb} {description}."


# A definition cell must open with the definition itself. These openings
# mark a derivation step or a continuation of an argument, not a
# standalone definition (accessibility session 26, STA-969).
_CONNECTIVE_OPENINGS = frozenset(
    {
        "therefore", "thus", "hence", "so", "consequently", "accordingly",
        "however", "moreover", "furthermore", "with", "then",
        "multiply", "multiplying", "dividing", "drop", "dropping",
        "using", "applying", "substituting", "taking",
    }
)


def _opens_with_connective(text: str) -> bool:
    """True when text opens with a connective or an imperative derivation step."""
    words = re.findall(r"[A-Za-z']+", re.sub(r"[*_`]+", "", text.strip()))
    return bool(words) and words[0].lower() in _CONNECTIVE_OPENINGS


def _splice_equation(text: str, tex: str) -> str:
    """Inline a display equation where the prose points at it.

    "The adjusted $R^2$ is then the following." plus its equation becomes
    "The adjusted $R^2$ is then $R^2_{\\mathrm{adj}} = \\ldots$"; a colon
    ending or a mid-sentence verb takes the equation directly. No full
    stop is added: prose after the equation may complete the sentence.
    """
    tex = tex.strip()
    if tex.endswith("."):
        tex = tex[:-1].rstrip()  # the sentence's full stop, re-added after the closing $
    eq = f"${tex}$"
    cites = ""
    cite_match = re.search(r"(\s*\{\{cite:[^}]+\}\}(\s*\([^)]*\))?)+\s*$", text)
    if cite_match:
        cites = text[cite_match.start() :].strip()
        text = text[: cite_match.start()]
    text = re.sub(r"\s+the following\s*[.:]?$", "", text.rstrip(), flags=re.I)
    text = re.sub(r"\s+follows\s*[.:]?$", "", text, flags=re.I)
    out = f"{text} {eq}" if text else eq
    if cites:
        out = f"{out} {cites}"
    return out


_DEFINITION_CELL_CAP = 600


def definition_cell(lines: list[str]) -> str:
    """A complete standalone definition from a definition box's own lines.

    Sentences and the first display equation are taken whole, the equation
    inlined where the prose points at it, so the cell states the page's
    actual definition instead of a length-cut opening excerpt. Leading
    derivation steps (sentences opening with a connective or an
    imperative) are dropped when the definition itself follows. Returns
    "" when the box cannot yield a compliant cell; the caller then falls
    back to the reviewed plain lead.
    """
    tokens: list[tuple[str, str]] = []  # ("prose", sentence) | ("math", tex)
    prose: list[str] = []

    def flush_prose() -> None:
        if prose:
            tokens.extend(("prose", s) for s in _split_sentences(" ".join(prose)))
            prose.clear()

    i = 0
    while i < len(lines):
        stripped = lines[i].strip()
        if stripped.startswith("$$"):
            flush_prose()
            rest = stripped[2:]
            if "$$" in rest:
                tex = rest.split("$$", 1)[0]
                i += 1
            else:
                parts = [rest] if rest else []
                i += 1
                while i < len(lines) and "$$" not in lines[i]:
                    parts.append(lines[i].strip())
                    i += 1
                if i < len(lines):
                    parts.append(lines[i].split("$$", 1)[0].strip())
                    i += 1
                tex = " ".join(p for p in parts if p)
            tokens.append(("math", " ".join(tex.split())))
            continue
        if not stripped:
            i += 1
            continue
        if stripped.startswith((":::", "#", "|", "!")) or stripped.startswith("\\begin{") or _is_list_line(stripped):
            break
        prose.append(stripped)
        i += 1
    flush_prose()

    while len(tokens) > 1 and tokens[0][0] == "prose" and _opens_with_connective(tokens[0][1]):
        tokens.pop(0)

    out = ""
    saw_math = False
    for idx, (kind, value) in enumerate(tokens):
        if kind == "math":
            if saw_math:
                break
            if re.search(r"\\begin\{(align|align\*|multline|multline\*|eqnarray|gather)", value):
                break  # a multi-equation environment cannot inline into a cell
            saw_math = True
            out = _splice_equation(out, value)
            continue
        nxt = tokens[idx + 1] if idx + 1 < len(tokens) else None
        if saw_math and nxt and nxt[0] == "math" and not _cell_tail(value).endswith((".", "?", "!")):
            break  # a lead-in to a later equation, which the cell does not take
        if out and _cell_tail(out).endswith((".", "?", "!")) and len(out) + len(value) + 1 > _DEFINITION_CELL_CAP:
            break
        out = f"{out} {value}".strip() if out else value
    out = " ".join(out.split())
    tail = _cell_tail(out)
    if tail.endswith("$"):
        out = tail + "." + out[len(tail) :] if len(tail) < len(out) else out + "."
    if not out or len(out) > _DEFINITION_CELL_CAP + 200:
        return ""
    if glossary_cell_problems("definition", out):
        return ""
    return out


def glossary_cell_problems(kind: str, meaning: str) -> list[str]:
    """Ways a glossary Meaning cell fails the standalone-cell rules.

    Every cell must end a complete sentence: a trailing ellipsis, comma,
    semicolon or colon, or an unbalanced $...$, means the generator cut
    the source text mid-sentence. A definition cell must also open with
    the definition itself, not a connective or a derivation step, and
    must not point at an equation it does not contain. write_glossary
    fails the build when this returns anything, so a cut cell cannot
    regress silently (accessibility session 26, STA-969).
    """
    problems = []
    tail = _cell_tail(meaning)
    if not tail:
        return ["empty cell"]
    if tail.endswith("…"):
        problems.append("ends with an ellipsis (cut mid-sentence)")
    elif tail.endswith((",", ";", ":")):
        problems.append(f"ends with '{tail[-1]}' (cut mid-sentence)")
    elif not re.search(r"[.!?][\"')\]]*$", tail) and not tail.endswith("$"):
        problems.append("does not end with a complete sentence (cut mid-sentence)")
    if tail.count("$") % 2:
        problems.append("unbalanced $...$ math")
    if "definition" in kind:
        if _opens_with_connective(tail):
            problems.append("definition opens with a connective or derivation step, not the definition")
        if re.search(r"\b(the following|as follows)\s*[.:]?$", tail, flags=re.I):
            problems.append("definition points at an equation it does not contain")
    return problems


def glossary_question_meanings() -> dict[str, str]:
    """One-sentence definitions for question rows whose text would only repeat the question."""
    path = WIKI / "research" / "glossary-meanings.json"
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    meanings = data.get("questions", data) if isinstance(data, dict) else {}
    return {str(key): str(value).strip() for key, value in meanings.items() if str(value).strip()}


def _meaning_repeats_question(title: str, snippet: str) -> bool:
    def norm(text: str) -> str:
        return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()

    left, right = norm(title), norm(snippet)
    if not right:
        return True
    if right == left or right.endswith("?") or snippet.rstrip().endswith("?"):
        return True
    return left in right and len(right) <= len(left) + 12


def first_sentence(text: str) -> str:
    text = " ".join(text.split())
    for match in re.finditer(r"\.(?:\s|$)", text):
        if text[: match.start()].count("$") % 2 == 0:
            return text[: match.end()].strip()
    return text[:280].strip()


def source_lead_citations(blocks: list[tuple[bool, str, str]], include_math: bool = False) -> str:
    """Carry source citations onto the replacement lead when its prose is removed."""
    markers = []
    for _, label, body in blocks:
        if label == "lead" and (include_math or "$" not in body):
            markers.extend(re.findall(
                r"\{\{cite:[^}]+\}\}(?:\s*\((?:Ch\.|§|Thm\.|p\.|pp\.|Glossary|Ex\.|Summary)[^)\n]*\))?",
                body,
            ))
    return "".join(dict.fromkeys(markers))


def source_math_definition(article: dict, blocks: list[tuple[bool, str, str]]) -> str:
    """Keep source formulas in Definition while replacing the opening lead."""
    pieces = []
    for _, label, body in blocks:
        if label != "lead" or "$" not in body:
            continue
        body = re.sub(r"\A\s*\*\*[^*]+?\.\*\*\s*", "", body)
        body = re.sub(r"\*\*" + re.escape(article["term"]) + r"\*\*", article["term"], body, flags=re.I)
        pieces.append(body.strip())
    return "\n\n".join(pieces)


def source_plain_definition(article: dict, blocks: list[tuple[bool, str, str]]) -> str:
    """Keep explanatory source prose after replacing its framed opening sentence."""
    pieces = []
    for _, label, body in blocks:
        if label != "lead" or "$" in body:
            continue
        body = re.sub(r"\A\s*\*\*[^*]+?\.\*\*\s*", "", body.strip())
        body = re.sub(r"\*\*" + re.escape(article["term"]) + r"\*\*", article["term"], body, flags=re.I)
        if len(re.findall(r"\b\w+\b", body)) >= 8:
            pieces.append(body)
    return "\n\n".join(pieces)


def collapse_source_proofs(body: str) -> str:
    """Give a copied textbook proof one collapsible label."""
    def replacement(match: re.Match) -> str:
        proof = re.sub(r"\A\s*\*Proof\.\*\s*", "", match.group(1)).strip()
        return '::: {.callout-note collapse="true" title="Proof"}\n::: {.proof}\n' + proof + '\n:::\n:::'

    return re.sub(r"(?ms)^::: \{\.proof\}\s*\n(.*?)^:::$", replacement, body)


def theorem_article_template(article: dict, blocks: list[tuple[bool, str, str]]) -> list[tuple[bool, str, str]]:
    """Keep all result articles in one section order, omitting empty sections."""
    by_label: dict[str, list[str]] = {}
    for _, label, body in blocks:
        by_label.setdefault(label, []).append(body)

    def content(*labels: str) -> str:
        pieces = []
        for _, label, body in blocks:
            if label not in labels:
                continue
            if label == "excerpt-head":
                body = re.sub(r"\A## In [^\n]*\n(?:[ \t]*\n)?", "", body, count=1)
            elif label in {"statement-head", "properties-head", "examples-head", "figures-head", "see-also", "used-in"}:
                body = re.sub(r"^\s*## [^\n]+\n+", "", body)
            if label != "example-answer-open":
                body = re.sub(r"^## (?!#)", "### ", body, flags=re.M)
            if body.strip():
                pieces.append(body.strip())
        return "\n\n".join(pieces)

    box = article["box"]
    research_file = WIKI / "research" / "content" / f"{article['slug']}.md"
    researched: dict[str, str] = {}
    display_titles: dict[str, str] = {}
    if research_file.is_file():
        allowed = {"Lead context", "Motivating example", "Statement", "Intuition", "Key results",
                   "Proof", "Generalizations", "Related concepts", "Statistical use",
                   "Common misconceptions", "History", "Worked example"}
        researched, display_titles = read_research_content(research_file, allowed)
    depth = theorem_depth.RESULT_DEPTH.get(article["slug"], {})
    out = [(False, "guide", article_study_guide(article)),
           (False, "hatnote", "".join(by_label.get("hatnote", []))),
           (True, "lead", article_lead(article) + (" " + depth["context"] if depth else "")
            + (" " + researched["Lead context"] if researched.get("Lead context") else "") + "\n\n"),
           (False, "infobox", "".join(by_label.get("infobox", [])))]

    statement = content("lead", "lead-title", "statement-head", "statement", "excerpt-head", "excerpt")
    intuition = content("explanation", "figures-head", "figure")
    if depth.get("setup"):
        statement = depth["setup"] + "\n\n" + statement
    if researched.get("Statement"):
        statement += "\n\n" + researched["Statement"]
    if article["slug"] == "interior-dirichlet-mode":
        statement = statement.replace("Consequently,", "The $k$th coordinate of its joint mode is", 1)
        statement = statement.replace(r"\operatorname{mode}(P_k)", r"\widehat p_{k,\mathrm{joint\,MAP}}", 1)
    if depth.get("intuition"):
        intuition = depth["intuition"] + "\n\n" + intuition
    if researched.get("Intuition"):
        intuition = "\n\n".join(filter(None, [researched["Intuition"], intuition]))
    source_proof = re.search(r"::: \{\.proof\}\s*\n(.*?)\n:::" , statement, flags=re.S)
    if source_proof:
        statement = (statement[:source_proof.start()] + statement[source_proof.end():]).strip()
    else:
        source_proof = re.search(r"::: \{\.proof\}\s*\n(.*?)\n:::" , intuition, flags=re.S)
        if source_proof:
            intuition = (intuition[:source_proof.start()] + intuition[source_proof.end():]).strip()
    proof = theorem_depth.PROOFS.get(article["slug"], THEOREM_PROOFS.get(article["slug"], ""))
    if researched.get("Proof"):
        proof = researched["Proof"]
    if not proof and source_proof:
        proof = source_proof.group(1).strip()
        if "{{cite:" not in proof:
            proof += "\n\n{{cite:mccullagh_nelder1989}}"
    if proof:
        PROVED_RESULT_SLUGS.add(article["slug"])
        if not proof.startswith('::: {.callout-note collapse="true" title="Proof"}'):
            proof = re.sub(r"\A\s*\*Proof\.\*\s*", "", proof)
            proof = "::: {.callout-note collapse=\"true\" title=\"Proof\"}\n::: {.proof}\n" + proof + "\n:::\n:::"

    intuition_parts, misconception_parts = [], []
    for piece in re.split(r"(?=^### )", intuition, flags=re.M):
        if re.match(r"### .*\b(?:mistake|misconception|pitfall)\b", piece, flags=re.I):
            misconception_parts.append(piece.strip())
        elif piece.strip():
            intuition_parts.append(piece.strip())
    intuition = "\n\n".join(intuition_parts)

    uses = content("used-in")
    see_also = content("see-also")
    if uses and not depth and not researched:
        see_also += "\n\n<span id=\"used-in\"></span>\n\n**Further reading and use**\n\n" + uses
    examples = "\n\n".join(filter(None, [try_it_callout(article), content("example-head", "example", "example-answer-open", "example-answer-close")]))
    if depth.get("example"):
        examples += "\n\n" + depth["example"].replace(r"\n", "\n")
    if researched.get("Worked example"):
        examples += "\n\n" + researched["Worked example"]
    related = []
    for relation in theorem_depth.RELATIONSHIPS:
        if article["slug"] == relation["a"]:
            target, prose = relation["b"], relation["a_text"]
        elif article["slug"] == relation["b"]:
            target, prose = relation["a"], relation["b_text"]
        else:
            continue
        link = f"[{ARTICLE_LEADS[target]['term']}]({href(article['path'], ARTICLE_DIR / f'{target}.qmd')})"
        related.append(prose.replace("{target}", link))
    history = ARTICLE_HISTORIES.get(article["slug"], "")
    if depth.get("history"):
        history = "\n\n".join(filter(None, [history, depth["history"]]))
    if depth.get("history_add"):
        history = "\n\n".join(filter(None, [history, depth["history_add"]]))
    if researched.get("History"):
        history = "\n\n".join(filter(None, [history, researched["History"]]))

    sections = (
        ("Statement", "statement", statement),
        ("Motivating example", "motivating-example", researched.get("Motivating example", "")),
        ("Intuition", "intuition", intuition),
        ("Key results", "key-results", researched.get("Key results", "")),
        ("Proof", "proof", proof),
        ("Generalizations", "generalizations", "\n\n".join(filter(None, [content("property-head", "property"), researched.get("Generalizations", "")]))),
        ("Related concepts", "related-concepts", "\n\n".join(filter(None, [*related, researched.get("Related concepts", "")]))),
        ("Statistical use", "statistical-use", "\n\n".join(filter(None, [depth.get("use", ""), researched.get("Statistical use", ""), uses if depth or researched else ""]))),
        ("Common misconceptions", "common-misconceptions", "\n\n".join(filter(None, [*misconception_parts, researched.get("Common misconceptions", "")]))),
        ("History", "history", history),
        ("Examples", "examples", examples),
        ("See also", "see-also", see_also),
    )
    for title, ident, body in sections:
        if body.strip():
            if ident == "proof":
                out.append((True, ident, f"\n\n{body.strip()}\n\n"))
            else:
                out.append((True, ident, f"\n\n## {display_titles.get(title, title)} {{#{ident}}}\n\n{body.strip()}\n\n"))
    return out


def concept_article_template(article: dict, blocks: list[tuple[bool, str, str]]) -> list[tuple[bool, str, str]]:
    """Fixed definition/concept section order for every remaining article."""
    by_label: dict[str, list[str]] = {}
    for _, label, body in blocks:
        by_label.setdefault(label, []).append(body)

    def content(*labels: str) -> str:
        pieces = []
        for _, label, body in blocks:
            if label not in labels:
                continue
            if label == "excerpt-head":
                body = re.sub(r"\A## In [^\n]*\n(?:[ \t]*\n)?", "", body, count=1)
            elif label in {"statement-head", "properties-head", "examples-head", "figures-head", "see-also", "used-in"}:
                body = re.sub(r"^\s*## [^\n]+\n+", "", body)
            if label != "example-answer-open":
                body = re.sub(r"^## (?!#)", "### ", body, flags=re.M)
            body = collapse_source_proofs(body)
            if body.strip():
                pieces.append(body.strip())
        return "\n\n".join(pieces)

    out = [(False, "guide", article_study_guide(article)),
           (False, "hatnote", "".join(by_label.get("hatnote", []))),
           (True, "lead", article_lead(article) + source_lead_citations(blocks) + "\n\n"),
           (False, "infobox", "".join(by_label.get("infobox", [])))]
    definition = "\n\n".join(filter(None, [source_math_definition(article, blocks), source_plain_definition(article, blocks),
                                           content("statement-head", "statement", "excerpt-head", "excerpt")]))
    interpretation = content("explanation", "figures-head", "figure")
    uses = content("used-in")
    see_also = content("see-also")
    if uses:
        see_also += "\n\n<span id=\"used-in\"></span>\n\n**Further reading and use**\n\n" + uses
    examples = "\n\n".join(filter(None, [try_it_callout(article), content("example-head", "example", "example-answer-open", "example-answer-close")]))
    research_file = WIKI / "research" / "content" / f"{article['slug']}.md"
    if research_file.is_file():
        # Page-specific researched prose lives in its own source file so each
        # article can be committed and reverted independently. Existing copied
        # definitions, examples, figures, and citations remain in place.
        allowed = {"Lead context", "Motivating example", "Intuition", "Definition", "Interpretation", "Properties",
                   "Statistical use", "Worked example", "Common misconceptions", "Assumptions and limits",
                   "Connections", "Check yourself", "History"}
        researched, display_titles = read_research_content(research_file, allowed)
        out[2] = (True, "lead", article_lead(article) + source_lead_citations(blocks)
                  + " " + researched.get("Lead context", "") + "\n\n")
        connections_body = researched.get("Connections", "")
        if connections_body.strip() and is_detemplated_article(article):
            converted = connection_links.to_link_list(connections_body, _connection_leads())
            if converted is not None:
                if not converted:
                    DROPPED_CONNECTIONS.append(article["slug"])
                    connections_body = ""
                else:
                    connections_body = "\n".join(converted)
        ordered = (
            ("Motivating example", "motivating-example", researched.get("Motivating example", "")),
            ("Intuition", "intuition", researched.get("Intuition", "")),
            ("Definition", "definition", "\n\n".join(filter(None, [definition, researched.get("Definition", "")]))),
            ("Interpretation", "interpretation", "\n\n".join(filter(None, [researched.get("Interpretation", ""), interpretation]))),
            ("Properties", "properties", "\n\n".join(filter(None, [content("property-head", "property"), researched.get("Properties", "")]))),
            ("Statistical use", "statistical-use", researched.get("Statistical use", "")),
            ("Worked example", "worked-example", researched.get("Worked example", "")),
            ("Examples", "examples", examples),
            ("Common misconceptions", "common-misconceptions", researched.get("Common misconceptions", "")),
            ("Assumptions and limits", "assumptions-and-limits", researched.get("Assumptions and limits", "")),
            ("Connections", "connections", connections_body),
            ("Check yourself", "check-yourself", researched.get("Check yourself", "")),
            ("History", "history", "\n\n".join(filter(None, [ARTICLE_HISTORIES.get(article["slug"], ""), researched.get("History", "")]))),
            ("See also", "see-also", see_also),
        )
        for title, ident, body in ordered:
            if body.strip():
                out.append((True, ident, f"\n\n## {display_titles.get(title, title)} {{#{ident}}}\n\n{body.strip()}\n\n"))
        return out
    sections = (
        ("Definition", "definition", definition),
        ("Properties", "properties", content("property-head", "property")),
        ("Interpretation", "interpretation", interpretation),
        ("History", "history", ARTICLE_HISTORIES.get(article["slug"], "")),
        ("Examples", "examples", examples),
        ("See also", "see-also", see_also),
    )
    for title, ident, body in sections:
        if body.strip():
            out.append((True, ident, f"\n\n## {title} {{#{ident}}}\n\n{body.strip()}\n\n"))
    return out


def _html_href(from_qmd: Path, to_qmd: Path, fragment: str = "") -> str:
    rel = href(from_qmd, to_qmd)
    if rel.endswith(".qmd"):
        rel = rel[:-4] + ".html"
    return f"{rel}#{fragment}" if fragment else rel


def _article_group_label(article: dict) -> str:
    box = article.get("box")
    if article.get("standalone"):
        return "Definitions"
    if not box:
        return "Distributions"
    kind = box.get("kind") or ""
    if kind == "definition":
        return "Definitions"
    if kind in {"theorem", "proposition", "corollary", "remark"}:
        return "Theorems and results"
    return "Topics and sections"


def _distribution_topic_page() -> Path:
    return WIKI / "notes" / "probability-distributions.qmd"


def _fundamentals_topic_page() -> Path:
    return WIKI / "notes" / "fundamentals.qmd"


def render_topic_navbox(article: dict) -> str:
    """Bottom-of-page topic navigation box and Category/Part links for a concept article."""
    path = article["path"]
    box = article.get("box")
    home = article_home(article)
    on_distribution_topic = topic_hubs.is_distribution_page(article["slug"], DISTRIBUTIONS)
    if article.get("standalone"):
        topic_name = article["standalone"]
        topic_target, frag = standalone_topic_target(topic_name)
        hub_title = topic_name
        part_name = topic_name
        siblings = sorted(
            [a for a in ARTICLES.values() if a.get("standalone") == topic_name],
            key=lambda a: a["term"].lower(),
        )
        aria = topic_name
        head_title = f'<a href="{html_escape(_html_href(path, topic_target, frag))}">{html_escape(topic_name)}</a>'
        part_html = (
            f'<span class="navbox-part">Part: <a href="{html_escape(_html_href(path, topic_target, frag))}">'
            f"{html_escape(topic_name)}</a></span>"
        )
    elif box and not article.get("card"):
        hub_title = PAGE_TITLES.get(home, box.get("chapter_title") or home.stem)
        part_name = box.get("part") or PAGE_PART.get(home, "")
        home_str = article_home_str(article)
        siblings = sorted(
            [a for a in ARTICLES.values() if article_home_str(a) == home_str],
            key=lambda a: a["term"].lower(),
        )
        aria = f"Concepts in {hub_title}"
        head_title = f'Concepts in <a href="{html_escape(_html_href(path, home))}">{html_escape(hub_title)}</a>'
        part_html = (
            f'<span class="navbox-part">Part: <a href="{html_escape(_html_href(path, WIKI / "notes" / "index.qmd", slug(part_name)))}">'
            f"{html_escape(part_name)}</a></span>"
            if part_name
            else ""
        )
    else:
        # No box, or a distribution card: the navbox is the distribution
        # topic's, whatever chapter derives the page.
        hub_title = "Probability distributions"
        part_name = "Probability distributions"
        siblings = sorted(
            [a for a in ARTICLES.values() if a.get("card") is not None],
            key=lambda a: a["term"].lower(),
        )
        aria = "Probability distributions"
        head_title = f'<a href="{html_escape(_html_href(path, _distribution_topic_page()))}">Probability distributions</a>'
        part_html = (
            f'<span class="navbox-part">Part: <a href="{html_escape(_html_href(path, _distribution_topic_page()))}">'
            "Probability distributions</a></span>"
        )

    grouped: dict[str, list[dict]] = {
        "Definitions": [],
        "Theorems and results": [],
        "Topics and sections": [],
        "Distributions": [],
    }
    for item in siblings:
        grouped[_article_group_label(item)].append(item)
    active_groups = [(label, items) for label, items in grouped.items() if items]

    def fmt_item(item: dict) -> str:
        name = html_escape(item["term"])
        if item["slug"] == article["slug"]:
            return f'<strong class="navbox-current" aria-current="page">{name}</strong>'
        return f'<a href="{html_escape(_html_href(path, item["path"]))}">{name}</a>'

    rows_html: list[str] = []
    for label, items in active_groups:
        links_str = " · ".join(fmt_item(it) for it in items)
        if len(active_groups) == 1 and label == "Distributions":
            rows_html.append(f'      <div class="navbox-row navbox-row-single"><div class="navbox-links">{links_str}</div></div>')
        else:
            rows_html.append(
                f'      <div class="navbox-row"><span class="navbox-group">{html_escape(label)}</span>'
                f'<div class="navbox-links">{links_str}</div></div>'
            )

    open_attr = " open" if len(siblings) <= 12 else ""
    count_badge = f'<span class="navbox-count">({len(siblings)})</span>'
    if on_distribution_topic and not article.get("standalone"):
        part_html = (
            f'<span class="navbox-part">Part: <a href="{html_escape(_html_href(path, _distribution_topic_page()))}">'
            "Probability distributions</a></span>"
        )

    # Collect clean Category / Part hub links. The first link is the primary topic.
    cat_links: list[str] = []
    seen_cats: set[str] = set()

    def add_cat(label_txt: str, target_qmd: Path, frag: str = "") -> None:
        if not label_txt or label_txt in seen_cats:
            return
        seen_cats.add(label_txt)
        cat_links.append(f'<a href="{html_escape(_html_href(path, target_qmd, frag))}">{html_escape(label_txt)}</a>')

    if article.get("standalone"):
        topic_name = article["standalone"]
        target, frag = standalone_topic_target(topic_name)
        add_cat(topic_name, target, frag)
    elif on_distribution_topic:
        add_cat("Probability distributions", _distribution_topic_page())
        if box:
            if part_name:
                add_cat(part_name, WIKI / "notes" / "index.qmd", slug(part_name))
            add_cat(hub_title, home)
            for extra in (article.get("extra_boxes") or []) + (article.get("extra_sections") or []):
                ch_path = extra.get("chapter")
                if ch_path and ch_path != home:
                    ch_part = PAGE_PART.get(ch_path)
                    if ch_part:
                        add_cat(ch_part, WIKI / "notes" / "index.qmd", slug(ch_part))
                    add_cat(PAGE_TITLES.get(ch_path, extra.get("chapter_title") or ch_path.stem), ch_path)
            if article.get("card"):
                add_cat("Common distributions", DIST_SHEET)
        else:
            add_cat("Common distributions", DIST_SHEET)
            add_cat("Reference", WIKI / "reference" / "index.qmd")
    elif box:
        if part_name:
            add_cat(part_name, WIKI / "notes" / "index.qmd", slug(part_name))
        add_cat(hub_title, home)
        for extra in (article.get("extra_boxes") or []) + (article.get("extra_sections") or []):
            ch_path = extra.get("chapter")
            if ch_path and ch_path != home:
                ch_part = PAGE_PART.get(ch_path)
                if ch_part:
                    add_cat(ch_part, WIKI / "notes" / "index.qmd", slug(ch_part))
                add_cat(PAGE_TITLES.get(ch_path, extra.get("chapter_title") or ch_path.stem), ch_path)
        if article.get("card"):
            add_cat("Common distributions", DIST_SHEET)
    else:
        add_cat("Reference", WIKI / "reference" / "index.qmd")
        add_cat("Common distributions", DIST_SHEET)
    if article["slug"] in topic_hubs.FUNDAMENTALS_ORDER and not article.get("standalone"):
        add_cat("Fundamentals", _fundamentals_topic_page())

    cats_block = (
        '  <div class="wiki-categories" role="navigation" aria-label="Categories">\n'
        f'    <span class="cat-label">Categories:</span> {" · ".join(cat_links)}\n'
        "  </div>\n"
        if cat_links
        else ""
    )

    return (
        "\n\n```{=html}\n"
        f'<nav class="topic-navbox" aria-label="{html_escape(aria)}">\n'
        f"  <details class=\"navbox-details\"{open_attr}>\n"
        '    <summary class="navbox-header">\n'
        f'      <span class="navbox-title">{head_title} {count_badge}</span>\n'
        f"      {part_html}\n"
        "    </summary>\n"
        '    <div class="navbox-body">\n'
        + "\n".join(rows_html)
        + "\n    </div>\n"
        "  </details>\n"
        "</nav>\n"
        + cats_block
        + "```\n"
    )


def render_chapter_categories(page: dict) -> str:
    """Bottom Category/Part hub links on chapters and final-preparation pages."""
    path = page["path"]
    part_name = page.get("part") or ""
    if not part_name:
        return ""
    frag = "final-preparation" if page["kind"] == "final" else slug(part_name)
    topics_href = html_escape(_html_href(path, WIKI / "notes" / "index.qmd", frag))
    links = [f'<a href="{topics_href}">{html_escape(part_name)}</a>']
    if page["kind"] == "chapter":
        q_href = html_escape(_html_href(path, WIKI / "questions" / "by-topic.qmd", slug(part_name)))
        links.append(f'<a href="{q_href}">{html_escape(part_name)} questions</a>')
    return (
        "\n\n```{=html}\n"
        '<div class="wiki-categories" role="navigation" aria-label="Categories">\n'
        f'  <span class="cat-label">Categories:</span> {" · ".join(links)}\n'
        "</div>\n"
        "```\n"
    )


def _public_page_url(path: Path, wiki_root: Path = WIKI) -> str:
    rel = path.relative_to(wiki_root)
    if rel.suffix == ".qmd":
        rel = rel.with_suffix(".html")
    if rel.as_posix() == "index.html":
        return "https://www.statwiki.io/"
    return "https://www.statwiki.io/" + rel.as_posix()


def _bibtex_escape(text: str) -> str:
    text = text.replace("\\", "\\textbackslash{}")
    for ch in ("{", "}", "%", "&", "#", "_"):
        text = text.replace(ch, "\\" + ch)
    return text


def render_cite_this_page(path: Path, title: str, now: datetime | None = None, wiki_root: Path = WIKI) -> str:
    """Accessible ``Cite this page`` ``<details>`` disclosure with Brisbane date and BibTeX."""
    today = (now or datetime.now(BRISBANE_TZ)).astimezone(BRISBANE_TZ)
    date_human = f"{today.day} {today:%B %Y}"
    date_iso = f"{today:%Y-%m-%d}"
    url = _public_page_url(path, wiki_root=wiki_root)
    clean_title = " ".join(plain(title).split()) or path.stem
    bib_key = "statwiki_" + re.sub(r"[^a-z0-9]+", "_", path.stem.lower()).strip("_")
    plain_cite = f'{SITE_NAME} ({today.year}). "{clean_title}." {SITE_NAME}. Last updated {date_human}. {url}'
    bibtex = (
        f"@misc{{{bib_key},\n"
        f"  author = {{{{{SITE_NAME}}}}},\n"
        f"  title = {{{{{_bibtex_escape(clean_title)}}}}},\n"
        f"  year = {{{today.year}}},\n"
        f"  url = {{{url}}},\n"
        f"  urldate = {{{date_iso}}},\n"
        f"  note = {{{SITE_NAME}, last updated {date_human}}}\n"
        f"}}"
    )
    return (
        "\n\n```{=html}\n"
        '<details class="cite-this-page">\n'
        "  <summary>Cite this page</summary>\n"
        '  <div class="cite-body">\n'
        '    <div class="cite-entry">\n'
        '      <span class="cite-format">Plain text</span>\n'
        f'      <pre class="cite-code"><code>{html_escape(plain_cite)}</code></pre>\n'
        "    </div>\n"
        '    <div class="cite-entry">\n'
        '      <span class="cite-format">BibTeX</span>\n'
        f'      <pre class="cite-code"><code>{html_escape(bibtex)}</code></pre>\n'
        "    </div>\n"
        "  </div>\n"
        "</details>\n"
        "```\n"
    )


def render_distribution_navbox(article: dict) -> str:
    """Site-wide family navigation, independent of the chapter navbox."""
    path = article["path"]
    links = []
    for slug_, facts in DISTRIBUTIONS.items():
        name = html_escape(facts["name"])
        if slug_ == article["slug"]:
            links.append(f'<strong class="navbox-current" aria-current="page">{name}</strong>')
        else:
            target = ARTICLE_DIR / f"{slug_}.qmd"
            links.append(f'<a href="{html_escape(_html_href(path, target))}">{name}</a>')
    sheet = html_escape(_html_href(path, DIST_SHEET))
    return (
        "\n\n```{=html}\n"
        '<nav class="topic-navbox" aria-label="Probability distributions">\n'
        '<details class="navbox-details">\n'
        f'<summary class="navbox-header"><span class="navbox-title"><a href="{sheet}">Probability distributions</a> ({len(DISTRIBUTIONS)})</span></summary>\n'
        f'<div class="navbox-body"><div class="navbox-row navbox-row-single"><div class="navbox-links">{" · ".join(links)}</div></div></div>\n'
        '</details>\n</nav>\n```\n'
    )


def render_global_article_navbox(article: dict, title: str, members: list[dict]) -> str:
    """Site-wide result or inference navigation after the chapter navbox."""
    links = []
    for other in sorted(members, key=lambda a: a["term"].lower()):
        name = html_escape(other["term"])
        if other["slug"] == article["slug"]:
            links.append(f'<strong class="navbox-current" aria-current="page">{name}</strong>')
        else:
            links.append(f'<a href="{html_escape(_html_href(article["path"], other["path"]))}">{name}</a>')
    return (
        "\n\n```{=html}\n"
        f'<nav class="topic-navbox" aria-label="{html_escape(title)}">\n'
        '<details class="navbox-details">\n'
        f'<summary class="navbox-header"><span class="navbox-title">{html_escape(title)} ({len(members)})</span></summary>\n'
        f'<div class="navbox-body"><div class="navbox-row navbox-row-single"><div class="navbox-links">{" · ".join(links)}</div></div></div>\n'
        '</details>\n</nav>\n```\n'
    )


def attach_navboxes_and_cite_footers(pages: list[dict], article_by_path: dict[Path, dict]) -> None:
    """Attach topic navboxes, category links, and Cite this page disclosures to built pages."""
    now = datetime.now(BRISBANE_TZ)
    for page in pages:
        kind = page["kind"]
        if kind == "article":
            article = article_by_path.get(page["path"])
            if article is not None:
                page["blocks"].append((False, "navbox", render_topic_navbox(article)))
                if article["card"]:
                    page["blocks"].append((False, "navbox", render_distribution_navbox(article)))
                box = article["box"]
                if box and box["kind"] in {"theorem", "proposition", "corollary"} and box["part"] in {"Probability", "Stochastic processes"}:
                    results = [a for a in ARTICLES.values() if a["box"] and a["box"]["kind"] in {"theorem", "proposition", "corollary"}
                               and a["box"]["part"] in {"Probability", "Stochastic processes"}]
                    page["blocks"].append((False, "navbox", render_global_article_navbox(article, "Theorems in probability", results)))
                if box and box["part"] == "Statistical inference":
                    inference = [a for a in ARTICLES.values() if a["box"] and a["box"]["part"] == "Statistical inference"]
                    page["blocks"].append((False, "navbox", render_global_article_navbox(article, "Statistical inference", inference)))
            page["blocks"].append((False, "cite-page", render_cite_this_page(page["path"], page["title"], now=now)))
        elif kind in {"chapter", "final"}:
            cats = render_chapter_categories(page)
            if cats:
                page["blocks"].append((False, "categories", cats))
            page["blocks"].append((False, "cite-page", render_cite_this_page(page["path"], page["title"], now=now)))
        elif kind == "reference":
            page["blocks"].append((False, "cite-page", render_cite_this_page(page["path"], page["title"], now=now)))
        elif kind == "history":
            page["blocks"].append((False, "cite-page", render_cite_this_page(page["path"], page["title"], now=now)))


_CITE_FOOTER_RE = re.compile(
    r'\n*```\{=html\}\n<details class="cite-this-page">.*?</details>\n```\s*\Z',
    re.S,
)


def _title_from_frontmatter(text: str, fallback: str) -> str:
    m = re.search(r'^title:\s*"?(.*?)"?\s*$', text, re.M)
    return m.group(1).replace('\\"', '"') if m else fallback


def upsert_static_cite_footers(wiki_root: Path = WIKI, now: datetime | None = None) -> None:
    """Ensure overview, reference sheets, glossary, and laboratory pages end with Cite this page."""
    stamp = now or datetime.now(BRISBANE_TZ)
    targets = [
        wiki_root / "overview.qmd",
        wiki_root / "reference" / "index.qmd",
        wiki_root / "reference" / "distributions.qmd",
        wiki_root / "reference" / "notation.qmd",
        wiki_root / "reference" / "glossary.qmd",
        *sorted(p for p in (wiki_root / "labs").glob("*.qmd") if not p.name.startswith("_")),
    ]
    for path in targets:
        if not path.is_file():
            continue
        raw = path.read_text(encoding="utf-8")
        stripped = _CITE_FOOTER_RE.sub("", raw).rstrip()
        title = _title_from_frontmatter(stripped, path.stem)
        updated = stripped + render_cite_this_page(path, title, now=stamp, wiki_root=wiki_root)
        if updated != raw:
            path.write_text(updated, encoding="utf-8")


# ---------------------------------------------------------------------------
# Infoboxes, properties, examples and figures
#
# The hand-chosen lists live in article_extras.py. Everything shown is copied
# from the book, the booklets or the formula lookup; nothing is written anew.
# ---------------------------------------------------------------------------

from article_extras import (  # noqa: E402
    ARTICLE_HISTORIES, BOOK_EXAMPLES, CHAPTER_FIGURES, EXAMPLES, FIGURES,
    NOTES, PROPERTIES, THEOREM_INFO, THEOREM_PROOFS,
)

SELF_CHECKS = json.loads((WIKI / "research" / "self-checks.json").read_text(encoding="utf-8"))

KERNEL_ROWS: dict[str, str] = {}  # distribution slug -> "Main summaries" cell of the kernel table
CONJ_ROWS: list[dict] = []  # likelihood, prior, posterior cells, with the distributions they name
OPERATOR_SLUGS = {
    "Bin": "binomial-distribution",
    "Beta": "beta-distribution",
    "Multinomial": "multinomial-distribution",
    "Dirichlet": "dirichlet-distribution",
    "N": "normal-distribution",
    "InvGamma": "inverse-gamma-distribution",
    "Gamma": "gamma-distribution",
    "Poisson": "poisson-distribution",
}
# Shape-rate letters: the kernel table writes Beta(a,b); the distribution sheet writes Beta(alpha,beta).
GREEK_PARAMS = {"beta-distribution", "gamma-distribution", "inverse-gamma-distribution"}


def first_operator(cell_text: str) -> str | None:
    match = re.search(r"\\operatorname\{(\w+)\}", cell_text)
    return OPERATOR_SLUGS.get(match.group(1)) if match else None


def table_rows(text: str, header: str) -> list[list[str]]:
    """Cells of the pipe table whose header row starts with `header`."""
    lines = text.split("\n")
    start = next((i for i, l in enumerate(lines) if l.startswith(header)), None)
    if start is None:
        return []
    rows = []
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            break
        rows.append([c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]])
    return rows


def read_formula_tables(notes: dict) -> None:
    """The kernel table and the conjugate update map from the formula lookup."""
    note = next(n for n in notes.values() if n["kind"] == "reference")
    text = prepare(strip_first_heading(note["prose"]), "../figures")
    for name, _density, summaries in table_rows(text, "| Distribution | Density or mass function"):
        slug_ = first_operator(name)
        if slug_:
            KERNEL_ROWS[slug_] = summaries
    for likelihood, prior, posterior in table_rows(text, "| Likelihood | Prior | Posterior"):
        lik, pri = first_operator(likelihood), first_operator(prior)
        if lik and pri and "_n" not in likelihood:  # the regression row is not a single distribution
            CONJ_ROWS.append({"likelihood": likelihood, "prior": prior, "posterior": posterior, "lik": lik, "pri": pri})
    if not KERNEL_ROWS or not CONJ_ROWS:
        raise SystemExit("Could not read the kernel table or the conjugate map from the formula lookup")


def to_greek(tex: str) -> str:
    tex = re.sub(r"(?<![\\A-Za-z])a(?![A-Za-z])", r"\\alpha", tex)
    return re.sub(r"(?<![\\A-Za-z])b(?![A-Za-z])", r"\\beta", tex)


def short_caption(caption: str) -> str:
    """The first sentence of a figure caption, for an infobox."""
    out = ""
    for match in re.finditer(r"[.](\s|$)", caption):
        if caption[: match.start()].count("$") % 2 == 0:
            out = caption[: match.end()].strip()
            break
    return out or caption


def figure_md(file: str, page: Path, short: bool = False, credit: bool = True) -> str:
    info = FIGURE_INFO[file]
    caption = short_caption(info["caption"]) if short else info["caption"]
    attrs = _with_fig_alt("", file)
    if file == "prob-weibull-hazards.png" and page == ARTICLE_DIR / "weibull-distribution.qmd":
        caption = ("Weibull hazard rates at unit scale. The figure labels its shape β, "
                   "which is k on this page: values below one give a falling hazard, "
                   "one gives a constant hazard, and values above one give a rising hazard.")
        attrs = ('{fig-alt="Line plot of Weibull hazard against time at unit scale. '
                 'The plotted shape beta equals k in this article; beta 0.5 falls, beta 1 is flat, '
                 'and beta 2 and 3 rise."}')
    where = href(page, info["chapter"]) + (f"#{info['id']}" if info["id"] else "")
    source = f" *From [{info['chapter_title']}]({where}).*" if credit else ""
    caption = rebase_links(caption, info["chapter"], page)
    return f"![{caption}{source}]({href(page, WIKI / 'figures' / file)}){attrs}"


def png_size(path: Path) -> tuple[int, int]:
    """Width and height from a PNG header."""
    head = path.read_bytes()[:24]
    return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")


def kilobytes(path: Path) -> str:
    return f"{max(1, round(path.stat().st_size / 1024))} KB"


def write_file_pages() -> None:
    """One page per figure, as on Wikipedia: the image, what it shows, downloads, and where it is used."""
    figures_dir, files_dir = WIKI / "figures", WIKI / "files"
    files_dir.mkdir(exist_ok=True)
    usage: dict[str, list[tuple[str, Path]]] = {}
    alt_text: dict[str, str] = {}
    image = re.compile(r"!\[((?:[^\[\]]|\[[^\]]*\])*)\]\([^)\s]*figures/([^)\s/]+\.png)\)(?:\{[^}]*\})?")
    for folder in ("notes", "articles", "questions", "reference"):
        for page in sorted((WIKI / folder).rglob("*.qmd")):
            text = page.read_text(encoding="utf-8")
            found = image.findall(text)
            if not found:
                continue
            title = re.search(r'^title:\s*"?(.*?)"?\s*$', text, re.M)
            name = title.group(1).replace('\\"', '"') if title else page.stem
            for alt, png in found:
                alt_text.setdefault(png, alt)
                if (name, page) not in usage.setdefault(png, []):
                    usage[png].append((name, page))
    gallery: dict[str, list[str]] = {}
    # Chapter order, as in the sidebar; figures that no chapter shows come last.
    order = {png: i for i, png in enumerate(FIGURE_INFO)}
    for png, made in sorted(FIGURE_FILES.items(), key=lambda item: (order.get(item[0], len(order)), item[0])):
        path = files_dir / f"{Path(png).stem}.qmd"
        info = FIGURE_INFO.get(png)
        if info:
            caption = rebase_links(info["caption"], info["chapter"], path)
            home = f"[{info['chapter_title']}]({href(path, info['chapter'])}{'#' + info['id'] if info['id'] else ''})"
        else:
            caption = re.sub(r"\s*\*From \[.*$", "", alt_text.get(png, "")).strip()
            home = ""
        width, height = png_size(figures_dir / png)
        fig_alt = figure_alts.alt_for(png)
        alt_escaped = markdown_alt(fig_alt)
        desc_text = caption or fig_alt
        lines = [
            '::: {.file-page}',
            f'[![{caption}]({href(path, figures_dir / png)}){{fig-alt="{alt_escaped}"}}]({href(path, figures_dir / (made["full"] or png))})',
            "",
            f"*Size of this preview: {width} × {height} pixels. Select it to open the high-resolution file.*",
            ":::",
            "",
            "## Summary",
            "",
            f"**Description.** {desc_text}",
            "",
        ]
        if home:
            lines += [f"**Appears in.** {home}", ""]
        lines += [f"**Made by.** {made['how']}", "", "## Download", ""]
        if made["full"]:
            full_w, full_h = png_size(figures_dir / made["full"])
            lines.append(f"- [PNG, high resolution]({href(path, figures_dir / made['full'])}) ({full_w} × {full_h} pixels, {kilobytes(figures_dir / made['full'])})")
        lines.append(f"- [PNG, as shown on the wiki]({href(path, figures_dir / png)}) ({width} × {height} pixels, {kilobytes(figures_dir / png)})")
        pdf = figures_dir / made["pdf"]
        pages = f", {made['pages']} pages" if made["pages"] > 1 else ""
        lines.append(f"- [PDF, vector, prints at any size]({href(path, pdf)}) ({kilobytes(pdf)}{pages})")
        if made["source"]:
            kind = "TikZ source" if made["source"].endswith(".tex") else "Python script"
            lines.append(f"- [{kind}]({href(path, figures_dir / made['source'])}) (`{made['source']}`)")
        lines += ["", "## File usage", ""]
        used = usage.get(png, [])
        if used:
            lines.append(f"{'This page shows' if len(used) == 1 else f'These {len(used)} pages show'} the file:")
            lines.append("")
            lines += [f"- [{name}]({href(path, page)})" for name, page in sorted(used, key=lambda u: u[0].lower())]
        else:
            lines.append("No page shows this file yet.")
        write_qmd(path, f"File:{png}", "\n".join(lines) + "\n", description=f"Figure file · {info['chapter_title'] if info else SITE_NAME}")
        group = info["chapter_title"] if info else "Other figures"
        # An empty caption keeps a lone thumbnail from becoming a captioned figure.
        gallery.setdefault(group, []).append(
            f'[![]({href(files_dir / "index.qmd", figures_dir / png)}){{fig-alt="{alt_escaped}"}}]({href(files_dir / "index.qmd", path)})'
        )
    body = ["Select a figure to open its file page, with a larger view, a description, downloads, and the pages that use it.", ""]
    for group, thumbs in gallery.items():
        body += [f"## {group}", "", "::: {.file-gallery}", *thumbs, ":::", ""]
    write_qmd(files_dir / "index.qmd", "All figures", "\n".join(body), description="Every figure on the wiki")


def check_extras(qmap: dict) -> None:
    problems = []
    redirects = {slug(alias) for alias in [*topics.ALIASES, *SEE_ALSO]}
    for table, name in ((PROPERTIES, "PROPERTIES"), (EXAMPLES, "EXAMPLES"), (FIGURES, "FIGURES")):
        for slug_ in table:
            if slug_ not in ARTICLES:
                problems.append(f"{name}: no article {slug_}")
    for slug_, note_text in NOTES.items():
        if slug_ not in ARTICLES and slug_ not in RETIRED and slug_ not in redirects and slug_ not in MERGED_ARTICLES:
            problems.append(f"NOTES: no article {slug_}")
        elif slug_ in ARTICLES and note_text.strip():
            ARTICLES[slug_]["notes"] = expand_macros(note_text.strip())
    for slug_, results in PROPERTIES.items():
        problems += [f"PROPERTIES[{slug_}]: no article {r}" for r in results if r not in ARTICLES]
    for slug_, ids in EXAMPLES.items():
        for qid in ids:
            if qid not in qmap:
                problems.append(f"EXAMPLES[{slug_}]: no question {qid}")
            elif not qmap[qid].get("answer"):
                problems.append(f"EXAMPLES[{slug_}]: {qid} has no worked answer")
    for slug_, ids in SELF_CHECKS.items():
        if slug_ not in ARTICLES:
            problems.append(f"SELF_CHECKS: no article {slug_}")
        if len(ids) not in {2, 3}:
            problems.append(f"SELF_CHECKS[{slug_}]: expected 2–3 questions")
        if any(isinstance(item, dict) for item in ids):
            for item in ids:
                if not isinstance(item, dict) or not str(item.get("prompt", "")).strip() or not str(item.get("answer", "")).strip():
                    problems.append(f"SELF_CHECKS[{slug_}]: each inline question needs a prompt and an answer")
                elif "{{cite:" in item.get("answer", ""):
                    problems.append(f"SELF_CHECKS[{slug_}]: hidden answer contains a citation")
            continue
        if len(set(ids)) != len(ids):
            problems.append(f"SELF_CHECKS[{slug_}]: expected 2–3 distinct question IDs")
        for qid in ids:
            if qid not in qmap:
                problems.append(f"SELF_CHECKS[{slug_}]: no question {qid}")
            elif not qmap[qid].get("answer"):
                problems.append(f"SELF_CHECKS[{slug_}]: {qid} has no worked answer")
            if qid in EXAMPLES.get(slug_, []):
                problems.append(f"SELF_CHECKS[{slug_}]: {qid} duplicates an embedded example")
    for exm, slugs in BOOK_EXAMPLES.items():
        if exm not in BOOK_EXAMPLE_BOXES:
            problems.append(f"BOOK_EXAMPLES: no example box {exm}")
        problems += [f"BOOK_EXAMPLES[{exm}]: no article {s}" for s in slugs if s not in ARTICLES]
    for slug_, files in FIGURES.items():
        problems += [f"FIGURES[{slug_}]: no chapter figure {f}" for f in files if f not in FIGURE_INFO]
    for chapter, file in CHAPTER_FIGURES.items():
        if file not in FIGURE_INFO:
            problems.append(f"CHAPTER_FIGURES[{chapter}]: no chapter figure {file}")
    if problems:
        raise SystemExit("article_extras.py:\n  " + "\n  ".join(problems))


def self_check_section(article: dict, qmap: dict) -> str:
    """Show selected bank questions on the article with their answers folded away."""
    path = article["path"]
    parts = ["\n\n## Check yourself {#check-yourself}\n\nTry these questions before opening an answer.\n"]
    for n, qid in enumerate(SELF_CHECKS[article["slug"]], 1):
        if isinstance(qid, dict):
            title = qid.get("title") or f"Question {n}"
            parts.append(
                f"\n### {title} {{#self-check-{article['slug']}-{n}}}\n\n"
                f"{qid['prompt'].strip()}\n\n"
                f":::::::::: {{.statwiki-generated-check-answer}}\n\n"
                f":::::::: {{.callout-tip collapse=\"true\" title=\"Answer\"}}\n\n"
                f"{qid['answer'].strip()}\n\n::::::::\n\n::::::::::\n"
            )
            continue
        q = qmap[qid]
        body = demote_headings(copy_for_article(q["prepared_body"], q["path"], path))
        answer = demote_headings(copy_for_article(q["prepared_answer"], q["path"], path))
        parts.append(
            f"\n### {q['title']} {{#self-check-{qid}}}\n\n"
            f"[Question-bank page: {q['title']}]({href(path, q['path'])})\n\n"
            f"{body}\n\n"
            f":::::::::: {{.statwiki-generated-check-answer}}\n\n"
            f":::::::: {{.callout-tip collapse=\"true\" title=\"Answer\"}}\n\n"
            f"{answer}\n\n::::::::\n\n::::::::::\n"
        )
    return "".join(parts)


def article_sections(article: dict, qmap: dict) -> list[tuple[bool, str, str]]:
    """Notes, Properties, Examples and Figures, below an article's lead."""
    path, slug_ = article["path"], article["slug"]
    detemplate = is_detemplated_article(article)
    blocks: list[tuple[bool, str, str]] = []

    if article.get("notes"):
        blocks.append((True, "explanation", "\n\n" + article["notes"] + "\n\n"))

    results = PROPERTIES.get(slug_, [])
    if results:
        blocks.append((False, "properties-head", "\n\n## Properties {#properties}\n\n"))
        for r in results:
            other = ARTICLES[r]
            box = other["box"]
            if detemplate:
                blocks.append((False, "property-head", f"### {other['term']} {{#property-{r}}}\n\n"))
                blocks.append(
                    (
                        True,
                        "property",
                        f"{_article_lead_with_citations(other)}\n\n"
                        f"::: {{.mainarticle}}\nMain article: [{other['term']}]({href(path, other['path'])})\n:::\n\n",
                    )
                )
            else:
                blocks.append(
                    (
                        False,
                        "property-head",
                        f"### {other['term']} {{#property-{r}}}\n\n"
                        f"::: {{.mainarticle}}\nMain article: [{other['term']}]({href(path, other['path'])})\n:::\n\n",
                    )
                )
                blocks.append((True, "property", copy_for_article("\n".join(box["lines"]), box["chapter"], path) + "\n\n"))

    worked = [e for e, slugs in BOOK_EXAMPLES.items() if slug_ in slugs] + TOPIC_EXAMPLES.get(slug_, [])
    asked = EXAMPLES.get(slug_, [])
    if worked or asked:
        blocks.append((False, "examples-head", "\n\n## Examples {#examples}\n\n"))
    for exm in worked:
        box = BOOK_EXAMPLE_BOXES[exm]
        home_article = _book_example_home_article(exm) if detemplate else None
        if home_article is not None and home_article["slug"] != slug_:
            blocks.append((False, "example-head", f"### {box['title']} {{#example-{exm}}}\n\n"))
            blocks.append(
                (
                    True,
                    "example",
                    f"{_article_lead_with_citations(home_article)}\n\n"
                    f"::: {{.mainarticle}}\nMain article: [{home_article['term']}]({href(path, home_article['path'])})\n:::\n\n",
                )
            )
        else:
            blocks.append(
                (
                    False,
                    "example-head",
                    f"### {box['title']} {{#example-{exm}}}\n\n"
                    f"::: {{.mainarticle}}\nWorked example from [{box['chapter_title']}]({href(path, box['chapter'])}#{exm})\n:::\n\n",
                )
            )
            blocks.append((True, "example", demote_headings(copy_for_article("\n".join(box["lines"]), box["chapter"], path)) + "\n\n"))
    for qid in asked:
        q = qmap[qid]
        blocks.append(
            (
                False,
                "example-head",
                f"### {q['title']} {{#example-{qid}}}\n\n"
                f"::: {{.mainarticle}}\nQuestion page: [{q['title']}]({href(path, q['path'])})\n:::\n\n",
            )
        )
        blocks.append((True, "example", demote_headings(copy_for_article(q["prepared_body"], q["path"], path)) + "\n\n"))
        if detemplate:
            blocks.append((False, "example", f"[Worked answer]({href(path, q['path'])}#worked-answer)\n\n"))
        else:
            blocks.append((False, "example-answer-open", ":::::::: {.callout-tip collapse=\"true\" title=\"Worked answer\"}\n\n"))
            blocks.append((True, "example", demote_headings(copy_for_article(q["prepared_answer"], q["path"], path)) + "\n"))
            blocks.append((False, "example-answer-close", "\n::::::::\n\n"))

    # Distribution infoboxes show generated plots, so keep every source figure
    # in the article body. Other infoboxes still show their first source figure.
    extra = FIGURES.get(slug_, []) if slug_ in DISTRIBUTIONS else FIGURES.get(slug_, [])[1:]
    if extra:
        blocks.append((False, "figures-head", "\n\n## Figures {#figures}\n\n"))
        for file in extra:
            blocks.append((False, "figure", figure_md(file, path) + "\n\n"))
    return blocks


def infobox_md(title: str, rows: list[tuple[str, str]], image: str = "", note: str = "") -> str:
    lines = [":::: {.infobox}", "::: {.infobox-title}", title, ":::", ""]
    if image:
        lines += [image, ""]
    lines += ["| Fact | Value |", "|:--|:--|"]
    lines += [f"| {label} | {value} |" for label, value in rows if value and value.strip()]
    if note:
        lines += ["", f"::: {{.infobox-note}}\n{note}\n:::"]
    lines += ["::::", "", ""]
    return "\n".join(lines)


def article_infobox(article: dict, links: list, by_topic: dict) -> str:
    path, slug_, box, card = article["path"], article["slug"], article["box"], article["card"]
    rows: list[tuple[str, str]] = []
    note = ""
    if box and box["kind"] in {"theorem", "proposition", "corollary"} and not card:
        info = THEOREM_INFO.get(slug_, {})
        rows = [
            ("Field", box["part"]),
            ("Statement", "[Read statement](#statement)"),
            ("Conditions", info.get("conditions", "")),
            ("Generalizations", info.get("generalizations", "")),
            ("Named after", info.get("named_after", "")),
        ]
        figures = FIGURES.get(slug_, [])
        image = figure_md(figures[0], path, short=True) if figures else ""
        return infobox_md(article["term"], rows, image)
    if card:
        facts = DISTRIBUTIONS[slug_]
        rows.extend((label, facts[field]) for field, label in DISTRIBUTION_ROW_LABELS)
        note = f"From the [distribution comparison]({href(path, DIST_SHEET)}#{card['anchor']})."
    elif article.get("standalone"):
        topic_name = article["standalone"]
        target, frag = standalone_topic_target(topic_name)
        rows.append(("Topic", f"[{topic_name}]({href(path, target)}{'#' + frag if frag else ''})"))
    else:
        rows.append(("Type", box["kind"].capitalize()))
    if box and box["kind"] in TOPIC_KINDS:
        taught = list(topic_where(article, path))
        for extra in article.get("extra_boxes") or []:
            item = f"[{extra['chapter_title']}]({href(path, extra['chapter'])}#{extra['anchor']})"
            if item not in taught:
                taught.append(item)
        rows.append(("Taught in", " · ".join(taught)))
        chapters_seen = (
            [e["chapter"] for e in box["excerpts"]]
            + [n["path"] for _, n, _, _ in box.get("places", [])]
            + [extra["chapter"] for extra in article.get("extra_boxes") or []]
        )
        parts = list(dict.fromkeys([box["part"]] + [PAGE_PART.get(c, box["part"]) for c in chapters_seen]))
        rows.append(("Part", " · ".join(part_link(p, path) for p in parts)))
    elif box:
        taught = [f"[{box['chapter_title']}]({href(path, box['chapter'])}#{box['anchor']})"]
        extra_chaps = []
        for extra in (article.get("extra_boxes") or []) + (article.get("extra_sections") or []):
            item = f"[{extra['chapter_title']}]({href(path, extra['chapter'])}#{extra['anchor']})"
            if extra["chapter"] != box["chapter"] and item not in taught:
                taught.append(item)
            extra_chaps.append(extra["chapter"])
        rows.append(("Taught in", " · ".join(taught)))
        parts = list(dict.fromkeys([box["part"]] + [PAGE_PART.get(c, box["part"]) for c in extra_chaps if c in PAGE_PART]))
        rows.append(("Part", " · ".join(part_link(p, path) for p in parts)))
    elif article.get("standalone"):
        topic_name = article["standalone"]
        target, frag = standalone_topic_target(topic_name)
        rows.append(("Listed on", f"[{topic_name}]({href(path, target)}{'#' + frag if frag else ''})"))
    else:
        rows.append(("Listed on", f"[Distribution sheet]({href(path, DIST_SHEET)}#{card['anchor']})"))
    related_peers = list(
        dict.fromkeys(
            r for group in topics.RELATED if slug_ in group for r in group if r != slug_ and r in ARTICLES
        )
    )[:4]
    if related_peers:
        rows.append(
            (
                "Related",
                " · ".join(f"[{ARTICLES[r]['term']}]({href(path, ARTICLES[r]['path'])})" for r in related_peers),
            )
        )
    n_props = len(PROPERTIES.get(slug_, []))
    n_examples = len(EXAMPLES.get(slug_, [])) + sum(1 for s in BOOK_EXAMPLES.values() if slug_ in s) + len(TOPIC_EXAMPLES.get(slug_, []))
    research_file = WIKI / "research" / "content" / f"{slug_}.md"
    has_research_example = research_file.is_file() and "## Worked example\n" in research_file.read_text(encoding="utf-8")
    n_examples += int(has_research_example)
    n_questions = len({source["path"] for source, _, _ in links if source["kind"] == "question"})
    if n_props:
        rows.append(("Property" if n_props == 1 else "Properties", f"[{n_props}](#properties)"))
    if n_examples:
        rows.append(("Worked example" if n_examples == 1 else "Worked examples",
                     f"[{n_examples}](#{'worked-example' if has_research_example else 'examples'})"))
    if n_questions:
        rows.append(("Question using it" if n_questions == 1 else "Questions using it", f"[{n_questions}](#used-in)"))
    figures = FIGURES.get(slug_, [])
    if card:
        plot_dir = WIKI / "reference" / "plots"
        spec = DISTRIBUTIONS[slug_]["plot"]
        views = spec.get("views", [])
        shape = "simplex" if spec.get("scipy") in {"dirichlet3", "multinomial3"} else (
            "two-dimensional contour" if spec.get("scipy") == "mvnorm2" else "one-dimensional"
        )
        plots = []
        for kind in views:
            chart = "PMF" if facts["kind"] == "discrete" and kind == "pdf" else kind.upper()
            caption = f"{card['name']} {chart}" if shape != "one-dimensional" else chart
            measure = "probability mass" if chart == "PMF" else "probability density" if chart == "PDF" else "cumulative probability"
            plots.append(
                f"![{caption} ({spec['parameters']})]({href(path, plot_dir / f'{slug_}-{kind}.png')})"
                f'{{fig-alt="{shape} {measure} plot for the {card["name"]} distribution with parameters {spec["parameters"]}; the chart shows values across the support"}}'
            )
        image = "\n\n".join(plots)
    else:
        image = figure_md(figures[0], path, short=True) if figures else ""
    return infobox_md(article["term"], rows, image, note)


def chapter_infobox(note: dict, part: str, siblings: list[dict], own: list[dict], own_articles: list[dict]) -> str:
    path = note["path"]
    i = next(k for k, n in enumerate(siblings) if n["path"] == path)
    level = chapter_guides.GUIDES[path.name]["level"].capitalize()
    rows = [("Part", part_link(part, path)), ("Level", level), ("Chapter", f"{i + 1} of {len(siblings)} in this part")]
    if i > 0:
        rows.append(("Previous", f"[{siblings[i - 1]['title']}]({href(path, siblings[i - 1]['path'])})"))
    if i + 1 < len(siblings):
        rows.append(("Next", f"[{siblings[i + 1]['title']}]({href(path, siblings[i + 1]['path'])})"))
    if own:
        rows.append(("Question" if len(own) == 1 else "Questions", f"[{len(own)}](#questions-on-this-topic)"))
    defs = [a for a in own_articles if a["box"]["kind"] == "definition"]
    results = [a for a in own_articles if a["box"]["kind"] in {"theorem", "proposition", "corollary"}]
    if defs:
        rows.append(("Definition" if len(defs) == 1 else "Definitions", " · ".join(f"[{a['term']}]({href(path, a['path'])})" for a in defs)))
    if results:
        rows.append(("Result" if len(results) == 1 else "Results", " · ".join(f"[{a['term']}]({href(path, a['path'])})" for a in results)))
    seen = CHAPTER_FIGURES_SEEN.get(path, [])
    if seen:
        n_figs = len(dict.fromkeys(seen))
        rows.append(("Figure" if n_figs == 1 else "Figures", str(n_figs)))
    lead = CHAPTER_FIGURES.get(path.name) or (seen[0] if seen else "")
    image = figure_md(lead, path, short=True, credit=False) if lead else ""
    return infobox_md(note["title"], rows, image)


CHECK_GAPS: list[str] = []
_CALLOUT_OPEN = re.compile(
    r"(?m)^(:{3,})[ \t]*\{[^\n]*\bcallout\b[^\n]*\}[ \t]*$"
    r"|^(:{10}) \{\.statwiki-generated-check-answer\}$"
)


def _callout_key(body: str) -> str:
    body = re.sub(r"\{\{cite:[^}]+\}\}", "", body)
    return re.sub(r"\s+", " ", body).strip().lower()


def _question_ids(text: str) -> set[str]:
    ids = set(re.findall(r"questions/([\w-]+)\.qmd", text))
    ids.update(re.findall(r"\{#(?:self-check|example)-([\w-]+)\}", text))
    return ids


def _iter_callouts(text: str):
    pos = 0
    while True:
        match = _CALLOUT_OPEN.search(text, pos)
        if not match:
            if pos < len(text):
                yield ("text", text[pos:])
            break
        if match.start() > pos:
            yield ("text", text[pos : match.start()])
        fence = match.group(1) or match.group(2)
        close = re.search(rf"(?m)^{re.escape(fence)}[ \t]*$", text[match.end() :])
        if not close:
            yield ("text", text[match.start() :])
            break
        end = match.end() + close.end()
        body = text[match.end() : match.end() + close.start()]
        if match.group(2):
            # Only this generated wrapper is atomic: dedupe the original
            # inner answer, but keep/drop/park its provenance with it.
            inner = list(_iter_callouts(body.strip()))
            if len(inner) != 1 or inner[0][0] != "callout":
                yield ("text", text[match.start() : end])
                pos = end
                continue
            body = inner[0][2]
        yield ("callout", text[match.start() : end], body)
        pos = end


def _strip_duplicate_callouts(text: str, seen: set[str], also_drop: set[str] | None = None) -> str:
    drop = seen if also_drop is None else seen | also_drop
    parts: list[str] = []
    for item in _iter_callouts(text):
        if item[0] == "text":
            parts.append(item[1])
            continue
        key = _callout_key(item[2])
        if len(key) >= 80 and key in drop:
            continue
        if len(key) >= 80 and key not in (also_drop or ()):
            seen.add(key)
        parts.append(item[1])
    return "".join(parts)


def _split_h3(text: str) -> tuple[str, list[str]]:
    headings: list[tuple[int, int]] = []
    offset = 0
    for item in _iter_callouts(text):
        # An answer's own headings are not new practice questions. Keep just
        # the named generated wrapper atomic; authored blocks keep their split.
        if not item[1].startswith(":::::::::: {.statwiki-generated-check-answer}\n"):
            headings.extend((offset + m.start(), offset + m.end())
                            for m in re.finditer(r"(?m)^### [^\n]*$", item[1]))
        offset += len(item[1])
    if not headings:
        return text, []
    return text[:headings[0][0]], [
        text[start:end] + "\n" + text[end:headings[i + 1][0] if i + 1 < len(headings) else len(text)]
        for i, (start, end) in enumerate(headings)
    ]


_PROMPT_LINE = re.compile(r"^(?:\*\*\d+\.\*\*|\d+\. )")


def _split_prompts(text: str) -> tuple[str, list[str]]:
    """Split a Check yourself block into the questions it actually asks.

    Some notes use a third-level heading, some a numbered line. A numbered
    line inside an answer stays with that answer.
    """
    intro, sections = _split_h3(text)
    if sections:
        return intro, sections
    lines = text.split("\n")
    depth = 0
    fence = ""
    intro_lines: list[str] = []
    buf: list[str] = []
    chunks: list[str] = []
    started = False
    for line in lines:
        if depth:
            buf.append(line)
            if re.fullmatch(rf"{re.escape(fence)}[ \t]*", line):
                depth -= 1
            continue
        opener = re.match(r"^(:{3,})[ \t]*\{", line)
        if opener:
            fence = opener.group(1)
            depth = 1
            buf.append(line)
            continue
        if _PROMPT_LINE.match(line):
            if started:
                chunks.append("\n".join(buf))
            else:
                intro_lines = buf
                started = True
            buf = [line]
            continue
        buf.append(line)
    if not started:
        return text, []
    chunks.append("\n".join(buf))
    return "\n".join(intro_lines), chunks


def _count_checks(text: str) -> int:
    headings = len(re.findall(r"(?m)^### ", text))
    if headings:
        return headings
    numbered = len(re.findall(r"(?m)^(?:\*\*\d+\.\*\*|\d+\. )", text))
    if numbered:
        return numbered
    return len(re.findall(r'title="Answer"', text))


def _render_bank_check(article: dict, question: dict) -> str:
    path = article["path"]
    body = demote_headings(copy_for_article(question["prepared_body"], question["path"], path))
    answer = demote_headings(copy_for_article(question["prepared_answer"], question["path"], path))
    return (
        f"\n### {question['title']} {{#self-check-{question['id']}}}\n\n"
        f"[Question-bank page: {question['title']}]({href(path, question['path'])})\n\n"
        f"{body}\n\n"
        f":::::::::: {{.statwiki-generated-check-answer}}\n\n"
        f":::::::: {{.callout-tip collapse=\"true\" title=\"Answer\"}}\n\n"
        f"{answer}\n\n::::::::\n\n::::::::::\n"
    )


def _chapter_questions(article: dict, qmap: dict, used: set[str]) -> list[dict]:
    chapter = (article.get("box") or {}).get("chapter")
    if not isinstance(chapter, Path):
        return []
    found = []
    for qid, question in qmap.items():
        if qid in used or not str(question.get("prepared_answer") or "").strip():
            continue
        home = question.get("notes_path") or (question.get("topic_note") or {}).get("path")
        if home == chapter:
            found.append(question)
    found.sort(key=lambda question: question["id"])
    return found


def balance_check_yourself(article: dict, blocks: list[tuple[bool, str, str]], qmap: dict) -> list[tuple[bool, str, str]]:
    """Show a bank question once, and keep two Check yourself questions when the bank has them."""
    example_ids = set(EXAMPLES.get(article["slug"], []))
    for _, label, text in blocks:
        if label.startswith("example") or label in {"worked-example", "examples"}:
            example_ids |= _question_ids(text)
    def _preferred(label: str) -> bool:
        return label == "check-yourself" or label.startswith("example") or label in {"worked-example", "examples"}

    preferred_keys: set[str] = set()
    for _, label, text in blocks:
        if not _preferred(label):
            continue
        for item in _iter_callouts(text):
            if item[0] != "callout":
                continue
            key = _callout_key(item[2])
            if len(key) >= 80:
                preferred_keys.add(key)
    seen: set[str] = set()
    rewritten: list[tuple[bool, str, str]] = []
    parked: list[tuple[set[str], str]] = []
    for is_content, label, text in blocks:
        if label != "check-yourself":
            # A repeated answer stays with the exercise. An earlier copy, in
            # History for example, is the one that goes.
            extra = None if _preferred(label) else preferred_keys
            rewritten.append((is_content, label, _strip_duplicate_callouts(text, seen, extra)))
            continue
        intro, sections = _split_prompts(text)
        if not sections:
            cleaned = _strip_duplicate_callouts(text, seen).strip()
            if cleaned and _count_checks(cleaned):
                rewritten.append((is_content, label, cleaned + "\n"))
            continue
        kept: list[str] = []
        for section in sections:
            ids = _question_ids(section)
            callouts = [item for item in _iter_callouts(section) if item[0] == "callout"]
            keys = [_callout_key(item[2]) for item in callouts]
            repeated = any(len(key) >= 80 and key in seen for key in keys)
            if ids & example_ids or repeated:
                if ids & example_ids and not repeated and not is_detemplated_article(article):
                    for item in callouts:
                        parked.append((ids, item[1]))
                continue
            for key in keys:
                if len(key) >= 80:
                    seen.add(key)
            kept.append(section.strip() + "\n")
        intro = _strip_duplicate_callouts(intro, seen)
        if kept:
            rewritten.append((is_content, label, intro.rstrip() + "\n\n" + "\n".join(kept) + "\n"))
        elif _count_checks(intro):
            rewritten.append((is_content, label, intro))
    blocks = rewritten
    for ids, callout in parked:
        inner = callout.strip()
        comparison = inner
        if inner.startswith(":::::::::: {.statwiki-generated-check-answer}\n"):
            comparison = inner.split("\n", 1)[1].rsplit("\n", 1)[0].strip()
        key = _callout_key(comparison)
        placed = False
        for index, (flag, label, text) in enumerate(blocks):
            if not (label.startswith("example") or label in {"worked-example", "examples"}):
                continue
            if not (_question_ids(text) & ids):
                continue
            if key and key in _callout_key(text):
                placed = True
                break
            blocks[index] = (flag, label, text.rstrip() + "\n\n" + inner + "\n")
            placed = True
            break
        if not placed and inner:
            blocks.append((True, "check-yourself", "\n\n## Check yourself {#check-yourself}\n\n" + inner + "\n"))
    count = 0
    last = None
    for index, (_, label, text) in enumerate(blocks):
        if label != "check-yourself":
            continue
        count += _count_checks(text)
        last = index
    if count >= 2:
        return blocks
    used: set[str] = set()
    for _, _, text in blocks:
        used |= _question_ids(text)
    need = 2 - count
    choices = _chapter_questions(article, qmap, used)
    if len(choices) < need:
        CHECK_GAPS.append(article["slug"])
        return blocks
    extra = "".join(_render_bank_check(article, question) for question in choices[:need])
    if last is None:
        section = (
            "\n\n## Check yourself {#check-yourself}\n\n"
            "Try these questions before opening an answer.\n"
            + extra
        )
        at = next((i for i, (_, label, _) in enumerate(blocks) if label in {"history", "see-also"}), len(blocks))
        blocks.insert(at, (True, "check-yourself", section))
    else:
        is_content, label, text = blocks[last]
        blocks[last] = (is_content, label, text.rstrip() + "\n" + extra + "\n")
    return blocks


def write_check_gaps(slugs: list[str]) -> None:
    """Record articles that have no chapter question to use as a check."""
    path = WIKI / "research" / "todo.md"
    raw = path.read_bytes()
    newline = "\r\n" if b"\r\n" in raw else "\n"
    text = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    start, end = "<!-- check-yourself-gaps:start -->", "<!-- check-yourself-gaps:end -->"
    if start in text and end in text:
        text = text[: text.index(start)] + text[text.index(end) + len(end) :]
        text = re.sub(r"\n{3,}", "\n\n", text)
    names = sorted(set(slugs))
    if names:
        body = "\n".join(
            [
                start,
                "## Articles with no Check yourself section",
                "",
                "Fewer than two questions in the bank are filed under the same chapter, so these pages stay short of two Check yourself questions.",
                "",
                *[f"- `{slug}`" for slug in names],
                end,
                "",
            ]
        )
        if not text.endswith("\n"):
            text += "\n"
        text = text.rstrip() + "\n\n" + body
    path.write_bytes(text.replace("\n", newline).encode("utf-8"))


_SNIPPET_CITE_SUP = (
    r"<sup\b(?:"
    r'[^>]*\b(?:class=(?:"[^"]*\bcite-ref\b[^"]*"|\'[^\']*\bcite-ref\b[^\']*\')|id=(?:"cite_ref-[^"]*"|\'cite_ref-[^\']*\')|data-cite-key=)[^>]*>(?:(?!<sup\b|</sup>).)*?'
    r"|[^>]*>(?:(?!<sup\b|</sup>).)*?#cite_note-(?:(?!<sup\b|</sup>).)*?"
    r")</sup>"
)
_SNIPPET_CITE_ATOM = rf"(?:{_SNIPPET_CITE_SUP}|\{{\{{cite:[^}}]+\}}\}})"
_SNIPPET_LOCATOR_LEAD = (
    r"(?:§§?|"
    r"(?:Ch|Sec|App|Thm|Prop|Lem|Cor|Def|Exs?|Tbl|Fig|Eqs?|pp?|Vol|No|Paras?)\.|"
    r"(?:Chapter|Section|Appendix|Theorem|Proposition|Lemma|Corollary|Definition|Glossary|Description|Format|Usage|Details|Summary|Introduction|Abstract|Background|Algorithm|Link[ \t]+function)\b|"
    r"(?:Table|Figure|Equations?|Example|Part|Box|Slide|Entry)(?=[ \t]+(?:\d|[IVX]+|[\"“‘]))|"
    r'\[(?:§§?|Ch\.|Sec\.|App\.|Thm\.|pp?\.|Glossary|\d)[^\]]*\]|'
    r'\[[^\]]*\]\(https?://[^)\n]*\)(?=[ \t]*(?:[,;)]|\Z))|'
    r'["“‘][^"”’()\n]+["”’](?:[ \t]+and[ \t]+["“‘][^"”’()\n]+["”’])?(?=[ \t]*(?:[,;)]|\Z))|'
    r"https?://)"
)
_SNIPPET_CITE_LOCATOR = rf"\([ \t]*{_SNIPPET_LOCATOR_LEAD}(?:[^()\n]|\([^()\n]*\))*\)"
_SNIPPET_CITE_UNCLOSED = rf"\([ \t]*{_SNIPPET_LOCATOR_LEAD}[^\n)]*\Z"
_SNIPPET_CITE_ITEM = (
    rf"{_SNIPPET_CITE_ATOM}(?:[ \t]*(?:{_SNIPPET_CITE_LOCATOR}|{_SNIPPET_CITE_UNCLOSED}))?"
)
_SNIPPET_CITE_CLUSTER_RE = re.compile(
    rf"[ \t]*{_SNIPPET_CITE_ITEM}(?:[ \t]*[;,]?[ \t]*{_SNIPPET_CITE_ITEM})*[ \t]*",
    re.S | re.I,
)
_SNIPPET_CITE_UNCLOSED_RE = re.compile(
    rf"{_SNIPPET_CITE_ATOM}[ \t]*{_SNIPPET_CITE_UNCLOSED}",
    re.S | re.I,
)


def _strip_snippet_citations(text: str) -> str:
    if 'cite-ref' not in text.lower() and 'cite_ref-' not in text.lower() and 'data-cite-key' not in text.lower() and '#cite_note-' not in text.lower() and "{{cite:" not in text:
        return text
    had_unclosed = bool(_SNIPPET_CITE_UNCLOSED_RE.search(text))
    cleaned = text
    while True:
        match = _SNIPPET_CITE_CLUSTER_RE.search(cleaned)
        if not match:
            break
        before = cleaned[: match.start()]
        after = cleaned[match.end() :]
        if before.endswith("..") and not before.endswith("..."):
            before = before[:-1]
        if before and before[-1] in ".,;:!?" and after and after[0] in ".,;:!?":
            if before[-1] in ",;:" and after[0] in ".?!":
                before = before[:-1]
            else:
                after = after[1:].lstrip(" \t")
        odd_quotes = before.count('"') % 2 == 1
        opening_before = not before or before.endswith(("\n", "(", "[", "{", "“", "‘")) or (odd_quotes and before.endswith('"'))
        closing_after = not after or after[0] in "\n.,;:!?)]}”’" or (odd_quotes and after.startswith('"'))
        cleaned = before + ("" if opening_before or closing_after else " ") + after
    cleaned = re.sub(r"([.?!])\s+…\Z", r"\1", cleaned)
    cleaned = re.sub(r"[,;:]\s+(?=…\Z)", " ", cleaned)
    if had_unclosed:
        # A citation was cut in two by the excerpt: drop the dangling
        # remnant and keep only complete sentences, never an ellipsis.
        kept = ""
        for sentence in _split_sentences(cleaned):
            if _cell_tail(sentence).endswith((".", "?", "!")):
                kept = f"{kept} {sentence}".strip()
        cleaned = kept
    return cleaned


def clean_snippet(text: str) -> str:
    text = _strip_snippet_citations(text)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)(\{[^}]*\})?", r"\1", text)
    text = re.sub(r"\[\^[^\]]+\]", "", text)

    def eq_number(ident: str | None) -> str:
        n = EQ_NUMBERS.get(ident or "")
        return f"equation ({n})" if n else "a displayed equation"

    text = re.sub(r"\\eqref\{([^{}]+)\}", lambda m: eq_number(EQ_LABELS.get(m.group(1), (None,))[0]), text)
    text = re.sub(r"@(eq-[\w-]+)", lambda m: eq_number(m.group(1)), text)
    return cell(" ".join(text.split()))


def _article_glossary_snippet(article: dict, kinds: list[str]) -> str:
    """The Meaning cell for an article's glossary row.

    A definition box's cell is built from the box itself by
    definition_cell(), so it is the page's actual definition, complete;
    other articles keep their stored snippet, and anything empty falls
    back to the reviewed plain lead.
    """
    box = article["box"]
    if box and "definition" in kinds:
        built = definition_cell(box["lines"])
        if built:
            return built
        if box.get("snippet") and not glossary_cell_problems("definition", clean_snippet(box["snippet"])):
            return box["snippet"]
        return glossary_plain_lead(article)
    return (box["snippet"] if box and box.get("snippet") else "") or glossary_plain_lead(article)


def write_glossary(questions: list[dict]) -> None:
    page = WIKI / "reference" / "glossary.qmd"
    # Named objects are articles: one row each, pointing at the article.
    entries = []
    for article in ARTICLES.values():
        box, card = article["box"], article["card"]
        kinds = ([box["kind"]] if box else []) + (["distribution"] if card else [])
        if article.get("standalone"):
            kinds = ["definition"]
        where = article["standalone"] if article.get("standalone") else (box["chapter_title"] if box else "Common distributions")
        entries.append(
            {
                "term": article["term"],
                "kind": " · ".join(kinds),
                "page": article["path"],
                "anchor": "",
                "where": where,
                "snippet": _article_glossary_snippet(article, kinds),
                "home": article_home(article),
            }
        )
    named = {(e["term"].lower(), e["home"]) for e in entries}
    # Sections stay links into their chapter, unless a box of the same name has an article.
    for e in GLOSSARY:
        if e["kind"] == "section" and (e["page"].name, e["anchor"]) in SECTION_PAGE:
            continue  # the heading's page is an entry already
        if e["kind"] == "section" and (e["page"].name, e["anchor"]) in NO_PAGE:
            continue  # a step in its chapter, not a term
        if e["kind"] == "section" and (e["term"].lower(), e["page"]) not in named:
            entries.append(dict(e))
    # Concept checks are short questions on one idea each.
    question_meanings = glossary_question_meanings()
    for q in questions:
        if q["group"] == "concepts":
            title = re.sub(r"^C\d+\.\s*", "", q["title"])
            snippet = question_meanings.get(q["id"]) or first_sentence(q.get("prepared_body") or q.get("body") or q.get("title") or "")
            if _meaning_repeats_question(title, snippet) and q["id"] not in question_meanings:
                snippet = question_meanings.get(title, snippet)
            entries.append(
                {
                    "term": title,
                    "kind": "question",
                    "page": q["path"],
                    "anchor": "",
                    "where": q["topic_note"]["title"] if q.get("topic_note") else "Question bank",
                    "snippet": snippet,
                }
            )
    # Aliases are redirects: the row's own link goes straight to the real entry.
    by_term = {e["term"].lower(): e for e in entries}
    for alias, target in SEE_ALSO.items():
        found = next((e for e in entries if e["term"].lower() == target.lower() and e["page"].parent.name == "articles"), None) or by_term.get(target.lower())
        if not found:
            raise SystemExit(f"Redirect {alias!r} points at {target!r}, which has no entry")
        link = href(page, found["page"]) + (f"#{found['anchor']}" if found["anchor"] else "")
        entries.append(
            {
                **found,
                "term": alias,
                "kind": "redirect",
                "snippet": f"Redirects to [{found['term']}]({link}).",
                "keep_links": True,
            }
        )

    def sort_key(entry: dict) -> str:
        term = re.sub(r"^(the|a|an)\s+", "", entry["term"].lower())
        return re.sub(r"[^a-z0-9 ]", "", term)

    seen, rows_by_letter = set(), {}
    problems: list[str] = []
    search_heads: dict[str, list[str]] = {}
    for entry in sorted(entries, key=sort_key):
        key = (entry["term"].lower(), entry["page"], entry["anchor"])
        if key in seen:
            continue
        seen.add(key)
        first = (sort_key(entry) or "#")[0]
        letter = first.upper() if first.isalpha() else "#"
        target = href(page, entry["page"]) + (f"#{entry['anchor']}" if entry["anchor"] else "")
        search_target = href(WIKI / "index.qmd", entry["page"])
        if search_target.endswith(".qmd"):
            search_target = search_target.removesuffix(".qmd") + ".html"
        if entry["anchor"]:
            search_target += f"#{entry['anchor']}"
        search_heads.setdefault(search_target, []).append(entry["term"])
        term = f"[{cell(entry['term'])}]({target})"
        kind = f"[{entry['kind']}]{{.gtype}}"
        meaning = cell(" ".join(entry["snippet"].split())) if entry.get("keep_links") else clean_snippet(entry["snippet"])
        problems.extend(f"{entry['term']}: {problem}" for problem in glossary_cell_problems(entry["kind"], meaning))
        rows_by_letter.setdefault(letter, []).append(f"| {term} {kind} | {meaning} | {cell(entry['where'])} |")

    if problems:
        shown = "\n  ".join(problems[:25])
        more = f"\n  and {len(problems) - 25} more" if len(problems) > 25 else ""
        raise SystemExit(
            f"glossary: {len(problems)} Meaning cell(s) are cut mid-sentence or are not standalone definitions:\n  {shown}{more}"
        )

    (WIKI / "search-glossary-heads.json").write_text(
        json.dumps(search_heads, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    letters = sorted(rows_by_letter, key=lambda l: (l == "#", l))
    jump = " · ".join(f"[{'Other' if l == '#' else l}](#letter-{l.lower() if l != '#' else 'other'})" for l in letters)
    n_articles = len(ARTICLES)
    lines = [
        f"Every named idea, A to Z: {len(seen)} entries. "
        f"The {n_articles} definitions, theorems, remarks, distributions, topics and sections each have a page of their own; "
        "questions link to their page, and redirects to the entry they stand for. "
        "Hover over a link to preview it.",
        "",
        filter_box("Filter the glossary, e.g. prior, deviance, stationary"),
        "",
        "::: {.glossary-jump}",
        jump,
        ":::",
        "",
    ]
    for letter in letters:
        ident = letter.lower() if letter != "#" else "other"
        heading = "Other" if letter == "#" else letter
        lines += [
            f"## {heading} {{#letter-{ident}}}",
            "",
            "::: {.qtable .glossary}",
            "| Term | Meaning | Where |",
            "|:--|:--|:--|",
            *rows_by_letter[letter],
            ":::",
            "",
        ]
    # Glossary snippets are copied from the same source as article leads.  They
    # can therefore contain explicit citation markers and need the same linker.
    import citations

    linker = citations.PageCitationLinker(())
    body = linker.process_text("\n".join(lines)) + linker.render_references_section()
    page.write_text("---\ntitle: \"Glossary and index\"\ntoc: false\n---\n\n" + body.rstrip() + "\n", encoding="utf-8")


def slug(text: str) -> str:
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))  # Fréchet -> frechet
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


_GREEK_FOLD = {
    "σ": "sigma", "α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta",
    "ε": "epsilon", "θ": "theta", "λ": "lambda", "μ": "mu", "π": "pi",
    "ρ": "rho", "τ": "tau", "φ": "phi", "χ": "chi", "ω": "omega",
}
_EPONYM_PLURAL_RE = re.compile(
    r"\b("
    + "|".join(
        (
            "akaike", "basu", "chebyshev", "cramer", "fatou", "fisher", "frechet",
            "fubini", "gambler", "gumbel", "holder", "hotelling", "ito", "jensen",
            "kolmogorov", "laplace", "levy", "little", "lloyd", "markov", "mercer",
            "newton", "neyman", "pearson", "renyi", "simpson", "slutsky", "spearman",
            "stirling", "student", "sylvester", "tukey", "vapnik", "wald", "ward",
            "welch", "wilcoxon", "wilk", "wold",
        )
    )
    + r")s\b"
)


def canonical_search_key(text: str) -> str:
    """Unified search normalisation key matching canonicalSearchKey() in search-rank.js."""
    s = unicodedata.normalize("NFKD", str(text or ""))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[’‘`´]", "'", s)
    s = re.sub(r"[–—−]", "-", s)
    s = s.replace("²", "2").replace("³", "3").replace("∞", "infinity").lower()
    for ch, word in _GREEK_FOLD.items():
        s = s.replace(ch, word)
    s = re.sub(r"\^([0-9]+)\b", r"\1", s)
    s = re.sub(r"\b(?:[a-z]\.){2,}[a-z]?(?=\W|$)", lambda m: m.group(0).replace(".", ""), s)
    s = re.sub(r"([a-z])'s\b", r"\1", s)
    s = re.sub(r"([s])'(?=\W|$)", r"\1", s)
    s = _EPONYM_PLURAL_RE.sub(r"\1", s)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def write_random_page(questions: list[dict]) -> None:
    page = WIKI / "questions" / "random.qmd"
    payload = [
        {
            "href": "/" + q["path"].relative_to(WIKI).with_suffix(".html").as_posix(),
            "title": q["title"],
            "topic": q["topic_note"]["title"],
            "part": q["topic_note"].get("part") or "",
            "level": q["level"],
            "answered": bool(q.get("answer")),
        }
        for q in questions
    ]
    blob = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(
        f"""---
title: "Random question"
toc: false
---

Open one question. The list starts with questions that have a worked answer. Choose a topic, a level, or both.

{chapter_guides.LEVEL_RULE}

```{{=html}}
<form id="random-question" class="random-question">
  <label>Topic <select id="rq-topic"></select></label>
  <label>Level <select id="rq-level">
    <option value="">Any level</option>
    <option value="beginner">Beginner</option>
    <option value="intermediate">Intermediate</option>
    <option value="advanced">Advanced</option>
  </select></label>
  <label class="rq-check"><input id="rq-answered" type="checkbox" checked> Only questions with a worked answer</label>
  <button type="submit">Open a question</button>
  <p id="rq-status"></p>
</form>
<script id="rq-data" type="application/json">{blob}</script>
<script>
(function () {{
  var bank = JSON.parse(document.getElementById("rq-data").textContent);
  var topic = document.getElementById("rq-topic");
  var level = document.getElementById("rq-level");
  var answered = document.getElementById("rq-answered");
  var status = document.getElementById("rq-status");
  function pool() {{
    return bank.filter(function (q) {{
      if (answered.checked && !q.answered) return false;
      if (level.value && q.level !== level.value) return false;
      if (topic.value && q.topic !== topic.value) return false;
      return true;
    }});
  }}
  function fillTopics() {{
    var previous = topic.value;
    var seen = [];
    bank.forEach(function (q) {{
      if (answered.checked && !q.answered) return;
      if (level.value && q.level !== level.value) return;
      if (seen.some(function (item) {{ return item.topic === q.topic; }})) return;
      seen.push(q);
    }});
    seen.sort(function (a, b) {{ return a.part.localeCompare(b.part) || a.topic.localeCompare(b.topic); }});
    topic.innerHTML = "";
    var all = document.createElement("option");
    all.value = "";
    all.textContent = "All topics";
    topic.appendChild(all);
    var part = "";
    seen.forEach(function (q) {{
      if (q.part !== part) {{
        part = q.part;
        var group = document.createElement("optgroup");
        group.label = part || "Topics";
        topic.appendChild(group);
      }}
      var option = document.createElement("option");
      option.value = q.topic;
      option.textContent = q.topic;
      topic.lastChild.appendChild(option);
    }});
    var stillThere = Array.prototype.some.call(topic.options, function (option) {{ return option.value === previous; }});
    if (stillThere) topic.value = previous;
  }}
  function refresh() {{
    fillTopics();
    var n = pool().length;
    status.textContent = n ? (n === 1 ? "1 question matches." : n + " questions match.") : "No question matches. Clear a filter.";
  }}
  level.addEventListener("change", refresh);
  answered.addEventListener("change", refresh);
  topic.addEventListener("change", refresh);
  document.getElementById("random-question").addEventListener("submit", function (event) {{
    event.preventDefault();
    var matches = pool();
    if (!matches.length) {{ refresh(); return; }}
    window.location.href = matches[Math.floor(Math.random() * matches.length)].href;
  }});
  refresh();
}})();
</script>
```
""",
        encoding="utf-8",
    )


def plain_phrases_from_pattern(pattern: str) -> list[str]:
    """Extract plain-text alias phrases from simple regex alternatives in topics.py and TERMS."""
    out: list[str] = []
    for raw_alt in split_alternatives(pattern):
        alt = raw_alt.strip()
        if alt.startswith("re:"):
            alt = alt[3:].strip()
        if re.search(r"\(\?[=!<]|\\[dswDSW]|\.\*|\.\+", alt):
            continue
        s = alt.replace(r"\.", ".").replace(r"\'", "'")
        s = s.replace("σ", "sigma").replace("α", "alpha").replace("β", "beta").replace("λ", "lambda")
        s = s.replace("(?:--|–|-| )", "-").replace("(?:--|–|-)", "-")
        s = s.replace("[–-]", "-").replace("[- ]?", "-").replace("[- ]", " ")
        s = s.replace("['’]?", "'").replace("['’]", "'")
        s = s.replace("[sz]", "s").replace("u?", "u")
        s = re.sub(r"matri\(\?:x\|ces\)", "matrix", s)
        s = re.sub(r"\[ie\]s$", "is", s)
        s = re.sub(r"\(\?:y\|ies\)$", "y", s)
        s = re.sub(r"ies\?$", "y", s)
        s = re.sub(r"\(\?:s\|es\)\?$", "", s)
        s = re.sub(r"s\?$", "", s)
        if "(" in s or "[" in s or "\\" in s or "?" in s or "*" in s or "+" in s or "^" in s or "$" in s:
            short = re.sub(r"\(\?:[^()]+\)\?", "", s)
            short = re.sub(r"\s+", " ", short).strip(" -")
            if len(short) >= 2 and not re.search(r"[()\[\]\\?*+^$]", short):
                out.append(short)
            expanded = re.sub(r"\(\?:([^()|]+)\)\?", r"\1", s)
            expanded = re.sub(r"\s+", " ", expanded).strip(" -")
            if expanded != short and len(expanded) >= 2 and not re.search(r"[()\[\]\\?*+^$]", expanded):
                out.append(expanded)
            continue
        s = re.sub(r"\s+", " ", s).strip(" -")
        if len(s) >= 2:
            out.append(s)
    return out


def term_target_href(notes: dict, code: str, key: str) -> str | None:
    if code == "ART":
        article = ARTICLES.get(key)
        return f"articles/{article['slug']}.html" if article else None
    fname = CHAPTER_CODES.get(code)
    if not fname or fname not in notes:
        return None
    if key == "":
        return f"notes/{Path(fname).stem}.html"
    if key.startswith(("def-", "thm-", "prp-", "cor-", "rem-")):
        if key in BOX_ARTICLE:
            return f"articles/{BOX_ARTICLE[key]}.html"
        return f"notes/{Path(fname).stem}.html"
    anchor = HEADING_ANCHORS.get((fname, plain(key)), "")
    if (fname, anchor) in SECTION_PAGE:
        return f"articles/{SECTION_PAGE[(fname, anchor)]}.html"
    return f"notes/{Path(fname).stem}.html"


SEARCH_ALIASES: dict[str, tuple[str, str]] = {}  # alias slug -> (canonical href, display label)
# Page href -> display names already collected for site search. wiki.json appends these.
SEARCH_PAGE_ALIASES: dict[str, list[str]] = {}


def collect_search_aliases(notes: dict, chapters: list[tuple[str, dict]], final_notes: list[dict]) -> dict:
    """Build canonical concept metadata, unambiguous aliases, and disambiguations for search and redirects."""
    pages: dict[str, dict] = {}
    for article in sorted(ARTICLES.values(), key=lambda a: a["slug"]):
        href_ = f"articles/{article['slug']}.html"
        box = article.get("box")
        raw_summary = ""
        if box:
            raw_summary = box.get("snippet") or box.get("lead") or ""
        summary = re.sub(r"!?\[([^\]]*)\]\([^)]*\)(\{[^}]*\})?", r"\1", raw_summary)
        summary = re.sub(r"\s+", " ", summary).strip()
        entry = {"title": article["term"], "kind": "article", "aliases": []}
        if summary:
            entry["summary"] = summary[:220]
        pages[href_] = entry
    for _part, note in chapters:
        href_ = f"notes/{note['path'].stem}.html"
        pages[href_] = {"title": note["title"], "kind": "chapter", "aliases": []}
    for note in final_notes:
        href_ = f"notes/{note['path'].stem}.html"
        pages[href_] = {"title": note["title"], "kind": "chapter", "aliases": []}
    pages["overview.html"] = {"title": "What statistics is", "kind": "overview", "aliases": []}
    pages["notes/index.html"] = {"title": "Topics", "kind": "index", "aliases": []}
    pages["questions/index.html"] = {"title": "Question bank", "kind": "index", "aliases": []}
    pages["questions/by-topic.html"] = {"title": "Questions by topic", "kind": "index", "aliases": []}
    pages["questions/random.html"] = {"title": "Random question", "kind": "index", "aliases": []}
    pages["reference/index.html"] = {"title": "Reference", "kind": "reference", "aliases": []}
    pages["reference/glossary.html"] = {"title": "Glossary and index", "kind": "reference", "aliases": []}
    pages["reference/distributions.html"] = {"title": "Common distributions", "kind": "reference", "aliases": []}
    pages["reference/notation.html"] = {"title": "Notation", "kind": "reference", "aliases": []}
    pages["reference/formulas.html"] = {"title": "Formula lookup", "kind": "reference", "aliases": []}
    for lab_qmd in sorted((WIKI / "labs").glob("*.qmd")):
        if lab_qmd.name.startswith("_"):
            continue
        raw = lab_qmd.read_text(encoding="utf-8")
        m = re.search(r'^title:\s*"?(.*?)"?\s*$', raw, re.M)
        lab_title = m.group(1).replace('\\"', '"') if m else lab_qmd.stem
        pages[f"labs/{lab_qmd.stem}.html"] = {"title": lab_title, "kind": "laboratory", "aliases": []}

    title_slugs: set[str] = set()
    for info in pages.values():
        for k in (slug(info["title"]), canonical_search_key(info["title"])):
            if k:
                title_slugs.add(k)
    aliases_map: dict[str, str] = {}
    SEARCH_ALIASES.clear()

    def register_alias(label: str, target_href: str, allow_single_char: bool = False) -> None:
        base_href = target_href.split("#", 1)[0]
        if base_href not in pages:
            return
        clean = label.strip()
        if not clean:
            return
        min_len = 1 if allow_single_char else 2
        keys = []
        for k in (slug(clean), canonical_search_key(clean)):
            if k and len(k) >= min_len and k not in keys:
                keys.append(k)
        if not keys:
            return
        page_entry = pages[base_href]
        if clean.lower() != page_entry["title"].lower():
            if not any(existing.lower() == clean.lower() for existing in page_entry["aliases"]):
                page_entry["aliases"].append(clean)
        for k in keys:
            if k in ARTICLES or k in RETIRED or k in MERGED_ARTICLES or base_href == f"articles/{k}.html":
                continue
            if k in aliases_map:
                continue
            if k in title_slugs and k not in {slug(page_entry["title"]), canonical_search_key(page_entry["title"])}:
                continue
            aliases_map[k] = target_href
            if len(k) >= 2:
                SEARCH_ALIASES[k] = (target_href, clean)

    # 0. Explicit statistical shorthands, 1-/2-char tokens, and eponymous variants.
    for shorthand, target_href in getattr(topics, "SEARCH_SHORTHANDS", {}).items():
        base_href = target_href.split("#", 1)[0]
        if base_href not in pages:
            raise SystemExit(f"topics.SEARCH_SHORTHANDS[{shorthand!r}]: unknown target {target_href!r}")
        register_alias(shorthand, target_href, allow_single_char=True)

    # 1. Explicit concept aliases in topics.ALIASES and SEE_ALSO.
    for alias, target in topics.ALIASES.items():
        if target in ARTICLES:
            register_alias(alias, f"articles/{target}.html")
    for alias, target_term in SEE_ALSO.items():
        found = next((a for a in ARTICLES.values() if a["term"].lower() == target_term.lower()), None)
        if found:
            register_alias(alias, f"articles/{found['slug']}.html")

    # 1b. Canonical unpunctuated/possessive-stripped forms of every page title
    # (e.g. "Bayes' rule" -> "bayes-rule", "Chebyshev's inequality" -> "chebyshev-inequality",
    # "Hotelling's T² test" -> "hotelling-t2-test").
    for href_, info in sorted(pages.items()):
        ck = canonical_search_key(info["title"])
        sk = slug(info["title"])
        if ck and ck != sk:
            register_alias(info["title"], href_)
        if "'" in info["title"] or "’" in info["title"]:
            stripped_title = re.sub(r"([A-Za-z])['’]s\b", r"\1", info["title"])
            stripped_title = re.sub(r"([sS])['’](?=\W|$)", r"\1", stripped_title)
            if stripped_title != info["title"]:
                register_alias(stripped_title, href_)

    # 2. Distribution family short names (e.g. "normal", "beta", "poisson", "chi-squared").
    for article in sorted(ARTICLES.values(), key=lambda a: a["slug"]):
        term = article["term"]
        if term.lower().endswith(" distribution"):
            short = term[: -len(" distribution")].strip()
            if (
                len(slug(short)) >= 1
                and not re.search(r"\b(?:of|a|an|the|and|in|for)$", short, re.I)
                and slug(short) not in ARTICLES
                and slug(short) not in RETIRED
            ):
                register_alias(short, f"articles/{article['slug']}.html", allow_single_char=True)

    # 3. Unambiguous phrases from topics.TOPICS, topics.LINKS, TERMS, and topics.LINKS_LAST.
    all_rows = [tuple(t)[:3] for t in topics.LINKS + TOPIC_TERMS + TERMS + TOPIC_TERMS_LATE + topics.LINKS_LAST]
    phrase_targets: dict[str, set[str]] = {}
    ordered_candidates: list[tuple[str, str]] = []
    for pattern, code, key in all_rows:
        target_href = term_target_href(notes, code, key)
        if not target_href:
            continue
        for phrase in plain_phrases_from_pattern(pattern):
            s = canonical_search_key(phrase) or slug(phrase)
            if not s or len(s) < 2:
                continue
            phrase_targets.setdefault(s, set()).add(target_href)
            ordered_candidates.append((phrase, target_href))
    for phrase, target_href in ordered_candidates:
        s = canonical_search_key(phrase) or slug(phrase)
        if len(phrase_targets.get(s, set())) == 1 and s not in RETIRED:
            register_alias(phrase, target_href)

    # 4. Structured disambiguation registry from topics.DISAMBIGUATION.
    disambiguations_map: dict[str, dict] = {}
    for raw_key, spec in sorted(getattr(topics, "DISAMBIGUATION", {}).items()):
        ck = canonical_search_key(raw_key) or slug(raw_key)
        options_out = []
        for href_opt, label_opt, desc_opt in spec.get("options", []):
            base_opt = href_opt.split("#", 1)[0]
            if base_opt not in pages:
                raise SystemExit(f"topics.DISAMBIGUATION[{raw_key!r}]: unknown option page {href_opt!r}")
            options_out.append(
                {
                    "href": href_opt,
                    "label": label_opt,
                    "description": desc_opt,
                }
            )
        disambiguations_map[ck] = {
            "term": spec.get("term") or raw_key,
            "aliases": list(spec.get("aliases") or []),
            "options": options_out,
        }

    redirects_map = {
        s: f"notes/{chapter.stem}.html#{anchor}"
        for s, (chapter, anchor) in sorted(RETIRED.items())
    }
    for old_slug, target_slug in sorted(MERGED_ARTICLES.items()):
        redirects_map[old_slug] = f"articles/{target_slug}.html"
    return {
        "pages": pages,
        "aliases": aliases_map,
        "disambiguations": disambiguations_map,
        "redirects": redirects_map,
    }


def write_search_aliases(notes: dict, chapters: list[tuple[str, dict]], final_notes: list[dict]) -> dict:
    payload = collect_search_aliases(notes, chapters, final_notes)
    SEARCH_PAGE_ALIASES.clear()
    for href, info in payload["pages"].items():
        names = [str(name) for name in info.get("aliases") or [] if str(name).strip()]
        if names:
            SEARCH_PAGE_ALIASES[href] = names
    (WIKI / "search-aliases.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return payload


def write_search_page() -> None:
    page = WIKI / "search.qmd"
    page.write_text(
        """---
title: "Search"
toc: false
---

Press Enter in the search box at the top to open this page. Each page appears once, with exact concept and alias matches first and figure files last.

```{=html}
<form id="site-search" class="site-search" role="search">
  <label for="site-search-q">Search</label>
  <input id="site-search-q" type="search" name="query" autocomplete="off">
  <button type="submit">Search</button>
</form>
<div id="site-search-exact" class="search-exact" hidden></div>
<p id="site-search-note" role="status" aria-live="polite" aria-atomic="true"></p>
<ol id="site-search-results"></ol>
<script type="module">
import {
  resolveExactMatch,
  resolveDisambiguation,
  resolveComparison,
  expandedTerms,
  tierOf,
} from "./search-rank.js";

import { searchLoader } from "./search-data.js";

const form = document.getElementById("site-search");
const input = document.getElementById("site-search-q");
const exactBox = document.getElementById("site-search-exact");
const note = document.getElementById("site-search-note");
note.setAttribute("role", "status");
note.setAttribute("aria-live", "polite");
note.setAttribute("aria-atomic", "true");
const list = document.getElementById("site-search-results");
const params = new URLSearchParams(location.search);
const hashParams = new URLSearchParams(location.hash.startsWith("#") ? location.hash.slice(1) : "");
input.value = params.get("query") || params.get("q") || hashParams.get("q") || "";

const loader = searchLoader(new URL("./", location.href));
let lastRenderedQuery = "";
let searchRevision = 0;

function kindOf(href) {
  const path = String(href || "").split("#")[0].replace(/^\\//, "");
  if (path.startsWith("labs/")) return "Laboratory";
  if (path.startsWith("questions/")) return "Question";
  if (path.startsWith("reference/")) return "Reference";
  const tier = tierOf(href);
  if (tier === 0) return "Article";
  if (tier === 1) return "Chapter";
  if (tier === 3) return "Figure";
  return "Page";
}

function snippet(doc, terms) {
  const text = String(doc.text || "").replace(/\\s+/g, " ").trim();
  if (!text) return doc.disambiguation || "";
  const folded = text.toLowerCase();
  let at = -1;
  for (const term of terms) {
    const found = folded.indexOf(term.toLowerCase());
    if (found >= 0 && (at < 0 || found < at)) at = found;
  }
  if (at < 0) return text.slice(0, 180);
  const start = Math.max(0, at - 60);
  return (start ? "…" : "") + text.slice(start, start + 180) + (start + 180 < text.length ? "…" : "");
}

async function run(query, allowRedirect = false) {
  list.innerHTML = "";
  exactBox.hidden = true;
  exactBox.textContent = "";
  const q = query.trim();
  lastRenderedQuery = q;
  const revision = ++searchRevision;
  if (!q) {
    note.textContent = "Type a word, phrase, question, or abbreviation (such as sd, t test, Bayes theorem, ANOVA, or what is a p value).";
    return;
  }
  let docs, meta, found;
  try {
    ({ docs, meta, hits: found } = await loader.search(q));
  } catch (_err) {
    if (revision === searchRevision) note.textContent = "The search index is not available.";
    return;
  }
  if (revision !== searchRevision) return;
  const disambig = resolveDisambiguation(q, meta);
  const comparison = !disambig ? resolveComparison(q, meta, docs) : null;
  const exact = !disambig && !comparison ? resolveExactMatch(q, meta, docs) : null;
  if (allowRedirect && exact) {
    window.location.href = exact.href;
    return;
  }
  if (disambig) {
    const p = document.createElement("p");
    p.className = "search-disambig-title";
    p.textContent = "“" + disambig.term + "” refers to several concepts — choose the intended page:";
    exactBox.appendChild(p);
    const ul = document.createElement("ul");
    ul.className = "search-disambig-list";
    for (const opt of disambig.options) {
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = opt.href;
      a.style.fontWeight = "600";
      a.textContent = opt.label;
      li.appendChild(a);
      if (opt.description) {
        li.appendChild(document.createTextNode(" — " + opt.description));
      }
      ul.appendChild(li);
    }
    exactBox.appendChild(ul);
    exactBox.hidden = false;
  } else if (comparison) {
    const p = document.createElement("p");
    p.className = "search-disambig-title";
    p.textContent = "Comparing canonical pages:";
    exactBox.appendChild(p);
    const ul = document.createElement("ul");
    ul.className = "search-disambig-list";
    for (const target of comparison.targets) {
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = target.href;
      a.style.fontWeight = "600";
      a.textContent = target.title;
      li.appendChild(a);
      ul.appendChild(li);
    }
    exactBox.appendChild(ul);
    exactBox.hidden = false;
  } else if (exact) {
    const p = document.createElement("p");
    p.append("Direct match: ");
    const directLink = document.createElement("a");
    directLink.href = exact.href;
    directLink.style.fontWeight = "600";
    directLink.textContent = exact.title;
    p.append(directLink);
    if (exact.alias && exact.alias.toLowerCase() !== exact.title.toLowerCase()) {
      p.append(" (alias: " + exact.alias + ")");
    }
    p.append(" — press Enter again to open directly.");
    exactBox.appendChild(p);
    exactBox.hidden = false;
  }

  const terms = expandedTerms(q);
  const pageWord = found.length === 1 ? "page" : "pages";
  note.textContent = terms.length > 1
    ? found.length + " " + pageWord + ". Also matching " + terms.join(", ") + "."
    : found.length + " " + pageWord + ".";
  for (const doc of found.slice(0, 40)) {
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = doc.href;
    link.textContent = doc.title || doc.href;
    const kind = document.createElement("span");
    kind.className = "search-kind";
    kind.textContent = kindOf(doc.href);
    item.append(link, kind);
    if (doc.matchedAlias) {
      const badge = document.createElement("span");
      badge.className = "search-alias";
      badge.textContent = doc.matchedAlias;
      item.append(badge);
    }
    const blurb = document.createElement("p");
    if (doc.section && doc.sectionHref) {
      const secLink = document.createElement("a");
      secLink.href = doc.sectionHref;
      secLink.className = "search-section-link";
      secLink.textContent = "§ " + doc.section;
      blurb.append(secLink, document.createTextNode(" — " + snippet(doc, terms)));
    } else {
      const sectionPrefix = doc.section ? doc.section + ". " : "";
      blurb.textContent = sectionPrefix + snippet(doc, terms);
    }
    item.append(blurb);
    list.appendChild(item);
  }
}

form.addEventListener("submit", async function (event) {
  event.preventDefault();
  const q = input.value.trim();
  if (q && q === lastRenderedQuery && cachedDocs) {
    const disambig = resolveDisambiguation(q, cachedMeta);
    const comparison = !disambig ? resolveComparison(q, cachedMeta, cachedDocs) : null;
    const exact = !disambig && !comparison ? resolveExactMatch(q, cachedMeta, cachedDocs) : null;
    if (exact) {
      window.location.href = exact.href;
      return;
    }
  }
  const url = new URL(location.href);
  if (q) url.searchParams.set("query", q); else url.searchParams.delete("query");
  url.searchParams.delete("q");
  url.searchParams.delete("go");
  url.hash = "";
  history.replaceState(null, "", url);
  await run(q, false);
});

run(input.value, params.get("go") === "1");
</script>
```
""",
        encoding="utf-8",
    )


def _hub_article_link(from_path: Path, slug_: str) -> str:
    article = ARTICLES[slug_]
    return f"- [{cell(article['term'])}]({href(from_path, article['path'])})"


def write_topic_hubs(fundamentals_page: Path, distributions_page: Path) -> None:
    """Write the Fundamentals and Probability distributions topic pages."""
    fund_lines = [topic_hubs.FUNDAMENTALS_INTRO, ""]
    for title, members in topic_hubs.FUNDAMENTALS_GROUPS:
        fund_lines += [f"## {title}", ""]
        for hub_slug in members:
            if hub_slug not in ARTICLES:
                raise SystemExit(f"Fundamentals lists {hub_slug}, which has no article")
            fund_lines.append(_hub_article_link(fundamentals_page, hub_slug))
        fund_lines.append("")
    fund_lines += [
        "The [distribution topic](probability-distributions.qmd) is the next stop when a named family is needed, "
        "and the [history](../history.qmd) is the chronological account.",
        "",
    ]
    write_qmd(
        fundamentals_page,
        "Fundamentals",
        "\n".join(fund_lines),
        description="The on-ramp for statistics: data, collection, description, inference, and the probability underneath.",
    )

    groups = topic_hubs.distribution_groups(list(DISTRIBUTIONS.items()))
    dist_lines = [topic_hubs.DISTRIBUTIONS_INTRO, ""]
    dist_lines += [
        "The [distribution laboratory](../labs/distributions.qmd) draws a probability mass or density and a distribution function, with a slider for each parameter. "
        "The [Beta–Binomial laboratory](../labs/beta-binomial.qmd) is the updating picture for the beta and binomial families. "
        "The [interval coverage laboratory](../labs/ci-coverage.qmd) draws repeated samples from a normal or exponential population, and from a Bernoulli population when the target is a proportion.",
        "",
        "The parameterisation of each card is the one on the [distribution sheet](../reference/distributions.qmd).",
        "",
    ]
    for title, members in groups:
        dist_lines += [f"## {title}", ""]
        for hub_slug in members:
            if hub_slug not in ARTICLES:
                raise SystemExit(f"Probability distributions lists {hub_slug}, which has no article")
            dist_lines.append(_hub_article_link(distributions_page, hub_slug))
        dist_lines.append("")
    write_qmd(
        distributions_page,
        "Probability distributions",
        "\n".join(dist_lines),
        description="Every probability distribution on StatWiki, grouped by the kind of value it describes.",
    )

    applications_page = WIKI / "notes" / "applications.qmd"
    app_slugs = sorted(
        (article["slug"] for article in ARTICLES.values() if article.get("standalone") == "Applications"),
    )
    app_lines = [
        "A field page says what a discipline counts, which methods it borrows, and where those methods are developed on this site.",
        "",
    ]
    for hub_slug in app_slugs:
        app_lines.append(_hub_article_link(applications_page, hub_slug))
    write_qmd(
        applications_page,
        "Applications",
        "\n".join(app_lines),
        description="Fields of statistics, from biostatistics and official statistics to the methods that belong to them.",
    )


def write_indexes(notes, chapters, final_notes, questions, by_source, by_topic) -> None:
    parts: dict[str, list[dict]] = {}
    for part, note in chapters:
        parts.setdefault(part, []).append(note)
    counts = {name: len(qs) for name, qs in by_topic.items()}
    n_answers = sum(1 for q in questions if q.get("answer"))

    # Topics: a contents page for the whole book.
    topics_path = WIKI / "notes" / "index.qmd"
    lines = [
        "Every chapter is an article. Each one ends with a table of the questions on its topic. "
        "The Probability section is the common language for the later chapters: experiments, random variables, simulation, dependence, limits, Markov chains and reliability. "
        "Stochastic processes continues from there: branching and first passage, Markov chains in discrete and continuous time, Poisson processes and queues, then sigma-algebras, modes of convergence, and maxima. "
        "Statistical learning builds classifiers, clusters, and high-dimensional fits on top of the regression, GLM, and smoothing chapters. "
        "Statistical inference then turns a random sample into an estimate, an interval, or a test. "
        "Data analysis is where a study and a table of summaries meet those methods. "
        "Using R is where those calculations are written down: objects, exploration, simulation, resampling, and the fits used in the later parts.",
        "",
        chapter_guides.LEVEL_RULE,
        "",
        "Three further topics collect articles rather than chapters. "
        "[Fundamentals](fundamentals.qmd) is the path for a reader who is starting. "
        "[Probability distributions](probability-distributions.qmd) holds every distribution article. "
        "[Applications](applications.qmd) holds the field pages.",
        "",
        "## Fundamentals {#fundamentals}",
        "",
        f"[Open Fundamentals](fundamentals.qmd). {len(topic_hubs.FUNDAMENTALS_ORDER)} pages, in learning order.",
        "",
        "## Probability distributions {#probability-distributions}",
        "",
        f"[Open Probability distributions](probability-distributions.qmd). "
        f"{len(topic_hubs.distribution_page_slugs(list(DISTRIBUTIONS)))} distribution pages, plus the family relationships.",
        "",
        "## Applications {#applications}",
        "",
        f"[Open Applications](applications.qmd). "
        f"{sum(1 for article in ARTICLES.values() if article.get('standalone') == 'Applications')} field and method pages.",
        "",
        "## History {#history}",
        "",
        "The [history](../history.qmd) is the chronological account. These articles sit beside it:",
        "",
    ]
    for article in sorted(
        (a for a in ARTICLES.values() if a.get("standalone") == "History"),
        key=lambda a: a["term"].lower(),
    ):
        lines.append(f"- [{cell(article['term'])}]({href(topics_path, article['path'])})")
    lines.append("")
    for part, members in parts.items():
        lines += [f"## {part} {{#{slug(part)}}}", "", "| Chapter | Level | Questions |", "|:--|:-:|--:|"]
        for note in members:
            n = counts.get(note["path"].name, 0)
            level = chapter_guides.GUIDES[note["path"].name]["level"].capitalize()
            shown = str(n) if n else "–"
            lines.append(f"| [{cell(note['title'])}]({href(topics_path, note['path'])}) | {level} | {shown} |")
        extras = sorted(
            (a for a in ARTICLES.values() if a.get("standalone") == part),
            key=lambda a: a["term"].lower(),
        )
        if extras:
            lines.append("")
            lines.append("Articles filed here rather than inside a chapter:")
            lines.append("")
            for article in extras:
                lines.append(f"- [{article['term']}]({href(topics_path, article['path'])})")
        lines.append("")
    lines += ["## Final preparation {#final-preparation}", ""]
    for note in final_notes:
        lines.append(f"- [{note['title']}]({href(topics_path, note['path'])})")
    fit = strip_first_heading(notes["index.qmd"]["prose"]).split("\n## On this site")[0].strip()
    # The prerequisites named in this paragraph are chapters on this site.
    fit = fit.replace(
        "a working knowledge of probability, the linear model,",
        "a working knowledge of [probability](prob-01-experiments.qmd), [the linear model](inf-06-regression.qmd),",
    )
    fit = fit.replace(
        "When a fit is shown, it is in R.",
        "When a fit is shown, it is in R, and the commands are gathered in [Using R](da-03-using-r.qmd).",
    )
    fit = autolink(prepare(fit, "../figures"), topics_path, None)
    lines += ["", "## How the topics fit together", "", fit]
    body = prepare("\n".join(lines), "../figures")
    topics_path.write_text(f"---\ntitle: \"Topics\"\n---\n\n{body}\n", encoding="utf-8")

    # Question bank is one list. By topic is the same questions under each chapter.
    q_index = WIKI / "questions" / "index.qmd"
    by_topic_path = WIKI / "questions" / "by-topic.qmd"
    random_path = WIKI / "questions" / "random.qmd"
    ordered: list[dict] = []
    part_totals: dict[str, int] = {}
    for part, members in parts.items():
        part_questions: list[dict] = []
        for note in members:
            part_questions.extend(by_topic.get(note["path"].name, []))
        ordered.extend(part_questions)
        part_totals[part] = len(part_questions)
    if {q["id"] for q in ordered} != {q["id"] for q in questions}:
        missing = [q["id"] for q in questions if q["id"] not in {item["id"] for item in ordered}]
        raise SystemExit(f"Question lists omit {missing[:8]}")
    lines = [
        f"All {len(ordered)} questions in one list. {n_answers} have a worked answer, folded away at the bottom of the question page.",
        "",
        chapter_guides.LEVEL_RULE,
        "",
        f"The [by topic]({href(q_index, by_topic_path)}) page groups these same questions under each chapter. "
        f"The [random question]({href(q_index, random_path)}) page draws one, from the worked answers unless you say otherwise.",
        "",
        filter_box("Filter questions, e.g. gibbs, poisson, deviance"),
        "",
        qcount_marker(len(ordered)) + question_table(ordered, q_index, with_topic=True),
    ]
    body = "\n".join(lines)
    check_qcounts(body, "question bank")
    q_index.write_text(f"---\ntitle: \"Question bank\"\ntoc: false\n---\n\n{body}\n", encoding="utf-8")

    lines = [
        f"The same {len(ordered)} questions as the [question bank]({href(by_topic_path, q_index)}), grouped under the chapter each one belongs to. "
        f"{n_answers} have a worked answer.",
        "",
        chapter_guides.LEVEL_RULE,
        "",
        filter_box("Filter questions, e.g. gibbs, poisson, deviance"),
        "",
    ]
    for part, members in parts.items():
        total = part_totals[part]
        if not total:
            continue
        noun = "question" if total == 1 else "questions"
        lines += [f"## {part} {{#{slug(part)}}}", "", f"{total} {noun} in this part.", ""]
        for note in members:
            qs = by_topic.get(note["path"].name, [])
            if not qs:
                continue
            lines += [
                f"### [{note['title']}]({href(by_topic_path, note['path'])})",
                "",
                qcount_marker(len(qs)) + question_table(qs, by_topic_path),
                "",
            ]
    body = "\n".join(lines)
    check_qcounts(body, "questions by topic")
    stated = sum(int(n) for n in re.findall(r"^(\d+) questions? in this part\.", body, flags=re.M))
    if stated != len(questions):
        raise SystemExit(f"By topic part counts sum to {stated}, not {len(questions)}")
    by_topic_path.write_text("---\ntitle: \"Questions by topic\"\ntoc-depth: 2\n---\n\n" + body + "\n", encoding="utf-8")
    write_random_page(questions)
    write_search_aliases(notes, chapters, final_notes)
    write_search_page()

    # Reference landing page and the distribution sheet.
    write_qmd(
        WIKI / "reference" / "index.qmd",
        "Reference",
        """Four lookup pages sit beside the chapters.

- [Glossary and index](glossary.qmd), every defined term, theorem and section from A to Z.
- [Common distributions](distributions.qmd), with the parameterisation used on these pages.
- [Notation](notation.qmd), general statistical symbols and distribution parameters.
- [Formula lookup](formulas.qmd), the kernel table and the problem-solving workflow.
""",
    )
    def card_link(match: re.Match) -> str:
        article = ARTICLES.get(slug(f"{match.group(2)} distribution"))
        if not article:
            return match.group(0)
        up = f"[Article: {article['term']} →]({href(DIST_SHEET, article['path'])}){{.box-article}}"
        return f"{match.group(1)}\n\n{up}\n:::"

    sheet = re.sub(r"(::: \{\.dist-card\}\n### (.+?)\n.*?)\n:::", card_link, distributions_body(), flags=re.S)
    sheet = re.sub(r"^### (.+)$", lambda m: f"### {m.group(1)} {{#{dist_anchor(m.group(1))}}}", sheet, flags=re.M)
    write_qmd(WIKI / "reference" / "distributions.qmd", "Common distributions", prepare(sheet, "../figures"))
    notation_page = WIKI / "reference" / "notation.qmd"
    notation_rows = ["| Symbol | Meaning | First used |", "|:--|:--|:--|"]
    notation_seen: set[tuple[str, str]] = set()
    for entry in GENERAL_NOTATION:
        article = ARTICLES[entry["article"]]
        target = href(notation_page, article["path"])
        notation_rows.append(f"| {entry['symbol']} | {entry['meaning']} | [{article['term']}]({target}) |")
        notation_seen.add((entry["symbol"], entry["meaning"]))
    for slug_, facts in DISTRIBUTIONS.items():
        for entry in facts["notation_symbols"]:
            key = (entry["symbol"], entry["meaning"])
            if key in notation_seen:
                continue
            notation_seen.add(key)
            target = href(notation_page, ARTICLE_DIR / f"{slug_}.qmd")
            notation_rows.append(f"| {entry['symbol']} | {entry['meaning']} | [{facts['name']} distribution]({target}) |")
    write_qmd(notation_page, "Notation", "General statistical notation and symbols used by the distribution families.\n\n" + "\n".join(notation_rows))

    # Main page: search first, then a library built from the same parts as the indexes.
    home = WIKI / "index.qmd"

    def library_card(title: str, blurb: str, count: int, links: list[tuple[str, Path]], more: str) -> str:
        noun = "page" if count == 1 else "pages"
        items = "\n".join(f"- [{cell(label)}]({href(home, path)})" for label, path in links)
        return (
            "::: {.library-card}\n"
            f"### {title}\n\n"
            f"{blurb}\n\n"
            f"::: {{.library-count}}\n{count} {noun}\n:::\n\n"
            f"{items}\n\n"
            f"{more}\n"
            ":::\n"
        )

    def chapter_blurb(members: list[dict]) -> str:
        titles = [member["title"] for member in members[:3]]
        n = len(members)
        if n == 1:
            return f"1 chapter: {titles[0]}."
        if n == 2:
            return f"2 chapters: {titles[0]} and {titles[1]}."
        return f"{n} chapters, including {', '.join(titles[:-1])}, and {titles[-1]}."

    fundamentals_page = WIKI / "notes" / "fundamentals.qmd"
    distributions_page = WIKI / "notes" / "probability-distributions.qmd"
    write_topic_hubs(fundamentals_page, distributions_page)
    fundamental_links = []
    for hub_slug in topic_hubs.FUNDAMENTALS_ORDER:
        article = ARTICLES.get(hub_slug)
        if article:
            fundamental_links.append((article["term"], article["path"]))
    distribution_slugs = topic_hubs.distribution_page_slugs(list(DISTRIBUTIONS))
    distribution_links = [(ARTICLES[s]["term"], ARTICLES[s]["path"]) for s in distribution_slugs if s in ARTICLES]
    cards = [
        library_card(
            "Fundamentals",
            "The on-ramp: what a measurement is, how it is collected, and the first claims made from it.",
            len(fundamental_links),
            fundamental_links[:4],
            f"[See all fundamentals]({href(home, fundamentals_page)}){{.library-more}}",
        ),
        library_card(
            "History",
            "A chronological narrative of probability and statistics, with a timeline of the dated steps.",
            1,
            [("History of statistics", WIKI / "history.qmd")],
            f"[See the whole history]({href(home, WIKI / 'history.qmd')}){{.library-more}}",
        ),
        library_card(
            "Probability distributions",
            "Every named distribution, grouped into discrete, continuous, multivariate, and family relationships.",
            len(distribution_links),
            distribution_links[:4],
            f"[See all distributions]({href(home, distributions_page)}){{.library-more}}",
        ),
    ]
    applications_page = WIKI / "notes" / "applications.qmd"
    application_links = [
        (article["term"], article["path"])
        for article in sorted(
            (a for a in ARTICLES.values() if a.get("standalone") == "Applications"),
            key=lambda a: a["term"].lower(),
        )
    ]
    cards.append(
        library_card(
            "Applications",
            "Fields of statistics, and the methods that are used in those fields.",
            len(application_links),
            application_links[:4],
            f"[See all applications]({href(home, applications_page)}){{.library-more}}",
        )
    )
    for part, members in parts.items():
        total = part_totals[part]
        more = f"[See all topics in {part}]({href(home, WIKI / 'notes' / 'index.qmd')}#{slug(part)}){{.library-more}}"
        if total:
            noun = "question" if total == 1 else "questions"
            more += f" · [{total} {noun} →]({href(home, by_topic_path)}#{slug(part)}){{.library-more}}"
        cards.append(
            library_card(
                part,
                chapter_blurb(members),
                len(members),
                [(member["title"], member["path"]) for member in members[:4]],
                more,
            )
        )
    final_links = []
    for note in final_notes:
        own_n = sum(1 for q in by_source["final"] if q["notes_path"] == note["path"])
        label = note["title"] + (f" ({own_n})" if own_n else "")
        final_links.append((label, note["path"]))
    cards.append(
        library_card(
            "Final preparation",
            "The closing guide and the two examination halves.",
            len(final_notes),
            final_links,
            f"[See all final-preparation notes]({href(home, WIKI / 'notes' / 'index.qmd')}#final-preparation){{.library-more}}",
        )
    )
    cards.append(
        library_card(
            "Question bank",
            f"All {len(questions)} questions in one list, {n_answers} of them with a worked answer.",
            len(questions),
            [
                ("Question bank", q_index),
                ("By topic", by_topic_path),
                ("Random question", random_path),
            ],
            f"[See all questions]({href(home, q_index)}){{.library-more}}",
        )
    )
    reference_links = [
        ("Reference", WIKI / "reference" / "index.qmd"),
        ("Glossary and index", WIKI / "reference" / "glossary.qmd"),
        ("Common distributions", WIKI / "reference" / "distributions.qmd"),
        ("Notation", WIKI / "reference" / "notation.qmd"),
        ("Formula lookup", WIKI / "reference" / "formulas.qmd"),
    ]
    cards.append(
        library_card(
            "Reference",
            "Lookup pages: a glossary, distributions, notation, and formulas.",
            len(reference_links) - 1,
            reference_links[1:],
            f"[See all reference pages]({href(home, reference_links[0][1])}){{.library-more}}",
        )
    )
    lab_links = [
        ("Kernel density estimation", WIKI / "labs" / "kernel-density.qmd"),
        ("Beta–Binomial updating", WIKI / "labs" / "beta-binomial.qmd"),
        ("A Markov chain", WIKI / "labs" / "markov-chain.qmd"),
        ("Interval coverage", WIKI / "labs" / "ci-coverage.qmd"),
        ("Distribution explorer", WIKI / "labs" / "distributions.qmd"),
    ]
    cards.append(
        library_card(
            "Laboratories",
            "Interactive pages where the population is known, so the error is visible.",
            len(lab_links),
            lab_links,
            f"[See all laboratories]({href(home, WIKI / 'labs' / 'index.qmd')}){{.library-more}}",
        )
    )
    library = ":::: {.library}\n" + "\n".join(cards) + "::::\n"
    starter = "\n".join(
        f"{i}. [{notes[name]['title']}]({href(home, notes[name]['path'])})"
        for i, name in enumerate(chapter_guides.STARTER, 1)
    )
    overview_page = WIKI / "overview.qmd"
    if not overview_page.is_file():
        raise SystemExit("Missing overview.qmd")
    overview_href = href(home, overview_page)
    n_chapters = len(chapters)
    n_final = len(final_notes)
    n_articles = len(ARTICLES)
    home_text = f"""---
title: {yaml_quote(SITE_NAME)}
toc: false
---

```{{=html}}
<p class="home-tagline">A study wiki for probability, inference, and the calculations that connect a sample to a conclusion.</p>
<form id="home-search" class="home-search" role="search" action="search.html" method="get">
  <label class="home-search-label" for="home-search-q">Search</label>
  <input id="home-search-q" class="home-search-input" type="search" name="query" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Concepts, chapters, questions" role="combobox" aria-autocomplete="list" aria-controls="home-search-results" aria-expanded="false">
</form>
<p id="home-search-note" class="home-search-note" role="status" aria-live="polite" aria-atomic="true"></p>
<ul id="home-search-results" class="home-search-results" role="listbox" hidden></ul>
<script type="module" src="home-search.js"></script>
```

{library}
::: {{.portal-intro}}
A study wiki for data analysis, probability, stochastic processes, statistical learning, statistical inference, and the R used to compute them: **{n_chapters} topic chapters** (plus **{n_final} final-preparation pages**), **{n_articles} concept articles**, and **{len(questions)} questions**, {n_answers} of them with worked answers. Every chapter lists the questions on its topic, and every question links back to its chapter. Press Enter in the search box for a results page, or open a [random question]({href(home, random_path)}).
:::

:::: {{.portal-top}}
::: {{.start-here}}
## New to statistics? Start here

[What statistics is]({overview_href}) is the map of the field as these pages teach it, and the place to start.

Then five chapters, in this order. Each later chapter says what to read first.

{starter}
:::

::: {{.how-to-study}}
## How to study with it

1. Read a chapter. The contents on the right jump between its sections.
2. Scroll to **Questions on this topic** at the end and open one.
3. Attempt it, then open **Worked answer** at the bottom of the question page.
4. The line **6 of 17** is your place among the questions on that topic. **‹ 5 of 17** and **7 of 17 ›** move to the previous and next one.
:::
::::
"""
    if home_text.find(overview_href) < 0 or home_text.find(overview_href) > home_text.find(starter.splitlines()[0]):
        raise SystemExit("Overview is not first in the start-here box")
    for part, total in part_totals.items():
        if not total:
            continue
        noun = "question" if total == 1 else "questions"
        needle = f"[{total} {noun} →]"
        if needle not in home_text:
            raise SystemExit(f"Home page is missing the {part} count {needle}")
    home.write_text(home_text, encoding="utf-8")


# Ask StatWiki: one small launcher on every page. The chat itself loads when
# someone opens it. Built from ask/widget by the publish workflow.
ASK_JS = """
<script>
(function () {
  var meta = document.querySelector('meta[name="quarto:offset"]');
  var offset = meta ? meta.getAttribute("content") : "./";
  var s = document.createElement("script");
  s.type = "module";
  s.src = offset + "ask/widget/dist/loader.js";
  document.head.appendChild(s);
})();
</script>
"""


# Run R in the browser on the Using R pages. This loader is on every page. It
# imports webr/runner.js only on a page of these parts that has an R block,
# and R itself downloads only when a reader presses Run. See webr/README.md.
RUNNABLE_PARTS = ("Using R",)
WEBR_FILES = ["runner.js", "engine.js", "session.js", "packages.js", "version.js"]
LAB_JS = [
    "lab-chrome.js",
    "svg-chart.js",
    "stat-math.js",
    "kde-math.js",
    "beta-binomial-math.js",
    "beta-binomial.js",
    "markov-math.js",
    "markov-chain.js",
    "coverage-math.js",
    "ci-coverage.js",
    "distribution-explorer-math.js",
    "distribution-explorer.js",
]
WEBR_JS = """
<script>
(function () {
  var pages = __RUNNABLE__;
  var meta = document.querySelector('meta[name="quarto:offset"]');
  var offset = meta ? meta.getAttribute("content") : "./";
  var root = new URL(offset, location.href).pathname;
  var here = location.pathname.slice(root.length).replace(/\\.html$/, "");
  if (pages.indexOf(here) < 0 || !document.querySelector("pre.sourceCode.r")) return;
  var start = function () {
    import(new URL(offset + "webr/runner.js", location.href).href).then(function (m) { m.install(); });
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
</script>
"""


def runnable_pages() -> list[str]:
    """Site paths, without .html, of the pages whose R blocks get Run buttons."""
    return [
        f"notes/{Path(filename).stem}"
        for part, files in PARTS
        if part in RUNNABLE_PARTS
        for filename, kind in files
        if kind == "notes"
    ]


# Every figure opens its file page, as an image does on Wikipedia. The file
# page itself links its image to the full PNG instead.
FILE_LINK_JS = """
<script>
document.addEventListener("DOMContentLoaded", () => {
  const hideDecorativeIcons = (root) => {
    root.querySelectorAll("i.bi, #quarto-search svg, .aa-DetachedSearchButtonIcon svg, svg.observablehq--caret, .quarto-ojs-cell-container .observablehq--inspect svg").forEach((el) => {
      if (!el.hasAttribute("aria-label") && !el.hasAttribute("aria-labelledby") && el.getAttribute("role") !== "img") {
        el.setAttribute("aria-hidden", "true");
      }
    });
  };
  hideDecorativeIcons(document);
  if (window.MutationObserver) {
    new MutationObserver(() => hideDecorativeIcons(document)).observe(document.body, { childList: true, subtree: true });
  }
  document.querySelectorAll("main img").forEach((img) => {
    const src = img.getAttribute("src") || "";
    const m = src.match(/^(.*?)figures\\/([^\\/?#]+)\\.png$/);
    if (!m || img.closest("a")) return;
    const link = document.createElement("a");
    link.href = m[1] + "files/" + m[2] + ".html";
    link.className = "file-link";
    link.title = "Open the file page: larger view, downloads, and where it is used";
    img.parentNode.insertBefore(link, img);
    link.appendChild(img);
  });
  document.querySelectorAll(".cite-this-page .cite-entry").forEach((entry) => {
    const code = entry.querySelector("code");
    const label = entry.querySelector(".cite-format");
    if (!code || !label || entry.querySelector(".cite-copy")) return;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "cite-copy";
    btn.textContent = "Copy";
    btn.setAttribute("aria-label", "Copy " + label.textContent.trim() + " citation");
    btn.addEventListener("click", () => {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(code.textContent || "").then(() => {
          btn.textContent = "Copied";
          setTimeout(() => { btn.textContent = "Copy"; }, 1600);
        }).catch(() => {});
      }
    });
    label.after(btn);
  });
});
</script>
"""


# Share cards use one wide image on every page: the browser-tab icon drawn
# at card size by make_share_image.py. The site's name and description live
# in search_meta.py, which also writes each page's own description after render.
SHARE_IMAGE = "share-icon.png"
SHARE_IMAGE_ALT = f"Contours of a bivariate normal density in viridis, the {SITE_NAME} icon"
SHARE_WIDTH = 1200
SHARE_HEIGHT = 630


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()[:24]
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise SystemExit(f"{path.name} is not a PNG")
    return struct.unpack(">II", data[16:24])


BRISBANE_TZ = ZoneInfo("Australia/Brisbane")


def navbar_yaml() -> str:
    """Five top-level items. The rest sit in menus so search and the theme
    toggle stay on screen. Below the xl breakpoint the items collapse."""
    return """\
  navbar:
    collapse-below: xl
    left:
      - text: Main page
        href: index.qmd
      - text: Study
        menu:
          - text: Overview
            href: overview.qmd
          - text: History
            href: history.qmd
          - text: Topics
            href: notes/index.qmd
          - text: Fundamentals
            href: notes/fundamentals.qmd
          - text: Distributions
            href: notes/probability-distributions.qmd
          - text: Applications
            href: notes/applications.qmd
      - text: Questions
        menu:
          - text: "Question bank: every question in one list"
            href: questions/index.qmd
          - text: "By topic: the same questions under each chapter"
            href: questions/by-topic.qmd
          - text: Random question
            href: questions/random.qmd
      - text: Reference
        menu:
          - text: "Lookup pages: glossary, distributions, notation, and formulas"
            href: reference/index.qmd
          - text: Glossary and index
            href: reference/glossary.qmd
          - text: Common distributions
            href: reference/distributions.qmd
          - text: Notation
            href: reference/notation.qmd
          - text: Formula lookup
            href: reference/formulas.qmd
      - text: Laboratories
        menu:
          - text: "All laboratories"
            href: labs/index.qmd
          - text: Kernel density estimation
            href: labs/kernel-density.qmd
          - text: "Beta–Binomial updating"
            href: labs/beta-binomial.qmd
          - text: A Markov chain
            href: labs/markov-chain.qmd
          - text: Interval coverage
            href: labs/ci-coverage.qmd
          - text: Distribution explorer
            href: labs/distributions.qmd
"""


def footer_text(now: datetime | None = None) -> str:
    """Copyright and the date of this build in Australia/Brisbane, for the foot of every page."""
    today = (now or datetime.now(BRISBANE_TZ)).astimezone(BRISBANE_TZ)
    return f"© {today.year} {SITE_NAME} · Last updated {today.day} {today:%B %Y}"


def topic_sidebar_lines(
    articles: dict[str, dict],
    distributions: dict[str, dict],
    wiki: Path,
    chapters: list | None = None,
) -> list[str]:
    """One sidebar entry for every article, under its topic.

    Fundamentals and the distribution groups come first. Each course part then
    lists its chapters, and each chapter lists the articles taken from it.
    A section title is not also a link when a child already points at that page,
    so the hub heading and its Overview are not both marked current.

    Question pages and file pages are not listed. There are several hundred of
    each, and repeating them makes prev/next and the build slower. The page
    script marks the chapter, or the files index, as the current item instead.
    """
    seen: set[str] = set()

    def rel_href(path) -> str:
        if not isinstance(path, Path):
            path = Path(path)
        try:
            return path.relative_to(wiki).as_posix()
        except ValueError:
            return path.as_posix()

    def link_item(text: str, href: str, indent: int) -> list[str]:
        pad = " " * indent
        return [f"{pad}- text: {yaml_quote(text)}", f"{pad}  href: {href}"]

    def article_item(slug_: str, indent: int) -> list[str]:
        article = articles.get(slug_)
        if not article:
            raise SystemExit(f"Sidebar lists {slug_}, which has no article")
        href = rel_href(article["path"])
        if not href.startswith("articles/") or not href.endswith(".qmd"):
            raise SystemExit(f"Sidebar topic entry {slug_} resolved to {href}, not an articles page")
        if href in seen:
            raise SystemExit(f"Sidebar lists {href} more than once")
        term = str(article.get("term") or "").strip()
        if not term:
            raise SystemExit(f"Sidebar article {slug_} has no display title")
        seen.add(href)
        return link_item(term, href, indent)

    def section(title: str, indent: int, body: list[str]) -> list[str]:
        if not body:
            raise SystemExit(f"Sidebar section {title} has no entries")
        pad = " " * indent
        return [f"{pad}- section: {yaml_quote(title)}", f"{pad}  contents:", *body]

    fund_body = link_item("Overview", "notes/fundamentals.qmd", 14)
    # Hub page order is the grouped list, which is not FUNDAMENTALS_ORDER.
    for _title, members in topic_hubs.FUNDAMENTALS_GROUPS:
        for hub_slug in members:
            fund_body.extend(article_item(hub_slug, 14))
    lines = section("Fundamentals", 10, fund_body)

    dist_body = link_item("Overview", "notes/probability-distributions.qmd", 14)
    for title, members in topic_hubs.distribution_groups(list(distributions.items())):
        if not members:
            continue
        group_body: list[str] = []
        for hub_slug in members:
            group_body.extend(article_item(hub_slug, 18))
        pad = " " * 14
        dist_body.append(f"{pad}- section: {yaml_quote(title)}")
        dist_body.append(f"{pad}  contents:")
        dist_body.extend(group_body)
    lines.extend(section("Probability distributions", 10, dist_body))
    if not chapters:
        return lines

    by_chapter: dict[str, list[str]] = {}
    by_topic: dict[str, list[str]] = {}
    for slug_, article in articles.items():
        if rel_href(article["path"]) in seen:
            continue
        box = article.get("box") or {}
        chapter = box.get("chapter")
        if chapter:
            by_chapter.setdefault(rel_href(chapter), []).append(slug_)
        else:
            topic = str(article.get("standalone") or box.get("part") or "Other")
            by_topic.setdefault(topic, []).append(slug_)

    def emit_articles(slugs: list[str], indent: int) -> list[str]:
        body: list[str] = []
        ordered = sorted(slugs, key=lambda item: str(articles[item].get("term") or item).lower())
        for slug_ in ordered:
            if rel_href(articles[slug_]["path"]) in seen:
                continue
            body.extend(article_item(slug_, indent))
        return body

    def grouped(slugs: list[str], indent: int) -> list[str]:
        pending = [slug_ for slug_ in slugs if rel_href(articles[slug_]["path"]) not in seen]
        if len(pending) <= 18:
            return emit_articles(pending, indent)
        buckets: dict[str, list[str]] = {}
        for slug_ in pending:
            term = str(articles[slug_].get("term") or slug_)
            letter = next((char.upper() for char in term if char.isalpha()), "Other")
            buckets.setdefault(letter, []).append(slug_)
        ranges: list[tuple[list[str], list[str]]] = []
        acc_letters: list[str] = []
        acc: list[str] = []
        for letter in sorted(buckets):
            acc_letters.append(letter)
            acc.extend(buckets[letter])
            if len(acc) >= 10:
                ranges.append((acc_letters[:], acc[:]))
                acc_letters, acc = [], []
        if acc:
            if ranges and len(acc) < 6:
                prev_letters, prev = ranges[-1]
                ranges[-1] = (prev_letters + acc_letters, prev + acc)
            else:
                ranges.append((acc_letters, acc))
        body: list[str] = []
        for range_letters, members in ranges:
            title = range_letters[0] if len(range_letters) == 1 else f"{range_letters[0]}–{range_letters[-1]}"
            body.extend(section(title, indent, emit_articles(members, indent + 4)))
        return body

    parts_order: list[str] = []
    chapters_by_part: dict[str, list] = {}
    for part, note in chapters:
        if part not in chapters_by_part:
            parts_order.append(part)
            chapters_by_part[part] = []
        chapters_by_part[part].append(note)

    for part in parts_order:
        body: list[str] = []
        for note in chapters_by_part[part]:
            chapter_href = rel_href(note["path"])
            inner = link_item("Chapter notes", chapter_href, 18)
            inner.extend(emit_articles(by_chapter.get(chapter_href, []), 18))
            body.extend(section(str(note["title"]), 14, inner))
        extra = by_topic.pop(part, [])
        if extra:
            body.extend(section("Further reading", 14, grouped(extra, 18)))
        if body:
            lines.extend(section(part, 10, body))

    for topic in sorted(by_topic):
        pending = [slug_ for slug_ in by_topic[topic] if rel_href(articles[slug_]["path"]) not in seen]
        if not pending:
            continue
        body = []
        if topic == "Applications":
            body.extend(link_item("Overview", "notes/applications.qmd", 14))
        body.extend(grouped(pending, 14))
        lines.extend(section(topic, 10, body))

    orphans = [
        slug_
        for slugs in by_chapter.values()
        for slug_ in slugs
        if rel_href(articles[slug_]["path"]) not in seen
    ]
    if orphans:
        lines.extend(section("Other", 10, emit_articles(orphans, 14)))
    return lines


def assert_sidebar_article_hrefs_once(yml: str) -> None:
    """An article href in two sidebar places makes Quarto prev/next use only the first."""
    try:
        sidebar = yml.split("  sidebar:\n", 1)[1].split("\n  page-navigation:", 1)[0]
    except IndexError as exc:
        raise SystemExit("Generated _quarto.yml has no sidebar block") from exc
    hrefs = re.findall(r"(?m)^[ \t]*(?:-[ \t]+)?href:[ \t]*(\S+?)[ \t]*$", sidebar)
    bare = re.findall(r"(?m)^[ \t]*-[ \t]+([^\s:#]+\.qmd)[ \t]*$", sidebar)
    article_hrefs = [href for href in hrefs + bare if href.startswith("articles/")]
    dupes = sorted(href for href, count in Counter(article_hrefs).items() if count > 1)
    if dupes:
        raise SystemExit("Sidebar lists articles more than once: " + ", ".join(dupes[:8]))


SIDEBAR_JS = """
<script>
(function () {
  function sidebarRoot() {
    return document.getElementById("quarto-sidebar");
  }
  var scrollKey = "statwiki-sidebar-navigation";
  var manualSidebar = false;
  var pendingNavigation = null;
  var restoredNavigation = null;
  var lastSidebarSnapshot = null;
  var navigation = performance.getEntriesByType("navigation")[0];
  function historyStorageKey() {
    var entry = window.navigation && window.navigation.currentEntry;
    return entry && entry.key ? "statwiki-sidebar-history:" + entry.key : null;
  }
  // Native entry keys distinguish repeated visits without changing history.state.
  // Do not replay on reload, ordinary navigation, or same-document fragments.
  try {
    var historyKey = historyStorageKey();
    var snapshot = historyKey && JSON.parse(sessionStorage.getItem(historyKey));
    if (navigation && navigation.type === "back_forward" && snapshot &&
        snapshot.url === location.href && Number.isFinite(snapshot.top) && snapshot.top >= 0 &&
        Array.isArray(snapshot.open) && snapshot.open.every(function (id) { return typeof id === "string"; })) {
      restoredNavigation = snapshot;
    }
  } catch (_) { /* Missing entry keys or storage leave the normal reveal in place. */ }
  // Consume once, only on the intended ordinary navigation in this tab.
  try {
    var saved = JSON.parse(sessionStorage.getItem(scrollKey));
    sessionStorage.removeItem(scrollKey);
    if (saved && navigation && navigation.type === "navigate" &&
        saved.to === location.href && saved.from === document.referrer &&
        Date.now() - saved.time >= 0 && Date.now() - saved.time < 30000 &&
        Number.isFinite(saved.top) && saved.top >= 0 && Array.isArray(saved.open)) {
      restoredNavigation = saved;
    }
  } catch (_) { /* Navigation still works when storage is unavailable. */ }
  function captureSidebar() {
    var root = sidebarRoot();
    // A closed mobile drawer reports zero scrollTop. Keep its last visible view.
    if (root && root.clientHeight && root.querySelector('ul[data-hydrated="true"]')) {
      lastSidebarSnapshot = {
        top: root.scrollTop,
        open: Array.from(root.querySelectorAll(".sidebar-section.collapse.show"), function (el) { return el.id; })
      };
    }
    return lastSidebarSnapshot || restoredNavigation;
  }
  function rememberHistory() {
    var snapshot = captureSidebar();
    if (!snapshot) return;
    try {
      var key = historyStorageKey();
      if (key) sessionStorage.setItem(key, JSON.stringify({url: location.href, top: snapshot.top, open: snapshot.open}));
    } catch (_) { /* A failed snapshot must never interfere with navigation. */ }
  }
  function restoreSections() {
    var root = sidebarRoot();
    if (!root || !restoredNavigation) return;
    root.querySelectorAll(".sidebar-section.collapse").forEach(function (section) {
      var open = restoredNavigation.open.indexOf(section.id) !== -1;
      section.classList.toggle("show", open);
      root.querySelectorAll('[data-bs-target="#' + section.id + '"]').forEach(function (toggle) {
        toggle.classList.toggle("collapsed", !open);
        toggle.setAttribute("aria-expanded", open ? "true" : "false");
      });
    });
  }
  function rememberNavigation(event) {
    pendingNavigation = null;
    var root = sidebarRoot();
    var link = event.target.closest && event.target.closest("a.sidebar-link[href]");
    if (!root || !link || !root.contains(link) || event.defaultPrevented ||
        event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey ||
        link.hasAttribute("download") || link.hasAttribute("data-bs-toggle")) return;
    var base = document.querySelector("base[target]");
    var target = link.getAttribute("target") || (base && base.getAttribute("target"));
    if (target && target.toLowerCase() !== "_self") return;
    var url = new URL(link.href);
    if (!/^https?:$/.test(url.protocol) || url.origin !== location.origin) return;
    // A bare link to the current page reloads it; only fragments stay in this document.
    if (url.pathname === location.pathname && url.search === location.search &&
        url.href.indexOf("#") !== -1) return;
    pendingNavigation = {
      from: location.href.split("#")[0], to: url.href, time: Date.now(),
      top: root.scrollTop,
      open: Array.from(root.querySelectorAll(".sidebar-section.collapse.show"), function (el) { return el.id; })
    };
  }
  // Wait for a real departure: modifier clicks and cancelled links leave no record.
  window.addEventListener("pagehide", function () {
    rememberHistory();
    if (!pendingNavigation) return;
    try { sessionStorage.setItem(scrollKey, JSON.stringify(pendingNavigation)); } catch (_) {}
    pendingNavigation = null;
  });
  window.addEventListener("pageshow", function (event) {
    pendingNavigation = null;
    if (event.persisted) manualSidebar = true;
  });
  ["pointerdown", "wheel", "keydown"].forEach(function (type) {
    document.addEventListener(type, function (event) {
      captureSidebar();
      pendingNavigation = null;
      var root = sidebarRoot();
      if (root && root.contains(event.target)) manualSidebar = true;
    }, {capture: true, passive: true});
  });
  document.addEventListener("scroll", function (event) {
    if (event.target === sidebarRoot()) captureSidebar();
  }, {capture: true, passive: true});
  function expandTo(link) {
    var root = sidebarRoot();
    var el = link.parentElement;
    while (el && el !== root) {
      if (el.classList && el.classList.contains("collapse")) {
        el.classList.add("show");
        if (el.id) {
          var toggle = document.querySelector('[data-bs-target="#' + el.id + '"]');
          if (toggle) {
            toggle.classList.remove("collapsed");
            toggle.setAttribute("aria-expanded", "true");
          }
        }
      }
      el = el.parentElement;
    }
  }
  function linkFor(absolute) {
    var root = sidebarRoot();
    if (!root || !absolute) return null;
    var target = absolute.split("#")[0].replace(/\\.qmd$/, ".html");
    var links = root.querySelectorAll("a.sidebar-link");
    for (var i = 0; i < links.length; i++) {
      var href = links[i].href.split("#")[0].replace(/\\.qmd$/, ".html");
      if (href === target) return links[i];
    }
    return null;
  }
  function linkEnding(suffix) {
    var root = sidebarRoot();
    if (!root) return null;
    var links = root.querySelectorAll("a.sidebar-link");
    for (var i = 0; i < links.length; i++) {
      if (links[i].pathname.endsWith(suffix)) return links[i];
    }
    return null;
  }
  function markParents() {
    var path = location.pathname;
    var link = null;
    if (path.indexOf("/questions/") !== -1 && !/\\/(index|by-topic|random)\\.html$/.test(path)) {
      var hat = document.querySelector(".hatnote a[href*='notes/']");
      link = hat ? linkFor(hat.href) : null;
    } else if (path.indexOf("/files/") !== -1 && !/\\/index\\.html$/.test(path)) {
      link = linkEnding("/files/index.html");
    }
    if (!link) return;
    link.classList.add("active");
    link.setAttribute("aria-current", "page");
    expandTo(link);
  }
  function clearDoubleActive() {
    var root = sidebarRoot();
    if (!root) return;
    var actives = root.querySelectorAll("a.sidebar-link.active");
    actives.forEach(function (link) {
      var section = link.closest("li.sidebar-item-section");
      if (!section) return;
      var header = section.querySelector(":scope > .sidebar-item-container > a.sidebar-link");
      if (header && header !== link && header.href === link.href && header.classList.contains("active")) {
        header.classList.remove("active");
        header.removeAttribute("aria-current");
      }
    });
  }
  function scrollerFor(link) {
    var el = link.parentElement;
    var root = sidebarRoot();
    while (el && el !== root) {
      if (el.scrollHeight > el.clientHeight + 8) return el;
      el = el.parentElement;
    }
    return root;
  }
  function revealActive() {
    var root = sidebarRoot();
    if (!root || manualSidebar) return;
    if (restoredNavigation) {
      root.scrollTop = restoredNavigation.top;
      return;
    }
    var link = root.querySelector("a.sidebar-link.active");
    if (!link) return;
    var scroller = scrollerFor(link);
    if (!scroller) return;
    var topOf = function (el) {
      return el.getBoundingClientRect().top - scroller.getBoundingClientRect().top + scroller.scrollTop;
    };
    var linkTop = topOf(link);
    var linkBottom = linkTop + link.offsetHeight;
    var item = link.closest("li.sidebar-item");
    var section = item && item.parentElement ? item.parentElement.closest("li.sidebar-item-section") : null;
    var header = section ? section.querySelector(":scope > .sidebar-item-container") : null;
    var headerTop = header ? topOf(header) : linkTop;
    var view = scroller.clientHeight || window.innerHeight;
    var ask = window.matchMedia("(max-width: 991px)").matches ? 96 : 12;
    var target = headerTop - 8;
    if (linkBottom - target > view - ask) {
      target = linkBottom - (view - ask);
      if (header && linkTop - headerTop < view - ask - 36) target = Math.min(target, headerTop - 8);
    }
    scroller.scrollTop = Math.max(0, target);
  }
  function markScrollers() {
    document.querySelectorAll(".katex-display, .infobox, .infobox td, .callout, .theorem, .qtable, .qtable table, main table").forEach(function (el) {
      el.classList.toggle("can-scroll-x", el.scrollWidth > el.clientWidth + 2);
    });
  }
  function compactRange() {
    return window.matchMedia("(min-width: 900px) and (max-width: 1200px)").matches;
  }
  function syncInfobox(box) {
    var button = box.querySelector(".infobox-toggle");
    var label = box.querySelector(".infobox-label");
    var body = box.querySelector(".infobox-body");
    var compact = compactRange();
    var open = !compact || box.classList.contains("is-open");
    // Expose the new focus target before hiding the old one on resize.
    if (compact) {
      button.hidden = false;
      button.disabled = false;
      if (!open && body.contains(document.activeElement)) button.focus();
      label.hidden = true;
    } else {
      label.hidden = false;
      if (button.contains(document.activeElement)) label.focus();
      button.hidden = true;
      button.disabled = true;
    }
    button.setAttribute("aria-expanded", open ? "true" : "false");
    button.querySelector(".infobox-cue").textContent = open ? "Hide details" : "Show details";
    body.inert = !open;
    body.setAttribute("aria-hidden", open ? "false" : "true");
    box.classList.toggle("is-compact", compact);
  }
  function syncCompact() {
    document.querySelectorAll(".infobox[data-infobox-ready]").forEach(syncInfobox);
  }
  function armInfoboxes() {
    document.querySelectorAll(".infobox").forEach(function (box, index) {
      var title = box.querySelector(".infobox-title");
      if (!title || box.hasAttribute("data-infobox-ready")) return;
      var heading = document.createElement("h2");
      heading.className = "infobox-title";
      var label = document.createElement("span");
      label.className = "infobox-label";
      label.tabIndex = -1;
      // Pandoc puts the title's inline maths and text inside a paragraph.
      label.innerHTML = title.firstElementChild && title.firstElementChild.tagName === "P"
        ? title.firstElementChild.innerHTML : title.innerHTML;
      var body = document.createElement("div");
      body.className = "infobox-body";
      var id = "infobox-body-" + (index + 1);
      while (document.getElementById(id)) id += "-details";
      body.id = id;
      var button = document.createElement("button");
      button.type = "button";
      button.className = "infobox-toggle";
      button.hidden = true;
      button.setAttribute("aria-controls", id);
      var name = document.createElement("span");
      name.innerHTML = label.innerHTML;
      var cue = document.createElement("span");
      cue.className = "infobox-cue";
      button.append(name, cue);
      button.addEventListener("click", function () {
        if (!compactRange()) return;
        box.classList.toggle("is-open");
        syncInfobox(box);
        markScrollers();
      });
      heading.append(label, button);
      // Nothing is hidden until the native control and its handler exist.
      title.replaceWith(heading);
      Array.from(box.children).forEach(function (child) {
        if (child !== heading) body.appendChild(child);
      });
      box.appendChild(body);
      box.setAttribute("data-infobox-ready", "true");
      syncInfobox(box);
    });
  }
  function applySidebar(payload) {
    var root = sidebarRoot();
    if (!root || !payload || !payload.html) return false;
    var ul = root.querySelector(".sidebar-menu-container > ul");
    if (!ul || ul.getAttribute("data-hydrated") === "true") return false;
    var meta = document.querySelector('meta[name="quarto:offset"]');
    var offset = meta ? meta.getAttribute("content") : "./";
    var html = payload.html.replace(/href="([^"]*)"/g, function (_, href) {
      if (!href || /^(?:[a-z][a-z0-9+.-]*:|\\/|#)/i.test(href)) return 'href="' + href + '"';
      return 'href="' + offset + href.replace(/^\\.\\//, "") + '"';
    });
    ul.innerHTML = html;
    ul.setAttribute("data-hydrated", "true");
    return true;
  }
  function normalisePath(value) {
    var path = String(value || "").replace(/\\\\/g, "/");
    var cut = path.search(/[?#]/);
    if (cut >= 0) path = path.slice(0, cut);
    path = path.replace(/\\/index\\.html$/, "/");
    path = path.replace(/\\.html$/, "");
    if (path.length > 1 && path.charAt(path.length - 1) === "/") path = path.slice(0, -1);
    return path;
  }
  function markCurrent() {
    var root = sidebarRoot();
    if (!root) return;
    var path = normalisePath(location.pathname);
    var links = root.querySelectorAll("a.sidebar-link");
    var best = null;
    for (var i = 0; i < links.length; i++) {
      if (normalisePath(links[i].pathname) === path) { best = links[i]; break; }
    }
    if (!best) return;
    root.querySelectorAll("a.sidebar-link.active").forEach(function (link) {
      if (link !== best) {
        link.classList.remove("active");
        link.removeAttribute("aria-current");
      }
    });
    best.classList.add("active");
    best.setAttribute("aria-current", "page");
    expandTo(best);
  }
  function schedule() {
    clearDoubleActive();
    revealActive();
    markScrollers();
    setTimeout(revealActive, 60);
    setTimeout(revealActive, 350);
  }
  // Quarto's quarto-nav.js defers updateDocumentOffset behind ResizeObserver +
  // setTimeout(..., 0), which on cold Back/Forward runs after pageshow and shifts
  // body padding-top (64px -> 62px) and sticky sidebar bounds by 2px per visit.
  function syncFixedHeaderOffset() {
    var header = document.querySelector("header.fixed-top");
    if (!header || !document.body) return;
    var top = header.clientHeight;
    if (top <= 0) return;
    document.body.setAttribute("data-bs-offset", String(top));
    document.body.style.paddingTop = top + "px";
    document.querySelectorAll(".sidebar, .headroom-target").forEach(function (sb) {
      if (window.Headroom && sb.classList.contains("sidebar-unpinned")) return;
      sb.style.top = top + "px";
      sb.style.maxHeight = "calc(100vh - " + top + "px)";
    });
  }
  syncFixedHeaderOffset();
  var sidebarBooted = false;
  function bootSidebar() {
    if (sidebarBooted) {
      schedule();
      return;
    }
    sidebarBooted = true;
    armInfoboxes();
    syncCompact();
    function finish() {
      restoreSections();
      markCurrent();
      markParents();
      schedule();
    }
    if (window.__STATWIKI_SIDEBAR) {
      applySidebar(window.__STATWIKI_SIDEBAR);
      finish();
      return;
    }
    var meta = document.querySelector('meta[name="quarto:offset"]');
    var offset = meta ? meta.getAttribute("content") : "./";
    var script = document.createElement("script");
    script.src = new URL(offset + "sidebar-nav.js", location.href).href;
    script.onload = function () {
      applySidebar(window.__STATWIKI_SIDEBAR);
      finish();
    };
    script.onerror = finish;
    document.head.appendChild(script);
  }
  document.addEventListener("DOMContentLoaded", bootSidebar);
  window.addEventListener("load", function () {
    if (!document.querySelector("#quarto-sidebar .sidebar-menu-container > ul[data-hydrated]")) bootSidebar();
    else schedule();
  });
  window.addEventListener("resize", function () {
    armInfoboxes();
    syncCompact();
    markScrollers();
  });
  document.addEventListener("click", function (event) {
    rememberNavigation(event);
    var target = event.target;
    if (target && target.closest && target.closest(".quarto-btn-toggle, #quarto-sidebar-toggle, a.sidebar-item-toggle")) {
      setTimeout(schedule, 80);
      setTimeout(schedule, 400);
    }
  });
})();
</script>
"""


def katex_macros_json_text() -> str:
    """The shared shorthand table, sorted, for katex_macros.json."""
    return json.dumps(katex_macro_definitions(), ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def katex_macros_literal() -> str:
    """The same table as a JavaScript object literal for the hover preview."""
    return json.dumps(katex_macro_definitions(), ensure_ascii=False, sort_keys=True)


def write_config(chapters, final_notes, questions) -> None:
    share = WIKI / SHARE_IMAGE
    width, height = png_size(share)
    if (width, height) != (SHARE_WIDTH, SHARE_HEIGHT):
        raise SystemExit(f"{SHARE_IMAGE} must be {SHARE_WIDTH} by {SHARE_HEIGHT}, not {width} by {height}")

    preview_js = PREVIEW_JS.replace("/*__KATEX_MACROS__*/{}", katex_macros_literal(), 1)
    if "/*__KATEX_MACROS__*/{}" in preview_js:
        raise SystemExit("The hover preview did not receive the KaTeX macros")
    (WIKI / "_random.html").write_text(
        RANDOM_AND_FILTER_JS
        + preview_js
        + FILE_LINK_JS
        + SIDEBAR_JS
        + ASK_JS
        + WEBR_JS.replace("__RUNNABLE__", json.dumps(runnable_pages())),
        encoding="utf-8",
    )

    finals = "\n".join(f"              - {n['path'].relative_to(WIKI).as_posix()}" for n in final_notes)
    final_block = f"          - section: \"Final preparation\"\n            contents:\n{finals}"

    yml = f"""lang: en
project:
  type: website
  output-dir: _site
  # Quarto's alias pages are redirects. Give each one a canonical link after render.
  # Then write each page's search description and the home page's title and
  # site name, and check the share tags.
  post-render:
    - canonical_redirects.py
    - search_meta.py
    - tools/search_assets.py
    - share_preview.py
    - sidebar_share.py
  # Render the generated pages only, not the course files copied into sources/.
  render:
    - "*.qmd"
    - "labs/*.qmd"
    - "!labs/_*.qmd"
    - "!sources/"
  resources:
    - katex/
    - figures/*.pdf
    - figures/*.tex
    - figures/*.py
    - figures/*-full.png
{chr(10).join(f"    - labs/{name}" for name in LAB_JS)}
{chr(10).join(f"    - webr/{name}" for name in WEBR_FILES)}
    - robots.txt
    - search-rank.js
    - search-data.js
    - home-search.js
    - search-aliases.json
    # Redirects from heading pages that are no longer made to their chapters.
    - articles/*.html
    - {SHARE_IMAGE}
    - wiki.json
    - ask/widget/dist/

website:
  title: {yaml_quote(SITE_NAME)}
  description: {yaml_quote(SITE_DESCRIPTION)}
  # Browser-tab icon: a bivariate normal density in viridis, 16 to 128 px.
  favicon: favicon.ico
  # Public host. Quarto writes sitemap.xml from this and each page's canonical link.
  site-url: "https://www.statwiki.io"
  repo-url: https://github.com/ChrisWnuczynski/stat-wiki
  repo-actions: [edit, issue]
  # Leading slash: the same project file on every page, copied into the site root.
  image: /{SHARE_IMAGE}
  image-alt: {yaml_quote(SHARE_IMAGE_ALT)}
  open-graph:
    description: {yaml_quote(SITE_DESCRIPTION)}
    image: /{SHARE_IMAGE}
    image-alt: {yaml_quote(SHARE_IMAGE_ALT)}
    image-width: {SHARE_WIDTH}
    image-height: {SHARE_HEIGHT}
  twitter-card:
    card-style: summary_large_image
    description: {yaml_quote(SITE_DESCRIPTION)}
    image: /{SHARE_IMAGE}
    image-alt: {yaml_quote(SHARE_IMAGE_ALT)}
  search:
    location: navbar
    type: textbox
{navbar_yaml()}  sidebar:
    style: docked
    collapse-level: 2
    contents:
      - text: Main page
        href: index.qmd
      - text: Overview
        href: overview.qmd
      - text: History
        href: history.qmd
      - text: Random question
        href: questions/random.qmd
      - section: Laboratories
        contents:
          - text: "All laboratories"
            href: labs/index.qmd
          - text: Kernel density estimation
            href: labs/kernel-density.qmd
          - text: "Beta–Binomial updating"
            href: labs/beta-binomial.qmd
          - text: A Markov chain
            href: labs/markov-chain.qmd
          - text: Interval coverage
            href: labs/ci-coverage.qmd
          - text: Distribution explorer
            href: labs/distributions.qmd
      - section: Topics
        href: notes/index.qmd
        contents:
{chr(10).join(topic_sidebar_lines(ARTICLES, DISTRIBUTIONS, WIKI, chapters))}
{final_block}
      - section: Question bank
        contents:
          - text: "Question bank: every question in one list"
            href: questions/index.qmd
          - text: "By topic: the same questions under each chapter"
            href: questions/by-topic.qmd
      - section: Reference
        contents:
          - text: "Lookup pages: glossary, distributions, notation, and formulas"
            href: reference/index.qmd
          - reference/glossary.qmd
          - reference/distributions.qmd
          - reference/notation.qmd
          - reference/formulas.qmd
          - files/index.qmd
  page-navigation: true
  page-footer:
    center: {yaml_quote(footer_text())}

format:
  html:
    # Two themes give a light/dark switch in the top bar; the choice is remembered.
    # theme.scss turns off the themes' Google fonts. The pages use a system stack.
    theme:
      light: [cosmo, theme.scss]
      dark: [darkly, theme.scss]
    css: styles.css
    toc: true
    toc-depth: 2
    toc-location: right
    toc-title: Contents
    # KaTeX is bundled in the katex folder, so equations work offline.
    html-math-method:
      method: katex
      url: /katex/
    smooth-scroll: true
    # Scroll, not wrap: R output is aligned in columns.
    code-overflow: scroll
    link-external-newwindow: true
    # In dark mode, apply the theme before the page is drawn; see _theme-head.html.
    # _katex-macros.html teaches KaTeX the site shorthand used by laboratories.
    include-in-header:
      - _theme-head.html
      - _katex-macros.html
    include-before-body: _theme-body.html
    include-after-body: _random.html
    # One canonical link per page, on the public host, so every page can be indexed.
    canonical-url: true
"""
    assert_sidebar_article_hrefs_once(yml)
    (WIKI / "_quarto.yml").write_text(yml, encoding="utf-8")
    if "noindex" in yml or "nofollow" in yml:
        raise SystemExit("Pages must not send noindex or nofollow")
    robots = (WIKI / "robots.txt").read_text(encoding="utf-8")
    if "User-agent: *" not in robots or "Allow: /" not in robots:
        raise SystemExit("robots.txt must allow every crawler")


OVERVIEW_SOURCE = WIKI / "research" / "content" / "what-is-statistics.md"
OVERVIEW_ANCHORS = (
    "what-the-design-will-support",
    "probability",
    "from-the-sample-back-to-the-parameter",
    "when-a-normal-line-is-the-wrong-shape",
    "many-measurements-and-a-label",
    "a-probability-for-the-parameter",
    "a-path",
    "writing-the-calculation-down",
)


def write_overview() -> None:
    """Rebuild overview.qmd from the encyclopedia source. The public URL stays overview.qmd."""
    if not OVERVIEW_SOURCE.is_file():
        raise SystemExit(f"Missing {OVERVIEW_SOURCE.relative_to(WIKI)}")
    text = OVERVIEW_SOURCE.read_text(encoding="utf-8").strip()
    if history_word_count(text) < 4000:
        raise SystemExit(f"Statistics article is {history_word_count(text)} words; need at least 4000")
    keys = re.findall(r"\{\{cite:([^}]+)\}\}|data-cite-key=\"([^\"]+)\"", text)
    flat = [a or b for a, b in keys]
    if len(flat) < 5 or len(set(flat)) < 2:
        raise SystemExit("Statistics article needs at least 5 citations from 2 sources")
    if not flat or flat[0] != "fisher1935_doe":
        raise SystemExit(f"Statistics article must cite fisher1935_doe first, not {flat[:1]}")
    if "hastings1970" not in flat:
        raise SystemExit("Statistics article dropped hastings1970")
    for anchor in OVERVIEW_ANCHORS:
        if f"{{#{anchor}}}" not in text:
            raise SystemExit(f"Statistics article is missing # {anchor}")
    if 'class="overview-roadmap"' not in text:
        raise SystemExit("Statistics article dropped the roadmap")
    page = WIKI / "overview.qmd"
    page.write_text(
        '---\n'
        'title: "What statistics is"\n'
        'description: "What statistics is, how data become a claim, and how the chapters grow out of that claim."\n'
        '---\n\n'
        + tex_math.convert_tex_delimiters(text)
        + "\n",
        encoding="utf-8",
    )


def distributions_body() -> str:
    """Build the reference sheet from the same catalogue as article infoboxes."""
    lines = [
        "The distributions below use the parameterisation fixed in each card. "
        "The longer kernel table is on the [formula lookup](formulas.qmd) page.",
        "", "## Comparison", "",
        "| Family | Support | Parameters | Mean | Variance |",
        "|:--|:--|:--|:--|:--|",
    ]
    for slug_, item in DISTRIBUTIONS.items():
        page = ARTICLE_DIR / f"{slug_}.qmd"
        label = item["name"] + " distribution"
        cells = [f"[{label}]({href(DIST_SHEET, page)})"]
        cells += [item[key] or "—" for key in ("support", "parameters", "mean", "variance")]
        lines.append("| " + " | ".join(cells) + " |")
    lines += ["", "## Relationships", "", "```{mermaid}", "flowchart LR"]
    for parent, item in DISTRIBUTIONS.items():
        for child in item["related"]:
            lines.append(f'    {parent.replace("-", "_")} --> {child.replace("-", "_")}')
    for slug_, item in DISTRIBUTIONS.items():
        if item["related"] or any(slug_ in parent["related"] for parent in DISTRIBUTIONS.values()):
            lines.append(f'    {slug_.replace("-", "_")}["{item["name"]}"]')
    lines += ["```", ""]
    for kind in ("discrete", "continuous"):
        lines += [f"## {kind.capitalize()}", ""]
        for slug_, item in DISTRIBUTIONS.items():
            if item["kind"] != kind:
                continue
            lines += ["::: {.dist-card}", f"### {item['name']}", "", "| | |", "|---|---|"]
            for field, label in DISTRIBUTION_ROW_LABELS:
                if item[field]:
                    value = rebase_links(item[field], ARTICLE_DIR / f"{slug_}.qmd", DIST_SHEET)
                    lines.append(f"| {label} | {value} |")
            lines += [":::", ""]
    return "\n".join(lines)


def chapter_source(filename: str) -> Path:
    """Chapter files live with the book, except the probability notes."""
    for folder in (BOOK / "chapters", PROBABILITY / "chapters", INFERENCE / "chapters", DATA / "chapters", USING / "chapters", STOCHASTIC / "chapters", LEARNING / "chapters"):
        path = folder / filename
        if path.exists():
            return path
    raise SystemExit(f"Missing chapter: {filename}")


_LIST_MARKER = re.compile(r"^\([a-z]\)\s*$")
_NEXT_LIST_ITEM = re.compile(r"^\([a-z]\)(?:\s*$|\s+\S)")


def strip_trailing_heading(body: str) -> str:
    """Drop a heading that a solution slice swallowed from the next group.

    A heading with paragraphs after it is part of the answer and stays.
    """
    matches = list(re.finditer(r"(?m)^#{1,6} [^\n]*\n?", body))
    if not matches:
        return body
    last = matches[-1]
    if body[last.end() :].strip():
        return body
    return body[: last.start()].rstrip() + "\n"


def keep_display_math_in_list(text: str) -> str:
    """Keep a display equation inside an (a)/(b)/(c) item.

    A marker alone on its line, then $$, makes Pandoc close the item before
    the equation and leave an empty list entry.
    """
    lines = text.split("\n")
    out: list[str] = []
    i = 0
    while i < len(lines):
        if _LIST_MARKER.match(lines[i].rstrip("\r")):
            j = i + 1
            while j < len(lines) and lines[j].strip() == "":
                j += 1
            if j < len(lines) and lines[j].strip() == "$$" and not lines[j].startswith((" ", "\t")):
                out.append(lines[i])
                k = i + 1
                while k < len(lines):
                    row = lines[k]
                    if _NEXT_LIST_ITEM.match(row.rstrip("\r")) or re.match(r"^#{1,6} ", row) or row.startswith("[]{#"):
                        break
                    out.append(row if row.strip() == "" else "    " + row)
                    k += 1
                i = k
                continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)


def main() -> None:
    self_test()
    assert_research_math_delimiters()
    if not BOOK.exists():
        raise SystemExit(f"Missing book: {BOOK}")
    if not PRACTICE_TEX.exists():
        raise SystemExit(f"Missing practice source: {PRACTICE_TEX}")
    clean_output()
    convert_figures()
    from distribution_plots import write_plots

    write_plots(DISTRIBUTIONS, WIKI / "reference" / "plots")

    notes: dict[str, dict] = {}
    questions: list[dict] = []
    answers: list[dict] = []
    book_questions_by_id: dict[str, dict] = {}

    print("Reading the course book")
    for part, files in PARTS:
        for filename, kind in files:
            raw = chapter_source(filename).read_text(encoding="utf-8")
            title = first_heading(raw)
            prose, exercises = extract_exercises(raw)
            if kind == "reference":
                path = WIKI / "reference" / "formulas.qmd"
            else:
                path = WIKI / "notes" / filename
            note = {
                "path": path,
                "title": title,
                "kind": kind,
                "part": part,
                "prose": prose,
                "exercises": [],
            }
            notes[filename] = note
            applied = False
            for lead, ex_id, body in exercises:
                applied = applied or "Applied" in lead
                q_title = exercise_title(body)
                q_path = WIKI / "questions" / f"{ex_id}.qmd"
                record = {
                    "group": "book",
                    "id": ex_id,
                    "title": q_title,
                    "body": without_title(body),
                    "path": q_path,
                    "lead": lead,
                    "part": part,
                    "chapter": title,
                    "chapter_file": filename,
                    "notes_path": path,
                    "answer_id": solution_link(body),
                    "applied": applied,
                    "description": f"Exercise · {title}",
                    "categories": ["Exercises", part, title],
                }
                questions.append(record)
                book_questions_by_id[ex_id] = record
                note["exercises"].append(record)

    for sol_path in (
        BOOK / "chapters" / "bayes-11-solutions.qmd",
        PROBABILITY / "chapters" / "prob-solutions.qmd",
        INFERENCE / "chapters" / "inf-solutions.qmd",
        DATA / "chapters" / "da-solutions.qmd",
        STOCHASTIC / "chapters" / "sp-solutions.qmd",
        LEARNING / "chapters" / "sl-solutions.qmd",
        USING / "chapters" / "ur-solutions.qmd",
    ):
        solutions = sol_path.read_text(encoding="utf-8")
        matches = list(re.finditer(r"^\[\]\{#(sol-[\w-]+)\}", solutions, flags=re.M))
        for i, match in enumerate(matches):
            sol_id = match.group(1)
            end = matches[i + 1].start() if i + 1 < len(matches) else len(solutions)
            body = solutions[match.end() : end]
            body = strip_trailing_heading(body)
            body = keep_display_math_in_list(body)
            linked = re.search(r"\(#(ex-[\w-]+)\)", body)
            ex_id = linked.group(1) if linked else None
            body = re.sub(r"\*\*\[[^\]]*\]\(#ex-[\w-]+\)\.\*\*", "", body, count=1)
            q = book_questions_by_id.get(ex_id or "")
            title = "Answer: " + (q["title"] if q else sol_id)
            answers.append(
                {
                    "group": "book",
                    "id": sol_id,
                    "title": title,
                    "body": body.strip(),
                    "path": WIKI / "answers" / "book" / f"{sol_id}.qmd",
                    "question_id": ex_id,
                    "question_path": q["path"] if q else None,
                    "notes_path": q["notes_path"] if q else None,
                    "description": "Worked answer · " + (q["chapter"] if q else "Applied exercise"),
                    "categories": ["Exercise answers", q["part"] if q else "Bayesian statistics"],
                }
            )

    print("Reading the final-preparation booklet")
    guide = (PREP / "index.qmd").read_text(encoding="utf-8")
    guide = re.sub(
        r"\]\(#sec-distributions\)",
        "](../reference/distributions.qmd)",
        guide,
    )
    # Answers now sit folded inside their question pages; resolve_links
    # turns the remaining #ex- and #sol- anchors into links to those pages.
    guide = re.sub(r"\]\(#sec-ian\)", "](final-bayesian.qmd)", guide)
    guide = re.sub(r"\]\(#sec-alan\)", "](final-applied.qmd)", guide)
    guide = re.sub(r"\]\(#sec-ian-answers\)", "](final-bayesian.qmd)", guide)
    guide = re.sub(r"\]\(#sec-alan-answers\)", "](final-applied.qmd)", guide)
    notes["final-preparation.qmd"] = {
        "path": WIKI / "notes" / "final-preparation.qmd",
        "title": "How to use the final preparation",
        "kind": "notes",
        "part": "Final preparation",
        "prose": guide,
        "exercises": [],
    }

    final_sources = [
        ("final-bayesian.qmd", PREP / "chapters" / "ian.qmd", PREP / "chapters" / "ian-answers.qmd", "Bayesian final questions"),
        ("final-applied.qmd", PREP / "chapters" / "alan.qmd", PREP / "chapters" / "alan-answers.qmd", "Applied final questions"),
    ]
    for note_name, q_file, a_file, fallback_title in final_sources:
        raw = q_file.read_text(encoding="utf-8")
        lines = raw.splitlines()
        first_ex = next(i for i, line in enumerate(lines) if EX_OPEN.match(line))
        prose = "\n".join(lines[:first_ex]).rstrip() + "\n"
        # The source headings are "Ian's Half" and "Alan's Half"; say what each half covers.
        title = fallback_title
        note = {
            "path": WIKI / "notes" / note_name,
            "title": title,
            "kind": "notes",
            "part": "Final preparation",
            "prose": prose,
            "exercises": [],
        }
        notes[note_name] = note
        _, exercises = extract_exercises("## Exercises\n" + "\n".join(lines[first_ex:]))
        for lead, ex_id, body in exercises:
            raw_title = exercise_title(body)
            q_title = plain_question_title(raw_title)
            number = re.match(r"Question\s+(\d+)", raw_title)
            record = {
                "group": "final",
                "n": int(number.group(1)) if number else 99,
                "id": ex_id,
                "title": q_title,
                "body": without_title(body),
                "path": WIKI / "questions" / f"{ex_id}.qmd",
                "lead": lead,
                "part": "Final preparation",
                "chapter": title,
                "chapter_file": note_name,
                "notes_path": note["path"],
                "answer_id": solution_link(body),
                "description": "Final preparation",
                "categories": ["Final preparation", title],
            }
            questions.append(record)
            note["exercises"].append(record)
        answer_text = a_file.read_text(encoding="utf-8")
        blocks = re.split(r"(?=^## Question )", answer_text, flags=re.M)
        for block in blocks:
            heading = re.match(r"## Question .+?\{#(sol-[\w-]+)\}", block)
            if not heading:
                continue
            sol_id = heading.group(1)
            body = re.sub(r"^## Question .+?\n+", "", block, count=1).strip()
            body = re.sub(r"\[Question[^\]]*\]\(#ex-[\w-]+\)\n*", "", body).strip()
            q = next((item for item in note["exercises"] if item["answer_id"] == sol_id), None)
            answers.append(
                {
                    "group": "final",
                    "id": sol_id,
                    "title": "Answer: " + (q["title"] if q else sol_id),
                    "body": body,
                    "path": WIKI / "answers" / "final" / f"{sol_id}.qmd",
                    "question_id": q["id"] if q else None,
                    "question_path": q["path"] if q else None,
                    "notes_path": note["path"],
                    "description": "Final preparation answer",
                    "categories": ["Final preparation answers"],
                }
            )

    print("Converting the practice booklet")
    concept_qs, concept_as, exam_qs, exam_as = load_practice()
    if [q["n"] for q in concept_qs] != list(range(1, 51)):
        raise SystemExit("Concept questions are not numbered 1 through 50")
    if [a["n"] for a in concept_as] != list(range(1, 51)):
        raise SystemExit("Concept answers are not numbered 1 through 50")
    if [a["n"] for a in exam_as] != list(range(1, 60)):
        raise SystemExit(f"Practice answers are not 1 through 59: {[a['n'] for a in exam_as]}")
    if len(exam_qs) != 59:
        raise SystemExit(f"Expected 59 practice questions, found {len(exam_qs)}")

    fragments = {}
    for item in concept_qs:
        fragments[f"cq{item['n']:02d}"] = preprocess_practice_latex(item["text"])
    for item in concept_as:
        fragments[f"ca{item['n']:02d}"] = preprocess_practice_latex(
            "\\textbf{Definitions/notation.} " + item["body"]
        )
    for n, item in enumerate(exam_qs, 1):
        fragments[f"pq{n:02d}"] = preprocess_practice_latex(item["body"])
    for item in exam_as:
        fragments[f"pa{item['n']:02d}"] = preprocess_practice_latex(item["body"])
    converted = pandoc_many(fragments)

    concept_titles = {a["n"]: a["title"] for a in concept_as}
    for item in concept_qs:
        n = item["n"]
        title = plain_question_title(concept_titles.get(n) or item["topic"] or f"Concept {n}")
        questions.append(
            {
                "group": "concepts",
                "n": n,
                "id": f"c-{n:02d}",
                "label": item["label"],
                "title": title,
                "body": converted[f"cq{n:02d}"],
                "path": WIKI / "questions" / f"c-{n:02d}.qmd",
                "notes_path": None,
                "answer_id": f"c-{n:02d}",
                "description": "Concept check · " + item["topic"],
                "categories": ["Concept checks", item["topic"] or "Concept checks"],
                "question_path_for_answer": WIKI / "questions" / f"c-{n:02d}.qmd",
            }
        )
    for item in concept_as:
        n = item["n"]
        answers.append(
            {
                "group": "concepts",
                "id": f"c-{n:02d}",
                "title": f"Answer C{n}. {item['title']}",
                "body": converted[f"ca{n:02d}"],
                "path": WIKI / "answers" / "concepts" / f"c-{n:02d}.qmd",
                "question_path": WIKI / "questions" / f"c-{n:02d}.qmd",
                "notes_path": None,
                "description": "Concept-check answer · " + item["topic"],
                "categories": ["Concept-check answers", item["topic"] or "Concept checks"],
            }
        )
    for n, item in enumerate(exam_qs, 1):
        label = plain_question_title(re.sub(r"^Question\s+\d+\s*:\s*", "", item["title"]).strip())
        questions.append(
            {
                "group": "practice",
                "n": n,
                "id": f"q-{n:02d}",
                "label": item["label"],
                "title": label,
                "body": converted[f"pq{n:02d}"],
                "path": WIKI / "questions" / f"q-{n:02d}.qmd",
                "notes_path": None,
                "answer_id": f"a-{n:02d}",
                "description": "Practice question",
                "categories": ["Practice questions"],
            }
        )
    for item in exam_as:
        n = item["n"]
        answers.append(
            {
                "group": "practice",
                "id": f"a-{n:02d}",
                "title": f"Answer {n}. {item['title']}",
                "body": converted[f"pa{n:02d}"],
                "path": WIKI / "answers" / "practice" / f"a-{n:02d}.qmd",
                "question_path": WIKI / "questions" / f"q-{n:02d}.qmd",
                "notes_path": None,
                "description": "Practice answer",
                "categories": ["Practice answers"],
            }
        )

    # Independently researched depth checks live in a source file alongside
    # the teaching materials. They become ordinary answered question-bank pages.
    for n, item in enumerate(json.loads(DEPTH_QUESTIONS.read_text(encoding="utf-8")), 1):
        qid = item["id"]
        if not re.fullmatch(r"(?:depth|exr)-[a-z0-9-]+", qid):
            raise SystemExit(f"Invalid depth question id: {qid}")
        if item["topic_code"] not in CHAPTER_CODES:
            raise SystemExit(f"Invalid depth question topic: {qid}")
        questions.append({
            "group": "depth", "n": n, "id": qid, "label": "question:" + qid,
            "title": item["title"], "body": item["body"],
            "path": WIKI / "questions" / f"{qid}.qmd", "notes_path": None,
            "answer_id": qid, "description": "Depth check", "topic_code": item["topic_code"],
            "categories": ["Depth checks"],
        })
        answers.append({
            "group": "depth", "id": qid, "title": "Answer: " + item["title"],
            "body": item["answer"], "path": WIKI / "answers" / "depth" / f"{qid}.qmd",
            "question_path": WIKI / "questions" / f"{qid}.qmd",
            "notes_path": None, "description": "Depth-check answer",
            "categories": ["Depth-check answers"],
        })

    print("Writing pages")
    book_index = strip_first_heading((BOOK / "index.qmd").read_text(encoding="utf-8"))
    notes["index.qmd"] = {
        "path": WIKI / "notes" / "index.qmd",
        "title": "Topics",
        "kind": "index",
        "part": "Notes",
        "prose": book_index,
        "exercises": [],
    }

    write_pages(notes, questions, answers)
    import wiki_graph

    for item in wiki_graph.write_graph(
        notes,
        questions,
        answers,
        ARTICLES,
        GLOSSARY,
        HEADING_ANCHORS,
        BOOK_EXAMPLE_BOXES,
        FIGURE_INFO,
        SECTION_SLICES,
        update_ids="--update-ids" in sys.argv,
        retired={s: (chapter.name, anchor) for s, (chapter, anchor) in RETIRED.items()},
        merged=dict(MERGED_ARTICLES),
        known_names=SEARCH_PAGE_ALIASES,
    ):
        print(f"Registry warning: vanished {item}")
    write_retired_pages()
    write_alias_redirect_pages()
    write_file_pages()

    leftover = []
    banned = re.compile(r"\\(vect|mat|BetaDist|GammaDist|InvGamma|xvec|betavec|thetavec|given|ind|eqref|label)\b")
    for path in WIKI.rglob("*.qmd"):
        if path.parts[len(WIKI.parts)] in {"_site", "_build", ".quarto", "_publish", "sources"}:
            continue
        pieces = re.split(r"(```.*?```)", path.read_text(encoding="utf-8"), flags=re.S)
        if any(banned.search(piece) for piece in pieces if not piece.startswith("```")):
            leftover.append(str(path.relative_to(WIKI)))
    if leftover:
        print("LaTeX macros still present in:")
        for name in leftover[:20]:
            print(" ", name)
    assert_no_unconverted_math_delimiters()

    # The wiki teaches each idea on its own pages. It does not send the reader
    # to a numbered section, a supplement or a set of notes somewhere else.
    outside = re.compile(
        r"\b(?:Example|Exercise|Section|Chapter|Theorem|Remark|Definition|Figure|Table|Supplement|Appendix|Lemma"
        r"|Corollary|Proposition)s? \d+\.\d+"
        r"|\bsupplement(?:ary)? notes?\b|\b(?:these|the|lecture|course) notes\b|\btextbook\b|\bthe book\b"
        r"|\bat the back\b|\?\?|\bMinitab\b|\bin lectures?\b|\bthe slides\b",
        re.I,
    )
    # A control character in a source file is almost always a lost backslash,
    # such as \b in \bmod turned into a backspace by a script.
    for path in sorted(SOURCES.rglob("*.qmd")):
        bad = re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", path.read_text(encoding="utf-8"))
        if bad:
            raise SystemExit(f"Control character {bad.group(0)!r} in {path.relative_to(WIKI)}")
    doubled_link_xref = re.compile(
        rf"\b(?:{XREF_NOUNS})\s+\[(?:Equation|Theorem|Lemma|Proposition|Corollary|Definition|Example|Figure|Table|Section|Chapter|Note)\b",
        re.I,
    )
    cited = []
    doubled = []
    for folder in ("notes", "questions", "articles", "reference"):
        for path in sorted((WIKI / folder).rglob("*.qmd")):
            pieces = re.split(r"(```.*?```)", path.read_text(encoding="utf-8"), flags=re.S)
            for piece in pieces:
                if not piece.startswith("```"):
                    cited += [f"{path.relative_to(WIKI)}: {m.group(0)}" for m in outside.finditer(piece)]
                    doubled += [f"{path.relative_to(WIKI)}: {m.group(0)}" for m in DOUBLED_XREF.finditer(piece)]
                    doubled += [f"{path.relative_to(WIKI)}: {m.group(0)}" for m in doubled_link_xref.finditer(piece)]
    if cited:
        raise SystemExit("Pages point at outside material:\n  " + "\n  ".join(cited[:20]))
    if doubled:
        raise SystemExit("Pages contain doubled cross-reference nouns:\n  " + "\n  ".join(doubled[:20]))

    n_topic_chapters = len([fname for _, files in PARTS for fname, kind in files if kind == "notes"])
    n_final_pages = len([n for n in notes.values() if n["kind"] == "notes"]) - n_topic_chapters
    print(f"Topic chapters: {n_topic_chapters}, final-preparation pages: {n_final_pages} ({n_topic_chapters + n_final_pages} total)")
    print(f"Concept articles: {len(ARTICLES)}")
    print(f"Question pages: {len(questions)}, with answers: {sum(1 for q in questions if q.get('answer'))}")
    print("Wiki source is ready.")


if __name__ == "__main__":
    main()
