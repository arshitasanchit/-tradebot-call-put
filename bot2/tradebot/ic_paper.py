#!/usr/bin/env python3
"""Artificial IC paper runner (exp385 stop3_loser live-paper version).

Rule set (backtest-verified, exp385):
  - Entry: 15:00 ET, sell 1x 0DTE SPY put + call at 0.5% OTM (strike = round(spot*0.995))
  - Artificial wing: short leg premium >= 3x entry -> buy back THAT leg only (loser exit)
  - Hard flat: 15:55 ET buy back anything open. NO overnight positions. Intraday only.
  - Paper mode only. Order ids prefixed icpaper- (no clash with bot).

Log: /tmp/ic_paper.log, trades: /tmp/ic_paper_trades.jsonl, state: /tmp/ic_paper_state.json
"""
import json
import os
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from tradebot.broker.alpaca import AlpacaBroker, Direction

ET = ZoneInfo("America/New_York")
STATE = "/tmp/ic_paper_state.json"
TRADES = "/tmp/ic_paper_trades.jsonl"
POLL_S = 30
ENTRY_H, ENTRY_M = 15, 0
FLAT_H, FLAT_M = 15, 55
STOP_MULT = 3.0
OTM = 0.995
REGIME_GATE_200DMA = False


def log_event(event, **kw):
    rec = {"ts": datetime.now(ET).isoformat(), "event": event, **kw}
    with open(TRADES, "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    print(json.dumps(rec), flush=True)


def load_state():
    if os.path.exists(STATE):
        with open(STATE) as fh:
            return json.load(fh)
    return {"last_entry": None, "legs": {}}


def save_state(st):
    with open(STATE, "w") as fh:
        json.dump(st, fh)


def build_contract(underlying, expiry, right, strike):
    ymd = expiry.replace("-", "")[2:]
    return f"{underlying}{ymd}{right}{int(round(strike)) * 1000:08d}"


def pick_strike(broker, expiry, right, target, spot):
    for off in (0, 1, -1, 2, -2, 3, -3, 5, -5):
        k = target + off
        sym = build_contract(broker.underlying, expiry, right, k)
        q = broker.get_option_premium(sym)
        if q.premium > 0:
            return sym, k, q.premium
    return None, None, 0.0


def below_200dma(broker):
    try:
        bars = broker.get_bars(broker.underlying, timeframe="1Day", limit=300)
        closes = [b.close for b in bars]
        if len(closes) < 210:
            return False
        dma = sum(closes[-200:]) / 200.0
        spot = closes[-1]
        below = spot < dma
        log_event("regime_gate", spot=round(spot, 2), dma200=round(dma, 2), below=below)
        return below
    except Exception as exc:
        log_event("regime_gate_error", error=str(exc)[:150])
        return False


def enter_strangle(broker, st, today):
    spot = broker._spot_price()
    if REGIME_GATE_200DMA and below_200dma(broker):
        log_event("entry_skip", reason="below_200dma_gate", spot=spot)
        st["last_entry"] = today.isoformat()
        save_state(st)
        return False
    target = int(round(spot * OTM))
    ymd_ex = today.isoformat()
    legs = {}
    for right, direction in (("P", Direction.PUT), ("C", Direction.CALL)):
        try:
            sym, k, quote = pick_strike(broker, ymd_ex, right, target, spot)
            if sym is None:
                log_event("entry_skip", reason=f"no {right} quote", spot=spot)
                return False
            res = broker.sell_option(sym, 1)
            if not res.filled:
                log_event("entry_rejected", leg=right, contract=sym)
                return False
            legs[right] = {"contract": sym, "strike": k, "entry": res.premium}
            log_event("sell", leg=right, contract=sym, strike=k, premium=res.premium, spot=spot)
        except Exception as exc:
            log_event("entry_error", leg=right, error=str(exc)[:200])
            return False
    st["legs"] = legs
    st["last_entry"] = today.isoformat()
    save_state(st)
    return True


def monitor(broker, st, now, force_flat):
    for right in list(st["legs"].keys()):
        leg = st["legs"][right]
        if leg.get("closed"):
            continue
        try:
            q = broker.get_option_premium(leg["contract"])
        except Exception as exc:
            log_event("quote_error", leg=right, error=str(exc)[:120])
            continue
        cur = q.premium
        if cur <= 0:
            continue
        trigger = force_flat or cur >= STOP_MULT * leg["entry"]
        if not trigger:
            continue
        res = broker.buy_option(leg["contract"], 1, cur)
        pnl = (leg["entry"] - (res.premium if res.filled else cur)) * 100
        leg["closed"] = True
        leg["exit"] = res.premium if res.filled else None
        leg["pnl"] = round(pnl, 2)
        log_event("buyback", leg=right, contract=leg["contract"], entry=leg["entry"],
                  exit=leg["exit"], pnl=pnl, reason="flat_eod" if force_flat else "stop3x")
    save_state(st)


def main():
    broker = AlpacaBroker(mode="paper")
    st = load_state()
    log_event("runner_start", stop_mult=STOP_MULT, otm=OTM)
    while True:
        now = datetime.now(ET)
        today = now.date()
        if now.weekday() >= 5:
            time.sleep(POLL_S)
            continue
        if not broker.is_market_open():
            if st.get("legs"):
                open_legs = [r for r, l in st["legs"].items() if not l.get("closed")]
                if open_legs:
                    log_event("market_closed_with_open_legs", legs=open_legs)
            time.sleep(POLL_S)
            continue
        mins = now.hour * 60 + now.minute
        entry_done_today = st.get("last_entry") == today.isoformat()
        if not entry_done_today and mins >= ENTRY_H * 60 + ENTRY_M:
            log_event("entry_window", spot_time=now.isoformat())
            try:
                enter_strangle(broker, st, today)
            except Exception as exc:
                log_event("entry_error", error=str(exc)[:200])
                st["last_entry"] = today.isoformat()
                save_state(st)
        elif entry_done_today and st.get("legs"):
            force_flat = mins >= FLAT_H * 60 + FLAT_M
            if any(not l.get("closed") for l in st["legs"].values()):
                monitor(broker, st, now, force_flat)
            elif force_flat and st.get("flat_logged") != today.isoformat():
                day_pnl = sum(l.get("pnl", 0.0) for l in st["legs"].values())
                log_event("day_summary", date=today.isoformat(), pnl=round(day_pnl, 2),
                          legs={r: {"entry": l["entry"], "exit": l.get("exit"),
                                    "pnl": l.get("pnl")} for r, l in st["legs"].items()})
                st["flat_logged"] = today.isoformat()
                st["legs"] = {}
                save_state(st)
        time.sleep(POLL_S)


if __name__ == "__main__":
    main()
