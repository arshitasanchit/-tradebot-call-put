#!/usr/bin/env python3
"""exp415: MQL4/MQL5 + Pine Script vocab mining — GitHub ecosystems the py sweeps never touched.

Walks cloned repos under /tmp/ghmine4, mines ONLY .mq4/.mq5/.mqh/.pine/.pines files:
- MQL builtin calls: iMA, iRSI, iMACD, iStochastic, iBands, iCCI, iATR, iADX,
  iAlligator, iIchimoku, iEnvelopes, iForce, iFractals, iGator, iBWMFI, iMFI,
  iMomentum, iSAR, iStdDev, iWPR, iDeMarker, iBearsPower, iBullsPower, iAC, iAO,
  iOsMA, iRVI, iCustom
- Pine ta.* calls: ta.sma/ema/wma/vwma/rma/hma/swma/alma/linreg/rsi/macd/stoch/
  cci/mfi/obv/cmf/atr/tr/bb/kc/supertrend/sar/roc/mom/cmo/cog/dev/stdev/pivothigh/
  pivotlow/vwap/wpr/barssince/crossover/crossunder/rising/falling/highest/lowest/
  percentrank/correlation/median + dmi + request.security
Diffs vs KNOWN family pool (py sweeps 798+105+17 atoms mapped to the same families).
Overload protocol: per-file 2MB cap, text-only.
Output: harness/data/exp415_mql_pine_vocab[_batchN].json
"""
import json
import os
import re
import sys

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
MINE_ROOT = "/tmp/ghmine4"
CAP = 2 * 1024 * 1024

EXTS = (".mq4", ".mq5", ".mqh", ".pine", ".pines")

MQL_RE = re.compile(
    r"\bi(AC|AO|ADX|Alligator|ATR|BearsPower|Bands|BullsPower|CCI|DeMarker"
    r"|Envelopes|Force|Fractals|Gator|Ichimoku|BWMFI|MFI|Momentum|MA|OsMA"
    r"|MACD|SAR|RSI|RVI|StdDev|Stochastic|WPR|Custom)\s*\(", re.IGNORECASE)
PINE_RE = re.compile(
    r"\bta\.(sma|ema|wma|vwma|rma|hma|swma|alma|linreg|rsi|macd|stoch|cci|mfi"
    r"|obv|cmf|atr|tr|bb|kc|supertrend|sar|roc|mom|cmo|cog|dev|stdev|variance"
    r"|pivothigh|pivotlow|vwap|wpr|barssince|change|cross|crossover|crossunder"
    r"|rising|falling|highest|lowest|percentrank|correlation|median|dmi)\s*\(",
    re.IGNORECASE)

MQL_FAMILY = {
    "ac": "ao", "ao": "ao", "adx": "adx", "alligator": "alligator",
    "atr": "atr", "bearspower": "bearspower", "bands": "bbands",
    "bullspower": "bullspower", "cci": "cci", "demarker": "demarker",
    "envelopes": "envelope", "force": "force", "fractals": "fractal",
    "gator": "gator", "ichimoku": "ichimoku", "bwmfi": "mfi", "mfi": "mfi",
    "momentum": "momentum", "ma": "ma", "osma": "osma", "macd": "macd",
    "sar": "psar", "rsi": "rsi", "rvi": "rvi", "stddev": "stdev",
    "stochastic": "stoch", "wpr": "willr", "custom": "custom",
}
PINE_FAMILY = {
    "sma": "ma", "ema": "ma", "wma": "ma", "vwma": "vwma", "rma": "ma",
    "hma": "hma", "swma": "swma", "alma": "alma", "linreg": "linreg",
    "rsi": "rsi", "macd": "macd", "stoch": "stoch", "cci": "cci",
    "mfi": "mfi", "obv": "obv", "cmf": "cmf", "atr": "atr", "tr": "tr",
    "bb": "bbands", "kc": "keltner", "supertrend": "supertrend",
    "sar": "psar", "roc": "roc", "mom": "momentum", "cmo": "cmo",
    "cog": "cog", "dev": "stdev", "stdev": "stdev", "variance": "variance",
    "pivothigh": "pivot", "pivotlow": "pivot", "vwap": "vwap",
    "wpr": "willr", "barssince": "barssince", "change": "change",
    "cross": "cross", "crossover": "cross", "crossunder": "cross",
    "rising": "rising", "falling": "falling", "highest": "highest",
    "lowest": "lowest", "percentrank": "percentrank",
    "correlation": "correlation", "median": "median", "dmi": "dmi",
}

