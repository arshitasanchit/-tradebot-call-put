"""EXP370 — Marci Silfrain "Little RZY" Measured-Move Trend strategy + CHUNK UNIVERSALITY VERIFY.

Video: https://youtu.be/AVVM-FyewLg (Chart Fanatics, Marci Silfrain — Robbins World Cup 2nd, +320%).
Rules source: chartfanatics.com/strategies/measured-move-trend-strategy + pickmytrade.trade PineScript v6 port.

TASK: (1) 10y backtest WITHOUT tradebot engine (standalone, raw bars).
      (2) CHUNK UNIVERSALITY VERIFY (user-directed): long single run vs naive chunks
          vs state-carry chunks. Chunks = universal rule ONLY if EXACT match.

Honest simplifications (documented):
- Entry: next-bar-open after signal bar close (Pine default fill). Exits intrabar from fill bar.
- Same-bar stop+target ambiguity: STOP-FIRST (conservative).
- BE move applied when high/low touches 0.5R level (from fill bar).
- ATR14 = Wilder RMA (Pine ta.atr), BB20/2.0 = population stdev (Pine ta.stdev).
- Pivots: strictly greater/lower than ALL bars in window (Pine pivothigh/low, pivLen each side).
- Sizing: risk% of equity / stop-dist, min 1 unit, no leverage cap, fees 0 (Pine default).
"""
import os, sys, json, copy
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

PIV = 7
BB_LEN, BB_MULT = 20, 2.0
ATR_LEN = 14
MM_MULT = 1.0          # Pine default (blog used 2.0 for gold runner; default 1.0 = Marci's exact measured move)
STOP_BUF = 0.25
TL_TOUCH = 1.0
MIN_RR = 1.2
MIN_STRUCT_ATR = 0.5
EXHAUST = 3
RISK_PCT = 1.0
ALLOW_LONGS, ALLOW_SHORTS = True, False

def rma(vals, ln):
    out, prev, seed = [None]*len(vals), None, []
    acc = 0.0
    for i, v in enumerate(vals):
        if v is None:
            out[i] = prev
            continue
        if prev is None:
            seed.append(v)
            if len(seed) == ln:
                prev = sum(seed)/ln
                out[i] = prev
            continue
        prev = (prev*(ln-1) + v)/ln
        out[i] = prev
    return out

