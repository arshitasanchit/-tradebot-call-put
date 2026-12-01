"""exp142b — GRAB standalone sim (Covel Ch25 pseudocode, book's own form).

GRAB is an independent entry system, NOT an overlay (fade-touch bars have
ZERO overlap with official entry signals — scan142 showed 0/26). Book flow:
  trend up   -> BUY call (limit) when price dips to near-box support
  trend down -> BUY put  (limit) when price rallies to near-box resistance
  exit long:  limit at near-box resistance OR stop at far-box support break
  exit short: limit at near-box support OR stop at far-box resistance break
  same-bar stop-priority if both hit (pessimistic); forced EOD exit.

Broker mechanics: premium proxy = entry base 1.0, evolves with underlying
move x leverage_proxy=8 (PaperBroker._simulate_premium) — same model the
official engine runs on, so PnL scale is comparable. Sizing 10% balance.
"""
import sys
sys.path.insert(0, '/workspace/tradebot-call-put')
sys.path.insert(0, '/workspace/tradebot-call-put/harness')
from verify84b import bars, naive
from tradebot.broker.paper import PaperBroker
from tradebot.strategy import Direction

GRAB_SETS = ((80, 40, "A"), (140, 110, "B"), (240, 120, "C"))

completed = list(bars)
n = len(completed)
trend = {X: [0] * n for X, Y, nm in GRAB_SETS}
for X, Y, nm in GRAB_SETS:
    t = trend[X]
    for i in range(1, n):
        if i < X:
            t[i] = t[i - 1]
            continue
        seg = completed[i - X:i]
        fr = max(b.high for b in seg)
        fs = min(b.low for b in seg)
        c = completed[i]
        if c.high >= fr:
            t[i] = 1
        elif c.low <= fs:
            t[i] = -1
        else:
            t[i] = t[i - 1]

day_of = [naive(b.timestamp).date() for b in completed]
eod_bar = {}
for i in range(n - 1, -1, -1):
    eod_bar[day_of[i]] = max(eod_bar.get(day_of[i], -1), i)

window = []

for X, Y, nm in GRAB_SETS:
    t = trend[X]
    broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
    start_bal = broker.balance
    peak = start_bal
    max_dd = 0.0
    trades = []
    touch_events = 0
    window.clear()
    for i in range(Y + 1, n):
        c = completed[i]
        window.append(c)
        broker.feed_bars(window)
        near = completed[i - Y:i]
        ns = min(b.low for b in near)
        nr = max(b.high for b in near)
        # ---- exits first (on completed bar i) ----
        pos = broker.position
        if pos is not None:
            if pos.direction == Direction.CALL:
                far_sup = min(b.low for b in completed[i - X:i])
                stop_hit = c.low <= far_sup
                limit_hit = c.high >= nr
            else:
                far_res = max(b.high for b in completed[i - X:i])
                stop_hit = c.high >= far_res
                limit_hit = c.low <= ns
            eod = (i == eod_bar[day_of[i]])
            if stop_hit or limit_hit or eod:
                px = broker.get_option_premium(pos.contract).premium
                pnl = (px - pos.entry_premium) * 100 * pos.qty
                res = broker.sell_option(pos.contract, pos.qty)
                if res.filled:
                    trades.append((pnl, 1 if pos.direction == Direction.CALL else -1))
        # ---- entry on fade-touch (causal: condition on completed bar i) ----
        pos = broker.position
        if pos is None and i < n - 1 and i != eod_bar[day_of[i]]:
            tr = t[i]
            touch_long = tr == 1 and c.low <= ns
            touch_short = tr == -1 and c.high >= nr
            if touch_long or touch_short:
                touch_events += 1
                d = Direction.CALL if touch_long else Direction.PUT
                c2c = broker.pick_contract("BT", d)
                qty = max(1, int(broker.balance * 0.10 / 100.0))
                if broker.buy_option(c2c, qty, 1.0).filled:
                    pass  # position now open; exit handled next bars
        peak = max(peak, broker.balance)
        max_dd = min(max_dd, (broker.balance - peak) / peak * 100)

    wins = sum(1 for p, d in trades if p > 0)
    net = sum(p for p, d in trades)
    longs = [p for p, d in trades if d == 1]
    shorts = [p for p, d in trades if d == -1]
    def stat(lst):
        if not lst:
            return "n=0"
        return f"n={len(lst)} wr={100*sum(1 for x in lst if x>0)/len(lst):.1f} net {sum(lst):+.2f}"
    print(f"GRAB-{nm} (X={X},Y={Y}): trades {len(trades)} net {net:+.2f} "
          f"wr {100*wins/max(len(trades),1):.1f}% dd {max_dd*100:.2f} "
          f"touch_events={touch_events}")
    print(f"   LONG  {stat(longs)}")
    print(f"   SHORT {stat(shorts)}")
    print(f"   pnl {[round(p,2) for p,d in trades]}")
