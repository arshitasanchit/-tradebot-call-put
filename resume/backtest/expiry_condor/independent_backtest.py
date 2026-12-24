import csv
import datetime as dt
import json
import math
import re
import statistics
from pathlib import Path

import pyarrow.parquet as pq

START = '2021-10-01'
END = '2026-09-30'
ENTRY_MIN = 9 * 60 + 45
EXIT_MIN = 14 * 60 + 30
QTY = 65
ORDERS = 8
BROKERAGE_PER_ORDER = 20.0
SLIPPAGE_PER_FILL = 1.62
REF_LOT = 66.6
GST = 0.18
SEBI = 1e-6
STAMP_BUY = 0.00003


def minute_from_time(value):
    return int(value[0:2]) * 60 + int(value[3:5])


def rate(table, date):
    for value, until in table:
        if until is None or date < until:
            return value
    raise ValueError(date)


STT_SELL = [(0.0005, dt.date(2023, 4, 1)), (0.000625, dt.date(2024, 10, 1)),
            (0.001, dt.date(2026, 4, 1)), (0.0015, None)]
EXCHANGE = [(0.000535, dt.date(2024, 10, 1)), (0.0003553, None)]


def costs(date, sell, buy):
    d = dt.date.fromisoformat(date)
    turnover = sell + buy
    fees = (rate(EXCHANGE, d) + SEBI) * turnover
    taxes = rate(STT_SELL, d) * sell + STAMP_BUY * buy + fees * (1 + GST)
    brokerage = ORDERS * BROKERAGE_PER_ORDER * (1 + GST)
    slippage = ORDERS * SLIPPAGE_PER_FILL * QTY / REF_LOT
    return round(brokerage, 2), round(taxes, 2), round(slippage, 2)


def load_spot(candidates):
    daily = {}
    morning = {d: [] for d in candidates}
    for path in sorted(Path('/tmp/nifty_spot_full').glob('*.csv')):
        with path.open(newline='') as handle:
            for row in csv.DictReader(handle):
                stamp = row.get('Timestamp', '')
                if len(stamp) < 16:
                    continue
                date = stamp[:10]
                minute = minute_from_time(stamp[11:16])
                if minute < 9 * 60 + 15 or minute >= 15 * 60 + 30:
                    continue
                open_ = float(row['Open'])
                high = float(row['High'])
                low = float(row['Low'])
                close = float(row['Close'])
                if date not in daily:
                    daily[date] = [open_, high, low, close]
                else:
                    item = daily[date]
                    item[1] = max(item[1], high)
                    item[2] = min(item[2], low)
                    item[3] = close
                if date in morning and minute < ENTRY_MIN:
                    morning[date].append((minute, open_, high, low, close))
    for date in morning:
        morning[date].sort(key=lambda x: x[0])
    return daily, morning


def candidate_dates():
    dates = set()
    with open('/tmp/exp436_nifty.csv', newline='') as handle:
        for row in csv.DictReader(handle):
            if START <= row['date'] <= END:
                dates.add(row['date'])
    for year in range(2020, 2025):
        for path in Path(f'/tmp/nifty_expiry_{year}').glob('nifty_options_*.csv'):
            match = re.search(r'nifty_options_(\d{2})_(\d{2})_(\d{4})\.csv$', path.name)
            if match:
                day, month, yr = match.groups()
                date = f'{yr}-{month}-{day}'
                if START <= date <= END:
                    dates.add(date)
    metadata = json.loads(Path('/tmp/hf_metadata.json').read_text())
    for entry in metadata['entries']:
        path = entry.get('path', '')
        if entry.get('type') == 'file' and path.startswith('options/NIFTY/'):
            date = Path(path).stem
            if START <= date <= END:
                dates.add(date)
    with open('/tmp/condor/trade_log.csv', newline='') as handle:
        for row in csv.DictReader(handle):
            if START <= row['date'] <= END:
                dates.add(row['date'])
    return sorted(dates)


