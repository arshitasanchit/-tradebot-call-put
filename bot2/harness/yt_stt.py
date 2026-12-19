#!/usr/bin/env python3
"""yt_stt: download AUDIO via yt-dlp (Actions runner IP, may bypass bot-gate) and
transcribe with faster-whisper tiny for videos that have NO captions.
Usage: python3 harness/yt_stt.py [batch_size]
Writes: harness/data/yt_stt/<videoId>.txt + updates manifest no_caption/have.
Prioritizes trading channels (skip pure news channels — low strategy value).
Always exits 0."""
import json, os, subprocess, sys, time
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(REPO, "harness/data/yt_corpus/manifest.json")
OUT = os.path.join(REPO, "harness/data/yt_stt")
os.makedirs(OUT, exist_ok=True)

NEWS = {"ZeeBusiness", "ETNow", "etnowswadesh", "BusinessToday", "CNBC-TV18", "cnbcawaaz",
        "CNBCtelevision", "livemint", "moneycontrol", "MoneyControlHindi18", "NDTVProfitIndia",
        "jagranbusiness", "YahooFinance", "FinancialTimes", "markets", "wsj", "BizTak",
        "BaatenBazarKi", "Groww", "upstoxofficial", "INDmoney", "DhanHQ", "MarketGurukul1",
        "marketsbyzerodha", "varsitybyzerodha", "AssetYogi", "LabourLawAdvisor",
        "PushkarRajThakurOfficial", "jhunjhunwala_b", "AnandSrinivasanOriginal", "pranjalkamra",
        "SIDDHARTHBHANUSHALI", "financewithsharan", "bwealthy", "antoof", "RachanaPhadke"}


def log(*a):
    print(*a, flush=True)


def main():
    batch = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    m = json.load(open(MANIFEST))
    have = set(m["have"])
    stt_done = {f[:-4] for f in os.listdir(OUT) if f.endswith(".txt")}
    have |= stt_done

    queue = []
    for h, vids in m["videos"].items():
        if h.split("@")[-1] in NEWS:
            continue
        for v in vids:
            vid = v["videoId"]
            if vid not in have and v.get("len", 0) >= 300:
                queue.append((h.split("@")[-1], vid, v.get("title", "")))
    log(f"stt queue: {len(queue)}")
    queue = queue[:batch]
    if not queue:
        log("nothing to do")
        return

    ok = fail = 0
    from faster_whisper import WhisperModel
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    for chan, vid, title in queue:
        audio = f"/tmp/{vid}.m4a"
        try:
            r = subprocess.run(
                ["yt-dlp", "--no-check-certificates", "-f", "bestaudio[ext=m4a]/bestaudio",
                 "--no-playlist", "-o", audio, f"https://www.youtube.com/watch?v={vid}"],
                capture_output=True, text=True, timeout=240)
            if not os.path.exists(audio):
                log(f"DL FAIL {vid}: {r.stderr.strip()[-120:]}")
                fail += 1
                continue
            log(f"DL OK {vid} ({os.path.getsize(audio)//1024}KB)")
            segments, info = model.transcribe(audio, vad_filter=True)
            text = " ".join(s.text.strip() for s in segments)
            text = " ".join(text.split())
            if len(text) > 100:
                open(os.path.join(OUT, vid + ".txt"), "w").write(f"{title}\n[{chan}] [STT-whisper-tiny]\n" + text)
                m["have"].append(vid)
                m.get("no_caption", {}).pop(vid, None)
                ok += 1
                log(f"STT OK {vid}: {len(text)} chars")
            else:
                fail += 1
                log(f"STT EMPTY {vid}")
        except Exception as e:
            log(f"ERR {vid}: {str(e)[:100]}")
            fail += 1
        finally:
            if os.path.exists(audio):
                os.remove(audio)
    json.dump(m, open(MANIFEST, "w"))
    log(f"DONE: {ok} ok / {fail} fail")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        log(f"FATAL (non-zero ok): {e}")
        sys.exit(0)
