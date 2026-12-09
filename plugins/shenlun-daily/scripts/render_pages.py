from collections import defaultdict
from hashlib import sha256
from html import escape
from pathlib import Path
import json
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

def render(text):
    html = markdown(escape(text, quote=False), extensions=["tables"])
    html = re.sub(r'href="(?!https://)[^"]*"', 'href="#"', html)
    return html.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")

def main():
    dates = []
    themes = defaultdict(list)
    for source in sorted((ROOT / "daily").glob("*.md"), reverse=True):
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", source.stem):
            continue
        text = source.read_text(encoding="utf-8")
        source.with_suffix(".html").write_text(page(source.stem + " · 申论合集", render(text), "../"), encoding="utf-8")
        dates.append(f'<li><a href="daily/{source.stem}.html">{source.stem}</a></li>')
        sections = re.split(r"(?m)^## (.+)$", text)
        for heading, content in zip(sections[1::2], sections[2::2]):
            group = heading.split("／", 1)[0]
            themes[group].append((source.stem, heading, content))

    theme_dir = ROOT / "topics"
    theme_dir.mkdir(exist_ok=True)
    topic_links = []
    for theme, entries in sorted(themes.items()):
        filename = sha256(theme.encode("utf-8")).hexdigest()[:12] + ".html"
        topic_links.append(f'<li><a href="topics/{filename}">{escape(theme)}</a>（{len(entries)} 条）</li>')
        blocks = [f"<h1>{escape(theme)}</h1>"]
        for day, heading, content in entries:
            blocks.append(f'<article><h2>{escape(heading)}</h2><a href="../daily/{day}.html">{day}</a>{render(content)}</article>')
        (theme_dir / filename).write_text(page(theme + " · 申论合集", "".join(blocks), "../"), encoding="utf-8")
    wallpaper = ROOT / "wallpaper" / "latest.json"
    download = ""
    if wallpaper.exists():
        date = json.loads(wallpaper.read_text(encoding="utf-8"))["date"]
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
            download = f'<p><a href="wallpaper/{date}.jpg">查看最新锁屏壁纸 · {date}</a></p>'
    home = (f"<h1>{TITLE}</h1>{download}<h2>按主题看素材</h2><ul>{''.join(topic_links)}</ul>"
            f"<h2>按日期看更新</h2><ul>{''.join(dates)}</ul>")
    (ROOT / "index.html").write_text(page(TITLE, home, "../"), encoding="utf-8")

if __name__ == "__main__":
    main()
