import urllib.request, json, os, time
from concurrent.futures import ThreadPoolExecutor, as_completed

OUT = "/tmp/yt_sweep"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
      "Content-Type": "application/json"}
CTX = {"context": {"client": {"clientName": "WEB", "clientVersion": "2.20240701.00.00", "hl": "en"}}}
TAB_PARAMS = {"videos": "EgZ2aWRlb3PyBgQKAjoA", "shorts": "EgZzaG9ydHPyBgUKA5oB", "streams": "EgdzdHJlYW1z8gYECgJ6AA%3D%3D"}


def post(payload, timeout=20, retries=3):
    for i in range(retries):
        try:
            req = urllib.request.Request("https://www.youtube.com/youtubei/v1/browse?prettyPrint=false",
                                         data=json.dumps(payload).encode(), headers=UA)
            return json.loads(urllib.request.urlopen(req, timeout=timeout).read())
        except Exception:
            if i == retries - 1:
                return None
            time.sleep(1.5)
    return None


def find_cont(obj):
    s = json.dumps(obj)
    import re
    m = re.search(r'"continuationCommand":\{"token":"([\w=-]+)"', s)
    return m.group(1) if m else None


def walk_videos(obj, acc):
    """recursively collect (videoId, title, length) from any shape"""
    if isinstance(obj, dict):
        vid = obj.get("videoId")
        if vid and ("videoRenderer" in obj or "richItemRenderer" in obj or "gridVideoRenderer" in obj):
            title = ""
            vr = obj.get("videoRenderer") or obj.get("gridVideoRenderer") or {}
            t = vr.get("title", {})
            title = "".join(r.get("text", "") for r in t.get("runs", [])) if isinstance(t, dict) and "runs" in t else t.get("simpleText", "")
            ln = vr.get("lengthText", {}).get("simpleText", "")
            acc.append({"videoId": vid, "title": title, "len": _sec(ln)})
        if "lockupViewModel" in obj:
            lk = obj["lockupViewModel"]
            cid = lk.get("contentId")
            if cid:
                acc.append({"videoId": cid, "title": _lockup_title(lk), "len": _lockup_len(lk)})
        for v in obj.values():
            walk_videos(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            walk_videos(v, acc)


def _sec(s):
    if not s:
        return 0
    p = [int(x) for x in s.split(":")[::-1]]
    return p[0] + (p[1] * 60 if len(p) > 1 else 0) + (p[2] * 3600 if len(p) > 2 else 0)


def _lockup_title(lk):
    try:
        return lk["metadata"]["lockupMetadataViewModel"]["title"].get("content", "")
    except Exception:
        return ""


def _lockup_len(lk):
    import re
    s = json.dumps(lk.get("contentImage", {}))
    m = re.search(r'"text":"(\d+:\d+(?::\d+)?)"', s)
    return _sec(m.group(1)) if m else 0


def list_tab(ucid, tab, maxpages=600):
    acc, token, pages = [], None, 0
    while pages < maxpages:
        payload = dict(CTX)
        payload["browseId"] = ucid
        if token:
            payload["continuation"] = token
        else:
            payload["params"] = TAB_PARAMS[tab]
        j = post(payload)
        if not j:
            break
        before = len(acc)
        walk_videos(j, acc)
        token = find_cont(j)
        pages += 1
        if not token or len(acc) == before:
            break
        time.sleep(0.3)
    return acc


def dedupe(items):
    seen, out = set(), []
    for v in items:
        if v["videoId"] not in seen:
            seen.add(v["videoId"])
            out.append(v)
    return out


if __name__ == "__main__":
    resolved = json.load(open(os.path.join(OUT, "resolved.json")))
    vpath = os.path.join(OUT, "chanvideos_innertube.json")
    cv = json.load(open(vpath)) if os.path.exists(vpath) else {}

    todo = [(h, u) for h, u in resolved.items() if u and h not in cv]
    print(f"channels: {len(todo)}", flush=True)

    def one(hu):
        h, ucid = hu
        vids = list_tab(ucid, "videos") + list_tab(ucid, "shorts") + list_tab(ucid, "streams")
        return h, dedupe(vids)

    with ThreadPoolExecutor(3) as ex:
        futs = {ex.submit(one, hu): hu for hu in todo}
        done = 0
        for f in as_completed(futs):
            try:
                h, vids = f.result()
            except Exception as e:
                print(f"ERR {futs[f][0]}: {e}", flush=True)
                continue
            cv[h] = vids
            done += 1
            json.dump(cv, open(vpath, "w"))
            print(f"[{done}/{len(todo)}] {h.split('@')[-1]}: {len(vids)}", flush=True)
    total = sum(len(v) for v in cv.values())
    print(f"TOTAL: {total}", flush=True)
