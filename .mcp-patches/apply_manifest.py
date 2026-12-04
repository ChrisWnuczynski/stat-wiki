from __future__ import annotations

import glob
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def apply_one(manifest_path: Path) -> None:
    m = json.loads(manifest_path.read_text(encoding="utf-8"))
    slug = m["slug"]
    prev = m["prev_slug"]

    # 1. article_leads.json (preserve 1-line-per-key format)
    leads_path = ROOT / "article_leads.json"
    leads_txt = leads_path.read_text(encoding="utf-8").rstrip()
    assert leads_txt.endswith("\n}")
    lead_line = f'  "{slug}": ' + json.dumps(m["article_lead"], ensure_ascii=False)
    leads_txt = leads_txt[:-2] + ",\n" + lead_line + "\n}\n"
    json.loads(leads_txt)
    leads_path.write_text(leads_txt, encoding="utf-8")

    # 2. bibliography.json (insert alphabetically without reformatting existing keys)
    bib_path = ROOT / "bibliography.json"
    bib_lines = bib_path.read_text(encoding="utf-8").splitlines(keepends=True)
    existing_bib = json.loads("".join(bib_lines))["works"]
    for bkey, bval in sorted(m["bibliography"].items()):
        if bkey in existing_bib:
            continue
        formatted = json.dumps({bkey: bval}, indent=2, ensure_ascii=False).splitlines()
        inner = ["  " + ln + "\n" for ln in formatted[1:-1]]
        inner[-1] = inner[-1].rstrip("\n") + ",\n"
        inserted = False
        for idx, ln in enumerate(bib_lines):
            mt = re.match(r'^    "([^"]+)": \{\s*$', ln)
            if mt and mt.group(1) > bkey:
                bib_lines[idx:idx] = inner
                inserted = True
                break
        if not inserted:
            end_idx = len(bib_lines) - 2
            assert bib_lines[end_idx].strip() == "}" and bib_lines[end_idx - 1].startswith("    }")
            bib_lines[end_idx - 1] = bib_lines[end_idx - 1].rstrip("\n") + ",\n"
            inner[-1] = inner[-1].rstrip(",\n") + "\n"
            bib_lines[end_idx:end_idx] = inner
    bib_txt = "".join(bib_lines)
    json.loads(bib_txt)
    bib_path.write_text(bib_txt, encoding="utf-8")

    # 3. citations.py
    cit_path = ROOT / "citations.py"
    cit_lines = cit_path.read_text(encoding="utf-8").splitlines(keepends=True)
    refs_tuple = ", ".join(repr(r) for r in m["citations_refs"])
    new_cit_line = f" (({slug!r},), ({refs_tuple})),\n"
    anchor_cit = f" (({prev!r},),"
    for idx, ln in enumerate(cit_lines):
        if ln.startswith(anchor_cit):
            cit_lines.insert(idx + 1, new_cit_line)
            break
    else:
        raise AssertionError(f"Anchor {anchor_cit} not found in citations.py")
    cit_path.write_text("".join(cit_lines), encoding="utf-8")

    # 4. graph/ids.json (insert alphabetically among article:* keys)
    ids_path = ROOT / "graph" / "ids.json"
    ids_lines = ids_path.read_text(encoding="utf-8").splitlines(keepends=True)
    target_id = f"article:{slug}"
    new_id_line = f'    "{target_id}": "article",\n'
    for idx, ln in enumerate(ids_lines):
        mt = re.match(r'^    "(article:[^"]+)": "article",\s*$', ln)
        if mt and mt.group(1) > target_id:
            ids_lines.insert(idx, new_id_line)
            break
    else:
        raise AssertionError(f"Could not find insertion point for {target_id}")
    ids_txt = "".join(ids_lines)
    json.loads(ids_txt)
    ids_path.write_text(ids_txt, encoding="utf-8")

    # 5. research/baseline.json
    base_path = ROOT / "research" / "baseline.json"
    base_txt = base_path.read_text(encoding="utf-8").rstrip()
    assert base_txt.endswith("\n  }\n}")
    b_words = m["baseline"]["words"]
    b_figs = m["baseline"]["figures"]
    base_add = (
        f",\n  \"{slug}\": {{\n"
        f"    \"words\": {b_words},\n"
        f"    \"figures\": {b_figs}\n"
        f"  }}\n}}\n"
    )
    base_txt = base_txt[:-2] + base_add
    json.loads(base_txt)
    base_path.write_text(base_txt, encoding="utf-8")

    # 6. topic_hubs.py
    th_path = ROOT / "topic_hubs.py"
    th_lines = th_path.read_text(encoding="utf-8").splitlines(keepends=True)
    th_entry = "    " + json.dumps(m["topic_hub_standalone"], ensure_ascii=False) + ",\n"
    anchor_th = f'    {{"slug": "{prev}",'
    for idx, ln in enumerate(th_lines):
        if ln.startswith(anchor_th):
            th_lines.insert(idx + 1, th_entry)
            break
    else:
        raise AssertionError(f"Anchor {anchor_th} not found in topic_hubs.py")
    th_path.write_text("".join(th_lines), encoding="utf-8")

    # 7. topics.py
    top_path = ROOT / "topics.py"
    top_lines = top_path.read_text(encoding="utf-8").splitlines(keepends=True)
    alias_lines = [f'    {json.dumps(k, ensure_ascii=False)}: "{v}",\n' for k, v in m["topics_aliases"].items()]
    for idx, ln in enumerate(top_lines):
        if f': "{prev}",' in ln and idx < 1500:
            ins_at = idx + 1
            while ins_at < len(top_lines) and f': "{prev}",' in top_lines[ins_at]:
                ins_at += 1
            top_lines[ins_at:ins_at] = alias_lines
            break
    else:
        raise AssertionError(f"Alias anchor for {prev} not found in topics.py")

    link_terms_str = ", ".join(json.dumps(t, ensure_ascii=False) for t in m["topics_link_terms"])
    new_link_line = f'    link([{link_terms_str}], "{slug}"),\n'
    for idx, ln in enumerate(top_lines):
        if f', "{prev}"),' in ln and idx > 1500:
            top_lines.insert(idx + 1, new_link_line)
            break
    else:
        raise AssertionError(f"LINKS anchor for {prev} not found in topics.py")

    for sh_key, sh_val in m.get("topics_search_shorthands", {}).items():
        prefix = f'    {json.dumps(sh_key, ensure_ascii=False)}: '
        for idx, ln in enumerate(top_lines):
            if ln.startswith(prefix) and idx > 1750:
                top_lines[idx] = f'{prefix}"{sh_val}",\n'
                break
        else:
            raise AssertionError(f"SEARCH_SHORTHANDS key {sh_key} not found in topics.py")

    top_path.write_text("".join(top_lines), encoding="utf-8")


if __name__ == "__main__":
    for p in sorted(glob.glob(str(ROOT / ".mcp-patches" / "*.json"))):
        apply_one(Path(p))
    print("Successfully applied registry manifest.")