def kaggle_path(date):
    year, month, day = date.split('-')
    path = Path(f'/tmp/nifty_expiry_{year}/nifty_options_{day}_{month}_{year}.csv')
    return path if path.exists() else None


def hf_path(date):
    for folder in ('/tmp/hf_nifty_2025_2026', '/tmp/hf_nifty_missing', '/tmp/hf_nifty_2024', '/tmp/hf_nifty_extra'):
        path = Path(folder) / f'{date}.parquet'
        if path.exists():
            return path
    return None


class Bars(dict):
    pass


def empty_bars():
    return Bars()


def add_bar(bars, strike, right, minute, open_, high, low, close, oi):
    if close is None or close <= 0:
        return
    key = (int(strike), right)
    if key not in bars:
        bars[key] = {}
    if minute not in bars[key]:
        bars[key][minute] = (open_, high, low, close, oi)


def load_kaggle(path, date):
    bars = empty_bars()
    with path.open(newline='') as handle:
        for row in csv.DictReader(handle):
            if row.get('date') != date:
                continue
            match = re.match(r'^NIFTY\d{2}[A-Z]{3}\d{2}(\d+)(CE|PE)$', row['symbol'])
            if not match:
                continue
            strike, right = match.groups()
            minute = minute_from_time(row['time'])
            def number(name):
                value = row.get(name, '')
                try:
                    return float(value) if value not in ('', None) else None
                except ValueError:
                    return None
            add_bar(bars, strike, right, minute, number('open'), number('high'), number('low'),
                    number('close'), number('oi') or 0.0)
    return bars


def load_hf(path, date):
    bars = empty_bars()
    parquet = pq.ParquetFile(path)
    columns = ['timestamp', 'open', 'high', 'low', 'close', 'open_interest', 'trading_day', 'expiry', 'strike', 'option_type']
    for batch in parquet.iter_batches(batch_size=4096, columns=columns):
        rows = batch.to_pylist()
        for row in rows:
            if row['trading_day'] != date or row['expiry'] != date:
                continue
            stamp = row['timestamp']
            minute = stamp.hour * 60 + stamp.minute
            add_bar(bars, row['strike'], row['option_type'], minute, row['open'], row['high'], row['low'],
                    row['close'], row['open_interest'] or 0)
    filled = 0
    for series in bars.values():
        last_oi = None
        for minute in sorted(series):
            open_, high, low, close, oi = series[minute]
            if oi and oi > 0:
                last_oi = oi
            elif last_oi is not None:
                series[minute] = (open_, high, low, close, last_oi)
                filled += 1
    bars._oi_forward_filled = filled
    return bars


def load_options(date):
    path = kaggle_path(date)
    if path is not None:
        return load_kaggle(path, date), 'kaggle'
    path = hf_path(date)
    if path is not None:
        return load_hf(path, date), 'hf'
    return empty_bars(), 'missing'


def entry_price(bars, key):
    series = bars.get(key)
    if not series:
        return None
    for minute in sorted(series):
        if minute >= ENTRY_MIN:
            value = series[minute][0]
            if value is not None and not (isinstance(value, float) and math.isnan(value)):
                return float(value)
    return None