class RZY:
    """Stateful Little-RZY sim. process(bar) one bar at a time; state snapshot = copy of __dict__ minus bars."""
    def __init__(self, start_equity=10000.0):
        self.eq = start_equity
        self.peak = start_equity
        self.maxdd = 0.0
        self.trades = []
        # indicators state
        self.i = -1
        self.closes = []
        self.prev_close = None
        self.atr_prev = None
        self.atr_seed = []
        self.tr_prev = None
        # pivots
        self.highs = []; self.lows = []
        self.ph1 = self.ph2 = self.pl1 = self.pl2 = None
        self.ph1b = self.ph2b = self.pl1b = self.pl2b = None
        # trend + rzy
        self.trend_dir = 0
        self.rzy_count = 0
        # short setup
        self.s_armed = False; self.s_rej = None; self.s_runlow = None; self.s_tl_at_low = None
        # long setup
        self.l_armed = False; self.l_rej = None; self.l_runhigh = None; self.s_tl = None
        self.l_tl_at_high = None
        # open position
        self.pos = None  # dict(dir, qty, entry, stop, target, be, entry_ts, tp_done, tp_qty)

    def snapshot(self):
        d = copy.copy(self.__dict__)
        d['closes'] = self.closes[-(BB_LEN+1):]
        d['highs'] = self.highs[-(2*PIV+1):]
        d['lows'] = self.lows[-(2*PIV+1):]
        d['trades'] = list(self.trades)
        d['atr_seed'] = list(self.atr_seed)
        d['pos'] = dict(self.pos) if self.pos else None
        return d

    def restore(self, d):
        self.__dict__.update(d)
        self.pos = dict(d['pos']) if d['pos'] else None

    def _atr(self, h, l, c):
        if self.tr_prev is None:
            tr = h - l
        else:
            tr = max(h - l, abs(h - self.tr_prev), abs(l - self.tr_prev))
        self.tr_prev = c
        if self.atr_prev is None:
            self.atr_seed.append(tr)
            if len(self.atr_seed) == ATR_LEN:
                self.atr_prev = sum(self.atr_seed)/ATR_LEN
            return self.atr_prev
        self.atr_prev = (self.atr_prev*(ATR_LEN-1) + tr)/ATR_LEN
        return self.atr_prev

    def _bb(self):
        if len(self.closes) < BB_LEN:
            return None, None, None
        w = self.closes[-BB_LEN:]
        m = sum(w)/BB_LEN
        sd = (sum((x-m)**2 for x in w)/BB_LEN)**0.5
        return m, m + BB_MULT*sd, m - BB_MULT*sd

    def _pivots(self, i):
        n = 2*PIV + 1
        if self.i + 1 < n:
            return None, None
        w_h = self.highs[-n:]; w_l = self.lows[-n:]
        c = PIV
        phv, plv = w_h[c], w_l[c]
        ph = phv if all(phv > w_h[j] for j in range(n) if j != c) else None
        pl = plv if all(plv < w_l[j] for j in range(n) if j != c) else None
        return ph, pl

    def _close_trade(self, price, ts, why, qty=None):
        p = self.pos
        q = p['qty'] if qty is None else qty
        pnl = q * ((price - p['entry']) if p['dir'] == 1 else (p['entry'] - price))
        self.eq += pnl
        self.peak = max(self.peak, self.eq)
        self.maxdd = min(self.maxdd, (self.eq - self.peak)/self.peak*100)
        self.trades.append({'dir': 'L' if p['dir'] == 1 else 'S', 'entry_ts': p['entry_ts'], 'exit_ts': ts,
                            'entry': round(p['entry'], 4), 'exit': round(price, 4), 'qty': q,
                            'pnl': round(pnl, 2), 'why': why})
        p['qty'] -= q
        if p['qty'] <= 0:
            self.pos = None

    def _exits(self, h, l, ts):
        p = self.pos
        if not p:
            return
        if p['dir'] == 1:
            if not p['tp_done'] and p['be'] is not None and h >= p['be']:
                p['stop'] = max(p['stop'], p['entry'])
            stop_hit = l <= p['stop']
            tp_hit = (not p['tp_done']) and h >= p['target']
        else:
            if not p['tp_done'] and p['be'] is not None and l <= p['be']:
                p['stop'] = min(p['stop'], p['entry'])
            stop_hit = h >= p['stop']
            tp_hit = (not p['tp_done']) and l <= p['target']
        if stop_hit:
            self._close_trade(p['stop'], ts, 'stop')
            return
        if tp_hit:
            q = p['qty']//2 if p['qty'] >= 2 else p['qty']
            self._close_trade(p['target'], ts, 'tp50', qty=q)
            if self.pos:
                self.pos['tp_done'] = True
                self.pos['be'] = None
                if p['dir'] == 1:
                    self.pos['limit2'] = p['target'] + (p['target'] - p['entry'])
                else:
                    self.pos['limit2'] = p['target'] - (p['entry'] - p['target'])
            return
        if p.get('tp_done') and p.get('limit2') is not None:
            if (p['dir'] == 1 and h >= p['limit2']) or (p['dir'] == -1 and l <= p['limit2']):
                self._close_trade(p['limit2'], ts, 'runner')

    def process(self, ts, o, h, l, c):
        self.i += 1
        self.closes.append(c); self.highs.append(h); self.lows.append(l)
        if len(self.closes) > 4000:
            pass
        atr = self._atr(h, l, c)
        basis, bb_u, bb_l = self._bb()
        if self.prev_close is not None:
            self._exits(h, l, ts)
        self.prev_close = c
        ph, pl = self._pivots(len(self.closes) - 1)
        if ph is not None:
            self.ph1, self.ph1b = self.ph2, self.ph2b
            self.ph2, self.ph2b = ph, self.i - PIV
        if pl is not None:
            self.pl1, self.pl1b = self.pl2, self.pl2b
            self.pl2, self.pl2b = pl, self.i - PIV
        up = (self.ph1 is not None and self.pl1 is not None
              and self.ph2 > self.ph1 and self.pl2 > self.pl1)
        dn = (self.ph1 is not None and self.pl1 is not None
              and self.ph2 < self.ph1 and self.pl2 < self.pl1)
        if up and self.trend_dir <= 0:
            self.trend_dir = 1; self.rzy_count = 0
        if dn and self.trend_dir >= 0:
            self.trend_dir = -1; self.rzy_count = 0
        tl_s = tl_l = None
        if self.ph1 is not None and self.ph2 is not None and self.ph2b != self.ph1b:
            tl_s = self.ph2 + (self.ph2 - self.ph1)/(self.ph2b - self.ph1b)*(self.i - self.ph2b)
        if self.pl1 is not None and self.pl2 is not None and self.pl2b != self.pl1b:
            tl_l = self.pl2 + (self.pl2 - self.pl1)/(self.pl2b - self.pl1b)*(self.i - self.pl2b)
        armed_now = False
        if dn and ph is not None and ALLOW_SHORTS:
            self.s_armed = True; self.s_rej = self.ph2
            self.s_runlow = self.lows[-1 - PIV]; self.s_tl_at_low = tl_s
            self.rzy_count += 1
            armed_now = True
        if up and pl is not None and ALLOW_LONGS:
            self.l_armed = True; self.l_rej = self.pl2
            self.l_runhigh = self.highs[-1 - PIV]; self.l_tl_at_high = tl_l
            self.rzy_count += 1
            armed_now = True
        if self.s_armed and h < self.s_runlow:
            self.s_runlow = h; self.s_tl_at_low = tl_s
        if self.l_armed and h > self.l_runhigh:
            self.l_runhigh = h; self.l_tl_at_high = tl_l
        blocked = self.rzy_count >= EXHAUST
        long_trig = False; short_trig = False
        if atr is not None:
            if self.l_armed and tl_l is not None and ALLOW_LONGS:
                touching = l <= tl_l + atr*TL_TOUCH
                struct = self.l_runhigh - self.l_tl_at_high if self.l_tl_at_high is not None else self.l_runhigh - self.l_rej
                stop = (min(l, tl_l) if tl_l is not None else min(l, self.l_rej)) - atr*STOP_BUF
                stopd = c - stop
                tgt = self.l_runhigh + struct*MM_MULT
                rr = (tgt - c)/stopd if stopd > 0 else 0
                if touching and c > o and self.trend_dir == 1 and not blocked \
                   and self.pos is None and rr >= MIN_RR and struct >= atr*MIN_STRUCT_ATR:
                    long_trig = True
            if self.s_armed and tl_s is not None and ALLOW_SHORTS:
                touching = h >= tl_s - atr*TL_TOUCH
                struct = self.s_tl_at_low - self.s_runlow if self.s_tl_at_low is not None else self.s_rej - self.s_runlow
                stop = (max(h, tl_s) if tl_s is not None else max(h, self.s_rej)) + atr*STOP_BUF
                stopd = stop - c
                tgt = self.s_runlow - struct*MM_MULT
                rr = (c - tgt)/stopd if stopd > 0 else 0
                if touching and c < o and self.trend_dir == -1 and not blocked \
                   and self.pos is None and rr >= MIN_RR and struct >= atr*MIN_STRUCT_ATR:
                    short_trig = True
        if long_trig:
            tl_l2 = tl_l
            stop = (min(l, tl_l2) if tl_l2 is not None else min(l, self.l_rej)) - atr*STOP_BUF
            struct = self.l_runhigh - (self.l_tl_at_high if self.l_tl_at_high is not None else self.l_rej)
            tgt = self.l_runhigh + struct*MM_MULT
            qty = max(1, int(self.eq*RISK_PCT/100.0/max(c - stop, 1e-9)))
            self.pos = {'dir': 1, 'qty': qty, 'entry': None, 'entry_pending': c, 'stop': stop,
                        'target': tgt, 'be': c + (tgt - c)*0.5, 'entry_ts': ts, 'tp_done': False, 'limit2': None}
            self._pending_entry = True
            self.l_armed = False
        elif short_trig:
            tl_s2 = tl_s
            stop = (max(h, tl_s2) if tl_s2 is not None else max(h, self.s_rej)) + atr*STOP_BUF
            struct = (self.s_tl_at_low if self.s_tl_at_low is not None else self.s_rej) - self.s_runlow
            tgt = self.s_runlow - struct*MM_MULT
            qty = max(1, int(self.eq*RISK_PCT/100.0/max(stop - c, 1e-9)))
            self.pos = {'dir': -1, 'qty': qty, 'entry': None, 'entry_pending': c, 'stop': stop,
                        'target': tgt, 'be': c - (c - tgt)*0.5, 'entry_ts': ts, 'tp_done': False, 'limit2': None}
            self._pending_entry = True
            self.s_armed = False
        if atr is not None:
            if self.l_armed and tl_l is not None and c < tl_l - atr*0.5:
                self.l_armed = False
            if self.s_armed and tl_s is not None and c > tl_s + atr*0.5:
                self.s_armed = False

    def fill_pending(self, ts, o):
        if self.pos and self.pos.get('entry') is None:
            self.pos['entry'] = o

    def mark(self, c):
        if self.pos and self.pos.get('entry') is not None:
            p = self.pos
            unreal = p['qty']*((c - p['entry']) if p['dir'] == 1 else (p['entry'] - c))
            e = self.eq + unreal
        else:
            e = self.eq
        self.peak = max(self.peak, e)
        self.maxdd = min(self.maxdd, (e - self.peak)/self.peak*100)


