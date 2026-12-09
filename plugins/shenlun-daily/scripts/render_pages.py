from html import escape
from pathlib import Path
import re

from markdown import markdown

ROOT = Path("shenlun")
TITLE = "申论合集（每日更新）"

def page(title, body, home):
    return f"""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<style>
body{{margin:0;background:#f4f6f3;color:#23372e;font:1rem/1.75 system-ui,sans-serif}}
main{{max-width:760px;margin:auto;padding:clamp(22px,5vw,55px)}}
nav{{margin-bottom:28px}}a{{color:#185b48;overflow-wrap:anywhere}}h1{{font-size:clamp(1.75rem,6vw,2.5rem);line-height:1.2}}
h2{{font-size:1.3rem;margin-top:32px}}li+li{{margin-top:8px}}
table{{width:100%;border-collapse:collapse;background:white}}th,td{{border:1px solid #d5ddd6;padding:8px;vertical-align:top}}
th{{text-align:left}}.table{{overflow-x:auto}}
</style><main><nav><a href="{home}">返回</a></nav>{body}</main></html>
"""

def main():
    links = []
    for source in sorted((ROOT / "daily").glob("*.md"), reverse=True):
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", source.stem):
            continue
        html = markdown(escape(source.read_text(encoding="utf-8"), quote=False), extensions=["tables"])
        html = re.sub(r'href="(?!https://)[^"]*"', 'href="#"', html)
        html = html.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
        source.with_suffix(".html").write_text(page(source.stem + " · 申论合集", html, "../"), encoding="utf-8")
        links.append(f'<li><a href="daily/{source.stem}.html">{source.stem}</a></li>')
    home = f"<h1>{TITLE}</h1><p>浏览每日好词、原文短句和示范段，按话题与写作位置积累申论素材。</p><h2>每日归档</h2><ul>{''.join(links)}</ul>"
    (ROOT / "index.html").write_text(page(TITLE, home, "../"), encoding="utf-8")

if __name__ == "__main__":
    main()
