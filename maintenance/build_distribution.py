#!/usr/bin/env python3
"""Build the current Chinese distribution from the single maintained skill.

No third-party dependencies, credentials, network access, or account installation.
Run with an immutable source commit, for example:
  python maintenance/build_distribution.py --source-commit <40-char-sha>

Generated files replace the current copies in dist/. The maintained research
instructions and evaluation files are never rewritten by this builder.
"""

import argparse
import hashlib
import io
import json
import posixpath
import re
import zipfile
from datetime import date
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

from check_runtime import audit


REPOSITORY = "https://github.com/clairesmile12/12-"
SKILL_NAME = "empirical-paper-writing"
PLUGIN_NAME = "empirical-paper-writing-cn"
LINK_RE = re.compile(r'\[([^\]]*)\]\(([^\s)]+)(?:\s+"[^\"]*")?\)')
ANCHOR_RE = re.compile(r'<a\s+(?:id|name)=["\']([^"\']+)["\']\s*>\s*</a>')
URL_RE = re.compile(r'https?://[^\s)\]>"\']+')


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def checked_sources(repo):
    root = repo / ".agents" / "skills" / SKILL_NAME
    report = audit(root.resolve())
    if report["status"] != "pass":
        raise ValueError(f"Source audit failed: {report['errors']}")
    saved = json.loads((repo / "maintenance/runtime-manifest.json").read_text(encoding="utf-8"))
    actual = {f["path"]: f["sha256"] for f in report["files"]}
    expected = {f["path"]: f["sha256"] for f in saved["files"]}
    if actual != expected:
        raise ValueError("Runtime manifest is stale; review source changes before packaging")
    paths = ["SKILL.md", *sorted(p for p in actual if p.startswith("references/") and p.endswith(".md"))]
    members = {p: (root / p).read_bytes() for p in paths}
    for path, raw in members.items():
        raw.decode("utf-8")
        if raw.startswith(b"\xef\xbb\xbf"):
            raise ValueError(f"Unexpected UTF-8 BOM: {path}")
    frontmatter = members["SKILL.md"].decode("utf-8").split("---\n", 2)
    if len(frontmatter) != 3 or frontmatter[0]:
        raise ValueError("SKILL.md must start with YAML frontmatter")
    fields = dict(line.split(": ", 1) for line in frontmatter[1].strip().splitlines())
    if fields.get("name") != SKILL_NAME or not fields.get("description"):
        raise ValueError("Invalid skill name or description")
    if set(fields) != {"name", "description"}:
        raise ValueError("Unexpected source frontmatter; review compatibility")
    return members, report, fields


