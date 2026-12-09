import argparse
import json
import os
import re
import time
from datetime import date, datetime
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup
from render_pages import ROOT, render

API = "https://api.weixin.qq.com/cgi-bin/"
ARCHIVE = "https://clairesmile12.github.io/12-/shenlun/daily/"
ERROR_HINTS = {
    40001: "检查公众号 AppID、AppSecret 和 access_token",
    40007: "封面 media_id 必须是同一公众号的有效永久图片素材",
    40164: "将此 runner 的公网出口 IP 加入公众号 API IP 白名单",
    45009: "此接口调用次数已达上限",
    48001: "在微信后台核对该公众号的接口权限",
}


def article_for(day):
    source = ROOT / "daily" / f"{day}.md"
    text = source.read_text(encoding="utf-8")
    _, _, body = text.partition("\n")
    if not re.search(r"(?m)^## \S", body):
        return None

    soup = BeautifulSoup(render(body), "html.parser")
    for table in soup.select("table"):
        labels = [cell.get_text(strip=True) for cell in table.select("th")]
        for row in table.select("tbody tr"):
            card = soup.new_tag("section", style="margin:12px 0;padding:12px;background-color:#fff5f0;")
            for label, cell in zip(labels, row.find_all("td", recursive=False)):
                line = soup.new_tag("p", style="margin:0 0 6px;")
                line.append(f"{label}　")
                for child in list(cell.contents):
                    line.append(child.extract())
                card.append(line)
            table.insert_before(card)
        table.decompose()
    for heading in soup.select("h2, h3"):
        heading["style"] = "margin:24px 0 10px;color:#9f2927;line-height:1.45;"
    content = (
        '<section style="color:#242424;font-size:16px;line-height:1.8;overflow-wrap:break-word;">'
        f'<p style="color:#9f2927;font-weight:bold;">每日申论 · {day}</p>{soup}</section>'
    )
    if len(content) >= 20_000 or len(content.encode("utf-8")) > 1_048_576:
        raise ValueError("当期正文超出公众号草稿接口长度限制。")
    return {
        "title": f"每日申论 · {day}",
        "digest": "申论素材、案例用法与写作练习，附原文出处。",
        "content": content,
        "content_source_url": f"{ARCHIVE}{day}.html",
    }


class WeChat:
    def __init__(self, app_id, app_secret):
        self.token = ""
        self.token = self.post("stable_token", {
            "grant_type": "client_credential",
            "appid": app_id,
            "secret": app_secret,
            "force_refresh": False,
        })["access_token"]

    def post(self, endpoint, payload):
        query = "?" + urlencode({"access_token": self.token}) if self.token else ""
        request = Request(
            API + endpoint + query,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json; charset=utf-8"},
        )
        try:
            with urlopen(request, timeout=20) as response:
                result = json.load(response)
        except (URLError, TimeoutError, ValueError):
            # Exception messages can include the access token in the URL.
            raise RuntimeError(f"微信 {endpoint} 请求失败。请查阅公众号后台确认结果后再重试。") from None
        code = result.get("errcode", 0)
        if code != 0:
            hint = ERROR_HINTS.get(code, "请在公众号后台核对接口调用结果")
            raise RuntimeError(f"微信 {endpoint} 返回错误码 {int(code)}，{hint}。")
        return result

    def find_article(self, endpoint, title):
        offset = 0
        while True:
            result = self.post(endpoint, {"offset": offset, "count": 20, "no_content": 0})
            total = result["total_count"]
            if total == 0:
                return None
            items = result["item"]
            for item in items:
                if any(article.get("title") == title for article in item["content"]["news_item"]):
                    return item
            offset += len(items)
            if offset >= total or not items:
                return None


def report(message):
    print(message)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as stream:
            stream.write(message + "\n\n")


def synchronize(wechat, article, cover, mode):
    title = article["title"]
    if mode == "publish" and wechat.find_article("freepublish/batchget", title):
        report(f"已发布，跳过重复提交。{title}")
        return
    if wechat.find_article("draft/batchget", title):
        if mode == "publish":
            raise RuntimeError(f"{title}已有草稿，请在后台检查并处理这份草稿。")
        report(f"草稿箱已有同标题稿件。{title}")
        return

    draft = wechat.post("draft/add", {"articles": [{**article, "thumb_media_id": cover}]})
    if mode == "draft":
        report(f"已同步到微信公众号草稿箱。{title}")
        return

    submission = wechat.post("freepublish/submit", {"media_id": draft["media_id"]})
    publish_id = submission["publish_id"]
    report(f"微信已受理发布，任务编号 {publish_id}。")
    for _ in range(12):
        result = wechat.post("freepublish/get", {"publish_id": publish_id})
        status = result["publish_status"]
        if status == 0:
            report(f"已发布。{title}")
            for published in result.get("article_detail", {}).get("item", []):
                url = published.get("article_url", "")
                if urlsplit(url).netloc == "mp.weixin.qq.com" and url.startswith("https://"):
                    report(url)
            return
        if status != 1:
            raise RuntimeError(f"微信发布任务 {publish_id} 的状态为 {status}，请在后台查看。")
        time.sleep(5)
    raise RuntimeError(f"微信发布任务 {publish_id} 仍在处理中，请在后台确认结果。")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["preview", "draft", "publish"], required=True)
    parser.add_argument("--date", type=date.fromisoformat)
    parser.add_argument("--archive-started")
    args = parser.parse_args()
    shanghai = ZoneInfo("Asia/Shanghai")
    started = datetime.fromisoformat(args.archive_started) if args.archive_started else datetime.now(shanghai)
    day = args.date or started.astimezone(shanghai).date()

    try:
        article = article_for(day)
        if article is None:
            report(f"{day} 暂无可同步的素材。")
            return
        if args.mode == "preview":
            Path("shenlun-wechat-preview.html").write_text(
                '<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width, initial-scale=1">'
                f'<title>{article["title"]}</title><main style="max-width:640px;margin:auto;padding:16px;">'
                f'{article["content"]}</main></html>',
                encoding="utf-8",
            )
            report(f"已生成公众号图文预览。{article['title']}")
            return
        names = ("WECHAT_APP_ID", "WECHAT_APP_SECRET", "WECHAT_THUMB_MEDIA_ID")
        missing = [name for name in names if not os.environ.get(name, "").strip()]
        if missing:
            raise ValueError("缺少公众号配置 " + "、".join(missing))
        app_id, app_secret, cover = (os.environ[name].strip() for name in names)
        synchronize(WeChat(app_id, app_secret), article, cover, args.mode)
    except FileNotFoundError:
        raise SystemExit(f"未找到 {day} 的每日申论归档。") from None
    except (RuntimeError, ValueError, KeyError) as exc:
        raise SystemExit(str(exc)) from None


if __name__ == "__main__":
    main()
