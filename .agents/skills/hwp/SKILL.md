---
name: hwp
description: Read, inspect, create, and edit Korean HWP/HWPX documents, including thesis formatting, pagination, tables, and PDF export. Use when working with .hwp or .hwpx files or applying a school's document template.
---

# HWP/HWPX document work

Use one integrated editing toolchain and keep school rules in separate profiles:

- `python-hwpx-automation/`: the single upstream tool bundle for Codex/MCP editing workflows, previews, and validation. Its setup installs the compatible `python-hwpx` document engine, so no separate engine checkout is needed.
- `<institution>-hwp/`: a separate profile containing only that institution's official requirements and notes. The existing `woosong-university-hwp/` profile applies only to Woosong University.

After cloning this repository, initialize the tool submodule before using it:

```sh
git submodule update --init --recursive
```

## Workflow

1. Identify the document type and the institution whose rules apply. Load only that institution's profile. Never carry formatting rules from one school profile into another.
2. If the matching profile is missing or does not contain current official requirements, use only the requirements and templates supplied for this task. Do not infer mandatory rules from an example thesis PDF.
3. Preserve the original. Make a working copy and edit only the requested output.
4. Inspect page size, margins, fonts, paragraph and heading styles, section breaks, page-number schemes, tables, figures, captions, and contents before changing layout.
5. Use the integrated automation workflow for natural-language editing and validation. Use its supported document-engine API for precise, scoped edits. Avoid raw XML edits when a supported API exists.
6. Keep each school's formatting rules inside its own `<institution>-hwp/` profile. When adding or updating one school's requirements, change only that profile unless the user explicitly requests a shared tool or workflow change.
7. After edits, reopen and validate the output. Render or export a PDF and inspect every changed page, page breaks, table/figure placement, Roman-to-Arabic pagination, and table-of-contents page references. Report anything that could not be confirmed.

## Format and export limits

- The mature workflow is HWPX. The integrated engine can read legacy HWP and save as HWPX; writing legacy `.hwp` is experimental. Do not promise a final HWP file unless it has been opened and checked in Hancom.
- The engine does not guarantee final page layout. Use Hancom Office to verify the native layout and refresh page references after pagination changes.
- Preserve font names and layout settings from the supplied template. Do not substitute fonts or infer margins from visual appearance alone.
- Do not claim a school requirement unless it appears in the matching official source. Separate confirmed rules from observations and recommendations.
- Do not upload unpublished thesis content to external services. Use local document workflows unless the user explicitly authorizes another destination.

## Windows setup for another Codex account

First check the active Codex skills directory. Reuse a working installation when available. For a fresh installation, use Git and Python 3.10+ with venv and pip. Run in PowerShell from a writable working directory. Replace `python` with the Python executable path if needed.

```powershell
$ErrorActionPreference = 'Stop'
$root = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$skill = Join-Path $root 'skills/hwp'
if (Test-Path $skill) { throw "Existing skill at $skill. Check it before reinstalling." }
$repo = Join-Path $PWD ("hwp-source-" + [guid]::NewGuid())
git clone --depth 1 https://github.com/clairesmile12/12-.git $repo
if ($LASTEXITCODE) { throw 'Repository clone failed' }
$src = Join-Path $repo '.agents/skills/hwp'
New-Item -ItemType Directory -Force (Split-Path $skill) | Out-Null
Copy-Item -LiteralPath $src -Destination $skill -Recurse
$module = Join-Path $skill 'python-hwpx-automation'
$rev = git -C $repo rev-parse HEAD:.agents/skills/hwp/python-hwpx-automation
if ($LASTEXITCODE) { throw 'Missing submodule revision' }
git clone --no-checkout https://github.com/airmang/python-hwpx-automation.git $module
if ($LASTEXITCODE) { throw 'Tool clone failed' }
git -C $module checkout --detach $rev
if ($LASTEXITCODE) { throw 'Tool checkout failed' }
python -m venv "$skill/.venv"
if ($LASTEXITCODE) { throw 'Python environment creation failed' }
$py = Join-Path $skill '.venv/Scripts/python.exe'
& $py -m pip install $module 'python-hwpx==7.3.1'
if ($LASTEXITCODE) { throw 'Dependency installation failed' }
& $py -m pip check
& "$skill/.venv/Scripts/hwpx.exe" --version
```

Use the skill's own `.venv/Scripts/python.exe` and `.venv/Scripts/hwpx.exe` on Windows. The tested combination is python-hwpx-automation 8.3.2 and python-hwpx 7.3.1. Use `HwpxDocument.open(path)` and `doc.save(new_path)`. Check for image-only pages before text formatting. Use Hancom Viewer for read-only inspection if installed. Keep manuscripts and virtual environments outside the GitHub repository.
