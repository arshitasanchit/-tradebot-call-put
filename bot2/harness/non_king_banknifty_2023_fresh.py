#!/usr/bin/env python3
import argparse
import csv
import gzip
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path

REPO = Path('/workspace/github__arshitasanchit__-tradebot-call-put')
DATA = REPO / 'bot2/harness/data'
OUT_DEFAULT = DATA / 'non_king_reanalysis/banknifty_2023_fresh'
TICK_RE = re.compile(r'BANKNIFTY(\d+)(CE|PE)$')
VARIANTS = (
    'BREAKOUT_ONLY',
    'WEAPON_ONLY',
    'BREAKOUT_PLUS_WEAPON_NO_STOP',
    'BREAKOUT_PLUS_WEAPON_STOP3K',
)


def git(*args, text=True):
    return subprocess.check_output(['git', '-C', str(REPO), *args], text=text)


def blob_info(path):
    line = git('ls-tree', 'HEAD', '--', path).strip()
    sha = line.split()[2]
    size = int(git('cat-file', '-s', f'HEAD:{path}').strip())
    return sha, size


def materialize(path):
    expected_sha, expected_size = blob_info(path)
    target = REPO / path
    if target.exists():
        actual_size = target.stat().st_size
        actual_sha = git('hash-object', str(target)).strip()
        if actual_size == expected_size and actual_sha == expected_sha:
            return target
        raise RuntimeError(f'Hash/size mismatch for existing {path}')
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(target.name + '.tmp')
    with temp.open('wb') as handle:
        handle.write(git('show', f'HEAD:{path}', text=False))
    actual_size = temp.stat().st_size
    actual_sha = git('hash-object', str(temp)).strip()
    if actual_size != expected_size or actual_sha != expected_sha:
        temp.unlink(missing_ok=True)
        raise RuntimeError(f'Hash/size verification failed for {path}')
    temp.replace(target)
    return target


def expiry_calendar():
    path = 'bot2/harness/data/exp436_expiry_days/exp436_expiry_days_BANKNIFTY.csv'
    text = git('show', f'HEAD:{path}')
    return {row['date'] for row in csv.DictReader(text.splitlines())}


EXPIRY = expiry_calendar()


def is_king(day):
    return day in EXPIRY


def minutes(value):
    return int(value[:2]) * 60 + int(value[3:5])


def shift(value, delta):
    result = minutes(value) + delta
    return f'{result // 60:02d}:{result % 60:02d}'


def before(hms, target):
    return next((hm for hm in reversed(hms) if hm <= target), None)


def lot_size(day):
    return 15 if day >= '2023-07-01' else 25


def cost(entry, exit_, lot):
    brokerage = 20.0
    exchange = 0.0005 * (entry + exit_) * lot
    stt = 0.000625 * exit_ * lot
    gst = 0.18 * (brokerage + exchange)
    return brokerage + exchange + stt + gst


def make_trade(day, system, side, strike, entry_time, entry, exit_time, exit_, reason, lot):
    gross = round((exit_ - entry) * lot, 2)
    charges = round(cost(entry, exit_, lot), 2)
    return {
        'date': day,
        'system': system,
        'side': side,
        'strike': float(strike),
        'entry_time': entry_time,
        'entry_premium': round(float(entry), 4),
        'exit_time': exit_time,
        'exit_premium': round(float(exit_), 4),
        'exit_reason': reason,
        'contract_lot': lot,
        'gross': gross,
        'cost': charges,
        'net': round(gross - charges, 2),
    }


def sequential_exit(chain, side, strike, entry_time, entry, hms):
    for hm in hms:
        if hm <= entry_time or hm > '15:25':
            continue
        value = chain[side].get(hm, {}).get(strike)
        if value is None:
            continue
        if value >= entry * 2:
            return hm, value, 'target_2x'
        if value <= entry:
            return hm, value, 'cost_to_cost'
    candidates = [hm for hm in hms if entry_time < hm <= '15:25' and chain[side].get(hm, {}).get(strike) is not None]
    if not candidates:
        return None
    hm = candidates[-1]
    return hm, chain[side][hm][strike], 'eod_15:25'


