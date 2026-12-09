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
    ("基层治理／矛盾化解", "对策段", ("基层治理", "矛盾化解", "协商议事", "网格化", "调解", "群众诉求", "清雪除冰", "社区工作者")),
    ("民生保障／公共服务", "对策段", ("公共服务", "民生保障", "社会救助", "养老服务", "便民服务", "群众需求")),
    ("乡村振兴／产业发展", "分论点或对策段", ("乡村振兴", "特色产业", "农民增收", "联农带农", "产业链", "合作社")),
    ("生态保护／绿色发展", "分论点或对策段", ("绿色发展", "生态保护", "节能降碳", "循环利用", "污染治理", "生态修复")),
    ("数字治理／服务提效", "对策段", ("数字治理", "数字化", "数据共享", "政务服务", "一网通办", "信息孤岛")),
    ("法治建设／规范履职", "分论点或对策段", ("法治思维", "依法履职", "行政执法", "法律法规", "依法治理", "权责")),
]
CASE_ANALYSES = (
    (("上塘街道", "科学臻选", "科技小院"), "对上塘街道而言，科创资源下乡首先要解决的是科研成果怎样与农业生产需求对接。杭州上塘街道依托“科学臻选”平台，把科研院所、科技小院、生产基地和产业链企业接到一起，通过技术路演、产品品鉴和展销，让基地和企业更容易找到能落地的成果。后续还要看技术有没有进入生产环节、农户采用后有没有降本增收。只统计办了多少场活动，回答不了技术到底有没有帮上农户。"),
    (("河南", "票根经济", "联动机制"), "一次演出带来的客流，散场后很快就会离开。河南提出建立票根联动机制，把看演出、看比赛同周边餐饮、住宿和景区串联起来。这里值得借鉴的是把原本分散的消费选择放进同一条出行路线，让观众更容易安排下一站。判断联动有没有用，可以看实际核销、观众停留时间和周边商户的新增消费。"),
    (("硬化", "权属", "邻里", "调解"), "入户道路硬化既涉及通行便利，也可能引发对土地权属的担忧。基层调解可以把问题拆成两步：先核清通行和土地使用的边界，再协商施工范围、费用和后期维护。双方知道各自的权利和责任，才有条件把口头协调变成可执行的约定。"),
    (("家门口", "远程", "就医"), "群众在家门口就医，难处往往在于基层能检查，却未必能及时找到上级专家判读。远程协作可以把初诊和必要检查留在基层，由上级医院提供诊断支持，并为确需转诊的患者安排后续服务。评价这项做法时，可以分别看检查是否重复、诊断等待多久、转诊能否衔接。"),
    (("老旧小区", "加装电梯", "低楼层"), "老旧小区加装电梯时，高楼层居民更看重通行便利，低楼层居民可能更在意采光、噪声和费用。协商时可以先公开设计方案和影响评估，再按楼层受益程度讨论费用分担，并约定后续维护。这样讨论的焦点就从赞不赞成加装，具体到不同居民的合理顾虑如何解决。"),
)

CASE_GUIDES = {
    "票根经济": (
        "河南提出把演出、赛事同餐饮、住宿、景区联动。",
        "消费场景之间的衔接，可以延长单场活动带来的消费链条。",
        "报道介绍的是拟推进的做法。客流停留时间、商户新增销售额可作为评估指标。",
        "国考地市级／省考基层类：写明确由活动主办方、商户和景区分别怎么联动。副省级：分析为什么要从单场活动转向组合供给。",
        "归纳概括｜80字以内",
        "归纳原文提出的促消费做法；把案例细节合并进上位要点。",
        "消费环节联动；按细分需求改进产品；营造可体验的场景；跟踪政策效果。",
        "只复述票根案例，漏掉需求、场景和跟踪问效。",
    ),
    "科学臻选": (
        "杭州上塘街道依托平台连接科研院所、科技小院、生产基地和产业链企业，组织技术路演、品鉴与展销。",
        "科研资源和农业生产需求可以通过平台对接，为技术进入生产环节创造条件。",
        "报道提供对接方式，农户采用率、生产成本及收入变化还需跟踪。",
        "国考地市级／省考基层类：写试用和服务安排。副省级：写技术供给与农业需求怎样对接。",
        "综合分析｜100字以内",
        "结合原文，解释为什么技术路演只是成果转化的起点。",
        "活动让技术供需双方建立联系；技术仍需经过试用和反馈；生产应用及农户收益需要后续核查。",
        "把举办活动写成已经转化成功，或把拟考察指标写成已实现成效。",
    ),
    "权属": (
        "江西寻乌的一起邻里纠纷涉及入户便道硬化和土地权属顾虑。",
        "处理小微纠纷时，厘清当事人各自的约束，有助于把争议变成可协商的事项。",
        "修路涉及的土地权属、施工和维护安排应结合题目材料逐项判断。这个个案无法支持普遍结论。",
        "国考地市级／省考基层类：写协商调解。行政执法类可积累释法说理表达，具体法定程序以题干和材料为准。",
        "提出对策｜100字以内",
        "面对通行便利与权属顾虑的冲突，写出基层工作人员可以采取的协调步骤。",
        "分别听取诉求；核实通行现状及权属依据；在明确边界后组织协商；记录约定并回访。",
        "直接替一方决定能否硬化，跳过核实和协商。",
    ),
}

