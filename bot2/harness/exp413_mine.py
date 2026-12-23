#!/usr/bin/env python3
"""exp413: GitHub batch-2 vocab mining (1,965 repos, list committed
harness/data/exp413_batch2_repolist.txt).

Walks cloned repos under /tmp/ghmine3 (or dirs passed as argv), regexes
indicator-call names, diffs against the KNOWN class pool (exp408 798-atom
classes + exp412 105-atom classes), and writes a per-batch vocab JSON.

Overload protocol: per-file 2MB cap, text-only, no data-file reading.
Output: harness/data/exp413_batch2_vocab[_batchN].json
"""
import json
import os
import re
import sys

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
MINE_ROOT = "/tmp/ghmine3"
CAP = 2 * 1024 * 1024

# KNOWN classes: exp408 798-atom pool families + exp412 new-vocab families
KNOWN = {
    # exp408/exp406 classic families (already atomized, fine grids)
    "rsi", "macd", "ema", "sma", "wma", "cci", "mfi", "adx", "dmi", "sar",
    "psar", "stoch", "stochf", "roc", "cmo", "trix", "dpo", "kama", "atr",
    "bbands", "bollinger", "willr", "ao", "awesomeoscillator", "tsm",
    "momentum", "vix", "dip", "buyandhold", "mgmt",
    # exp412 new-vocab families (already translated + tested)
    "aroon", "adosc", "chaikin", "ppo", "apo", "bop", "obv", "tsf",
    "linreg", "lrslope", "tema", "dema", "trima", "ultosc", "stochrsi",
    "vwma", "hma", "donchian", "alligator", "ichimoku", "tenkan", "kijun",
    "senkou", "chikou", "williamsfractal", "fractal", "zscore", "vortex",
    "fisher", "choppiness", "chop", "force", "eom", "coppock", "kst",
    "rvi", "chandelier", "adxr", "mama", "hilbert", "ht",
}

CALL_RE = re.compile(
    r"\b([A-Za-z_][A-Za-z0-9_]*?)\s*\(",
)
NAME_RE = re.compile(
    r"(rsi|macd|ema|sma|wma|hma|tema|dema|trima|aroon|obv|adx|adxr|dmi|cci|mfi"
    r"|roc|cmo|trix|dpo|kama|frama|stoch|willr|williams|atr|bbands|bollinger"
    r"|donchian|keltner|envelope|ichimoku|tenkan|kijun|senkou|chikou|vortex"
    r"|fisher|chop|coppock|kst|rvi|ultimate|ultosc|supertrend|parabolic|sar"
    r"|fractal|zscore|linreg|tsf|lrslope|vwma|adosc|chaikin|ppo|apo|bop|obv"
    r"|cmf|eom|force|vwap|tsi|uo|mama|vidya|er|efficiency|psar|macdz|trend"
    r"|squeeze|super|heikin|hull|zug|volume|vigor|rvgi|sququeeze|wave|zigzag"
    r"|renko|harmonic|gann|elliott|wave|fib|pivot|cpr|orb|openingrange)",
    re.IGNORECASE,
)


def base_of(call_name):
    m = NAME_RE.search(call_name)
    if not m:
        return None
    return m.group(1).lower()


def mine_dir(d, per_repo):
    classes = {}
    for root, _dirs, files in os.walk(d):
        for fn in files:
            p = os.path.join(root, fn)
            try:
                if os.path.getsize(p) > CAP:
                    continue
                if fn.endswith((".pyc", ".png", ".jpg", ".parquet", ".csv",
                                ".7z", ".zip", ".gz", ".so", ".dll")):
                    continue
                with open(p, "r", encoding="utf-8", errors="ignore") as f:
                    txt = f.read()
            except OSError:
                continue
            for m in CALL_RE.finditer(txt):
                b = base_of(m.group(1))
                if b:
                    classes[b] = classes.get(b, 0) + 1
                    per_repo.add(b)
    return classes


def main():
    batch = sys.argv[1] if len(sys.argv) > 1 else ""
    out = os.path.join(REPO, f"harness/data/exp413_batch2_vocab{batch}.json")
    root = MINE_ROOT
    if batch and os.path.isdir(os.path.join(MINE_ROOT, f"_batch{batch}")):
        root = os.path.join(MINE_ROOT, f"_batch{batch}")
    repos = sorted(
        d for d in os.listdir(root)
        if os.path.isdir(os.path.join(root, d)) and not d.startswith(".")
    ) if os.path.isdir(root) else []
    global_classes, new_classes, per_repo_map = {}, {}, {}
    for rd in repos:
        per_repo = per_repo_map.setdefault(rd, set())
        cls = mine_dir(os.path.join(root, rd), per_repo)
        for k, v in cls.items():
            global_classes[k] = global_classes.get(k, 0) + v
    for b in global_classes:
        if b not in KNOWN:
            new_classes[b] = {
                "calls": global_classes[b],
                "repos": sum(1 for s in per_repo_map.values() if b in s),
            }
    new_sorted = sorted(new_classes.items(),
                        key=lambda kv: -kv[1]["repos"])
    result = {
        "batch": batch or "all",
        "repos_mined": len(repos),
        "known_class_hits": len(global_classes) - len(new_classes),
        "new_class_count": len(new_classes),
        "new_classes": dict(new_sorted[:200]),
        "sample_repo_vocab": {k: sorted(v)[:20]
                              for k, v in list(per_repo_map.items())[:5]},
    }
    with open(out, "w") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({k: result[k] for k in
                      ("batch", "repos_mined", "new_class_count")}))
    print("top new:", [k for k, _ in new_sorted[:25]])


if __name__ == "__main__":
    main()
