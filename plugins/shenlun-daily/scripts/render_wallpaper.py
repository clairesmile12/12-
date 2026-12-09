import argparse
import json
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ARCHIVE_URL = "https://clairesmile12.github.io/12-/shenlun/"
WIDTH, HEIGHT = 1290, 2796
MARGIN = 148
INK = "#201e1a"
PAPER = "#f5e7cd"
ACCENT = "#80503c"


def field(section, pattern):
    match = re.search(pattern, section, re.MULTILINE)
    return match.group(1).strip() if match else ""


def issue(source):
    sections = re.split(r"(?m)^## (.+)$", source.read_text(encoding="utf-8"))
    for topic, section in zip(sections[1::2], sections[2::2]):
        link = re.search(r"(?m)^(?:来源|发布平台)[：:].*?\[([^\]]+)\]\((https?://[^)\s]+)\)", section)
        if not link:
            continue

        quote = field(section, r"^\|\s*好句[^|]*\|\s*([^|]+)") or field(
            section, r"^- \*\*(?:完整原文佳句|好句[^*]*)\*\*\s*([^\n]+)"
        )
        quote = field(quote, r"“([^”]+)”") or re.split(r"\s*适用话题[：:]|\s+适合", quote)[0].strip()
        facts = field(section, r"^- \*\*原文交代的事实\*\*\s*([^\n]+)")
        analysis = field(section, r"^\|\s*好段[^|]*\|\s*([^|]+)") or field(
            section, r"^- \*\*(?:申论论证段|论证段)[^*]*\*\*\s*([^\n]+)"
        )
        analysis = re.split(r"\s*适用话题[：:]|\*\*适用话题\*\*", analysis)[0].strip()
        if quote or facts or analysis:
            return {
                "date": source.stem,
                "topic": topic.split("／", 1)[0],
                "title": topic.split("／", 1)[-1],
                "quote": quote,
                "section_label": "案例事实" if facts else "论证示范",
                "case": facts or analysis,
                "application": field(section, r"^- \*\*能支撑的分论点\*\*\s*([^\n]+)"),
                "source_title": link.group(1),
            }


def wrap(draw, value, font, width, max_lines):
    lines = []
    line = ""
    for character in value:
        if line and draw.textlength(line + character, font=font) > width and character not in "，。；、！？）》”":
            lines.append(line)
            line = ""
        line += character
    if line:
        lines.append(line)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        line = lines[-1].rstrip("，。；、")
        while line and draw.textlength(line + "…", font=font) > width:
            line = line[:-1]
        lines[-1] = line + "…"
    return lines


def wallpaper(content, path, regular_path, bold_path, font_index):
    def font(size, bold=False):
        return ImageFont.truetype(bold_path if bold else regular_path, size, index=font_index)

    gradient = Image.new("RGB", (1, HEIGHT))
    gradient.putdata([
        tuple(round(a + (b - a) * y / HEIGHT) for a, b in zip((19, 27, 30), (37, 48, 46)))
        for y in range(HEIGHT)
    ])
    im = gradient.resize((WIDTH, HEIGHT))
    draw = ImageDraw.Draw(im)
    for offset in (0, 75, 156):
        draw.arc((845 - offset, 210 - offset, 1670 + offset, 1135 + offset),
                 84, 228, fill="#374642", width=2)

    left = MARGIN + 64
    measure = WIDTH - 2 * left
    draw.text((MARGIN, 710), "每日申论", font=font(55, True), fill="#eedec2", anchor="lt")
    draw.text((WIDTH - MARGIN, 735), content["date"], font=font(32), fill="#bfd0c0", anchor="rt")
    draw.rounded_rectangle((MARGIN, 835, WIDTH - MARGIN, 2328), radius=42, fill=PAPER)
    if content["topic"] != content["title"]:
        draw.text((left, 895), content["topic"], font=font(33, True), fill=ACCENT, anchor="lt")
    draw.line((left, 955, WIDTH - left, 955), fill="#b99b76", width=2)
    y = 1005
    title = font(82, True)
    for line in wrap(draw, content["title"], title, measure, 2):
        draw.text((left, y), line, font=title, fill=INK, anchor="lt")
        y += 110
    y += 58

    if content["quote"]:
        draw.text((left, y), "原文佳句", font=font(35, True), fill=ACCENT, anchor="lt")
        y += 66
        quote = font(57, True)
        for line in wrap(draw, f"“{content['quote']}”", quote, measure, 5):
            draw.text((left, y), line, font=quote, fill=INK, anchor="lt")
            y += 78
        y += 52

    if content["case"] and y + 132 <= 2090:
        draw.text((left, y), content["section_label"], font=font(35, True), fill=ACCENT, anchor="lt")
        y += 66
        case = font(45)
        for line in wrap(draw, content["case"], case, measure, min(6, (2090 - y) // 66)):
            draw.text((left, y), line, font=case, fill=INK, anchor="lt")
            y += 66

    if content["application"] and y + 170 < 2090:
        y += 25
        draw.text((left, y), "考场用法", font=font(35, True), fill=ACCENT, anchor="lt")
        y += 64
        application = font(42)
        for line in wrap(draw, content["application"], application, measure, min(4, (2090 - y) // 63)):
            draw.text((left, y), line, font=application, fill=INK, anchor="lt")
            y += 63

    draw.line((left, 2100, WIDTH - left, 2100), fill="#b99b76", width=2)
    draw.text((left, 2140), "来源", font=font(28, True), fill=ACCENT, anchor="lt")
    source_font = font(36)
    for index, line in enumerate(wrap(draw, content["source_title"], source_font, measure, 2)):
        draw.text((left, 2185 + 50 * index), line, font=source_font, fill=INK, anchor="lt")
    draw.text((MARGIN, 2418), "盐小野的消烦生活", font=font(32), fill="#bfd0c0", anchor="lt")
    im.save(path, format="JPEG", quality=92, optimize=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, default=Path("shenlun/daily"))
    parser.add_argument("--output", type=Path, default=Path("shenlun/wallpaper"))
    parser.add_argument("--regular", default="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    parser.add_argument("--bold", default="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")
    parser.add_argument("--font-index", type=int, default=2)
    args = parser.parse_args()

    for source in sorted(args.archive.glob("????-??-??.md"), reverse=True):
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", source.stem) and (content := issue(source)):
            break
    else:
        print("No dated archive contains sourced material for the wallpaper.")
        return

    day = content["date"]
    image = f"{day}.jpg"
    args.output.mkdir(parents=True, exist_ok=True)
    wallpaper(content, args.output / image, args.regular, args.bold, args.font_index)
    latest = {
        "date": day,
        "image": f"{ARCHIVE_URL}wallpaper/{image}",
        "article": f"{ARCHIVE_URL}daily/{day}.html",
    }
    (args.output / "latest.json").write_text(json.dumps(latest, indent=2) + "\n", encoding="utf-8")
    print(f"Rendered the {day} lock screen.")


if __name__ == "__main__":
    main()
