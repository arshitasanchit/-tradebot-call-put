import csv
import json
import math
import re
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

YEAR = sys.argv[1] if len(sys.argv) > 1 else '2020'
ROOT = Path(f'/tmp/nifty_expiry_{YEAR}')
OUT = Path(f'/tmp/options_lab_exact_{YEAR}.json')
MONTHS = {m: i for i, m in enumerate(['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC'], 1)}
SYMBOL_RE = re.compile(r'^NIFTY(\d{2})([A-Z]{3})(\d{2})(\d+(?:\.\d+)?)(CE|PE)$')
DATED_LOT = [
    ('2024-01-01', 50),
    ('2024-04-26', 25),
    ('2024-12-27', 75),
    ('2025-12-31', 65),
]


def parse_symbol(symbol):
    match = SYMBOL_RE.match(symbol)
    if not match:
        return None
    day, month_name, year, strike, right = match.groups()
    expiry = f'{2000 + int(year)}-{MONTHS[month_name]:02d}-{int(day):02d}'
    return expiry, float(strike), right


def parse_file_date(name):
    match = re.search(r'nifty_options_(\d{2})_(\d{2})_(\d{4})\.csv$', name)
    if not match:
        return None
    day, month, year = match.groups()
    return f'{year}-{month}-{day}'


def median(values):
    return statistics.median(values) if values else None


def parity_forward(rows):
    ce = {row['strike']: row['close'] for row in rows if row['right'] == 'CE'}
    pe = {row['strike']: row['close'] for row in rows if row['right'] == 'PE'}
    usable = [k for k in ce.keys() & pe.keys() if ce[k] > 0 and pe[k] > 0]
    if len(usable) < 10:
        return None
    implied = {k: k + ce[k] - pe[k] for k in usable}
    centre = median(list(implied.values()))
    nearest = sorted(usable, key=lambda k: abs(k - centre))[:10]
    return median([implied[k] for k in nearest])


def snapshot_before(rows, entry='11:00:00'):
    latest = {}
    for row in rows:
        if row['time'] <= entry:
            latest[(row['strike'], row['right'])] = row
    return list(latest.values())


def select_strike(strikes, forward, otm_pct=0.0075):
    target = forward * (1.0 - otm_pct)
    return min(strikes, key=lambda k: (abs(k - target), k))


def infer_lot(rows):
    grouped = defaultdict(list)
    for row in rows:
        if row.get('oi') is not None:
            grouped[(row['strike'], row['right'])].append((row['ts'], row['oi']))
    moves = []
    for values in grouped.values():
        values.sort()
        for (_, previous), (_, current) in zip(values, values[1:]):
            diff = current - previous
            if diff:
                moves.append(abs(int(diff)))
    if not moves:
        return None
    common = [value for value, _ in Counter(moves).most_common(5)]
    lot = common[0]
    for value in common[1:]:
        lot = math.gcd(lot, value)
    if lot <= 1:
        return None
    agreement = sum(1 for move in moves if move % lot == 0) / len(moves)
    if agreement < 0.95:
        return None
    return lot


def dated_lot(day):
    result = None
    for effective, lot in DATED_LOT:
        if effective <= day:
            result = lot
        else:
            break
    return result


def sell_to_settle_cost(credit, lot):
    qty = lot
    notional = credit * qty
    brokerage = 20.0
    stt = 0.0015 * notional
    exchange = 0.0003553 * notional
    sebi = 10.0 * notional / 1e7
    gst = 0.18 * (brokerage + exchange + sebi)
    spread_law = 0.162 + 0.00292 * max(credit, 0.0)
    spread_per_unit = max(0.05, 3.0 * spread_law)
    spread = spread_per_unit / 2.0 * qty
    return brokerage + stt + exchange + sebi + gst + spread


