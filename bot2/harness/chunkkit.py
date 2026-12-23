"""CHUNKKIT — UNIVERSAL STATE-CARRY CHUNK RUNNER (exp370 rule, FIXED).

RULE (user-approved, exp370 EXACT-verified): har backtest jo parallel chunks me
chalega wo STATE-CARRY format me hoga — boundary par poora state snapshot,
worker restore karke apne bars chalata hai. Warmup-only (naive) chunks BANNED
(state memory capture nahi hoti — daily test me 13x galat nikla).

EXACT GATE BUILT-IN: pehli baar (ya jab verify=True) long single run se
bit-exact compare hota hai. Mismatch = error, results invalid.

Sim protocol (exp370.RZY reference implementation):
    process(ts, o, h, l, c)   -> ek bar process karo
    fill_pending(ts, o)       -> pending entry fill (next-bar-open)
    mark(c)                   -> mark-to-market equity/dd update
    snapshot() -> dict        -> poora state (deep-copied)
    restore(dict)             -> state load
    .trades  -> list          -> closed trades (stitch-order = append order)
    .maxdd   -> float         -> worst drawdown %
    .pos     -> dict/None     -> open position (entry fill pending ho sakta hai)
"""
import copy
from concurrent.futures import ThreadPoolExecutor


def _drive(sim, bars, a, b, record=True):
    """bars[a:b] ko process karo (entry-fill order Pine-style next-bar-open)."""
    pending = sim.pos is not None
    for i in range(a, b):
        ts, o, h, l, c = bars[i]
        if pending:
            sim.fill_pending(ts, o)
            pending = False
        sim.process(ts, o, h, l, c)
        if sim.pos is not None and sim.pos.get('entry') is None:
            pending = True
        if record:
            sim.mark(c)


def run_state_carry(sim_factory, bars, nchunks=30, npar=8, verify=True, quiet=False):
    """Universal chunked backtest. sim_factory() -> fresh sim (protocol upar).

    Returns dict: trades (stitched), maxdd, chunks, exact (bool), long (metrics ref).
    verify=True par long single run se bit-exact compare — mismatch par ValueError.
    """
    n = len(bars)
    sz = (n + nchunks - 1) // nchunks
    bounds = [(i * sz, min((i + 1) * sz, n)) for i in range(nchunks) if i * sz < n]

    # Phase-1: sequential snapshot pass (mark har bar — peak/dd global hona chahiye)
    sim = sim_factory()
    snaps, poss = [], []
    for a, b in bounds:
        snaps.append(sim.snapshot())
        poss.append(sim.pos)
        _drive(sim, bars, a, b, record=True)

    # Phase-2: parallel workers, boundary state se
    def work(k):
        a, b = bounds[k]
        s = sim_factory()
        s.restore(copy.deepcopy(snaps[k]))
        start_n = len(s.trades)
        _drive(s, bars, a, b)
        return k, s.trades[start_n:], round(s.maxdd, 2)

    out = {}
    with ThreadPoolExecutor(max_workers=npar) as ex:
        for k, tr, dd in ex.map(work, range(len(bounds))):
            out[k] = (tr, dd)
    trades = []
    for k in sorted(out):
        trades.extend(out[k][0])
    maxdd = min(v[1] for v in out.values())

    exact = None
    if verify:
        ls = sim_factory()
        _drive(ls, bars, 0, n)
        long_trades, long_dd = ls.trades, round(ls.maxdd, 2)
        exact = (trades == long_trades) and abs(maxdd - long_dd) < 1e-9
        if not exact:
            raise ValueError(
                f"CHUNKKIT EXACT-GATE FAIL: carry {len(trades)}t/dd {maxdd} vs long "
                f"{len(long_trades)}t/dd {long_dd} — chunk results INVALID, use long run "
                "(state snapshot incomplete — sim protocol check karo)")
        if not quiet:
            print(f"CHUNKKIT: EXACT-GATE PASS ({nchunks} chunks == long run, {len(trades)}t)")

    return {'trades': trades, 'maxdd': maxdd, 'chunks': len(bounds), 'exact': exact}
