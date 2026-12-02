"""Neeraj Joshi channel audit (Book #11-channel-series) — exp156 part.

ANTI-STUCK PROTOCOL:
- background (nohup) + unbuffered log (python3 -u)
- staged: har stage apna result FILE me save karta hai (resume-safe)
- koi stage 120s se lamba na ho (CPU-bound regex, 74MB — seconds lagta hai)
- poll = chhote commands (log tail), koi blocking call nahi
"""
import json, re, hashlib, time
from collections import Counter, defaultdict

SRC = "/mnt/vibefs/uploads/a648cfe9-431a-4743-8884-80369e6a2a0a/EiUQkNRe-dataset_youtube-channel-transcripts_2026-12-01_23-31-31-369.json"
T0 = time.time()

def log(msg):
    print(f"[{time.time()-T0:6.1f}s] {msg}", flush=True)

FAM = {
    "candlestick": r"candlestick|doji|hammer|engulfing|pin bar",
    "smc_ict": r"order block|fair value gap|fvg|liquidity sweep|choch|\bbos\b|smart money|imbalance|mitigat|liquidation",
    "levels_sr": r"support|resistance|supply|demand|pivot",
    "fib": r"fibonacci|fib retracement|61\.8|0\.618",
    "trend_ma": r"moving average|ema\b|sma\b|trend line|trendline|heikin|supertrend",
    "breakout": r"breakout|fakeout|false break",
    "vwap": r"vwap",
    "tpo_vp": r"volume profile|point of control|value area|\bpoc\b|heatmap|heat map",
    "indicators": r"\brsi\b|macd|bollinger|stochastic|\badx\b|\batr\b|divergence",
    "patterns": r"head and shoulders|double top|double bottom|triangle|flag|wedge|harmonic|elliott|wyckoff",
    "day_type": r"gap (up|down|fill)|open range|daily open|previous day",
    "risk": r"position siz|risk management|risk reward|stop loss|lot size",
    "psych": r"psycholog|discipline|mindset|fomo|patience",
    "options": r"call option|put option|premium decay|greeks",
    "macro": r"fed\b|interest rate|inflation|cpi\b|recession|crash|economist|war\b|tariff",
    "crypto_meta": r"bitcoin|ethereum|crypto|halving|blockchain",
    "gold_commodity": r"gold|silver|crude",
    "fundamental": r"earnings|balance sheet|p/e ratio|valuation",
}
FAM_RX = {f: re.compile(rx, re.I) for f, rx in FAM.items()}
RULE_RX = re.compile(r"[^.?!]*\b(enter|entry|stop loss|target|take profit|buy|sell|if price|when price|retrace|pullback|breakout)\b[^.?!]*[.?!]", re.I)
DEEP_WANTS = ["heatmap", "multiple timeframe", "masterclass", "strategy", "setup", "system", "course", "full course"]

# ---- STAGE 1: load + family coverage ----
log("STAGE1 start: load JSON")
d = json.load(open(SRC))
ok = [v for v in d if v.get("text") and len(v["text"]) > 200 and v.get("channel", "").lower() == "neeraj joshi"]
log(f"STAGE1: {len(d)} items -> {len(ok)} full transcripts (channel=Neeraj joshi, >200c)")

fh = Counter(); zero = 0; zero_list = []
for v in ok:
    t = (v.get("title", "") + "\n" + v["text"]).lower()
    hits = [f for f, rx in FAM_RX.items() if rx.search(t)]
    if not hits:
        zero += 1
        zero_list.append(v.get("title", "?")[:80])
    for f in hits:
        fh[f] += 1
s1 = {"videos": len(ok), "zero_family": zero, "zero_list_sample": zero_list[:20],
      "family_hist": dict(fh.most_common())}
json.dump(s1, open("/tmp/nj_stage1.json", "w"), indent=2)
log(f"STAGE1 DONE -> /tmp/nj_stage1.json | zero-family {zero}/{len(ok)}")
log("family histogram: " + ", ".join(f"{f}={n}" for f, n in fh.most_common()))

# ---- STAGE 2: flagship deep-reads (FAST: finditer early-exit, split-all nahi) ----
log("STAGE2 start: flagship deep-reads (fast path)")
seen = set(); deep = 0
with open("/tmp/nj_deepreads.txt", "w") as out:
    for v in sorted(ok, key=lambda x: -len(x["text"])):
        title = v.get("title", "")
        if not any(w in title.lower() for w in DEEP_WANTS):
            continue
        if len(v["text"]) < 3000:
            continue
        key = title[:40]
        if key in seen:
            continue
        seen.add(key); deep += 1
        if deep > 12:
            break
        hits = []
        seg_text = v["text"][:150000]
        KW = re.compile(r"\b(enter|entry|stop loss|target|take profit|buy|sell|when price|retrace|pullback|breakout)\b", re.I)
        for m in KW.finditer(seg_text):
            s = seg_text[max(0, m.start()-140):m.end()+160].replace("\n", " ").strip()
            hits.append(s)
            if len(hits) >= 14:
                break
        out.write("=" * 90 + "\n")
        out.write(f"{title[:85]} | {len(v['text'])}c | rule-sents {len(hits)}+\n")
        for s in hits:
            out.write("   - " + s[:220] + "\n")
log(f"STAGE2 DONE -> /tmp/nj_deepreads.txt | {deep} flagship videos deep-read")

# ---- STAGE 3: duplicate check (title + 400c/200-step MD5 shingle) ----
log("STAGE3 start: duplicate detection")
title_seen = {}
dups = []
for v in ok:
    t = re.sub(r"\s+", " ", (v.get("title", "") or "").lower()).strip()
    if t in title_seen:
        dups.append({"dup_title": t[:90], "of": title_seen[t][:90]})
    else:
        title_seen[t] = v.get("title", "")
# shingle sample check (first 300 videos ke first 5 shingles) — cheap
def shingles(text, n=400, step=200, limit=5):
    return [hashlib.md5(text[i:i+n].encode()).hexdigest() for i in range(0, min(len(text), n*limit), step)]
sh_map = defaultdict(list)
sh_dup = 0
for v in ok[:300]:
    for sh in shingles(v["text"]):
        if sh in sh_map:
            sh_dup += 1
        else:
            sh_map[sh].append(v.get("title", "?")[:60])
s3 = {"exact_title_dups": len(dups), "dup_samples": dups[:15], "shingle_hits_sample300": sh_dup}
json.dump(s3, open("/tmp/nj_dups.json", "w"), indent=2)
log(f"STAGE3 DONE -> /tmp/nj_dups.json | title-dups {len(dups)}, shingle-hits(300 sample) {sh_dup}")
log("ALL STAGES COMPLETE")
