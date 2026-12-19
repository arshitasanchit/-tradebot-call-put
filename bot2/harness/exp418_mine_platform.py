#!/usr/bin/env python3
"""exp418: Platform-ecosystem vocab mining — Amibroker AFL, NinjaScript (C#),
ThinkScript, TradingView Pinescript-in-the-wild. Walks /tmp/ghmine5, mines
.afl/.cs/.ts/.pine files, regexes platform indicator calls, maps to families,
diffs vs KNOWN (py pools 798+105+61+40 + MQL/Pine families from exp415).
Output: harness/data/exp418_platform_vocab[_batchN].json
"""
import json
import os
import re
import sys

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
MINE_ROOT = "/tmp/ghmine5"
CAP = 2 * 1024 * 1024
EXTS = (".afl", ".cs", ".ts", ".pine", ".pines")

CALL_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*\(")

# platform-call -> family (NONE = ignore)
AFL = {
    "Cross": "cross", "HHV": "highest", "LLV": "lowest", "Ref": "ref",
    "IIf": None, "EMA": "ma", "MA": "ma", "WMA": "ma", "DEMA": "dema",
    "TEMA": "tema", "AMA": "kama", "RSI": "rsi", "MACD": "macd",
    "Stoch": "stoch", "CCI": "cci", "MFI": "mfi", "ATR": "atr",
    "ROC": "roc", "ADX": "adx", "OBV": "obv", "LinearReg": "linreg",
    "StdErr": "stderr", "StDev": "stdev", "Wilders": "wilder",
    "HullMA": "hma", "VWAP": "vwap", "Pivot": "pivot", "Fractal": "fractal",
    "ZigZag": "zigzag", "SuperTrend": "supertrend", "Keltner": "keltner",
    "Donchian": "donchian", "Aroon": "aroon", "TSF": "tsf", "CMF": "cmf",
    "Ultimate": "ultosc", "Vortex": "vortex", "Fisher": "fisher",
    "Chandelier": "chandelier", "SAR": "psar", "Parabolic": "psar",
    "AtrStop": "chandelier", "GapDown": "gap", "GapUp": "gap",
    "Outside": "outside", "Inside": "inside",
}
NINJA = {
    "CrossAbove": "cross", "CrossBelow": "cross", "Highest": "highest",
    "Lowest": "lowest", "SMA": "ma", "EMA": "ma", "WMA": "ma", "HMA": "hma",
    "VWMA": "vwma", "TEMA": "tema", "DEMA": "dema", "RSI": "rsi",
    "MACD": "macd", "Stochastic": "stoch", "CCI": "cci", "MFI": "mfi",
    "ATR": "atr", "ROC": "roc", "ADX": "adx", "DM": "dmi", "OBV": "obv",
    "LinReg": "linreg", "StdDev": "stdev", "KeltnerChannel": "keltner",
    "DonchianChannel": "donchian", "ParabolicSAR": "psar", "ZigZag": "zigzag",
    "SuperTrend": "supertrend", "Aroon": "aroon", "Vortex": "vortex",
    "Choppiness": "chop", "UltimateOscillator": "ultosc", "Bollinger": "bbands",
    "Range": "range", "Pivot": "pivot", "PriorDayOHLC": "priorday",
    "OpeningRange": "openingrange", "VolumeZone": "volzone",
}
THINK = {
    "reference": "ref", "Highest": "highest", "Lowest": "lowest", "crosses": "cross",
    "Average": "ma", "ExpAverage": "ma", "WMA": "ma", "HullMovingAvg": "hma",
    "MovingAverage": "ma", "RSI": "rsi", "MACD": "macd", "Stochastic": "stoch",
    "CCI": "cci", "MoneyFlow": "mfi", "AverageTrueRange": "atr", "Momentum": "momentum",
    "ADX": "adx", "LinearRegCurve": "linreg", "StandardDeviation": "stdev",
    "KeltnerChannels": "keltner", "BollingerBands": "bbands", "ParabolicSAR": "psar",
    "ZigZagSign": "zigzag", "AroonIndicator": "aroon", "VortexIndicator": "vortex",
    "WoodiesCCI": "cci", "PivotPoints": "pivot", "SecondaryPeriod": "mtf",
    "AddVerticalLine": None, "Def": None, "input": None, "plot": None,
}
PINE_EXTRA = {
    "ta": None, "request": "mtf", "security": "mtf", "alma": "alma",
    "cog": "cog", "swma": "swma", "supertrend": "supertrend", "wpr": "willr",
}

FAMILY_MAPS = [AFL, NINJA, THINK]
KNOWN = {
    "rsi", "macd", "ma", "wma", "vwma", "hma", "tema", "dema", "trima", "alma",
    "cci", "mfi", "adx", "dmi", "psar", "stoch", "stochrsi", "roc", "cmo",
    "trix", "dpo", "kama", "atr", "tr", "bbands", "willr", "ao", "momentum",
    "aroon", "adosc", "chaikin", "ppo", "apo", "bop", "obv", "tsf", "linreg",
    "ultosc", "donchian", "alligator", "ichimoku", "fractal", "zscore",
    "vortex", "fisher", "chop", "force", "eom", "coppock", "kst", "rvi",
    "chandelier", "supertrend", "envelope", "keltner", "cmf", "vwap", "tsi",
    "uo", "vidya", "er", "stdev", "variance", "median", "correlation",
    "pivot", "highest", "lowest", "cross", "rising", "falling", "barssince",
    "change", "percentrank", "custom", "vix", "gator", "osma", "demarker",
    "bearspower", "bullspower", "swma", "cog", "ichimoku",
}
NEW_HINT = {
    "ref": "Ref/NJ series-lag", "wilder": "Wilder smoothing", "stderr": "StdErr band",
    "gap": "gap up/down", "outside": "outside bar", "inside": "inside bar",
    "range": "range measure", "priorday": "PriorDayOHLC", "openingrange": "OpeningRange",
    "volzone": "VolumeZone", "mtf": "multi-timeframe security", "zigzag": "zigzag",
}


def family_of(name):
    for mp in FAMILY_MAPS:
        if name in mp:
            return mp[name]
    if name in PINE_EXTRA:
        return PINE_EXTRA[name]
    return None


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
            for m in CALL_RE.finditer(txt):
                b = family_of(m.group(1))
                if b:
                    fam[b] = fam.get(b, 0) + 1
                    per_repo.add(b)
    return fam


def main():
    batch = sys.argv[1] if len(sys.argv) > 1 else ""
    out = os.path.join(REPO, f"harness/data/exp418_platform_vocab{batch}.json")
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
            new_fam[b] = {"calls": global_fam[b],
                          "repos": sum(1 for s in per_repo_map.values() if b in s)}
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
    print(json.dumps({k: result[k] for k in ("batch", "repos_mined", "new_family_count")}))
    print("top new:", [k for k, _ in new_sorted[:25]])


if __name__ == "__main__":
    main()