# Host, channel, article path, preferred article-body containers.
MEDIA = {
    "www.news.cn": ("新华网", "https://www.news.cn/politics/", r"/20\d{6}/[a-f0-9]+/c\.html$", ("#detail", ".main-aticle", ".article")),
    "news.cctv.cn": ("央视网", "https://news.cctv.cn/china/index.shtml", r"/20\d{2}/\d{2}/\d{2}/ARTI[^/]+\.shtml$", (".content_area", ".cnt_bd", "#content_area")),
    "news.cctv.com": ("央视网", "", r"/20\d{2}/\d{2}/\d{2}/ARTI[^/]+\.shtml$", (".content_area", ".cnt_bd", "#content_area")),
    "guancha.gmw.cn": ("光明网", "https://guancha.gmw.cn/node_86599.htm", r"/20\d{2}-\d{2}/\d{2}/content_\d+\.htm$", (".u-mainText", "#contentMain", ".article")),
    "www.ce.cn": ("中国经济网", "https://www.ce.cn/", r"/20\d{6}/t20\d{6}_\d+\.shtml$", ("#article", ".TRS_Editor", ".article")),
    "district.ce.cn": ("中国经济网", "", r"/20\d{6}/t20\d{6}_\d+\.shtml$", ("#article", ".TRS_Editor", ".article")),
    "zjnews.zjol.com.cn": ("浙江在线", "https://zjnews.zjol.com.cn/xnlm/zjxw_xl/zjxw_xl_pplm_zth/", r"/20\d{6}/t20\d{6}_\d+\.shtml$", ("#article", ".article-content", ".TRS_Editor")),
    "cd.scol.com.cn": ("四川在线", "https://cd.scol.com.cn/ms/", r"/20\d{6}/\d+\.html$", ("#article", "#content", ".article-content")),
}

ACTIONS = ("清理", "核实", "协商", "清运", "调解", "检查", "转诊", "改造", "登记", "分担",
           "补贴", "受理", "办理", "反馈", "陪诊", "走访", "巡查", "调配", "对接", "监测",
           "互认", "核验", "改签", "核销", "铺设", "限流", "清障", "调度", "核对")
DETAILS = ("坡道", "积雪", "主干道", "楼栋", "入户", "权属", "施工", "订单", "转诊", "窗口",
           "名单", "费用", "执法记录", "许可证", "检测报告", "平台", "票根", "维修", "管网",
           "投诉", "台账", "灌溉", "工单", "材料", "污水", "采光", "排水", "就医", "取样")
CONTEXT = ("居民", "村民", "商户", "企业", "农户", "志愿者", "工作人员", "居委会", "社区", "街道", "部门", "执法人员")
VAGUE = ("提质增效", "焕发活力", "书写篇章", "凝聚合力", "激发活力", "贡献力量", "久久为功", "高质量发展")

def evidence_score(sentence):
    actions = sum(word in sentence for word in ACTIONS)
    specific = sum(word in sentence for word in DETAILS)
    quantity = bool(re.search(r"\d+\s*(?:户|件|分钟|小时|天|处|台|米|公里|元|次|个|%)", sentence))
    if not actions or not (specific or quantity):
        return 0
    return 2 * actions + 2 * specific + 2 * quantity + any(word in sentence for word in CONTEXT) - sum(word in sentence for word in VAGUE)