def breakout_day(spot, chain, lot, day):
    hms = sorted(spot)
    ce_strikes = sorted(chain['CE'].get('09:20', {}))
    if len(hms) < 100 or not ce_strikes:
        return []
    trades = []
    cursor = '09:50'
    while len(trades) < 3:
        box_from = before(hms, shift(cursor, -30)) or '09:15'
        segment = [spot[hm] for hm in hms if box_from <= hm <= cursor]
        if not segment:
            break
        high, low = max(segment), min(segment)
        five = [hm for hm in hms if cursor <= hm <= '14:30']
        signal = None
        for index in range(4, len(five)):
            window = five[index - 4:index + 1]
            closes = [spot.get(hm) for hm in window]
            if any(value is None for value in closes):
                continue
            if closes[-1] > high and closes[-2] <= high:
                signal = ('CE', window[-1], closes[-1])
                break
            if closes[-1] < low and closes[-2] >= low:
                signal = ('PE', window[-1], closes[-1])
                break
        if signal is None:
            break
        side, entry_time, signal_spot = signal
        strike = min(ce_strikes, key=lambda value: abs(value - signal_spot))
        entry = chain[side].get(entry_time, {}).get(strike)
        if entry is None or entry <= 0:
            cursor = shift(entry_time, 5)
            continue
        exit_result = sequential_exit(chain, side, strike, entry_time, entry, hms)
        if exit_result is None:
            cursor = shift(entry_time, 5)
            continue
        exit_time, exit_, reason = exit_result
        trades.append(make_trade(day, 'BREAKOUT', side, strike, entry_time, entry, exit_time, exit_, reason, lot))
        cursor = exit_time
    return trades


def weapon_day(spot, chain, lot, day):
    hms = sorted(spot)
    if len(hms) < 100:
        return []
    closes = [spot[hm] for hm in hms]
    trades = []
    last_entry = -999
    index = 1
    while index < len(hms):
        if not closes[index] < closes[index - 1]:
            index += 1
            continue
        end = index
        while end + 1 < len(hms) and closes[end + 1] < closes[end]:
            end += 1
        red_bars = end - index + 1
        entry_index = end + 1
        if red_bars >= 5 and entry_index < len(hms):
            entry_time = hms[entry_index]
            if minutes(entry_time) <= minutes('15:05') and minutes(entry_time) - last_entry >= 30:
                spot_now = closes[entry_index]
                premiums = chain['CE'].get(entry_time, {})
                if premiums:
                    strike = min(premiums, key=lambda value: abs(value - spot_now))
                    entry = premiums.get(strike)
                    target = shift(entry_time, 15)
                    exit_time = next((hm for hm in hms if hm > entry_time and minutes(hm) >= minutes(target) and hm <= '15:25'), None)
                    exit_ = chain['CE'].get(exit_time, {}).get(strike) if exit_time else None
                    if entry is not None and entry > 0 and exit_ is not None and exit_ > 0:
                        trades.append(make_trade(day, 'WEAPON', 'CE', strike, entry_time, entry, exit_time, exit_, 'plus_15m', lot))
                        last_entry = minutes(entry_time)
        index = entry_index + 1
    return trades


def process_day(day, chain, spot):
    if day not in spot or len(spot[day]) < 100:
        return 'nodata', [], []
    if not chain['CE'].get('09:20') or not chain['PE'].get('09:20'):
        return 'nodata', [], []
    lot = lot_size(day)
    return 'ok', breakout_day(spot[day], chain, lot, day), weapon_day(spot[day], chain, lot, day)


def load_spot(path):
    result = defaultdict(dict)
    with path.open(newline='') as handle:
        for row in csv.DictReader(handle):
            timestamp = row['Timestamp']
            result[timestamp[:10]][timestamp[11:16]] = float(row['Close'])
    return result


def read_progress(path):
    entries = {}
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                rec = json.loads(line)
                entries[rec['date']] = rec
    return entries


def append_progress(path, rec):
    with path.open('a') as handle:
        handle.write(json.dumps(rec, ensure_ascii=False) + '\n')


def run_options(month_path, spot, scheduled, done, progress_path, limit=0):
    current_day = None
    chain = None
    last_day = None

    def flush(day, current_chain):
        if day is None or day in done or day not in scheduled:
            return
        try:
            status, breakout, weapon = process_day(day, current_chain, spot)
        except Exception as exc:
            status, breakout, weapon = f'error:{str(exc)[:160]}', [], []
        rec = {'key': f'BANKNIFTY|{day}', 'date': day, 'status': status, 'breakout': breakout, 'weapon': weapon}
        append_progress(progress_path, rec)
        if status in ('ok', 'nodata'):
            done.add(day)
        print(day, status, 'breakout', len(breakout), 'weapon', len(weapon), flush=True)

    with gzip.open(month_path, 'rt', newline='') as handle:
        for row in csv.DictReader(handle):
            if limit and len(done) >= limit:
                return
            day = row['Date']
            if last_day is not None and day < last_day:
                raise RuntimeError(f'Unsorted dates in {month_path.name}: {last_day} -> {day}')
            last_day = day
            if day != current_day:
                flush(current_day, chain)
                current_day = day
                chain = {'CE': {}, 'PE': {}} if day in scheduled and day not in done else None
            if chain is None:
                continue
            match = TICK_RE.search(row['Ticker'])
            if not match:
                continue
            hm = row['Time'][:5]
            if hm < '09:15' or hm > '15:30':
                continue
            side = match.group(2)
            strike = float(match.group(1))
            try:
                close = float(row['Close'])
            except (TypeError, ValueError):
                continue
            chain[side].setdefault(hm, {})[strike] = close
    if not (limit and len(done) >= limit):
        flush(current_day, chain)


