"""exp349 probe: moomoo free keyless news API (MoomooOpen/moomoo-agent-hub discovery).

Sandbox IP se direct 504/geo-block; r.jina.ai proxy se kaam karta hai (free, no key).
Endpoints (GET, ai-news-search.moomoo.com):
  /news_search  keyword,size<=50,news_type=1|2|3 (News|Notice|Research),lang,sort_type=1|2
  /stock_feed   keyword,size  (community posts/sentiment)
Fields: news_id, title, publish_time (unix), url, source.
LIMIT: LIVE ONLY - koi historical archive/date-range nahi => backtest use ZERO, live-monitor use real.
"""
import ssl, urllib.request, urllib.parse, json


def moomoo_news(keyword, size=10, news_type=1, lang="en", sort_type=2):
    q = urllib.parse.urlencode({"keyword": keyword, "size": size, "news_type": news_type, "lang": lang, "sort_type": sort_type})
    url = "https://r.jina.ai/https://ai-news-search.moomoo.com/news_search?" + q
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=90, context=ssl._create_unverified_context()) as r:
        txt = r.read().decode("utf-8", "replace")
    i = txt.find("{")
    d = json.loads(txt[i:])
    if d.get("code") != 0:
        raise RuntimeError(str(d)[:200])
    return d["data"]


def moomoo_feed(keyword, size=10):
    q = urllib.parse.urlencode({"keyword": keyword, "size": size})
    url = "https://r.jina.ai/https://ai-news-search.moomoo.com/stock_feed?" + q
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=90, context=ssl._create_unverified_context()) as r:
        txt = r.read().decode("utf-8", "replace")
    i = txt.find("{")
    d = json.loads(txt[i:])
    if d.get("code") != 0:
        raise RuntimeError(str(d)[:200])
    return d["data"]


if __name__ == "__main__":
    for it in moomoo_news("S&P 500", size=5)[:5]:
        print(it.get("publish_time"), str(it.get("title"))[:110])
