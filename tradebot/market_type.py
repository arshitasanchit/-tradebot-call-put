"""BOOK3 EDIT-4 (Van K. Tharp, Super Trader, p6/p117): Tharp Market-Type model.

Exact book spec:
  - 13-week rolling window = 65 trading days (daily bars).
  - change = close[t] / close[t-65] - 1
      |change| < 5.53%  -> sideways   (5.53% = avg |13-week change| since 1950)
      change  > 0       -> bull, else bear
  - ATR% = (65-day mean true range) / close * 100
      ATR% >= 2.87% -> volatile, else quiet  (2.87% = avg 13-week ATR% since 1950)
  -> 6 market types: {bull,bear,sideways} x {volatile,quiet}

Tharp's rule: trade only systems designed for the current market type; if you
have none for it, stay out. Engine wiring: SmartExitConfig.market_type_allow
(allow-list of types; empty = gate OFF) and market_type_align (bull -> call
only, bear -> put only, sideways -> no trade).
"""
import json
from typing import Dict, Iterable, List, Optional, Tuple

TREND_TH_PCT = 5.53   # |13-week change| below this = sideways (book: avg since 1950)
ATR_TH_PCT = 2.87     # 13-week ATR% above this = volatile (book: avg since 1950)
WINDOW_DAYS = 65      # 13 weeks of trading days


def true_range(bars: List[Tuple[float, float, float, float]], i: int) -> float:
    """bars items = (open, high, low, close)."""
    _, h, l, _ = bars[i]
    if i == 0:
        return h - l
    pc = bars[i - 1][3]
    return max(h - l, abs(h - pc), abs(l - pc))


def classify_series(dates: Iterable[str],
                    ohlc: List[Tuple[float, float, float, float]],
                    window: int = WINDOW_DAYS,
                    trend_th: float = TREND_TH_PCT,
                    atr_th: float = ATR_TH_PCT) -> Dict[str, str]:
    """Classify each trading day (after the first `window` days) into one of the
    six Tharp market types. dates[i] must be 'YYYY-MM-DD' aligned with ohlc[i]."""
    dates = list(dates)
    trs = [true_range(ohlc, i) for i in range(len(ohlc))]
    out: Dict[str, str] = {}
    for i in range(window, len(ohlc)):
        c = ohlc[i][3]
        c0 = ohlc[i - window][3]
        if c0 <= 0:
            continue
        chg = (c / c0 - 1.0) * 100.0
        atr = sum(trs[i - window + 1:i + 1]) / window
        atr_pct = atr / c * 100.0
        trend = "sideways" if abs(chg) < trend_th else ("bull" if chg > 0 else "bear")
        vol = "volatile" if atr_pct >= atr_th else "quiet"
        out[dates[i]] = f"{trend}_{vol}"
    return out


def load_regime(path: str) -> Dict[str, str]:
    with open(path) as f:
        return json.load(f)


def gate_allows(today_type: str, allow: Tuple[str, ...]) -> bool:
    """Allow-list gate. Unknown ('') types are allowed when gate is on only if
    the runner had no data — but the engine treats '' as no-data -> allow, so
    the harness must pass '' only when regime truly is unavailable."""
    if not allow:
        return True
    return today_type in allow


def align_allows(today_type: str, direction: str) -> bool:
    """Direction-align gate: bull -> call only, bear -> put only,
    sideways/unknown -> no trade when alignment is on and type is known."""
    if not today_type:
        return True
    if today_type.startswith("bull"):
        return direction == "call"
    if today_type.startswith("bear"):
        return direction == "put"
    return False  # sideways