def stop3k(trades):
    by_day = defaultdict(list)
    for trade in trades:
        by_day[trade['date']].append(trade)
    kept = []
    for day in sorted(by_day):
        events = sorted(by_day[day], key=lambda row: (minutes(row['entry_time']), 0 if row['system'] == 'BREAKOUT' else 1))
        cumulative = 0.0
        halted = False
        for trade in events:
            if halted:
                continue
            if cumulative <= -3000:
                halted = True
                continue
            kept.append(trade)
            cumulative += trade['net']
    return kept


def metrics(trades, valid_days):
    daily = {day: 0.0 for day in valid_days}
    for trade in trades:
        if trade['date'] in daily:
            daily[trade['date']] += trade['net']
    cumulative = 0.0
    peak = 0.0
    max_dd = 0.0
    for day in sorted(daily):
        cumulative += daily[day]
        peak = max(peak, cumulative)
        max_dd = max(max_dd, peak - cumulative)
    net = sum(daily.values())
    return {
        'valid_days': len(valid_days),
        'trades': len(trades),
        'net': round(net, 2),
        'per_day': round(net / len(valid_days), 2) if valid_days else None,
        'win_rate': round(100 * sum(t['net'] > 0 for t in trades) / len(trades), 2) if trades else None,
        'worst_day': round(min(daily.values()), 2) if daily else None,
        'max_dd': round(max_dd, 2),
        'daily': daily,
    }


def write_results(entries, outdir):
    valid = {day for day, rec in entries.items() if rec['status'] == 'ok'}
    breakout = [trade for rec in entries.values() for trade in rec.get('breakout', [])]
    weapon = [trade for rec in entries.values() for trade in rec.get('weapon', [])]
    combined = breakout + weapon
    selected = {
        'BREAKOUT_ONLY': (breakout, valid),
        'WEAPON_ONLY': (weapon, valid),
        'BREAKOUT_PLUS_WEAPON_NO_STOP': (combined, valid),
        'BREAKOUT_PLUS_WEAPON_STOP3K': (stop3k(combined), valid),
    }
    results = []
    for variant in VARIANTS:
        trades, days = selected[variant]
        result = metrics(trades, days)
        result.update({'variant': variant, 'status': 'FRESH_BACKTEST'})
        results.append(result)
    (outdir / 'fresh_results.json').write_text(json.dumps(results, indent=2, ensure_ascii=False))
    with (outdir / 'fresh_daily.jsonl').open('w') as handle:
        for result in results:
            for day, pnl in sorted(result['daily'].items()):
                handle.write(json.dumps({'variant': result['variant'], 'date': day, 'pnl': round(pnl, 2)}) + '\n')
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit', type=int, default=0)
    parser.add_argument('--output-dir', default=str(OUT_DEFAULT))
    args = parser.parse_args()
    outdir = Path(args.output_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    progress_path = outdir / 'progress.jsonl'
    entries = read_progress(progress_path)
    done = {day for day, rec in entries.items() if rec['status'] in ('ok', 'nodata')}
    spot_path = materialize('harness/data/india_1min/BANKNIFTY_1min_2023.csv')
    spot = load_spot(spot_path)
    scheduled = {day for day in spot if not is_king(day)}
    ran = 0
    for month in range(1, 13):
        path = f'bot2/harness/data/india_options_2023/banknifty_options_2023_{month:02d}.csv.gz'
        month_path = materialize(path)
        run_options(month_path, spot, scheduled, done, progress_path, args.limit)
        entries = read_progress(progress_path)
        done = {day for day, rec in entries.items() if rec['status'] in ('ok', 'nodata')}
        ran = len(done)
        if args.limit and ran >= args.limit:
            break
    entries = read_progress(progress_path)
    done = {day for day, rec in entries.items() if rec['status'] in ('ok', 'nodata')}
    if not args.limit or ran < args.limit:
        for day in sorted(scheduled - set(entries)):
            rec = {'key': f'BANKNIFTY|{day}', 'date': day, 'status': 'nodata', 'breakout': [], 'weapon': []}
            append_progress(progress_path, rec)
            entries[day] = rec
    results = write_results(entries, outdir)
    print(json.dumps([{key: value for key, value in result.items() if key != 'daily'} for result in results], indent=2), flush=True)


if __name__ == '__main__':
    main()
