#!/usr/bin/env python3
"""Update an HTML paper reader's reference list from a per-paper DOI map.

Converts each bibliography section (<section ... class="thebibliography" ...>)
from <dl> or <ul> to <ol class="entries">, ensures minimal hanging-indent and
DOI wrapping CSS is present, and appends clickable https://doi.org/... links
keyed by each entry's id="X<citekey>" anchor. Idempotent: safe to re-run
after every make4ht rebuild or DOI-list edit.

Usage:
    python3 paper-html/add_dois.py gatekeeping-experts-dilemma
    python3 paper-html/add_dois.py --html path/to/index.html --dois path/to/dois.json
    python3 paper-html/add_dois.py gatekeeping-experts-dilemma --dry-run
"""

from __future__ import annotations

import argparse
import html
import json
import pathlib
import re
import sys
import urllib.parse

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

BIB_SECTION_RE = re.compile(
    r"(<section\b[^>]*\bclass=['\"][^'\"]*\bthebibliography\b[^'\"]*['\"][^>]*>)(.*?)(</section>)",
    re.DOTALL,
)
DD_ENTRY_RE = re.compile(
    r"(?:<dt>\s*</dt>\s*)?<dd>\s*<a\s+id=['\"]([^'\"]+)['\"]\s*>\s*</a>(.*?)</dd>",
    re.DOTALL,
)
LI_ENTRY_RE = re.compile(
    r"<li\s+id=['\"]([^'\"]+)['\"]\s*>(.*?)</li>",
    re.DOTALL,
)
EXISTING_DOI_LINK_RE = re.compile(
    r"\s*<a\s+href=['\"]https://doi\.org/[^'\"]+['\"]>https://doi\.org/[^<]+</a>\s*$",
    re.DOTALL,
)

CSS_ADD_RULES = [
    (".entries{", ".entries{list-style:none;padding:0}"),
    (".entries li{", ".entries li{margin:0 0 1em;padding-left:1.5em;text-indent:-1.5em}"),
    (".entries li:target", ".entries li:target{background:#fff1c8}"),
]

CSS_SYNC_RULES = [
    (
        re.compile(r"\.entries a\[href\]\{[^}]*\}"),
        ".entries a[href]{font-size:.82em;color:#013f0d;text-decoration:none;overflow-wrap:anywhere}",
    ),
    (
        re.compile(r"\.entries a\[href\]:hover\{[^}]*\}"),
        ".entries a[href]:hover{color:#1de9b6;text-decoration:none}",
    ),
]


def normalize_doi(raw: str) -> str:
    doi = raw.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/", "http://dx.doi.org/", "doi:", "DOI:"):
        if doi.startswith(prefix):
            doi = doi[len(prefix):].strip()
    return doi


def format_doi_link(doi: str) -> str:
    # Preserve standard DOI characters readable while escaping query/HTML specials
    encoded = urllib.parse.quote(doi, safe="/:()_-.;,[]+@")
    href = html.escape(f"https://doi.org/{encoded}", quote=True)
    text = html.escape(f"https://doi.org/{doi}", quote=False)
    return f'<a href="{href}">{text}</a>'


def strip_x_prefix(anchor_id: str) -> str:
    if anchor_id.startswith("Xsupp"):
        return anchor_id[5:]
    if anchor_id.startswith("X"):
        return anchor_id[1:]
    return anchor_id


def ensure_css(doc: str) -> tuple[str, list[str]]:
    style_m = re.search(r"(<style\b[^>]*>)(.*?)(</style>)", doc, re.DOTALL)
    if not style_m:
        return doc, []
    css = style_m.group(2)
    changed: list[str] = []
    added: list[str] = []
    for needle, rule in CSS_ADD_RULES:
        if needle not in css:
            added.append(rule)
            changed.append(rule)
    for pattern, rule in CSS_SYNC_RULES:
        m = pattern.search(css)
        if m:
            if m.group(0) != rule:
                css = css[:m.start()] + rule + css[m.end():]
                changed.append(rule)
        else:
            added.append(rule)
            changed.append(rule)
    if not changed:
        return doc, []
    new_css = css.rstrip() + ("\n" + "\n".join(added) if added else "") + "\n"
    new_doc = doc[:style_m.start(2)] + new_css + doc[style_m.end(2):]
    return new_doc, changed


