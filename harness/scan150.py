"""exp150 — EMT (Exhaustion Mean Theory) standalone sim.

Video rule: VWAP + 9EMA on 5m. Wait for price to STRETCH far from the mean
(close beyond vwap*(1+/-stretch) AND beyond/against 9EMA side). Then an
exhaustion candle: big wick against the stretch that stalls and CLOSES.
The NEXT candle breaking the exhaustion candle's mean-side extreme = entry
(after up-stretch: break of its low -> PUT; after down-stretch: break of its
high -> CALL). Stop: beyond the exhaustion wick extreme. Target: back at
VWAP. EOD force exit.

Standalone sim, broker flow like scan142b (premium proxy base 1.0,
leverage_proxy 8, sizing 10% balance). Variants (stretch, wick_frac):
A(0.002,0.33) B(0.0035,0.40) C(0.005,0.50).
"""
import sys
sys.path.insert(0, '/workspace/tradebot-call-put')
sys.path.insert(0, '/workspace/tradebot-call-put/harness')
from verify84b import bars, naive
from tradebot.broker.paper import PaperBroker
from tradebot.strategy import Direction

SETS = ((0.002, 0.33, "A"), (0.0035, 0.40, "B"), (0.005, 0.50, "C"))

completed = list(bars)
n = len(completed)
day_of = [naive(b.timestamp).date() for b in completed]
eod_bar = {}
for i in range(n - 1, -1, -1):
    eod_bar[day_of[i]] = max(eod_bar.get(day_of[i], -1), i)

# session VWAP + 9EMA (causal)
vwap = [0.0] * n
ema9 = [0.0] * n
cum_pv, cum_v = 0.0, 0.0
cur_day = None
for i in range(n):
    b = completed[i]
    d = day_of[i]
    if d != cur_day:
        cur_day = d
        cum_pv, cum_v = 0.0, 0.0
    tp = (b.high + b.low + b.close) / 3.0
    cum_pv += tp * max(1, b.volume or 1)
    cum_v += max(1, b.volume or 1)
    vwap[i] = cum_pv / cum_v
    ema9[i] = b.close if i == 0 else ema9[i - 1] + (2.0 / 10.0) * (b.close - ema9[i - 1])

window = []

for stretch, wick_frac, nm in SETS:
    window.clear()  # FIX exp150: window shared tha — variant B/C me duplicate bars jaate the
    broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
    peak = broker.balance
    max_dd = 0.0
    trades = []
    stretch_events = 0
    entries = 0
    armed = None          # ("PUT"/"CALL", exh_hi, exh_lo) awaiting trigger
    active = None         # (side, exh_hi, exh_lo) while position open
    cur_day = None
    for i in range(10, n):
        b = completed[i]
        d = day_of[i]
        if d != cur_day:
            cur_day = d
            armed = None
            active = None
        window.append(b)
        broker.feed_bars(window)
        v = vwap[i]
        # ---- exits first ----
        pos = broker.position
        if pos is not None and active is not None:
            side, eh, el = active
            if side == "PUT":
                stop_hit = b.high >= eh
                target_hit = b.low <= v
            else:
                stop_hit = b.low <= el
                target_hit = b.high >= v
            eod = (i == eod_bar[d])
            if stop_hit or target_hit or eod:
                px = broker.get_option_premium(pos.contract).premium
                pnl = (px - pos.entry_premium) * 100 * pos.qty
                res = broker.sell_option(pos.contract, pos.qty)
                if res.filled:
                    trades.append((pnl, 1 if pos.direction == Direction.CALL else -1))
                active = None
                armed = None
        # ---- entry trigger: armed from PREVIOUS bar, this bar breaks extreme ----
        pos = broker.position
        if pos is None and active is None and armed is not None and i != eod_bar[d]:
            side, eh, el = armed
            trigger = (b.low < el) if side == "PUT" else (b.high > eh)
            if trigger:
                d_dir = Direction.PUT if side == "PUT" else Direction.CALL
                c2c = broker.pick_contract("BT", d_dir)
                qty = max(1, int(broker.balance * 0.10 / 100.0))
                if broker.buy_option(c2c, qty, 1.0).filled:
                    active = (side, eh, el)
                    entries += 1
                armed = None
        # ---- arm on exhaustion candle (completed bar i) ----
        if broker.position is None and active is None and armed is None and i != eod_bar[d]:
            up_stretch = b.close > vwap[i] * (1 + stretch) and b.close > ema9[i]
            dn_stretch = b.close < vwap[i] * (1 - stretch) and b.close < ema9[i]
            rng = b.high - b.low
            if rng > 0:
                top_wick = b.high - max(b.open, b.close)
                bot_wick = min(b.open, b.close) - b.low
                if up_stretch and top_wick >= wick_frac * rng:
                    armed = ("PUT", b.high, b.low)
                    stretch_events += 1
                elif dn_stretch and bot_wick >= wick_frac * rng:
                    armed = ("CALL", b.high, b.low)
                    stretch_events += 1
        peak = max(peak, broker.balance)
        max_dd = min(max_dd, (broker.balance - peak) / peak * 100)

    wins = sum(1 for p, _ in trades if p > 0)
    net = sum(p for p, _ in trades)
    longs = [p for p, d in trades if d == 1]
    shorts = [p for p, d in trades if d == -1]
    def stat(lst):
        if not lst:
            return "n=0"
        return f"n={len(lst)} wr={100*sum(1 for x in lst if x>0)/len(lst):.1f} net {sum(lst):+.2f}"
    print(f"EMT-{nm} (stretch={stretch}, wick={wick_frac}): trades {len(trades)} "
          f"net {net:+.2f} wr {100*wins/max(len(trades),1):.1f}% dd {max_dd:.2f} "
          f"stretch_events={stretch_events} entries={entries}")
    print(f"   LONG  {stat(longs)}")
    print(f"   SHORT {stat(shorts)}")
    print(f"   pnl {[round(p,2) for p,_ in trades]}")
