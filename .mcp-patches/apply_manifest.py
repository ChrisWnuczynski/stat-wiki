"""Apply a JSON registration manifest to StatWiki's 7 shared registry files."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent


def find_nested_dict(data: dict) -> tuple[str | None, dict]:
    """Return (wrapper_key, mapping) for JSON files that wrap entries under a top-level key."""
    for k, v in data.items():
        if isinstance(v, dict) and len(v) > 20:
            return k, v
    return None, data


def update_article_leads(m: dict) -> None:
    p = ROOT / "article_leads.json"
    text = p.read_text(encoding="utf-8")
    slug = m["slug"]
    if f'"{slug}":' in text:
        return
    prev = m["prev_slug"]
    entry = f'  "{slug}": {json.dumps(m["lead"], ensure_ascii=False)}'
    lines = text.splitlines()
    out = []
    inserted = False
    for line in lines:
        if f'"{prev}":' in line:
            if not line.rstrip().endswith(","):
                line = line.rstrip() + ","
            out.append(line)
            out.append(entry)
            inserted = True
        else:
            out.append(line)
    assert inserted, f"prev_slug {prev!r} not found in article_leads.json"
    p.write_text("\n".join(out) + ("\n" if text.endswith("\n") else ""), encoding="utf-8")


def update_bibliography(m: dict) -> None:
    p = ROOT / "bibliography.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    wrapper, entries = find_nested_dict(data)
    for key, val in m["bib_entries"].items():
        if key not in entries:
            entries[key] = val
    sorted_entries = dict(sorted(entries.items()))
    if wrapper is not None:
        data[wrapper] = sorted_entries
    else:
        data = sorted_entries
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def update_citations(m: dict) -> None:
    p = ROOT / "citations.py"
    text = p.read_text(encoding="utf-8")
    slug = m["slug"]
    if f"('{slug}',)" in text:
        return
    prev = m["prev_slug"]
    keys_tuple = "(" + ", ".join(repr(k) for k in m["citation_keys"]) + ")"
    new_line = f" (('{slug}',), {keys_tuple}),"
    lines = text.splitlines()
    out = []
    inserted = False
    for line in lines:
        out.append(line)
        if f"(('{prev}',)," in line:
            out.append(new_line)
            inserted = True
    assert inserted, f"prev_slug {prev!r} not found in citations.py"
    p.write_text("\n".join(out) + "\n", encoding="utf-8")


def update_graph_ids(m: dict) -> None:
    p = ROOT / "graph" / "ids.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    wrapper, ids = find_nested_dict(data)
    ids[f"article:{m['slug']}"] = "article"
    sorted_ids = dict(sorted(ids.items()))
    if wrapper is not None:
        data[wrapper] = sorted_ids
    else:
        data = sorted_ids
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def update_baseline(m: dict, words: int | None = None) -> None:
    p = ROOT / "research" / "baseline.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    if words is None:
        built = ROOT / "articles" / f"{m['slug']}.qmd"
        if built.is_file():
            words = len(built.read_text(encoding="utf-8").split())
        else:
            src = ROOT / "research" / "content" / f"{m['slug']}.md"
            words = len(src.read_text(encoding="utf-8").split())
    data[m["slug"]] = {"words": words, "figures": m.get("baseline_figures", 0)}
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def update_topic_hubs(m: dict) -> None:
    p = ROOT / "topic_hubs.py"
    text = p.read_text(encoding="utf-8")
    slug = m["slug"]
    if f'"slug": "{slug}"' in text:
        return
    prev = m["prev_slug"]
    new_line = "    " + json.dumps(m["topic_hub"], ensure_ascii=False) + ","
    lines = text.splitlines()
    out = []
    inserted = False
    for line in lines:
        out.append(line)
        if f'"slug": "{prev}"' in line:
            out.append(new_line)
            inserted = True
    assert inserted, f"prev_slug {prev!r} not found in topic_hubs.py"
    p.write_text("\n".join(out) + "\n", encoding="utf-8")


def update_topics(m: dict) -> None:
    p = ROOT / "topics.py"
    text = p.read_text(encoding="utf-8")
    slug = m["slug"]
    if f'"{slug}"' in text:
        return
    prev = m["prev_slug"]
    lines = text.splitlines()

    last_alias_idx = -1
    for i, line in enumerate(lines):
        if f': "{prev}",' in line:
            last_alias_idx = i
    assert last_alias_idx != -1, f"No alias for {prev!r} found in topics.py"
    alias_lines = [f'    {json.dumps(k, ensure_ascii=False)}: "{slug}",' for k in m["topic_aliases"]]
    lines = lines[: last_alias_idx + 1] + alias_lines + lines[last_alias_idx + 1 :]

    link_idx = -1
    for i, line in enumerate(lines):
        if f', "{prev}"),' in line and line.lstrip().startswith("link("):
            link_idx = i
    assert link_idx != -1, f"No link() for {prev!r} found in topics.py"
    terms_json = json.dumps(m["topic_link_terms"], ensure_ascii=False)
    lines.insert(link_idx + 1, f'    link({terms_json}, "{slug}"),')
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    manifest_path = Path(sys.argv[1])
    m = json.loads(manifest_path.read_text(encoding="utf-8"))
    if "--update-baseline-only" in sys.argv:
        update_baseline(m)
        print(f"Updated baseline word count for {m['slug']}")
        return
    update_article_leads(m)
    update_bibliography(m)
    update_citations(m)
    update_graph_ids(m)
    update_baseline(m)
    update_topic_hubs(m)
    update_topics(m)
    print(f"Registered {m['slug']} in all 7 shared registry files.")


if __name__ == "__main__":
    main()
