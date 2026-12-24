import csv
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

YEAR = sys.argv[1] if len(sys.argv) > 1 else '2020'
SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = Path(os.environ.get('NIFTY_EXPIRY_DIR', f'/tmp/nifty_expiry_{YEAR}'))
OUTPUT_DIR = Path(os.environ.get('BACKTEST_OUTPUT_DIR', '/tmp'))
COMPACT_SETTLEMENTS = SCRIPT_DIR / 'data' / 'settlements' / f'settlements_{YEAR}.csv'
EOD_DIR = Path(os.environ.get('NSE_EOD_DIR', f'/tmp/nse_eod_{YEAR}'))


def lot_size_for_date(date):
    if YEAR == '2024':
        if date < '2024-04-26':
            return 50
        if date < '2024-11-20':
            return 25
        return 75
    return 50
MONTHS = {m: i for i, m in enumerate(['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'], 1)}
SYMBOL_RE = re.compile(r'^NIFTY(\d{2})([A-Z]{3})(\d{2})(\d+(?:\.\d+)?)(CE|PE)$')


def parse_date_from_name(name, prefix):
    match = re.search(rf'{prefix}(\d{{2}})_(\d{{2}})_(\d{{4}})\.csv$', name)
    day, month, year = match.groups()
    return f'{year}-{month}-{day}'


def parse_expiry(symbol):
    match = SYMBOL_RE.match(symbol)
    if not match:
        return None
    day, month_name, year, strike, cp = match.groups()
    month = MONTHS[month_name]
    return f'{2000 + int(year)}-{month:02d}-{int(day):02d}', float(strike), cp


def read_spot(path):
    rows = []
    with path.open(newline='') as handle:
        for row in csv.DictReader(handle):
            rows.append((row['time'], float(row['close'])))
    rows.sort()
    return rows


def read_settlements():
    settlements = {}
    paths = [COMPACT_SETTLEMENTS] if COMPACT_SETTLEMENTS.exists() else EOD_DIR.glob('*.csv')
    for path in paths:
        with path.open(newline='') as handle:
            for row in csv.DictReader(handle):
                try:
                    expiry = datetime.strptime(row['expiry'], '%d-%b-%Y').date().isoformat()
                except ValueError:
                    expiry = datetime.fromisoformat(row['expiry']).date().isoformat()
                key = (row['date'], expiry, float(row['strike']), row['cp'])
                settlements[key] = float(row['settle'])
    return settlements


def read_option_rows(path, expiry_date):
    rows = []
    with path.open(newline='') as handle:
        for row in csv.DictReader(handle):
            parsed = parse_expiry(row['symbol'])
            if not parsed:
                continue
            expiry, strike, cp = parsed
            if expiry != expiry_date or cp != 'PE':
                continue
            rows.append((row['time'], strike, float(row['close'])))
    rows.sort()
    return rows


def value_at_or_before(rows, target_time):
    value = None
    for time, close in rows:
        if time > target_time:
            break
        value = close
    return value


def next_value_after(rows, target_time):
    for time, close in rows:
        if time > target_time:
            return close
    return None


def metrics(trades):
    if not trades:
        return {}
    trades = sorted(trades, key=lambda trade: trade['date'])
    wins = sum(1 for trade in trades if trade['pnl'] > 0)
    losses = sum(1 for trade in trades if trade['pnl'] < 0)
    zero = len(trades) - wins - losses
    net = sum(trade['pnl'] for trade in trades)
    gross_profit = sum(trade['pnl'] for trade in trades if trade['pnl'] > 0)
    gross_loss = -sum(trade['pnl'] for trade in trades if trade['pnl'] < 0)
    equity = 0
    max_dd = 0
    for trade in trades:
        equity += trade['pnl']
        max_dd = max(max_dd, -equity if equity < 0 else 0)
        peak = max(peak if 'peak' in locals() else 0, equity)
        max_dd = max(max_dd, peak - equity)
    return {
        'trades': len(trades),
        'wins': wins,
        'losses': losses,
        'zero': zero,
        'win_rate': 100 * wins / len(trades),
        'net': net,
        'profit_factor': gross_profit / gross_loss if gross_loss else None,
        'max_drawdown': max_dd,
        'worst_trade': min(trade['pnl'] for trade in trades),
    }


