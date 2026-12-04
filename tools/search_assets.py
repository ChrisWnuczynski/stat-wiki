"""Pack Quarto's search records into a small header index and deferred bodies.

Keep search.json as the input to Quarto's incremental renderer. Published search
clients should request search-primary.json and only consult the manifest when
the primary results are sparse.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import re
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit

BUCKETS = 24
PRIMARY_GZIP_LIMIT = 600_000
PRIMARY = "search-primary.json"
MANIFEST = "search-shards.json"


def encoded(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def path_of(href: str) -> str:
    return unquote(urlsplit(href).path).lstrip("/")


def index_body(href: str) -> bool:
    path = path_of(href)
    return path != "questions/index.html" and not path.startswith("files/")


def head_key(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold()
    return " ".join(re.findall(r"[^\W_]+", value))


def write_assets(site: Path, glossary_path: Path | None = None) -> tuple[int, int]:
    index = json.loads((site / "search.json").read_text(encoding="utf-8"))
    aliases = site / "search-aliases.json"
    glossary = json.loads(glossary_path.read_text(encoding="utf-8")) if glossary_path and glossary_path.is_file() else {}
    # Reuse Quarto's hrefs and ids, including fragments. The base path (not the
    # section part) determines which bucket owns every record from a page.
    headers: list[dict] = []
    groups: list[list[list[str]]] = [[] for _ in range(BUCKETS)]
    for chunk in index:
        href = chunk["href"]
        header = {key: chunk[key] for key in ("objectID", "href", "title", "section") if key in chunk}
        # A glossary head already present as the chunk title or heading is
        # searchable without also scoring it as a separate synonym.
        existing = {head_key(str(header.get(key, ""))) for key in ("title", "section")}
        heads = [head for head in glossary.get(href, []) if head_key(head) not in existing]
        if heads:
            header["aliases"] = heads
        # Definition/statement leads carry essential disambiguating context.
        # A short sample here is much smaller than including every snippet.
        if index_body(href) and str(chunk.get("section", "")).casefold() in {"definition", "statement"}:
            preview = re.sub(r"^Skip to main content(?:\s|\\n)+", "", chunk.get("text") or "")
            if preview:
                header["text"] = preview[:165]
        headers.append(header)
        if not index_body(href) or not chunk.get("text"):
            continue
        bucket = int.from_bytes(hashlib.sha256(path_of(href).encode()).digest()[:4], "big") % BUCKETS
        groups[bucket].append([chunk.get("objectID", href), chunk["text"]])

    packed = encoded(headers)
    primary_bytes = len(gzip.compress(packed, mtime=0))
    if aliases.is_file():
        primary_bytes += len(gzip.compress(aliases.read_bytes(), mtime=0))
    if primary_bytes >= PRIMARY_GZIP_LIMIT:
        raise SystemExit(f"Search primary and aliases are {primary_bytes:,} bytes gzip; keep below {PRIMARY_GZIP_LIMIT:,}")

    # Content-addressed paths avoid mixing cached manifests with new bodies.
    shard_dir = site / "search-bodies"
    shard_dir.mkdir(exist_ok=True)
    names = []
    for bucket, group in enumerate(groups):
        if not group:
            continue
        payload = encoded(group)
        digest = hashlib.sha256(payload).hexdigest()[:16]
        name = f"{bucket:02d}-{digest}.json"
        (shard_dir / name).write_bytes(payload)
        names.append(f"{shard_dir.name}/{name}")
    (site / PRIMARY).write_bytes(packed)
    (site / MANIFEST).write_bytes(encoded(names))
    for child in shard_dir.glob("*.json"):
        if re.fullmatch(r"[0-9]{2}-[0-9a-f]{16}\.json", child.name) and f"{shard_dir.name}/{child.name}" not in names:
            child.unlink()
    return primary_bytes, len(names)


def patch_quarto_search(site: Path) -> None:
    # Keep Quarto's keyboard/overlay UI. Change only its own index URL.
    bundles = sorted((site / "site_libs").rglob("quarto-search.js"))
    for path in bundles:
        old = 'offsetURL("search.json")'
        new = f'offsetURL("{PRIMARY}")'
        source = path.read_text(encoding="utf-8")
        if source.count(old) == 1 and new not in source:
            path.write_text(source.replace(old, new, 1), encoding="utf-8")
        elif old in source or source.count(new) != 1:
            raise SystemExit(f"Unexpected Quarto search loader in {path}")


if __name__ == "__main__":
    site = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR") or "_site")
    glossary_path = Path(__file__).resolve().parents[1] / "search-glossary-heads.json"
    size, count = write_assets(site, glossary_path)
    patch_quarto_search(site)
    print(f"Search assets: {size:,} bytes gzip for the primary index and aliases; {count} deferred shards")
