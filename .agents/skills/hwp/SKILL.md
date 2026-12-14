---
name: hwp
description: Read, inspect, create, and edit Korean HWP/HWPX documents, including thesis formatting, pagination, tables, and PDF export. Use when working with .hwp or .hwpx files or applying a school's document template.
---

# HWP/HWPX document work

Keep the document engine, automation tools, and school-specific formatting rules independent:

- `python-hwpx/`: shared upstream document engine for reading and editing HWPX content, styles, page setup, headers, footers, page numbers, and tables.
- `python-hwpx-automation/`: shared Codex/MCP integration and higher-level workflows, previews, and validation.
- `<institution>-hwp/`: a separate profile containing only that institution's official requirements and notes. The existing `woosong-university-hwp/` profile applies only to Woosong University.

After cloning this repository, initialize the two tool submodules before using them:

```sh
git submodule update --init --recursive
```

## Workflow

1. Identify the document type and the institution whose rules apply. Load only that institution's profile. Never carry formatting rules from one school profile into another.
2. If the matching profile is missing or does not contain current official requirements, use only the requirements and templates supplied for this task. Do not infer mandatory rules from an example thesis PDF.
3. Preserve the original. Make a working copy and edit only the requested output.
4. Inspect page size, margins, fonts, paragraph and heading styles, section breaks, page-number schemes, tables, figures, captions, and contents before changing layout.
5. Prefer the automation workflow for natural-language tasks and validation; use the engine API for precise, scoped edits. Avoid raw XML edits when a supported API exists.
6. Keep each school's formatting rules inside its own `<institution>-hwp/` profile. When adding or updating one school's requirements, change only that profile unless the user explicitly requests a shared tool or workflow change.
7. After edits, reopen and validate the output. Render or export a PDF and inspect every changed page, page breaks, table/figure placement, Roman-to-Arabic pagination, and table-of-contents page references. Report anything that could not be confirmed.

## Format and export limits

- The mature workflow is HWPX. The core engine can read legacy HWP and save as HWPX; writing legacy `.hwp` is experimental. Do not promise a final HWP file unless it has been opened and checked in Hancom.
- The engine does not guarantee final page layout. Use Hancom Office to verify the native layout and refresh page references after pagination changes.
- Preserve font names and layout settings from the supplied template. Do not substitute fonts or infer margins from visual appearance alone.
- Do not claim a school requirement unless it appears in the matching official source. Separate confirmed rules from observations and recommendations.
- Do not upload unpublished thesis content to external services. Use local document workflows unless the user explicitly authorizes another destination.