def walk(legs, entry, bars, target_value):
    raw = {}
    for name, (strike, right, sign) in legs.items():
        series = bars.get((strike, right), {})
        values = {}
        for minute, row in series.items():
            if ENTRY_MIN <= minute < EXIT_MIN:
                values[minute] = tuple(value if value is not None and value > 0 else None for value in row[:4])
        raw[name] = values
    index = sorted(set().union(*(set(values) for values in raw.values()))) if raw else []
    if not index:
        return None
    columns = {}
    for name, (_, _, sign) in legs.items():
        values = raw[name]
        fields = {field: [] for field in range(4)}
        previous = [entry[name]] * 4
        for minute in index:
            current = values.get(minute)
            for field in range(4):
                value = current[field] if current is not None else None
                if value is not None:
                    previous[field] = value
                fields[field].append(previous[field])
        columns[name] = fields
    signs = {name: value[2] for name, value in legs.items()}

    def value_at(i, short_field, long_field):
        total = 0.0
        for name, sign in signs.items():
            field = short_field if sign < 0 else long_field
            total += -sign * columns[name][field][i]
        return total

    target = target_value
    for i, minute in enumerate(index):
        open_value = value_at(i, 0, 0)
        if i == 0 and open_value <= target:
            return {'exit_px': {name: columns[name][0][i] for name in legs}, 'exit_minute': minute, 'reason': 'target'}
        best = value_at(i, 2, 1)
        if best <= target:
            fill_target = min(target, open_value)
            px = {name: columns[name][3][i] for name in legs}
            shorts = [name for name, sign in signs.items() if sign < 0]
            big = max(shorts, key=lambda name: px[name])
            rest = sum(px[name] * -signs[name] for name in legs if name != big)
            low = columns[big][2][i]
            high = columns[big][1][i]
            px[big] = max(low, min(high, (fill_target - rest) / -signs[big]))
            return {'exit_px': px, 'exit_minute': minute, 'reason': 'target'}
    px = {}
    for name, (strike, right, sign) in legs.items():
        series = {minute: row for minute, row in bars.get((strike, right), {}).items() if row[3] is not None and row[3] > 0}
        if EXIT_MIN in series:
            px[name] = series[EXIT_MIN][0]
        else:
            previous = [minute for minute in series if minute < EXIT_MIN]
            if not previous:
                return None
            px[name] = series[max(previous)][3]
    return {'exit_px': px, 'exit_minute': EXIT_MIN, 'reason': 'time'}


