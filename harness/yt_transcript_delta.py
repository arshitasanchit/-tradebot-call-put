import urllib.request, json, os, re, time
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = "yt.chocolatemoo53.com"
OUT = "/tmp/yt_sweep"
TDIR = os.path.join(OUT, "transcripts")

def get(url, timeout=25, retries=2):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return json.loads(urllib.request.urlopen(req, timeout=timeout).read())
        except Exception:
            if i == retries - 1:
                return None
            time.sleep(1.5)
    return None

def transcript(vid):
    j = get(f"https://{BASE}/api/v1/captions/{vid}")
    if not j or not j.get("captions"):
        return None
    caps = j["captions"]
    cap = next((c for c in caps if c.get("languageCode", "").startswith("en")), caps[0])
    u = cap["url"]
    if u.startswith("/"):
        u = f"https://{BASE}{u}"
    u += "&fmt=vtt"
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        raw = urllib.request.urlopen(req, timeout=25).read().decode("utf8", "ignore")
    except Exception:
        return None
    lines = []
    for ln in raw.splitlines():
        if "-->" in ln or ln.startswith(("WEBVTT", "Kind:", "Language:")) or not ln.strip():
            continue
        ln = re.sub(r"<[^>]+>", "", ln).strip()
        if lines and lines[-1] == ln:
            continue
        lines.append(ln)
    return "\n".join(lines) if len(lines) > 5 else None

if __name__ == "__main__":
    cv = json.load(open(os.path.join(OUT, "chanvideos_UNION.json")))
    have = set(os.listdir(TDIR))
    queue = []
    for h, vids in cv.items():
        for v in vids:
            if v["videoId"] + ".txt" not in have:
                queue.append(v)
    print(f"queue: {len(queue)} | have: {len(have)}", flush=True)
    okc = fail = 0
    def work(v):
        return v, transcript(v["videoId"])
    with ThreadPoolExecutor(14) as ex:
        futs = {ex.submit(work, v): v for v in queue}
        for f in as_completed(futs):
            v, t = f.result()
            if t:
                open(os.path.join(TDIR, v["videoId"] + ".txt"), "w").write(v["title"] + "\n" + t)
                okc += 1
            else:
                fail += 1
            if (okc + fail) % 500 == 0:
                print(f"progress: {okc} ok / {fail} fail of {len(queue)}", flush=True)
    print(f"DONE: {okc} ok / {fail} fail | corpus: {len(os.listdir(TDIR))}", flush=True)
