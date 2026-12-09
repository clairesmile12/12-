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
    ("经济发展／提振消费", "对策段", ("提振消费", "扩大内需", "消费场景", "场景供给", "消费链条", "跟踪问效"),
     "提振消费可以从消费链条上的具体堵点入手。商圈和景区可联动推出赛事、餐饮和文旅活动，便利居民组合消费。政策实施后，可以跟踪客流能否转化为持续消费，并据此调整支持措施。"),
    ("基层治理／矛盾化解", "对策段", ("基层治理", "矛盾化解", "协商议事", "网格化", "调解", "群众诉求"),
     "基层干部可以通过走访和议事收集群众诉求，对高频问题明确办理责任，并向当事人反馈进展。把发现问题、协调处理和结果反馈连起来，能让群众知道问题由谁处理、处理到哪一步。"),
    ("民生保障／公共服务", "对策段", ("公共服务", "民生保障", "社会救助", "养老服务", "便民服务", "群众需求"),
     "优化公共服务，可以先梳理群众反复跑、办不成的事项，再调整办理流程，保留线下帮办渠道。评价服务成效时，可以同时看办结时间和群众是否解决了实际困难。"),
    ("乡村振兴／产业发展", "分论点或对策段", ("乡村振兴", "特色产业", "农民增收", "联农带农", "产业链", "合作社"),
     "发展乡村产业，可以从当地已有的产品和技能出发，解决加工、销售环节的瓶颈，再通过订单合作和岗位培训带动农户参与。产业发展的成效，还要看相关收益能否持续惠及农户。"),
    ("生态保护／绿色发展", "分论点或对策段", ("绿色发展", "生态保护", "节能降碳", "循环利用", "污染治理", "生态修复"),
     "推进绿色发展，可以先摸清治理对象和污染来源，按轻重缓急安排整治，同时明确日常巡查与维护责任。把短期治理和后续管护结合起来，才能巩固治理成果。"),
    ("数字治理／服务提效", "对策段", ("数字治理", "数字化", "数据共享", "政务服务", "一网通办", "信息孤岛"),
     "推进数字治理，可以优先打通高频事项涉及的数据和流程，减少群众重复填写和提交材料。线下窗口仍可提供帮办服务，让办事便利惠及不同群体。"),
    ("法治建设／规范履职", "分论点或对策段", ("法治思维", "依法履职", "行政执法", "法律法规", "依法治理", "权责"),
     "依法履职要落实到每一次决策和办理中。基层干部可以先明确权责和适用规则，再向群众说明依据与办理程序，并记录关键处理环节，让结果可查询、可核对。"),
]
HOSTS = {"paper.people.com.cn", "www.banyuetan.org", "banyuetan.org",
         "opinion.people.com.cn", "politics.people.com.cn"}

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
    else:
        publisher = "人民日报"
        if host != "paper.people.com.cn" and not re.search(r"来源\s*[：:]\s*(?:《\s*)?人民日报", soup.get_text(" ", strip=True)):
            return None
    title = soup.select_one("h1")
    selectors = ("#ozoom",) if host == "paper.people.com.cn" else ("#rwb_zw", ".rm_txt_con", ".article-content", "#articleContent")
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
    sentences = (sentence.strip("　 ") for p in paragraphs for sentence in re.split(r"[。！？；，：]", p))
    quote = max((s for s in sentences if 10 <= len(s) <= 25 and any(term in s for term in terms)),
                key=lambda s: sum(term in s for term in terms), default="")
    if not quote:
        return None
    return (publisher, published, title.get_text(" ", strip=True), url, topic, terms[:3], quote)

def collect(history):
    sources = [
        ("https://opinion.people.com.cn/", "people"),
        ("https://www.banyuetan.org/byt/jinritan/index.html", "half"),
        ("https://www.banyuetan.org/", "half"),
    ]
    for offset in range(3):
        day = TODAY - timedelta(days=offset)
        sources.extend((f"https://paper.people.com.cn/rmrb/pc/layout/{day:%Y%m/%d}/node_{page}.html", "paper")
                       for page in ("05", "11", "14"))
    seen, used_topics = set(), set()
    for url, kind in sources[3:] + sources[:3]:
        for link in links(url, kind)[:8]:
            if link in seen or link in history:
                continue
            seen.add(link)
            item = article(link)
            if item and item[4][0] not in used_topics:
                used_topics.add(item[4][0])
                yield item
                if len(used_topics) == 2:
                    return

def render(item):
    media, published, title, url, (topic, placement, _, paragraph), terms, quote = item
    escaped_title = title.replace("[", "［").replace("]", "］")
    return [
        f"## {topic}",
        "",
        f"- **好词**　{'、'.join(terms)}。适用话题：{topic}；位置：{placement}。",
        f"- **原文短句**　“{quote}” 适用话题：{topic}；位置：{placement}。",
        f"- **申论示范段（按主题编写）**　{paragraph} 适用话题：{topic}；位置：{placement}。",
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
    existing = sorted(archive.glob("*.md"), reverse=True)[:30]
    history = "\n".join(path.read_text(encoding="utf-8") for path in existing)
    items = list(collect(history))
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