def run_long(bars, record_from=0):
    sim = RZY()
    pending = False
    results = {'trades': [], 'maxdd': 0.0}
    n = len(bars)
    for i in range(record_from):
        ts, o, h, l, c = bars[i]
        if pending:
            sim.fill_pending(ts, o); pending = False
        sim.process(ts, o, h, l, c)
        if sim.pos and sim.pos.get('entry') is None:
            pending = True
    for i in range(record_from, n):
        ts, o, h, l, c = bars[i]
        if pending:
            sim.fill_pending(ts, o); pending = False
        sim.process(ts, o, h, l, c)
        if sim.pos and sim.pos.get('entry') is None:
            pending = True
        sim.mark(c)
    results['trades'] = sim.trades
    results['maxdd'] = round(sim.maxdd, 2)
    return results, sim.snapshot(), sim.pos


def run_chunk_carry(bars, bounds, snaps, poss, npar=8):
    """Phase-2: har chunk apne boundary-state se start hota hai. EXACT by construction if snapshot complete."""
    def work(k):
        a, b = bounds[k]
        sim = RZY()
        sim.restore(copy.deepcopy(snaps[k]))
        start_n = len(sim.trades)
        pending = poss[k] is not None
        if pending:
            pass
        for i in range(a, b):
            ts, o, h, l, c = bars[i]
            if pending:
                sim.fill_pending(ts, o); pending = False
            sim.process(ts, o, h, l, c)
            if sim.pos and sim.pos.get('entry') is None:
                pending = True
            sim.mark(c)
        return k, sim.trades[start_n:], round(sim.maxdd, 2)
    out = {}
    with ThreadPoolExecutor(max_workers=npar) as ex:
        for k, tr, dd in ex.map(work, range(len(bounds))):
            out[k] = (tr, dd)
    trades = []
    for k in sorted(out):
        trades.extend(out[k][0])
    return trades, min(v[1] for v in out.values())


