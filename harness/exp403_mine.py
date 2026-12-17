#!/usr/bin/env python3
"""exp403: REAL per-transcript mining of the full 17,006 corpus.
Extracts strategy statements (sentence-level), tags with rule atoms,
dedupes into candidate strategies with evidence. Output:
  harness/data/exp403_mine_atoms.json   (atom -> video count, quotes)
  harness/data/exp403_candidates.json   (top strategy candidates for testing)
"""
import json, os, re
from collections import defaultdict

T = "/tmp/yt_sync/transcripts"
OUT = "/workspace/github__arshitasanchit__-tradebot-call-put/harness/data"

# --- strategy-sentence detector: entry/exit/condition language ---
TRIG = re.compile(
    r"\b(buy|sell|long|short|entry|exit|stop ?loss|target|book profit|square off|"
    r"sl at|trailing|avoid|skip no|don'?t trade|no trade|stay away|wait for|only (?:buy|sell|enter)|"
    r"trade (?:only|when|if)|enter (?:when|if|above|below)|exit (?:when|if)|if .{0,40}(?:then|buy|sell|cross))\b", re.I)
IND = re.compile(
    r"\b(\d+(?:\.\d+)?\s*%|\d+(?:\.\d+)?\s*(?:point|pts?|level|cross|above|below)|"
    r"vwap|ema ?\d+|sma ?\d+|\d+ ?(?:ema|sma)|bollinger|rsi|macd|supertrend|super trend|"
    r"pivot|cpr|opening range|\borb\b|previous (?:day|week) (?:high|low)|pdh|pdl|"
    r"opening (?:candle|range|high|low)|first (?:5|15|30) ?(?:min|minute)|gap up|gap down|"
    r"straddle|strangle|iron (?:fly|condor)|atm|itm|otm|premium|theta decay|delta|"
    r"open interest|\boi\b|pcr|put wall|call wall|max pain|volume spike|candle|engulfing|"
    r"hammer|doji|inside bar|breakout|break down|support|resistance|supply|demand|"
    r"order block|fvg|fair value|imbalance|liquidity|higher high|lower low|trendline|"
    r"9:20|9:30|9:45|10:00|3:15|3:30)\b", re.I)

EXCLUDE = re.compile(r"(subscribe|like the video|channel ko|telegram|whatsapp|course|paid|discount|"
                     r"my book|instagram|welcome back|namaste doston|video me|previous video)", re.I)

atoms = defaultdict(lambda: {"videos": set(), "quotes": []})
n_files = 0
for f in os.listdir(T):
    if not f.endswith(".txt"):
        continue
    n_files += 1
    vid = f[:-4]
    try:
        text = open(os.path.join(T, f), encoding="utf8", errors="ignore").read()
    except Exception:
        continue
    # sentences: split on punctuation, min length
    for s in re.split(r"[.!?\u0964\u0965\n]+", text):
        s = s.strip()
        if len(s) < 30 or len(s) > 400 or EXCLUDE.search(s):
            continue
        if TRIG.search(s) and IND.search(s):
            # build atoms from indicator mentions in the sentence
            for a in IND.findall(s):
                a = a.strip().lower()
                if 2 < len(a) < 25:
                    atoms[a]["videos"].add(vid)
                    if len(atoms[a]["quotes"]) < 3:
                        atoms[a]["quotes"].append({"vid": vid, "q": s[:220]})

# rank atoms by distinct-video coverage
ranked = sorted(atoms.items(), key=lambda kv: -len(kv[1]["videos"]))
out = {}
for a, d in ranked:
    out[a] = {"videos": len(d["videos"]), "quotes": d["quotes"]}
json.dump(out, open(os.path.join(OUT, "exp403_mine_atoms.json"), "w"), indent=1, ensure_ascii=False)

print(f"files scanned: {n_files}")
print(f"strategy-atoms found: {len(out)}")
print("\nTOP 40 atoms (distinct videos using them):")
for a, d in ranked[:40]:
    print(f"  {a:32s} {len(d['videos']):5d} videos | e.g. {d['quotes'][0]['q'][:90] if d['quotes'] else ''}")
EOF_MARKER_NOT_USED = None
