"""EXP366 worker — verify84b.run ka REPORTING-ONLY copy: per-trade pnl+timestamp dump.

Engine logic ek-ek line same (V.* globals reuse); sirf trades.append par
timestamp capture + end me JSON dump (EXP366_DUMP env). EXACT gate: chunk
sum(trades) == exp364 aggregate (13761.13 control / 17057.39 combo).
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify84b as V


def run_dump(label, box_th, ign_th, mult, fl_th=0.0, fl_mult=1.0, mp_th=0.0, mp_mult=1.0,
             gh_mult=1.0, riskx=None, **fx):
    bars = V.bars
    defaults = dict(trend_adx_min=20.0, trend_require_macd=True, skip_first_bar=True,
                    tp_pct=9.0, time_stop_bars=18, rsi_block_hi=75.0, rsi_block_lo=25.0,
                    entry_vol_dead_zone=(0.8, 1.0), entry_gap_dip_zone=(-0.5, -0.2),
                    block_sweep_fades=True, event_days=V.EV_DAYS,
                    dead_zone_vap=0.15, high_vol_range_pct=0.011, round_dist_atr=0.5,
                    stop_loss_pct=27.0, block_call_after=13.5, min_truth_score=3,
                    gamma_expiry_weekdays=(), tight_cross_sep=0.092,
                    gas_box_th=box_th, ignite_vol_th=ign_th, gap_dn_boost_th=-4.567,
                    crowd_rush_th=1.386, flash_th=fl_th, monop_th=mp_th,
                    ghost_vol_th=0.8, ghost_rng_th=1.2)
    defaults.update(fx)
    bookscore_on = bool(defaults.pop("bookscore_block", False))
    vix_on = bool(defaults.pop("vix_block", False))
    vix_days = V.load_vix_spikes() if vix_on else {}
    bs_ctx = None
    if bookscore_on:
        day_hilo, day_box, days_b, day_close = {}, {}, [], {}
        for b0 in bars:
            db = V.naive(b0.timestamp).strftime("%Y-%m-%d")
            if db not in day_hilo:
                day_hilo[db] = [b0.high, b0.low]
                day_box[db] = []
                days_b.append(db)
            dh0 = day_hilo[db]
            if b0.high > dh0[0]:
                dh0[0] = b0.high
            if b0.low < dh0[1]:
                dh0[1] = b0.low
            day_close[db] = b0.close
            bx0 = day_box[db]
            bx0.append((b0.high, b0.low))
            if len(bx0) > 24:
                bx0.pop(0)
        day_pos = {d0: i0 for i0, d0 in enumerate(days_b)}
        hi20, boxprev, pdhlc = {}, {}, {}
        for i0, d0 in enumerate(days_b):
            if i0 >= 20:
                hi20[d0] = max(day_hilo[days_b[m0]][0] for m0 in range(i0 - 20, i0))
            if i0 >= 1:
                p0 = days_b[i0 - 1]
                pdhlc[d0] = (day_hilo[p0][0], day_hilo[p0][1], day_close[p0])
                bx0 = day_box[p0]
                if len(bx0) >= 12:
                    boxprev[d0] = (max(x0[0] for x0 in bx0), min(x0[1] for x0 in bx0))
        bs_ctx = (day_pos, hi20, boxprev, pdhlc, day_hilo)
    if isinstance(defaults.get("market_type_allow"), list):
        defaults["market_type_allow"] = tuple(defaults["market_type_allow"])
    cfg = V.SmartExitConfig(**defaults)
    strat = V.SmartExitStrategy(cfg)
    risk = V.AdaptiveRiskManager(V.RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), strat,
                                 adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
                                 after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
                                 vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=1.0,
                                 chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
                                 dead_zone_mult=1.5, high_vol_mult=1.1,
                                 gas_ignite_mult=mult, flash_sale_mult=fl_mult,
                                 monopoly_mult=mp_mult, ghost_mult=gh_mult, **(riskx or {}))
    window, day = [], None
    trades = []
    events = []
    hit = 0
    pos_accum = 0.0
    peak, equity, max_dd = 10000.0, 10000.0, 0.0
    broker = V.PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT",
                           day_lev_scale=V.DAY_LEV_SCALE)
    for bar in bars:
        ts = V.naive(bar.timestamp)
        if day != ts.date():
            day = ts.date()
            risk.reset_day()
            strat.market_type_today = V.REGIME.get(str(day), "")
        window.append(bar)
        broker.feed_bars(window)
        pos = broker.open_position()
        if pos:
            q = broker.get_option_premium(pos.contract)
            so = float(getattr(getattr(strat, "config", None), "scaleout_gain_pct", 0.0) or 0.0)
            if (so > 0 and not pos.scaled_out and pos.qty >= 3
                    and q.premium >= pos.entry_premium * (1 + so)):
                part = max(1, pos.qty // 3)
                res_p = broker.sell_option(pos.contract, part, partial=True)
                if res_p.filled:
                    p_pnl = (res_p.premium - pos.entry_premium) * 100 * part
                    pos_accum += p_pnl
                    equity += p_pnl
                    events.append([ts.strftime("%Y-%m-%d %H:%M"), "partial", round(p_pnl, 4)])
                    peak = max(peak, equity)
                    max_dd = min(max_dd, (equity - peak) / peak * 100)
                    pos.scaled_out = True
                    pos.stop_premium = pos.entry_premium
            reason = None
            if pos.scaled_out and pos.stop_premium and q.premium <= pos.stop_premium:
                reason = "scaleout_breakeven"
            if not reason:
                reason = strat.should_exit(pos, window, q.premium)
            if reason:
                res = broker.sell_option(pos.contract, pos.qty)
                if res.filled:
                    pnl = pos_accum + (res.premium - pos.entry_premium) * 100 * res.qty
                    risk.record_trade_close(pnl)
                    equity += pnl
                    events.append([ts.strftime("%Y-%m-%d %H:%M"), "close", round(pnl, 4)])
                    peak = max(peak, equity)
                    max_dd = min(max_dd, (equity - peak) / peak * 100)
                    trades.append(pnl)
                    pos_accum = 0.0
        else:
            pf, nf = V.fracs_for(bar.timestamp)
            strat.breadth_pos_frac = pf
            strat.breadth_neg_frac = nf
            d = strat.entry_signal(window)
            if d and risk.can_enter():
                if bookscore_on:
                    dyb = ts.strftime("%Y-%m-%d")
                    if V.bookscore_score(dyb, ts, bar, window, *bs_ctx) <= -2:
                        continue
                if vix_on:
                    dyv = ts.strftime("%Y-%m-%d")
                    if vix_days.get(dyv):
                        continue
                c2 = broker.pick_contract("BT", d)
                qt = broker.get_option_premium(c2)
                qty = int(risk.position_size(qt.premium, balance=broker.balance))
                if qty > 0 and broker.buy_option(c2, qty, qt.premium).filled:
                    pos_accum = 0.0
                    if strat.flash_sale or strat.monopoly:
                        hit += 1
    w = sum(1 for t in trades if t > 0)
    print(f"{label}: {len(trades)} trades net {sum(trades):+.2f} win% {100*w/max(len(trades),1):.1f} dd {max_dd*100:.2f} boosted {hit}")
    dump = os.environ.get("EXP366_DUMP")
    if dump:
        json.dump({"label": label, "net": round(sum(trades), 2), "n": len(trades),
                   "events": events}, open(dump, "w"))


if __name__ == "__main__":
    from official_stack import RX, BASE, POS
    riskx = dict(RX)
    pos = dict(zip(("box_th", "ign_th", "mult", "fl_th", "fl_mult"), POS))
    fx = dict(BASE)
    run_dump(os.environ.get("VLABEL", "dump"), pos["box_th"], pos["ign_th"], pos["mult"],
             pos["fl_th"], pos["fl_mult"], riskx=riskx, bookscore_block=True, **fx)