def deterministic_zip(members, release_date):
    target = io.BytesIO()
    stamp = (release_date.year, release_date.month, release_date.day, 0, 0, 0)
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path, raw in members.items():
            rel = PurePosixPath(path)
            if rel.is_absolute() or ".." in rel.parts or "\\" in path:
                raise ValueError(f"Unsafe ZIP path: {path}")
            if any(p.startswith(".") for p in rel.parts):
                raise ValueError(f"Hidden file in distribution: {path}")
            entry = zipfile.ZipInfo(path, date_time=stamp)
            entry.create_system = 0
            entry.external_attr = 0o100644 << 16
            entry.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(entry, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    result = target.getvalue()
    with zipfile.ZipFile(io.BytesIO(result)) as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP CRC check failed")
        if archive.namelist() != list(members):
            raise ValueError("ZIP file list differs from intended members")
        for path, raw in members.items():
            if archive.read(path) != raw:
                raise ValueError(f"ZIP content mismatch: {path}")
    return result


def merge_for_chat(members, source_commit, release_date):
    texts = {path: raw.decode("utf-8") for path, raw in members.items()}
    module_ids = {path: f"M{i:02d}" for i, path in enumerate(texts)}
    titles = {path: re.search(r"^#\s+(.+)$", body, re.M).group(1) for path, body in texts.items()}
    index = "\n".join(f"{module_ids[path]} | {titles[path]} | {path}" for path in texts)
    intro = f"""经营学写作：普通对话完整资料
分发日期：{release_date.isoformat()}
内容来源：{REPOSITORY}/tree/{source_commit}/.agents/skills/{SKILL_NAME}

使用方式
将本文件作为文本附件或知识库资料提供给支持该功能的 AI 软件，再发送自己的研究任务。
是否读取附件、可以读取多少内容、是否有联网和代码工具，由实际软件决定。
上传本文件是提供本次任务资料，不等于永久安装技能，也不证明已经完整阅读。
本文件完整合并入口及全部参考模块；按任务选择相关模块，不要求每次全量审查。
表中“参见本文件模块”已经改为本文件定位；其他原始文件名可在下面索引中查找。
已保留原文事实、推断、待确认的区别及未完成独立验收的标注。

可复制的启动提示词
请按我上传的《经营学写作：普通对话完整资料》处理接下来的任务。
先读 M00，根据任务定位并读取相关模块，再开始工作；无法读取时直接说明。
说明你实际读取的模块与材料范围，不要宣称已经永久安装、阅读全文或完成未执行的验证。
只翻译、润色或排版时直接交付，不启动完整研究审查。
研究任务区分原文证据、合理推断和待确认事项；不编造文献、数据、结果或已完成的修改。
没有联网或数据工具时先做能够完成的部分，查新与实证结论据实保留待核。
我的具体任务是：［在此填写任务、研究领域、可用材料及希望的输出］。

模块索引
{index}

以下为完整正文。模块内的旧日期或 draft 标注属于原始学习记录，分发日期不替代它们。
"""
    output = [intro]
    records = []
    links_rewritten = 0
    for path, source in texts.items():
        def rewrite_link(match):
            nonlocal links_rewritten
            label, target = match.groups()
            url = urlsplit(target)
            if url.scheme or url.netloc:
                return match.group(0)
            destination = posixpath.normpath(posixpath.join(posixpath.dirname(path), unquote(url.path))) if url.path else path
            if destination not in module_ids:
                raise ValueError(f"Unresolved chat reference: {path}: {target}")
            links_rewritten += 1
            section = f"，小节 {unquote(url.fragment).upper()}" if url.fragment else ""
            return f"{label}（参见本文件模块 {module_ids[destination]}：{titles[destination]}{section}）"

        body = LINK_RE.sub(rewrite_link, source)
        body = ANCHOR_RE.sub(lambda m: f"[小节定位：{m.group(1).upper()}]", body)
        for match in LINK_RE.finditer(body):
            parsed = urlsplit(match.group(2))
            if not (parsed.scheme or parsed.netloc):
                raise ValueError(f"Chat export contains a local file link: {path}")
        if URL_RE.findall(body) != URL_RE.findall(source):
            raise ValueError(f"External links changed while merging: {path}")
        module = module_ids[path]
        start, end = f"【模块起点：{module}】", f"【模块结束：{module}】"
        if start in source or end in source:
            raise ValueError("Module delimiter collides with original content")
        output.append(f"\n{start}\n原文件：{path}\n\n{body}\n{end}\n")
        records.append({"module": module, "source_path": path,
                        "source_sha256": sha256(members[path]),
                        "merged_body_sha256": sha256(body.encode("utf-8"))})
    result = "\n".join(output)
    for record in records:
        module = record["module"]
        start, end = f"【模块起点：{module}】", f"【模块结束：{module}】"
        if result.count(start) != 1 or result.count(end) != 1:
            raise ValueError(f"Incomplete or duplicate module: {module}")
    return result.encode("utf-8"), records, links_rewritten


def build(repo, source_commit, release_date, version):
    members, report, fields = checked_sources(repo)
    standard = deterministic_zip(members, release_date)
    plugin_manifest = {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        "name": PLUGIN_NAME,
        "version": version,
        "description": fields["description"],
        "repository": REPOSITORY,
        "extensions": {
            "com.doubao": {
                "displayName": {"zh": "经营学论文写作", "en": "Management Research Writing"},
                "displayDescription": {
                    "zh": "从零选题、证据核查、研究设计、成稿、返修回复与投稿材料准备。",
                    "en": "Research topics, evidence checks, study design, drafting, reviewer responses and submission materials."
                }
            }
        }
    }
    plugin_members = {"plugin.json": json_bytes(plugin_manifest)}
    plugin_members.update({f"skills/{SKILL_NAME}/{path}": raw for path, raw in members.items()})
    plugin = deterministic_zip(plugin_members, release_date)
    chat, modules, rewritten = merge_for_chat(members, source_commit, release_date)
    if rewritten != report["local_markdown_links_checked"]:
        raise ValueError("Chat merge did not rewrite every runtime document link")
    outputs = {
        "empirical-paper-writing-skill.zip": standard,
        "empirical-paper-writing-doubao.zip": plugin,
        "empirical-paper-writing-chat.txt": chat,
    }
    dist = repo / "dist"
    dist.mkdir(exist_ok=True)
    for name, raw in outputs.items():
        (dist / name).write_bytes(raw)
    manifest = {
        "package_version": version,
        "package_version_scope": "Distribution revision only; not a claim of validated academic performance",
        "release_date": release_date.isoformat(),
        "source_repository": REPOSITORY,
        "source_commit": source_commit,
        "source_skill_path": f".agents/skills/{SKILL_NAME}",
        "source_runtime_files_verified": len(report["files"]),
        "included_markdown_files": len(members),
        "reference_files": report["reference_files"],
        "source_files": [{"path": path, "bytes": len(raw), "sha256": sha256(raw)} for path, raw in members.items()],
        "outputs": [{"path": name, "bytes": len(raw), "sha256": sha256(raw)} for name, raw in outputs.items()],
        "layouts": {
            "empirical-paper-writing-skill.zip": {"root": "SKILL.md", "file_count": len(members)},
            "empirical-paper-writing-doubao.zip": {"root": "plugin.json", "skill_root": f"skills/{SKILL_NAME}", "file_count": len(plugin_members)},
            "empirical-paper-writing-chat.txt": {"modules": len(modules), "local_links_rewritten": rewritten}
        },
        "checks": {
            "source_runtime_manifest": "pass",
            "source_markdown_links_and_anchors": "pass",
            "zip_crc": "pass",
            "source_markdown_exact_bytes_in_both_archives": "pass",
            "chat_all_modules_present_once": "pass",
            "chat_external_urls_unchanged": "pass",
            "chat_no_local_markdown_links": "pass"
        },
        "chat_modules": modules,
        "excluded": ["evals/", "agents/openai.yaml", "assets/icon.svg", "maintenance/", "caches", "old distributions"],
        "limitations": [
            "Prepared from official package documentation; no installation on a user's Doubao, TRAE or Coze account was performed.",
            "The Doubao archive is a standard-protocol personal-plugin project payload, not the standalone enterprise/store Skill upload format.",
            "The personal-plugin setup requires the user's official CLI/account flow and its generated project.json; no account IDs or credentials are packaged.",
            "The TXT is task material, not proof of persistent installation, full retrieval, independent blind validation or publication readiness."
        ]
    }
    (dist / "manifest.json").write_bytes(json_bytes(manifest))
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--release-date", default="2026-12-14")
    parser.add_argument("--version", default="0.1.0")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-f0-9]{40}", args.source_commit):
        parser.error("--source-commit must be an immutable 40-character commit SHA")
    if not re.fullmatch(r"\d+\.\d+\.\d+", args.version):
        parser.error("--version must contain three numeric components")
    release_date = date.fromisoformat(args.release_date)
    repo = Path(__file__).resolve().parents[1]
    manifest = build(repo, args.source_commit, release_date, args.version)
    print(json.dumps({"outputs": manifest["outputs"], "layouts": manifest["layouts"],
                      "checks": manifest["checks"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