def run():
    candidates = candidate_dates()
    daily, morning = load_spot(candidates)
    spot_dates = sorted(daily)
    trades = []
    skips = []
    source_counts = {}
    for date in candidates:
        if date not in daily:
            skips.append({'date': date, 'reason': 'no_spot'})
            continue
        previous_dates = [d for d in spot_dates if d < date]
        if not previous_dates or not morning[date]:
            skips.append({'date': date, 'reason': 'no_morning_or_previous_spot'})
            continue
        previous = daily[previous_dates[-1]]
        bars_morning = morning[date]
        if not previous[2] <= bars_morning[0][1] <= previous[1]:
            skips.append({'date': date, 'reason': 'open_outside_previous_range'})
            continue
        bars, source = load_options(date)
        oi_forward_filled = getattr(bars, '_oi_forward_filled', 0)
        source_counts[source] = source_counts.get(source, 0) + 1
        if not bars:
            skips.append({'date': date, 'reason': 'no_options_data', 'source': source})
            continue
        pcr_minutes = [minute for series in bars.values() for minute in series if minute < ENTRY_MIN]
        if not pcr_minutes:
            skips.append({'date': date, 'reason': 'no_pcr_bar', 'source': source})
            continue
        latest = max(pcr_minutes)
        ce_oi = 0.0
        pe_oi = 0.0
        for (strike, right), series in bars.items():
            if latest in series:
                if right == 'CE':
                    ce_oi += series[latest][4] or 0.0
                else:
                    pe_oi += series[latest][4] or 0.0
        if not ce_oi or not 0.7 <= pe_oi / ce_oi <= 1.4:
            skips.append({'date': date, 'reason': 'pcr_filter', 'source': source, 'ce_oi': ce_oi, 'pe_oi': pe_oi,
                          'oi_forward_filled': oi_forward_filled})
            continue
        high = max(row[2] for row in bars_morning)
        low = min(row[3] for row in bars_morning)
        short_call = round(high / 50) * 50 + 50
        short_put = round(low / 50) * 50 - 50
        legs = {
            'SC': (short_call, 'CE', -1),
            'LC': (short_call + 100, 'CE', 1),
            'SP': (short_put, 'PE', -1),
            'LP': (short_put - 100, 'PE', 1),
        }
        entry = {name: entry_price(bars, (strike, right)) for name, (strike, right, sign) in legs.items()}
        if any(value is None for value in entry.values()):
            skips.append({'date': date, 'reason': 'missing_leg', 'source': source,
                          'missing': [name for name, value in entry.items() if value is None]})
            continue
        credit = entry['SC'] + entry['SP'] - entry['LC'] - entry['LP']
        if credit <= 0:
            skips.append({'date': date, 'reason': 'nonpositive_credit', 'source': source, 'credit': credit})
            continue
        result = walk(legs, entry, bars, credit * 0.4)
        if result is None:
            skips.append({'date': date, 'reason': 'walk_unpriced', 'source': source})
            continue
        gross = sum(-sign * (entry[name] - result['exit_px'][name]) for name, (_, _, sign) in legs.items()) * QTY
        sell = sum(entry[name] if sign < 0 else result['exit_px'][name] for name, (_, _, sign) in legs.items()) * QTY
        buy = sum(result['exit_px'][name] if sign < 0 else entry[name] for name, (_, _, sign) in legs.items()) * QTY
        brokerage, taxes, slippage = costs(date, sell, buy)
        trades.append({
            'date': date,
            'entry_minute': ENTRY_MIN,
            'exit_minute': result['exit_minute'],
            'exit_reason': result['reason'],
            'short_call': short_call,
            'short_put': short_put,
            'qty': QTY,
            'orders': ORDERS,
            'entry_px': round(credit, 2),
            'exit_px': round(sum(-sign * result['exit_px'][name] for name, (_, _, sign) in legs.items()), 2),
            'gross_pnl': round(gross, 2),
            'slippage': slippage,
            'brokerage': brokerage,
            'taxes': taxes,
            'net_pnl': round(gross - slippage - brokerage - taxes, 2),
            'margin': 65000,
            'source': source,
            'oi_forward_filled': oi_forward_filled,
        })
    nets = [row['net_pnl'] for row in trades]
    wins = sum(value > 0 for value in nets)
    losses = sum(value < 0 for value in nets)
    cumulative = 0.0
    max_dd = 0.0
    peak = 0.0
    for value in nets:
        cumulative += value
        peak = max(peak, cumulative)
        max_dd = max(max_dd, peak - cumulative)
    summary = {
        'start': START,
        'end': END,
        'candidate_sessions': len(candidates),
        'trades': len(trades),
        'wins': wins,
        'losses': losses,
        'win_rate': wins / len(trades) if trades else None,
        'net_pnl': round(sum(nets), 2),
        'mean_pnl': round(sum(nets) / len(nets), 2) if nets else None,
        'median_pnl': round(statistics.median(nets), 2) if nets else None,
        'worst_pnl': min(nets) if nets else None,
        'max_drawdown': round(max_dd, 2),
        'exit_reasons': {reason: sum(row['exit_reason'] == reason for row in trades) for reason in ('target', 'time')},
        'source_counts': source_counts,
        'data_notes': ['HF open_interest zero samples are forward-filled from the last observed nonzero OI per contract; Kaggle OI is used as stored.'],
        'skip_reasons': {reason: sum(row['reason'] == reason for row in skips) for reason in sorted({row['reason'] for row in skips})},
    }
    output = {'config': {'range_minutes': 30, 'buffer_pts': 50, 'wing_pts': 100, 'pcr_min': 0.7, 'pcr_max': 1.4,
                         'tp_pct': 60, 'exit_time': '14:30', 'lot_mode': 'fixed', 'qty': QTY},
              'summary': summary, 'trades': trades, 'skips': skips}
    Path('/tmp/condor_independent_results.json').write_text(json.dumps(output, indent=2))
    with open('/tmp/condor_independent_trades.csv', 'w', newline='') as handle:
        fields = list(trades[0].keys()) if trades else ['date']
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(trades)
    print(json.dumps(summary, indent=2))
    print('skips', len(skips))
    for row in skips:
        print(row)


if __name__ == '__main__':
    run()
