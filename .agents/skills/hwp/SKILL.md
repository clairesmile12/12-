---
name: hwp
description: Read, inspect, create, and edit Korean HWP/HWPX documents, including thesis formatting, pagination, tables, and PDF export. Use when working with .hwp or .hwpx files or applying a school's document template.
---

# HWP/HWPX document work

Use the bundled upstream projects as separate components:

- `python-hwpx/`: document engine for reading and editing HWPX content, styles, page setup, headers, footers, page numbers, and tables.
- `python-hwpx-automation/`: Codex/MCP integration and higher-level document workflows, previews, and validation.

After cloning this repository, initialize the two submodules before using them:

```sh
git submodule update --init --recursive
```

## Workflow

1. Identify whether the source is legacy `.hwp` or modern `.hwpx`. Inspect the source and any official school guide/template before choosing formatting values. A formatted thesis PDF is evidence of appearance, not proof of every mandatory school rule.
2. Preserve the original. Make a working copy and edit only the requested output.
3. Inspect page size, margins, fonts, paragraph and heading styles, section breaks, page-number schemes, tables, figures, captions, and contents before changing layout.
4. Prefer the automation workflow for natural-language tasks and validation; use the engine API for precise, scoped edits. Avoid raw XML edits when a supported API exists.
5. Keep the requested school's requirements as the source of truth. For a Woosong thesis, first read the current official requirements and templates in `woosong-university-hwp/` when supplied. Preserve the document's approved title-page and preliminary-page structure.
6. After edits, reopen and validate the output. Render or export a PDF and inspect every changed page, page breaks, table/figure placement, Roman-to-Arabic pagination, and table-of-contents page references. Report any part that could not be confirmed.

## Format and export limits

- The mature workflow is HWPX. The core engine can read legacy HWP and save as HWPX; writing legacy `.hwp` is experimental. Do not promise a final HWP file unless it has been opened and checked in Hancom.
- The engine does not guarantee final page layout. Use Hancom Office to verify the native layout and refresh page references after pagination changes.
- Preserve font names and layout settings from the supplied template. Do not substitute fonts or infer margins from visual appearance alone.
- Do not claim a school requirement unless it appears in the official source. Separate confirmed rules from observations and recommendations.
- Do not upload unpublished thesis content to external services. Use local document workflows unless the user explicitly authorizes another destination.