def metrics(trades, dd):
    net = round(sum(t['pnl'] for t in trades), 2)
    w = sum(1 for t in trades if t['pnl'] > 0)
    gp = sum(t['pnl'] for t in trades if t['pnl'] > 0)
    gl = -sum(t['pnl'] for t in trades if t['pnl'] < 0)
    pf = round(gp/gl, 2) if gl > 0 else float('inf')
    return {'trades': len(trades), 'net': net, 'win%': round(100*w/max(len(trades), 1), 1), 'pf': pf, 'maxdd%': dd}


def load_5m():
    from tradebot.backtest import load_bars_csv
    bars = load_bars_csv('/tmp/spy_10y_5m.csv')
    return [(b.timestamp.isoformat(), b.open, b.high, b.low, b.close) for b in bars]


def load_daily():
    import csv
    rows = []
    with open('/tmp/spy_daily_30y.csv') as f:
        for r in csv.DictReader(f):
            if r['Date'] >= '2016-12-01':
                rows.append((r['Date'], float(r['Open']), float(r['High']), float(r['Low']), float(r['Close'])))
    return rows


def verify(bars, label, nchunks=30, naive_warmup=1000):
    n = len(bars)
    sz = (n + nchunks - 1)//nchunks
    bounds = [(i*sz, min((i+1)*sz, n)) for i in range(nchunks) if i*sz < n]
    long_res, snaps, poss = run_long(bars)
    long_trades = long_res['trades']
    # carry-chunks: snapshot at each boundary
    sim = RZY()
    carry_snaps, carry_poss = [], []
    pending = False
    bi = 0
    for i in range(n):
        if bi < len(bounds) and i == bounds[bi][0]:
            carry_snaps.append(sim.snapshot()); carry_poss.append(sim.pos)
            bi += 1
        ts, o, h, l, c = bars[i]
        if pending:
            sim.fill_pending(ts, o); pending = False
        sim.process(ts, o, h, l, c)
        if sim.pos and sim.pos.get('entry') is None:
            pending = True
        sim.mark(c)
    carry_trades, carry_dd = run_chunk_carry(bars, bounds, carry_snaps, carry_poss)
    # naive-chunks: fresh state + warmup, no carry
    def naive(k):
        a, b = bounds[k]
        wa = max(0, a - naive_warmup)
        sim = RZY()
        pending = False
        for i in range(wa, a):
            ts, o, h, l, c = bars[i]
            if pending:
                sim.fill_pending(ts, o); pending = False
            sim.process(ts, o, h, l, c)
            if sim.pos and sim.pos.get('entry') is None:
                pending = True
        for i in range(a, b):
            ts, o, h, l, c = bars[i]
            if pending:
                sim.fill_pending(ts, o); pending = False
            sim.process(ts, o, h, l, c)
            if sim.pos and sim.pos.get('entry') is None:
                pending = True
            sim.mark(c)
        return sim.trades, round(sim.maxdd, 2)
    naive_out = [naive(k) for k in range(len(bounds))]
    naive_trades = []
    for t, _ in naive_out:
        naive_trades.extend(t)
    naive_dd = min(d for _, d in naive_out)
    m_long = metrics(long_trades, long_res['maxdd'])
    m_carry = metrics(carry_trades, carry_dd)
    m_naive = metrics(naive_trades, naive_dd)
    exact_carry = (carry_trades == long_trades) and abs(m_carry['maxdd%'] - m_long['maxdd%']) < 1e-9
    exact_naive = (naive_trades == long_trades)
    print(f"\n=== {label} ({n} bars) ===")
    print(f"LONG     : {m_long}")
    print(f"CARRY    : {m_carry}  EXACT={exact_carry}")
    print(f"NAIVE    : {m_naive}  EXACT={exact_naive}")
    if not exact_carry:
        for a, b in zip(long_trades, carry_trades):
            if a != b:
                print("  first diff long:", a, "\n  carry:", b); break
        print(f"  trade counts: long={len(long_trades)} carry={len(carry_trades)}")
    if not exact_naive:
        print(f"  naive vs long: {len(naive_trades)} vs {len(long_trades)} trades")
    return {'label': label, 'bars': n, 'long': m_long, 'carry': m_carry, 'naive': m_naive,
            'carry_exact': exact_carry, 'naive_exact': exact_naive}


if __name__ == '__main__':
    out = {}
    out['5m'] = verify(load_5m(), 'SPY 10y 5m (2016-2026)')
    out['daily'] = verify(load_daily(), 'SPY 10y daily (2016-2026)')
    json.dump(out, open(os.path.join(REPO, 'harness', 'data', 'exp370_rzy_chunk_verify.json'), 'w'), indent=1)
    print('\ndetail -> harness/data/exp370_rzy_chunk_verify.json')