# Families already atomized in py pools (exp408 798 + exp412 105 + exp413 61)
KNOWN = {
    "rsi", "macd", "ma", "wma", "vwma", "hma", "tema", "dema", "trima",
    "cci", "mfi", "adx", "dmi", "psar", "stoch", "stochrsi", "roc", "cmo",
    "trix", "dpo", "kama", "atr", "tr", "bbands", "willr", "ao", "momentum",
    "aroon", "adosc", "chaikin", "ppo", "apo", "bop", "obv", "tsf", "linreg",
    "ultosc", "donchian", "alligator", "ichimoku", "fractal", "zscore",
    "vortex", "fisher", "chop", "force", "eom", "coppock", "kst", "rvi",
    "chandelier", "supertrend", "envelope", "keltner", "cmf", "vwap", "tsi",
    "uo", "vidya", "er", "stdev", "variance", "median", "correlation",
    "pivot", "highest", "lowest", "cross", "rising", "falling", "barssince",
    "change", "percentrank", "custom", "vix",
}


def mine_dir(d, per_repo):
    fam = {}
    for root, _dirs, files in os.walk(d):
        for fn in files:
            if not fn.lower().endswith(EXTS):
                continue
            p = os.path.join(root, fn)
            try:
                if os.path.getsize(p) > CAP:
                    continue
                with open(p, "r", encoding="utf-8", errors="ignore") as f:
                    txt = f.read()
            except OSError:
                continue
            for m in MQL_RE.finditer(txt):
                b = MQL_FAMILY.get(m.group(1).lower())
                if b:
                    fam[b] = fam.get(b, 0) + 1
                    per_repo.add(b)
            for m in PINE_RE.finditer(txt):
                b = PINE_FAMILY.get(m.group(1).lower())
                if b:
                    fam[b] = fam.get(b, 0) + 1
                    per_repo.add(b)
    return fam


def main():
    batch = sys.argv[1] if len(sys.argv) > 1 else ""
    out = os.path.join(REPO, f"harness/data/exp415_mql_pine_vocab{batch}.json")
    root = MINE_ROOT
    repos = sorted(
        d for d in os.listdir(root)
        if os.path.isdir(os.path.join(root, d)) and not d.startswith(".")
    ) if os.path.isdir(root) else []
    global_fam, new_fam, per_repo_map = {}, {}, {}
    for rd in repos:
        per_repo = per_repo_map.setdefault(rd, set())
        cls = mine_dir(os.path.join(root, rd), per_repo)
        for k, v in cls.items():
            global_fam[k] = global_fam.get(k, 0) + v
    for b in global_fam:
        if b not in KNOWN:
            new_fam[b] = {
                "calls": global_fam[b],
                "repos": sum(1 for s in per_repo_map.values() if b in s),
            }
    new_sorted = sorted(new_fam.items(), key=lambda kv: -kv[1]["repos"])
    result = {
        "batch": batch or "all",
        "repos_mined": len(repos),
        "known_family_hits": len(global_fam) - len(new_fam),
        "new_family_count": len(new_fam),
        "new_families": dict(new_sorted),
        "all_family_counts": dict(sorted(global_fam.items(), key=lambda kv: -kv[1])),
    }
    with open(out, "w") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({k: result[k] for k in
                      ("batch", "repos_mined", "new_family_count")}))
    print("top new:", [k for k, _ in new_sorted[:25]])


if __name__ == "__main__":
    main()