def run_variant(trades, variant):
    results = []
    for trade in trades:
        pnl = None
        exit_reason = 'settlement'
        if variant == 'baseline':
            pnl = trade['entry_premium'] - trade['settlement_payoff']
        elif variant.startswith('time_'):
            target = variant.split('_')[1]
            exit_premium = value_at_or_before(trade['series'], target)
            if exit_premium is not None:
                pnl = trade['entry_premium'] - exit_premium
                exit_reason = f'time_{target}'
        elif variant.startswith('sl_'):
            multiple = float(variant.split('_')[1])
            threshold = trade['entry_premium'] * multiple
            signal_time = None
            for time, close in trade['series']:
                if time > '11:00:00' and close >= threshold:
                    signal_time = time
                    break
            if signal_time is not None:
                exit_premium = next_value_after(trade['series'], signal_time)
                if exit_premium is not None:
                    pnl = trade['entry_premium'] - exit_premium
                    exit_reason = f'sl_{multiple}'
        elif variant.startswith('rupee_'):
            threshold = float(variant.split('_')[1])
            signal_time = None
            for time, close in trade['series']:
                if time > '11:00:00' and (close - trade['entry_premium']) * lot_size_for_date(trade['date']) >= threshold:
                    signal_time = time
                    break
            if signal_time is not None:
                exit_premium = next_value_after(trade['series'], signal_time)
                if exit_premium is not None:
                    pnl = trade['entry_premium'] - exit_premium
                    exit_reason = f'rupee_{threshold}'
        if pnl is None:
            pnl = trade['entry_premium'] - trade['settlement_payoff']
            exit_reason = 'settlement_fallback'
        results.append({'date': trade['date'], 'strike': trade['strike'], 'pnl': pnl * lot_size_for_date(trade['date']), 'exit_reason': exit_reason})
    return sorted(results, key=lambda result: result['date'])


def main():
    settlements = read_settlements()
    trades = []
    skipped = []
    for options_path in sorted(ROOT.glob('nifty_options_*.csv')):
        date = parse_date_from_name(options_path.name, 'nifty_options_')
        spot_path = ROOT / options_path.name.replace('nifty_options_', 'nifty_spot')
        if not spot_path.exists():
            skipped.append((date, 'missing_spot'))
            continue
        spot_rows = read_spot(spot_path)
        forward = value_at_or_before(spot_rows, '11:00:00')
        settlement_spot = spot_rows[-1][1] if spot_rows else None
        if forward is None or settlement_spot is None:
            skipped.append((date, 'missing_spot_values'))
            continue
        option_rows = read_option_rows(options_path, date)
        entry_rows = [(time, strike, close) for time, strike, close in option_rows if time == '11:00:00']
        if not entry_rows:
            skipped.append((date, 'missing_1100_chain'))
            continue
        target = forward * 0.9925
        entry_time, strike, entry_premium = min(entry_rows, key=lambda row: abs(row[1] - target))
        series = [(time, close) for time, row_strike, close in option_rows if row_strike == strike and time > '11:00:00']
        official_settlement = settlements.get((date, date, strike, 'PE'))
        if official_settlement is not None and official_settlement > 1000:
            settlement_spot = official_settlement
        settlement_payoff = max(strike - settlement_spot, 0)
        trades.append({
            'date': date,
            'forward': forward,
            'strike': strike,
            'entry_premium': entry_premium,
            'settlement_spot': settlement_spot,
            'settlement_payoff': settlement_payoff,
            'series': series,
        })
    print('trades', len(trades), 'skipped', skipped)
    trades.sort(key=lambda trade: trade['date'])
    variants = ['baseline', 'time_15:00:00', 'sl_5.0']
    for variant in variants:
        results = run_variant(trades, variant)
        print(variant, metrics(results))
        output_name = f'expiry_put_results_{YEAR}_{variant.replace(":", "_")}.json'
        Path(OUTPUT_DIR / output_name).write_text(json.dumps(results))
    periods = {
        'train_Jan_Jun': lambda date: date < f'{YEAR}-07-01',
        'validation_Jul_Sep': lambda date: f'{YEAR}-07-01' <= date < f'{YEAR}-10-01',
        'final_Oct_Dec': lambda date: date >= f'{YEAR}-10-01',
    }
    for variant in ['baseline', 'sl_5.0']:
        results = run_variant(trades, variant)
        for period_name, predicate in periods.items():
            period_results = [result for result in results if predicate(result['date'])]
            print('period', variant, period_name, metrics(period_results))
    print('\nBaseline trades:')
    for trade in trades:
        pnl = (trade['entry_premium'] - trade['settlement_payoff']) * lot_size_for_date(trade['date'])
        print(trade['date'], 'F', trade['forward'], 'K', trade['strike'], 'entry', trade['entry_premium'], 'settle_spot', trade['settlement_spot'], 'payoff', trade['settlement_payoff'], 'pnl', round(pnl, 2))


if __name__ == '__main__':
    main()
