#!/usr/bin/env python3
"""yt_stt_local: run THIS on your own PC/laptop (home internet = YouTube allows).
Downloads audio for caption-less videos + transcribes with faster-whisper.
Usage:
  pip install yt-dlp faster-whisper
  python3 yt_stt_local.py 20          # 20 videos per run, repeat as you like
Results go to yt_stt_out/ folder — send them back (zip) or commit via git.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HERE, "data/yt_corpus/manifest.json")
OUT = os.path.join(os.path.expanduser("~"), "yt_stt_out")
os.makedirs(OUT, exist_ok=True)

NEWS = {"ZeeBusiness", "ETNow", "etnowswadesh", "BusinessToday", "CNBC-TV18", "cnbcawaaz",
        "CNBCtelevision", "livemint", "moneycontrol", "MoneyControlHindi18", "NDTVProfitIndia",
        "jagranbusiness", "YahooFinance", "FinancialTimes", "markets", "wsj", "BizTak",
        "BaatenBazarKi", "Groww", "upstoxofficial", "INDmoney", "DhanHQ", "MarketGurukul1",
        "marketsbyzerodha", "varsitybyzerodha", "AssetYogi", "LabourLawAdvisor",
        "PushkarRajThakurOfficial", "jhunjhunwala_b"}


def main():
    batch = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    model_size = sys.argv[2] if len(sys.argv) > 2 else "small"
    m = json.load(open(MANIFEST))
    done = set(m["have"])
    done |= {f[:-4] for f in os.listdir(OUT) if f.endswith(".txt")}

    queue = []
    for h, vids in m["videos"].items():
        if h.split("@")[-1] in NEWS:
            continue
        for v in vids:
            if v["videoId"] not in done and v.get("len", 0) >= 300:
                queue.append((h.split("@")[-1], v["videoId"], v.get("title", "")))
    print(f"missing (trading channels only): {len(queue)} | is run me: {batch}")
    queue = queue[:batch]

    from faster_whisper import WhisperModel
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    ok = fail = 0
    for chan, vid, title in queue:
        audio = os.path.join(OUT, vid + ".m4a")
        try:
            r = subprocess.run(["yt-dlp", "-f", "bestaudio[ext=m4a]/bestaudio", "--no-playlist",
                                "-o", audio, f"https://www.youtube.com/watch?v={vid}"],
                               capture_output=True, text=True, timeout=600)
            if not os.path.exists(audio):
                print(f"DL FAIL {vid}: {(r.stderr or '')[-100:]}")
                fail += 1
                continue
            print(f"DL OK {vid} ({os.path.getsize(audio)//1024}KB)")
            segs, _ = model.transcribe(audio, vad_filter=True)
            text = " ".join(" ".join(s.text.split()) for s in segs)
            if len(text) > 100:
                open(os.path.join(OUT, vid + ".txt"), "w").write(f"{title}\n[{chan}] [STT-whisper-small]\n{text}")
                ok += 1
                print(f"STT OK {vid}: {len(text)} chars")
            else:
                fail += 1
        except Exception as e:
            print(f"ERR {vid}: {str(e)[:100]}")
            fail += 1
        finally:
            if os.path.exists(audio):
                os.remove(audio)
    print(f"DONE: {ok} ok / {fail} fail | output folder: {OUT}")


if __name__ == "__main__":
    main()
