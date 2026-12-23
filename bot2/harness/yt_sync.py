#!/usr/bin/env python3
"""yt_sync: incremental YouTube corpus sync (runs in sandbox OR GitHub Actions).
- loads channel handles from harness/data/yt_channels.json
- resolves handle->UCID (YouTube HTML, Invidious fallback)
- full innertube listing (videos+shorts+streams) per channel
- union with committed manifest, fetch transcripts for NEW videos only
- no-caption videos retried at most weekly
- rebuilds corpus tarballs when >=100 new transcripts
- saves manifest + stats to harness/data/yt_corpus/ (commit these)
Zero third-party deps (urllib only). Always exits 0.
"""
import json, os, re, sys, time, base64, tarfile, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = os.path.join(REPO, "harness/data/yt_corpus")
WORK = "/tmp/yt_sync"
os.makedirs(os.path.join(WORK, "transcripts"), exist_ok=True)
MANIFEST = os.path.join(CORPUS, "manifest.json")
UA_HTML = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
UA_JSON = {**UA_HTML, "Content-Type": "application/json"}
INV_HOSTS = ["yt.chocolatemoo53.com", "invidious.nerdvpn.de", "inv.nadeko.net"]
TAB = {"videos": "EgZ2aWRlb3PyBgQKAjoA", "shorts": "EgZzaG9ydHPyBgUKA5oB", "streams": "EgdzdHJlYW1z8gYECgJ6AA%3D%3D"}


def log(*a):
    print(*a, flush=True)


def http_json(url, data=None, headers=UA_JSON, timeout=25, retries=3):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            return json.loads(urllib.request.urlopen(req, timeout=timeout).read())
        except Exception:
            if i == retries - 1:
                return None
            time.sleep(1.5 * (i + 1))
    return None


def http_text(url, headers=UA_HTML, timeout=25):
    try:
        req = urllib.request.Request(url, headers=headers)
        return urllib.request.urlopen(req, timeout=timeout).read().decode("utf8", "ignore")
    except Exception:
        return None


def load_manifest():
    if os.path.exists(MANIFEST):
        return json.load(open(MANIFEST))
    return {"resolved": {}, "videos": {}, "have": [], "no_caption": {}, "tarred": []}


def save_manifest(m):
    json.dump(m, open(MANIFEST, "w"))


def resolve(handle):
    html = http_text(f"https://www.youtube.com/@{handle.split('@')[-1]}")
    if html:
        m = re.search(r'"channelId":"(UC[\w-]{22})"', html) or re.search(r'"externalId":"(UC[\w-]{22})"', html)
        if m:
            return m.group(1)
    for host in INV_HOSTS:
        j = http_json(f"https://{host}/api/v1/resolveurl?url={urllib.parse.quote(handle)}", timeout=15, retries=1)
        if j and j.get("ucid"):
            return j["ucid"]
    return None


def yt_browse(payload, timeout=20, retries=3):
    return http_json("https://www.youtube.com/youtubei/v1/browse?prettyPrint=false",
                     data=json.dumps(payload).encode(), timeout=timeout, retries=retries)


def _sec(s):
    if not s:
        return 0
    p = [int(x) for x in s.split(":")[::-1]]
    return p[0] + (p[1] * 60 if len(p) > 1 else 0) + (p[2] * 3600 if len(p) > 2 else 0)


def find_cont(obj):
    m = re.search(r'"continuationCommand":\{"token":"([\w=-]+)"', json.dumps(obj))
    return m.group(1) if m else None


