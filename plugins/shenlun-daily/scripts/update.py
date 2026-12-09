import argparse
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

ROOT = Path("shenlun")
TODAY = datetime.now(ZoneInfo("Asia/Shanghai")).date()
TOPICS = [
    ("经济发展／提振消费", "对策段", ("提振消费", "扩大内需", "消费场景", "场景供给", "消费链条", "跟踪问效")),
    ("基层治理／矛盾化解", "对策段", ("基层治理", "矛盾化解", "协商议事", "网格化", "调解", "群众诉求")),
    ("民生保障／公共服务", "对策段", ("公共服务", "民生保障", "社会救助", "养老服务", "便民服务", "群众需求")),
    ("乡村振兴／产业发展", "分论点或对策段", ("乡村振兴", "特色产业", "农民增收", "联农带农", "产业链", "合作社")),
    ("生态保护／绿色发展", "分论点或对策段", ("绿色发展", "生态保护", "节能降碳", "循环利用", "污染治理", "生态修复")),
    ("数字治理／服务提效", "对策段", ("数字治理", "数字化", "数据共享", "政务服务", "一网通办", "信息孤岛")),
    ("法治建设／规范履职", "分论点或对策段", ("法治思维", "依法履职", "行政执法", "法律法规", "依法治理", "权责")),
]
CASE_ANALYSES = (
    (("上塘街道", "科学臻选", "科技小院"), "高校有技术、乡村有需求，两边缺的是把技术试到生产现场的渠道。杭州上塘街道依托“科学臻选”平台，把科研院所、科技小院、生产基地和产业链企业接到一起，通过技术路演、产品品鉴和展销，让基地和企业更容易找到能落地的成果。后续还要看技术有没有进入生产环节、农户采用后有没有降本增收。只统计办了多少场活动，回答不了技术到底有没有帮上农户。"),
    (("河南", "票根经济", "联动机制"), "一次演出带来的客流，散场后很快就会离开。河南提出建立票根联动机制，把看演出、看比赛同周边餐饮、住宿和景区串联起来。这里值得借鉴的是把原本分散的消费选择放进同一条出行路线，让观众更容易安排下一站。判断联动有没有用，可以看实际核销、观众停留时间和周边商户的新增消费。"),
    (("硬化", "权属", "邻里", "调解"), "入户道路硬化既涉及通行便利，也可能引发对土地权属的担忧。基层调解可以把问题拆成两步：先核清通行和土地使用的边界，再协商施工范围、费用和后期维护。双方知道各自的权利和责任，才有条件把口头协调变成可执行的约定。"),
    (("家门口", "远程", "就医"), "群众在家门口就医，难处往往在于基层能检查，却未必能及时找到上级专家判读。远程协作可以把初诊和必要检查留在基层，由上级医院提供诊断支持，并为确需转诊的患者安排后续服务。评价这项做法时，可以分别看检查是否重复、诊断等待多久、转诊能否衔接。"),
    (("老旧小区", "加装电梯", "低楼层"), "老旧小区加装电梯时，高楼层居民更看重通行便利，低楼层居民可能更在意采光、噪声和费用。协商时可以先公开设计方案和影响评估，再按楼层受益程度讨论费用分担，并约定后续维护。这样讨论的焦点就从赞不赞成加装，具体到不同居民的合理顾虑如何解决。"),
)

HOSTS = {"paper.people.com.cn", "www.banyuetan.org", "banyuetan.org",
         "opinion.people.com.cn", "politics.people.com.cn",
         "www.gov.cn", "www.moa.gov.cn", "xccys.moa.gov.cn"}

def fetch(url):
    try:
        with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=7) as response:
            if urlsplit(response.url).hostname not in HOSTS:
                return None
            data = response.read(2_000_001)
            if len(data) <= 2_000_000:
                return BeautifulSoup(data, "html.parser", from_encoding=response.headers.get_content_charset())
    except (OSError, ValueError) as exc:
        print(f"Source unavailable: {url} ({type(exc).__name__})")
    return None

