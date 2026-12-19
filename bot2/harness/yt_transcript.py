#!/usr/bin/env python3
"""YouTube transcript fetcher via Invidious (reverse-API, no browser, no login).
Usage: python3 harness/yt_transcript.py VIDEO_ID [out.txt]
"""
import json, re, sys, urllib.request

HOSTS = ["yt.chocolatemoo53.com", "invidious.nerdvpn.de", "inv.nadeko.net", "invidious.tiekoetter.com"]


def fetch(video_id, host=None):
    hosts = [host] if host else HOSTS
    for h in hosts:
        try:
            j = json.loads(urllib.request.urlopen(f"https://{h}/api/v1/captions/{video_id}", timeout=20).read())
            caps = j.get("captions", [])
            en = [c for c in caps if str(c.get("languageCode", "")).startswith("en")] or caps
            if not en:
                continue
            u = en[0]["url"]
            if u.startswith("/"):
                u = f"https://{h}{u}"
            data = urllib.request.urlopen(u + "&fmt=vtt", timeout=30).read().decode()
            lines = []
            prev = None
            for ln in data.splitlines():
                if "-->" in ln or ln.strip() in ("", "WEBVTT") or ln.startswith(("Kind:", "Language:", "NOTE")):
                    continue
                ln = re.sub(r"<[^>]+>", "", ln).strip()
                if ln and ln != prev:
                    lines.append(ln)
                prev = ln
            txt = " ".join(lines)
            txt = txt.replace("&#39;", "'").replace("&amp;", "&").replace("&gt;&gt;", ">>").replace("&quot;", '"')
            return j.get("title") or "", txt
        except Exception:
            continue
    return None, None


if __name__ == "__main__":
    vid = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else f"/tmp/yt_{vid}.txt"
    title, txt = fetch(vid)
    if txt is None:
        print("FAILED all hosts")
        sys.exit(1)
    open(out, "w").write(f"TITLE: {title}\nVIDEO: {vid}\n\n{txt}")
    print("TITLE:", title, "| LEN:", len(txt), "->", out)