def metrics(trades, key):
    if not trades:
        return {}
    ordered = sorted(trades, key=lambda t: t['date'])
    values = [t[key] for t in ordered]
    wins = sum(1 for value in values if value > 0)
    losses = sum(1 for value in values if value < 0)
    equity = 0.0
    peak = 0.0
    max_dd = 0.0
    for value in values:
        equity += value
        peak = max(peak, equity)
        max_dd = max(max_dd, peak - equity)
    gross_profit = sum(value for value in values if value > 0)
    gross_loss = -sum(value for value in values if value < 0)
    return {
        'trades': len(values),
        'wins': wins,
        'losses': losses,
        'win_rate_pct': round(100 * wins / len(values), 2),
        'net': round(sum(values), 2),
        'mean': round(statistics.mean(values), 2),
        'median': round(statistics.median(values), 2),
        'worst': round(min(values), 2),
        'max_drawdown': round(max_dd, 2),
        'profit_factor': round(gross_profit / gross_loss, 4) if gross_loss else None,
    }


def run_session(rows, day):
    snapshot = snapshot_before(rows)
    forward = parity_forward(snapshot)
    if forward is None:
        return None, 'thin_entry_chain'
    strikes = sorted({row['strike'] for row in snapshot})
    strike = select_strike(strikes, forward)
    leg = [row for row in snapshot if row['strike'] == strike and row['right'] == 'PE']
    if not leg or leg[0]['close'] <= 0:
        return None, 'missing_pe_quote'
    credit = leg[0]['close']
    window = [row for row in rows if '15:00:00' <= row['time'] < '15:30:00']
    by_minute = defaultdict(list)
    for row in window:
        by_minute[row['ts']].append(row)
    forwards = [parity_forward(minute_rows) for _, minute_rows in sorted(by_minute.items())]
    forwards = [value for value in forwards if value is not None]
    if not forwards:
        return None, 'thin_settlement_window'
    settlement = statistics.mean(forwards)
    intrinsic = max(strike - settlement, 0.0)
    gross_unit = credit - intrinsic
    lot = infer_lot(rows) or dated_lot(day)
    result = {
        'date': day,
        'forward': forward,
        'strike': strike,
        'credit': credit,
        'settlement': settlement,
        'intrinsic': intrinsic,
        'gross_unit': gross_unit,
        'lot': lot,
    }
    if lot is not None:
        qty = lot
        gross = gross_unit * qty
        cost = sell_to_settle_cost(credit, lot)
        result.update({
            'gross_pnl': gross,
            'cost': cost,
            'net_pnl': gross - cost,
            'won': gross - cost > 0,
        })
    else:
        result.update({'gross_pnl': None, 'cost': None, 'net_pnl': None, 'won': gross_unit > 0})
    return result, None


def main():
    trades = []
    skipped = []
    for path in sorted(ROOT.glob('nifty_options_*.csv')):
        day = parse_file_date(path.name)
        if not day or not day.startswith(YEAR):
            continue
        rows = []
        with path.open(newline='') as handle:
            for row in csv.DictReader(handle):
                parsed = parse_symbol(row['symbol'])
                if not parsed or parsed[0] != day:
                    continue
                expiry, strike, right = parsed
                rows.append({
                    'ts': f"{row['date']} {row['time']}",
                    'time': row['time'],
                    'strike': strike,
                    'right': right,
                    'close': float(row['close']),
                    'oi': float(row['oi']) if row.get('oi') not in (None, '') else None,
                    'volume': float(row['volume']) if row.get('volume') not in (None, '') else None,
                })
        if not rows:
            skipped.append((day, 'no_expiry_rows'))
            continue
        result, reason = run_session(rows, day)
        if result is None:
            skipped.append((day, reason))
        else:
            trades.append(result)
    output = {
        'year': YEAR,
        'source': 'Kaggle ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024 via old repo back test bank',
        'strategy': 'options-lab expiry-put 0.75% OTM, 11:00 parity forward, nearest strike, 15:00-15:30 parity settlement, quoted sell-to-settle costs',
        'trades': trades,
        'skipped': skipped,
        'index_points_metrics': metrics(trades, 'gross_unit'),
        'rupee_metrics': metrics([t for t in trades if t['net_pnl'] is not None], 'net_pnl'),
        'lot_missing_sessions': [t['date'] for t in trades if t['lot'] is None],
    }
    OUT.write_text(json.dumps(output, indent=2))
    print(json.dumps({k: v for k, v in output.items() if k not in ('trades', 'skipped')}, indent=2))
    print('skipped', len(skipped), skipped[:20])


if __name__ == '__main__':
    main()