def process_bibliography(
    section_body: str,
    dois: dict[str, str],
    seen_keys: set[str],
    linked_keys: set[str],
    missing_keys: list[str],
    replaced_count: list[int],
) -> tuple[str, int]:
    stripped = section_body.strip()
    if stripped.startswith("<dl"):
        entries = list(DD_ENTRY_RE.finditer(section_body))
        expected = len(re.findall(r"<dd\b", section_body))
        if len(entries) != expected:
            raise ValueError(f"Expected {expected} <dd> entries, parsed {len(entries)}; aborting to avoid data loss.")
    elif stripped.startswith("<ul") or stripped.startswith("<ol"):
        entries = list(LI_ENTRY_RE.finditer(section_body))
        expected = len(re.findall(r"<li\b", section_body))
        if len(entries) != expected:
            raise ValueError(f"Expected {expected} <li> entries, parsed {len(entries)}; aborting to avoid data loss.")
    else:
        raise ValueError(f"Unrecognized bibliography container starting with: {stripped[:60]!r}")

    items: list[str] = []
    for m in entries:
        anchor_id = m.group(1)
        body = m.group(2)
        citekey = strip_x_prefix(anchor_id)
        seen_keys.add(citekey)

        # Remove any previously appended DOI link so re-runs stay idempotent.
        had_link = bool(EXISTING_DOI_LINK_RE.search(body))
        body = EXISTING_DOI_LINK_RE.sub("", body).strip()
        if had_link:
            replaced_count[0] += 1

        doi = dois.get(anchor_id) or dois.get(citekey)
        if doi:
            body = f"{body} {format_doi_link(doi)}"
            linked_keys.add(citekey)
        else:
            missing_keys.append(anchor_id)

        items.append(f'<li id="{anchor_id}">{body}</li>')

    return '<ol class="entries">\n' + "\n".join(items) + "\n</ol>", len(items)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("slug", nargs="?", help="Paper slug under content/research/<slug>/ and paper-html/dois/<slug>.json")
    parser.add_argument("--html", type=pathlib.Path, help="Path to HTML reader file")
    parser.add_argument("--dois", type=pathlib.Path, help="Path to JSON file mapping citekey -> DOI")
    parser.add_argument("--dry-run", action="store_true", help="Report changes without modifying the HTML file")
    args = parser.parse_args()

    if args.slug:
        html_path = args.html or REPO_ROOT / "content" / "research" / args.slug / "html" / "index.html"
        dois_path = args.dois or REPO_ROOT / "paper-html" / "dois" / f"{args.slug}.json"
    elif args.html and args.dois:
        html_path = args.html
        dois_path = args.dois
    else:
        parser.error("Provide a paper <slug> or both --html and --dois.")

    if not html_path.is_file():
        print(f"ERROR: HTML file not found: {html_path}", file=sys.stderr)
        return 1
    if not dois_path.is_file():
        print(f"ERROR: DOI map not found: {dois_path}", file=sys.stderr)
        return 1

    raw_dois = json.loads(dois_path.read_text(encoding="utf-8"))
    dois = {k: normalize_doi(v) for k, v in raw_dois.items() if v}

    original = html_path.read_text(encoding="utf-8")
    before_bytes = len(original.encode("utf-8"))

    matches = list(BIB_SECTION_RE.finditer(original))
    if not matches:
        print(f"ERROR: No bibliography section found in {html_path}", file=sys.stderr)
        return 1

    seen_keys: set[str] = set()
    linked_keys: set[str] = set()
    missing_keys: list[str] = []
    replaced_count = [0]
    total_entries = 0

    parts: list[str] = []
    last_end = 0
    for m in matches:
        parts.append(original[last_end:m.start(2)])
        new_body, count = process_bibliography(m.group(2), dois, seen_keys, linked_keys, missing_keys, replaced_count)
        parts.append(new_body)
        last_end = m.end(2)
        total_entries += count
    parts.append(original[last_end:])

    updated = "".join(parts)
    updated, added_css = ensure_css(updated)
    after_bytes = len(updated.encode("utf-8"))

    unused_keys = sorted(set(dois) - seen_keys - {f"X{k}" for k in seen_keys})

    print(f"File: {html_path}")
    print(f"Bibliography sections converted to <ol class=\"entries\">: {len(matches)}")
    print(f"Total entries: {total_entries} (unique keys: {len(seen_keys)})")
    print(f"DOIs linked: {len(linked_keys)} unique (previously present & refreshed: {replaced_count[0]})")
    print(f"CSS rules added: {len(added_css)}")
    print(f"Entries without DOI in map ({len(missing_keys)}): {', '.join(missing_keys) if missing_keys else '(none)'}")
    if unused_keys:
        print(f"WARNING - unused DOI map keys ({len(unused_keys)}): {', '.join(unused_keys)}")
    print(f"Bytes: {before_bytes:,} -> {after_bytes:,} ({after_bytes - before_bytes:+,})")
    print(f"Headroom below 2,000,000 B: {2_000_000 - after_bytes:,} B | below 2 MiB (2,097,152 B): {2_097_152 - after_bytes:,} B")

    if args.dry_run:
        print("Dry run: no file written.")
        return 0

    if updated != original:
        html_path.write_text(updated, encoding="utf-8")
        print("Updated HTML written.")
    else:
        print("No changes needed (already up to date).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