def walk(obj, acc):
    if isinstance(obj, dict):
        vid = obj.get("videoId")
        if vid and ("videoRenderer" in obj or "richItemRenderer" in obj or "gridVideoRenderer" in obj):
            vr = obj.get("videoRenderer") or obj.get("gridVideoRenderer") or {}
            t = vr.get("title", {})
            title = "".join(r.get("text", "") for r in t.get("runs", [])) if isinstance(t, dict) and "runs" in t else t.get("simpleText", "")
            acc.append({"videoId": vid, "title": title, "len": _sec(vr.get("lengthText", {}).get("simpleText", ""))})
        if "lockupViewModel" in obj:
            lk = obj["lockupViewModel"]
            cid = lk.get("contentId")
            if cid:
                title = ""
                try:
                    title = lk["metadata"]["lockupMetadataViewModel"]["title"].get("content", "")
                except Exception:
                    pass
                ln = 0
                m = re.search(r'"text":"(\d+:\d+(?::\d+)?)"', json.dumps(lk.get("contentImage", {})))
                if m:
                    ln = _sec(m.group(1))
                acc.append({"videoId": cid, "title": title, "len": ln})
        for v in obj.values():
            walk(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            walk(v, acc)


def list_tab(ucid, tab, maxpages=600):
    acc, token, pages = [], None, 0
    while pages < maxpages:
        payload = {"context": {"client": {"clientName": "WEB", "clientVersion": "2.20240701.00.00", "hl": "en"}}, "browseId": ucid}
        if token:
            payload["continuation"] = token
        else:
            payload["params"] = TAB[tab]
        j = yt_browse(payload)
        if not j:
            break
        before = len(acc)
        walk(j, acc)
        token = find_cont(j)
        pages += 1
        if not token or len(acc) == before:
            break
        time.sleep(0.25)
    return acc


def fetch_transcript(vid):
    for host in INV_HOSTS:
        j = http_json(f"https://{host}/api/v1/captions/{vid}", timeout=20, retries=1)
        if not j or not j.get("captions"):
            continue
        caps = j["captions"]
        cap = next((c for c in caps if c.get("languageCode", "").startswith("en")), caps[0])
        u = cap["url"]
        if u.startswith("/"):
            u = f"https://{host}{u}"
        u += "&fmt=vtt"
        raw = http_text(u)
        if not raw:
            continue
        lines = []
        for ln in raw.splitlines():
            if "-->" in ln or ln.startswith(("WEBVTT", "Kind:", "Language:")) or not ln.strip():
                continue
            ln = re.sub(r"<[^>]+>", "", ln).strip()
            if lines and lines[-1] == ln:
                continue
            lines.append(ln)
        if len(lines) > 5:
            return "\n".join(lines)
    return None


def rebuild_tars(m):
    files = sorted(f for f in os.listdir(os.path.join(WORK, "transcripts")) if f.endswith(".txt"))
    for old in m.get("tarred", []):
        p = os.path.join(CORPUS, old)
        if os.path.exists(p):
            os.remove(p)
    names = []
    n_parts = max(1, -(-len(files) // 5400))
    per = -(-len(files) // n_parts)
    for i in range(n_parts):
        part = files[i * per:(i + 1) * per]
        name = f"yt_corpus_p{i + 1}.tar.gz"
        with tarfile.open(os.path.join(CORPUS, name), "w:gz") as tf:
            for f in part:
                tf.add(os.path.join(WORK, "transcripts", f), arcname=f"transcripts/{f}")
        names.append(name)
    m["tarred"] = names
    log(f"tarballs rebuilt: {names} ({len(files)} files)")


def main():
    m = load_manifest()
    handles = json.load(open(os.path.join(REPO, "harness/data/yt_channels.json")))
    log(f"handles: {len(handles)}")

    # resolve missing
    for h in handles:
        if h not in m["resolved"]:
            m["resolved"][h] = resolve(h)
            save_manifest(m)
    live = {h: u for h, u in m["resolved"].items() if u}
    log(f"resolved: {len(live)}/{len(handles)}")

    # list all channels (cheap via innertube), merge into manifest
    with ThreadPoolExecutor(3) as ex:
        futs = {ex.submit(lambda hu=hu: (hu[0], list_tab(hu[1], "videos") + list_tab(hu[1], "shorts") + list_tab(hu[1], "streams"))): hu for hu in live.items()}
        for f in as_completed(futs):
            try:
                h, vids = f.result()
                seen = {v["videoId"] for v in m["videos"].get(h, [])}
                new = [v for v in vids if v["videoId"] not in seen]
                m["videos"][h] = (m["videos"].get(h, []) + new)[-5000:]
                if new:
                    log(f"{h.split('@')[-1]}: +{len(new)} new videos")
            except Exception as e:
                log(f"list ERR {futs[f][0]}: {e}")
    save_manifest(m)
    total = sum(len(v) for v in m["videos"].values())
    log(f"total videos in manifest: {total}")

    # queue: videos not in have, minus recent no_caption failures (retry weekly)
    have = set(m["have"])
    nc = m["no_caption"]
    now = datetime.now(timezone.utc)
    retry_nc = {v for v, ts in nc.items() if datetime.fromisoformat(ts) < now - timedelta(days=7)}
    queue = []
    for h, vids in m["videos"].items():
        for v in vids:
            vid = v["videoId"]
            if vid not in have and (vid not in nc or vid in retry_nc):
                queue.append(v)
    log(f"transcript queue: {len(queue)}")
    got = 0
    def work(v):
        return v, fetch_transcript(v["videoId"])
    with ThreadPoolExecutor(10) as ex:
        futs = {ex.submit(work, v): v for v in queue}
        for f in as_completed(futs):
            v, t = f.result()
            vid = v["videoId"]
            if t:
                open(os.path.join(WORK, "transcripts", vid + ".txt"), "w").write(v["title"] + "\n" + t)
                m["have"].append(vid)
                nc.pop(vid, None)
                got += 1
            else:
                nc[vid] = now.isoformat()
            if (got + len(nc)) % 500 == 0:
                save_manifest(m)
                log(f"progress: {got} ok")
    save_manifest(m)
    log(f"sync done: +{got} transcripts, corpus={len(m['have'])}, no_caption={len(nc)}")

    new_since_tar = len(m["have"]) - len(m.get("tarred_have", []))
    if new_since_tar >= 100 or not m.get("tarred"):
        rebuild_tars(m)
        m["tarred_have"] = list(m["have"])
        save_manifest(m)
    else:
        log(f"tarball skip ({new_since_tar} new < 100)")
    return 0


import urllib.parse
if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        log(f"SYNC ERROR (non-fatal): {e}")
        sys.exit(0)
