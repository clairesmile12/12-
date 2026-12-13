#!/usr/bin/env python3
"""Check the distributable writing-skill files without reading evaluation data.

Run from any directory: python maintenance/check_runtime.py
Use --manifest PATH to save the same JSON result. Structural checks do not
measure academic accuracy or verify external links and literature claims.
"""

import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit


def audit(root):
    errors = []
    references = sorted((root / "references").glob("*.md"))
    markdown = [root / "SKILL.md", *references]
    runtime = [*markdown, root / "agents/openai.yaml"]
    runtime += sorted(p for p in (root / "assets").rglob("*") if p.is_file())
    files = []
    local_links = 0
    doi_links = set()
    routed = set()
    metrics_hosts = {"peeref.com", "cochat.ai", "deskready.eu", "researchguru.ai", "scholar4ai.com"}
    link_pattern = re.compile(r'\[[^\]]*\]\(([^\s)]+)(?:\s+"[^"]*")?\)')
    if not references:
        errors.append("No reference Markdown files found")
    for path in runtime:
        if not path.is_file():
            errors.append(f"Missing runtime file: {path.relative_to(root)}")
            continue
        raw = path.read_bytes()
        files.append({"path": path.relative_to(root).as_posix(), "bytes": len(raw),
                      "sha256": hashlib.sha256(raw).hexdigest()})
    for path in markdown:
        if not path.is_file():
            continue
        source = path.read_text(encoding="utf-8")
        label = path.relative_to(root).as_posix()
        if re.search(r"^(?:<<<<<<< |=======|>>>>>>> )", source, re.M):
            errors.append(f"Conflict marker: {label}")
        for target in link_pattern.findall(source):
            url = urlsplit(target)
            if url.scheme or url.netloc:
                host = (url.hostname or "").lower()
                if host in {"doi.org", "dx.doi.org"}:
                    doi_links.add(unquote(url.path.lstrip("/")).lower())
                if any(host == h or host.endswith("." + h) for h in metrics_hosts):
                    errors.append(f"Legacy metric source in runtime: {label}: {target}")
                continue
            local_links += 1
            resolved = (path.parent / unquote(url.path)).resolve() if url.path else path.resolve()
            if not resolved.is_relative_to(root):
                errors.append(f"Link leaves runtime package: {label}: {target}")
                continue
            rel = resolved.relative_to(root).as_posix()
            if rel.startswith("evals/"):
                errors.append(f"Runtime depends on evaluation files: {label}: {target}")
            if not resolved.is_file():
                errors.append(f"Missing link target: {label}: {target}")
                continue
            if path.name == "SKILL.md" and rel.startswith("references/"):
                routed.add(rel)
            if url.fragment:
                dest = resolved.read_text(encoding="utf-8")
                ids = set(re.findall(r'<a\s+(?:id|name)=["\']([^"\']+)["\']', dest))
                for heading in re.findall(r"^#{1,6}\s+(.+)$", dest, re.M):
                    ids.add(re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-"))
                if unquote(url.fragment) not in ids:
                    errors.append(f"Missing anchor: {label}: {target}")
    for path in references:
        if path.relative_to(root).as_posix() not in routed:
            errors.append(f"Reference absent from main routing: {path.name}")
    return {
        "scope": "SKILL.md, references, agents metadata, assets; evaluation files excluded",
        "reference_files": len(references),
        "runtime_files": len(files),
        "local_markdown_links_checked": local_links,
        "unique_doi_link_count": len(doi_links),
        "doi_count_meaning": "Linked identifiers only; not a count of fully read or validated papers",
        "files": files,
        "doi_links": sorted(doi_links),
        "errors": errors,
        "status": "pass" if not errors else "fail",
        "limits": "No external-URL verification, statistical rerun, blind model comparison, or human validation",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill-root", type=Path,
                        default=Path(__file__).resolve().parents[1] / ".agents/skills/empirical-paper-writing")
    parser.add_argument("--manifest", type=Path)
    args = parser.parse_args()
    result = audit(args.skill_root.resolve())
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.manifest:
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(output, encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k not in {"files", "doi_links"}}, ensure_ascii=False))
    raise SystemExit(0 if result["status"] == "pass" else 1)


if __name__ == "__main__":
    main()