def links(page, kind):
    soup = fetch(page)
    if soup is None:
        return []
    result = []
    for anchor in soup.select("a[href]"):
        url = urljoin(page, anchor["href"]).split("?")[0].split("#")[0]
        host = urlsplit(url).hostname
        path = urlsplit(url).path
        label = anchor.get_text(" ", strip=True)
        match = (
            kind == "paper" and host == "paper.people.com.cn" and "/content_" in path
            or kind == "people" and host in {"opinion.people.com.cn", "politics.people.com.cn"} and re.search(r"/n1/\d{4}/\d{4}/", path)
            or kind == "gov" and host == "www.gov.cn" and re.search(r"/\d{6}/content_\d+\.htm$", path)
            or kind == "moa" and host in {"www.moa.gov.cn", "xccys.moa.gov.cn"} and re.search(r"/\d{6}/t\d{8}_\d+\.htm$", path)
            or kind == "half" and host in {"www.banyuetan.org", "banyuetan.org"} and re.search(r"/\d{6}/[^/]+\.html$", path)
        )
        if match and label and url not in result:
            result.append(url)
    return result

def source_date(url, soup):
    path = urlsplit(url).path
    match = re.search(r"/(20\d{2})[-/]?(\d{2})[-/]?(\d{2})/", path)
    if match is None:
        match = re.search(r"(20\d{2})[年/-](\d{1,2})[月/-](\d{1,2})", soup.get_text(" ", strip=True)[:1200])
    try:
        return date(*map(int, match.groups())) if match else None
    except ValueError:
        return None

def article(url):
    soup = fetch(url)
    if soup is None:
        return None
    published = source_date(url, soup)
    if published is None or not TODAY - timedelta(days=6) <= published <= TODAY:
        return None
    host = urlsplit(url).hostname
    if host in {"www.banyuetan.org", "banyuetan.org"}:
        publisher = "半月谈"
        if not re.search(r"来源\s*[：:]\s*半月谈|半月谈记者", soup.get_text(" ", strip=True)):
            return None
    elif host == "www.gov.cn":
        publisher = "中国政府网"
    elif host in {"www.moa.gov.cn", "xccys.moa.gov.cn"}:
        publisher = "农业农村部官网"
    else:
        publisher = "人民日报"
        if host != "paper.people.com.cn" and not re.search(r"来源\s*[：:]\s*(?:《\s*)?人民日报", soup.get_text(" ", strip=True)):
            return None
    title = soup.select_one("h1, .article_title")
    selectors = ("#ozoom",) if host == "paper.people.com.cn" else ("#UCAP-CONTENT", ".TRS_Editor", "#rwb_zw", ".rm_txt_con", ".article-content", "#articleContent")
    body = next((node for selector in selectors if (node := soup.select_one(selector))), None)
    if title is None or body is None:
        return None
    paragraphs = [element.get_text("", strip=True) for element in body.select("p")]
    combined = " ".join(paragraphs)
    if len(combined) < 160:
        return None
    topic = max(TOPICS, key=lambda item: sum(word in combined for word in item[2]))
    terms = [word for word in topic[2] if word in combined]
    if len(terms) < 2:
        return None
    sentences = (sentence.strip() for p in paragraphs
                 for sentence in re.findall(r"(?:^|(?<=[。！？]))[^。！？]+[。！？]", p))
    quote = max((s for s in sentences if 10 <= len(s) <= 32 and any(term in s for term in terms)),
                key=lambda s: sum(term in s for term in terms), default="")
    paragraph = next((analysis for keys, analysis in CASE_ANALYSES
                      if all(key in combined for key in keys)), "")
    if not quote and not paragraph:
        return None
    return (publisher, published, title.get_text(" ", strip=True), url, topic, terms[:3], quote, paragraph)