HOSTS = {"paper.people.com.cn", "www.banyuetan.org", "banyuetan.org",
         "opinion.people.com.cn", "politics.people.com.cn",
         "www.gov.cn", "www.moa.gov.cn", "xccys.moa.gov.cn"} | MEDIA.keys()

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
            kind == "media" and host in MEDIA and re.search(MEDIA[host][2], path)
            or kind == "paper" and host == "paper.people.com.cn" and "/content_" in path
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
    elif host in MEDIA:
        publisher = MEDIA[host][0]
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
    if host in MEDIA:
        selectors = MEDIA[host][3] + ("#articleContent", "#detailContent", ".TRS_Editor", "article")
    body = next((node for selector in selectors if (node := soup.select_one(selector))), None)
    if title is None or body is None:
        return None
    paragraphs = [element.get_text("", strip=True) for element in body.select("p")]
    combined = " ".join(paragraphs)
    if not any(evidence_score(paragraph) > 0 for paragraph in paragraphs):
        return None
    if len(combined) < 160:
        return None
    topic = max(TOPICS, key=lambda item: sum(word in combined for word in item[2]))
    terms = [word for word in topic[2] if word in combined]
    if len(terms) < 2:
        return None
    sentences = (sentence.strip() for p in paragraphs
                 for sentence in re.findall(r"(?:^|(?<=[。！？]))[^。！？]+[。！？]", p))
    quote = max((s for s in sentences if 12 <= len(s) <= 42 and evidence_score(s) >= 4),
                key=evidence_score, default="")
    matched_case = next(((keys, analysis) for keys, analysis in CASE_ANALYSES
                         if all(key in combined for key in keys)), None)
    keys, paragraph = matched_case or ((), "")
    guide = next((CASE_GUIDES[key] for key in keys if key in CASE_GUIDES), None)
    practice = practice_for(terms, combined, quote)
    if not quote and not paragraph:
        return None
    return (publisher, published, title.get_text(" ", strip=True), url, topic, terms[:3], quote, paragraph, guide, practice)

def collect(history, recent):
    sources = [
        ("https://opinion.people.com.cn/", "people"),
        ("https://www.banyuetan.org/byt/jinritan/index.html", "half"),
        ("https://www.gov.cn/zhengce/", "gov"),
        ("https://xccys.moa.gov.cn/gzdt/", "moa"),
    ]
    sources.extend((channel, "media") for _, channel, _, _ in MEDIA.values() if channel)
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
            media, published, title, url, topic, terms, quote, paragraph, guide, practice = item
            quote = "" if quote and quote in history else quote
            paragraph = "" if paragraph and paragraph in history else paragraph
            if quote or paragraph:
                titles.add(title)
                candidates.append((media, published, title, url, topic, terms, quote, paragraph, guide if paragraph else None, practice))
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
        if any(chosen[1] == group for chosen in used) or wording.intersection(filter(None, item[6:8])):
            continue
        used.add((item[0], group))
        wording.update(filter(None, item[6:8]))
        yield item

def practice_for(terms, text, quote):
    subject = terms[0]
    if all(word in text for word in ("问题", "措施")):
        return ("提出对策｜100字以内",
                f"围绕原文涉及的「{subject}」，选一个已写明的问题提出对应措施。",
                "写清问题、执行主体和具体动作。",
                "措施与问题脱节，或承诺超出执行主体职责。")
    if quote and any(marker in quote for marker in ("因为", "关键", "取决于", "有助于", "既要")):
        return ("综合分析｜100字以内", f"结合上下文解释原句在「{subject}」议题中的含义。",
                "写清原句指向的具体情况，说明理由并回扣材料。",
                "只换一种说法重复原句，漏掉分析依据。")
    return ("归纳概括｜80字以内", f"提炼原文中与「{subject}」直接相关的事实或做法。",
            "每个要点都能回到原文，同类信息合并。",
            "堆砌活动名称，漏掉做法或目的。")

def render_guidance(guide, practice):
    lines = []
    if guide:
        fact, claim, limit, exam, *practice = guide
        lines.extend([
            "### 这条案例怎么用", "",
            f"- **原文交代的事实**　{fact}",
            f"- **能支撑的分论点**　{claim}",
            f"- **论据边界**　{limit}",
            f"- **适用卷别和写法**　{exam}", "",
        ])
    kind, prompt, check, trap = practice
    lines.extend(["### 题型练习（自拟）", "", f"- **{kind}**　{prompt}",
                  f"- **自查要点**　{check}", f"- **易失分处**　{trap}", ""])
    return lines

def render(item):
    media, published, title, url, (topic, placement, _), terms, quote, paragraph, guide, practice = item
    escaped_title = title.replace("[", "［").replace("]", "］")
    return [
        f"## {topic}",
        "",
        f"- **好词**　{'、'.join(terms)}。适用话题：{topic}；位置：{placement}。",
        *([f"- **完整原文佳句**　“{quote}” 适用话题：{topic}；位置：{placement}。"] if quote else []),
        *([f"- **申论论证段（基于原文案例改写）**　{paragraph} 适用话题：{topic}；位置：{placement}。"]
          if paragraph else []),
        "",
        *render_guidance(guide, practice),
        f"发布平台：{media} · {published} · [{escaped_title}]({url})",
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