def collect(history, recent):
    sources = [
        ("https://opinion.people.com.cn/", "people"),
        ("https://www.banyuetan.org/byt/jinritan/index.html", "half"),
        ("https://www.gov.cn/zhengce/", "gov"),
        ("https://xccys.moa.gov.cn/gzdt/", "moa"),
    ]
    day = TODAY
    sources.extend((f"https://paper.people.com.cn/rmrb/pc/layout/{day:%Y%m/%d}/node_{page}.html", "paper")
                   for page in ("05", "11", "14"))
    yesterday = TODAY - timedelta(days=1)
    sources.append((f"https://paper.people.com.cn/rmrb/pc/layout/{yesterday:%Y%m/%d}/node_05.html", "paper"))
    seen, titles, candidates = set(), set(), []
    queues = [links(url, kind)[:5] for url, kind in sources]
    for offset in range(5):
        for queue in queues:
            if offset >= len(queue):
                continue
            link = queue[offset]
            if link in seen or link in history:
                continue
            seen.add(link)
            item = article(link)
            if not item or item[2] in history or item[2] in titles:
                continue
            media, published, title, url, topic, terms, quote, paragraph = item
            quote = "" if quote and quote in history else quote
            paragraph = "" if paragraph and paragraph in history else paragraph
            if quote or paragraph:
                titles.add(title)
                candidates.append((media, published, title, url, topic, terms, quote, paragraph))
        if len(candidates) >= 8:
            break

    used, wording = set(), set()
    while candidates and len(used) < 2:
        item = min(candidates, key=lambda row: (
            recent.count(row[4][0].split("／")[0]),
            not bool(row[7]),
            any(chosen[0] == row[0] for chosen in used),
            -row[1].toordinal(),
        ))
        candidates.remove(item)
        group = item[4][0].split("／")[0]
        if any(chosen[1] == group for chosen in used) or wording.intersection(filter(None, item[6:])):
            continue
        used.add((item[0], group))
        wording.update(filter(None, item[6:]))
        yield item

def render(item):
    media, published, title, url, (topic, placement, _), terms, quote, paragraph = item
    escaped_title = title.replace("[", "［").replace("]", "］")
    return [
        f"## {topic}",
        "",
        f"- **好词**　{'、'.join(terms)}。适用话题：{topic}；位置：{placement}。",
        *([f"- **完整原文佳句**　“{quote}” 适用话题：{topic}；位置：{placement}。"] if quote else []),
        *([f"- **申论论证段（基于原文案例改写）**　{paragraph} 适用话题：{topic}；位置：{placement}。"]
          if paragraph else []),
        "",
        "### 题型练习（自拟）",
        "",
        f"- **归纳概括**　阅读下方原文，概括与「{topic}」有关的主要问题或做法。任选原文明示的一类，限80字。自查：是否按同类要点合并，是否能在原文找到依据。",
        f"- **大作文练笔**　围绕「{topic}」写一个约120字的对策段，用原文中的一项做法或案例支撑论点。自查：有没有写清谁来做、怎么做，以及对应解决什么问题。",
        "",
        f"来源：{media} · {published} · [{escaped_title}]({url})",
        "",
    ]

def main():
    archive = ROOT / "daily"
    archive.mkdir(parents=True, exist_ok=True)
    target = archive / f"{TODAY}.md"
    if target.exists():
        return
    existing = sorted(archive.glob("*.md"), reverse=True)
    history = "\n".join(path.read_text(encoding="utf-8") for path in existing)
    recent_text = "\n".join(path.read_text(encoding="utf-8") for path in existing[:7])
    recent = [heading.split("／")[0] for heading in re.findall(r"^## (.+)$", recent_text, re.MULTILINE)]
    items = list(collect(history, recent))
    lines = [f"# 申论合集（每日更新） · {TODAY}", ""]
    for item in items:
        lines.extend(render(item))
    if not items:
        lines.extend(["本期暂未核实到符合条件且近期未收录的新素材。", ""])
    target.write_text("\n".join(lines), encoding="utf-8")
    index = ROOT / "README.md"
    header = index.read_text(encoding="utf-8").split("## 每日归档")[0]
    entries = [f"- [{path.stem}](daily/{path.name})" for path in sorted(archive.glob("*.md"), reverse=True)]
    index.write_text(header + "## 每日归档\n\n" + "\n".join(entries) + "\n", encoding="utf-8")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", type=date.fromisoformat, default=TODAY)
    TODAY = parser.parse_args().date
    main()
