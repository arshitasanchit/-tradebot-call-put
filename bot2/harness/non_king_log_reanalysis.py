#!/usr/bin/env python3
import csv
import io
import json
import subprocess
from collections import defaultdict
from datetime import date as date_type
from pathlib import Path

REPO = Path('/workspace/github__arshitasanchit__-tradebot-call-put')
OUT = REPO / 'bot2/harness/data/non_king_reanalysis'
DATA = 'bot2/harness/data'
VARIANTS = (
    'BREAKOUT_ONLY',
    'WEAPON_ONLY',
    'BREAKOUT_PLUS_WEAPON_NO_STOP',
    'BREAKOUT_PLUS_WEAPON_STOP3K',
)


def git_text(path):
    return subprocess.check_output(['git', '-C', str(REPO), 'show', f'HEAD:{path}'], text=True)


def jsonl(path):
    for line in git_text(path).splitlines():
        if line.strip():
            yield json.loads(line)


def minutes(value):
    return int(value[:2]) * 60 + int(value[3:5])


def load_expiry_calendar():
    calendar = {}
    for inst in ('NIFTY', 'BANKNIFTY'):
        path = f'{DATA}/exp436_expiry_days/exp436_expiry_days_{inst}.csv'
        calendar[inst] = {row['date'] for row in csv.DictReader(io.StringIO(git_text(path)))}
    return calendar


EXPIRY = load_expiry_calendar()


def is_king(inst, day):
    if inst in EXPIRY:
        return day in EXPIRY[inst]
    if inst == 'SENSEX':
        if day >= '2025-09-01':
            return date_type.fromisoformat(day).weekday() == 3
        if day.startswith('2025-'):
            return date_type.fromisoformat(day).weekday() == 1
        return date_type.fromisoformat(day).weekday() == 4
    raise ValueError(f'No expiry calendar for {inst}')


def component(components, source, entity, kind, caveat):
    key = (source, entity, kind)
    if key not in components:
        components[key] = {
            'source': source,
            'entity': entity,
            'kind': kind,
            'trades': [],
            'valid': set(),
            'scheduled': set(),
            'invalid': {},
            'unknown': set(),
            'caveat': caveat,
        }
    return components[key]


def add_trade(comp, day, time_value, pnl, system):
    comp['trades'].append({
        'date': day,
        'time': time_value,
        'pnl': round(float(pnl), 2),
        'system': system,
    })


def apply_cooldown(trades):
    by_day = defaultdict(list)
    for trade in trades:
        by_day[trade['date']].append(trade)
    kept = []
    for day in sorted(by_day):
        last_entry = -999
        for trade in sorted(by_day[day], key=lambda row: minutes(row['time'])):
            now = minutes(trade['time'])
            if now - last_entry >= 30:
                kept.append(trade)
                last_entry = now
    return kept


def load_breakout_components(components):
    specs = (
        ('Kaggle NIFTY+BANKNIFTY 2020–2024', 'exp462_progress.jsonl', 'exp462_trades.jsonl', 'KAGGLE'),
        ('Dhan rolling NIFTY 2021–2026', 'exp466_dhan_progress.jsonl', 'exp466_dhan_trades.jsonl', 'DHAN'),
        ('Zenodo NIFTY options 2017–2020', 'exp466_zen_progress.jsonl', 'exp466_zen_trades.jsonl', 'ZEN'),
        ('Dhan rolling SENSEX 2021–2026', 'exp467_progress.jsonl', 'exp467_trades.jsonl', 'SENSEX'),
    )
    fixed_inst = {'DHAN': 'NIFTY', 'ZEN': 'NIFTY', 'SENSEX': 'SENSEX'}
    for source, progress_name, trades_name, prefix in specs:
        caveat = 'EXISTING_LOG_REANALYSIS from committed day-level logs; max-3 truncation; exp436/data-verified expiry calendar; full V.cost already in logged pnl.'
        for rec in jsonl(f'{DATA}/{progress_name}'):
            key = rec['key']
            if prefix == 'KAGGLE':
                inst, day = key.split('|')
            else:
                inst, day = fixed_inst[prefix], key.split('|')[1]
            if is_king(inst, day):
                continue
            comp = component(components, source, inst, 'BREAKOUT', caveat)
            comp['scheduled'].add(day)
            if rec.get('status') == 'ok':
                comp['valid'].add(day)
            else:
                comp['invalid'][day] = rec.get('status', 'error')
        for rec in jsonl(f'{DATA}/{trades_name}'):
            if rec.get('sys') not in ('BRK-ALL', 'BRK-NK'):
                continue
            inst = rec.get('inst')
            day = rec.get('date')
            if not inst or not day or is_king(inst, day):
                continue
            if int(rec.get('n', 99)) > 3:
                continue
            comp = component(components, source, inst, 'BREAKOUT', caveat)
            add_trade(comp, day, rec['et'], rec['rs'], 'BREAKOUT')


def load_stock_breakout(components):
    source = 'HF stock options 1-minute'
    caveat = 'EXISTING_LOG_REANALYSIS from exp469; parity-spot adaptation S=K0+CE-PE; lot 250 normalization; CC-BY-NC-4.0 educational/partial data; expiry-day excluded using logged king flag.'
    for rec in jsonl(f'{DATA}/exp469_progress.jsonl'):
        if rec.get('king'):
            continue
        stock, day = rec['key'].split('|')
        comp = component(components, source, stock, 'BREAKOUT', caveat)
        comp['scheduled'].add(day)
        if rec.get('status') == 'ok':
            comp['valid'].add(day)
        else:
            comp['invalid'][day] = rec.get('status', 'error')
    for rec in jsonl(f'{DATA}/exp469_trades.jsonl'):
        if rec.get('king') or int(rec.get('n', 99)) > 3:
            continue
        comp = component(components, source, rec['stock'], 'BREAKOUT', caveat)
        add_trade(comp, rec['date'], rec['et'], rec['rs'], 'BREAKOUT')


def load_kaggle_weapon(components):
    source = 'Kaggle NIFTY+BANKNIFTY 2020–2024'
    caveat = 'EXISTING_LOG_REANALYSIS from exp472; k>=5 red 1-min bars; next-bar-close ATM CE; +15-minute exit; 30-minute entry cooldown; no DIPCAP3/averaging; full V.cost; exp436 expiry calendar.'
    for rec in jsonl(f'{DATA}/exp472_progress.jsonl'):
        inst, day = rec['inst'], rec['date']
        if is_king(inst, day):
            continue
        comp = component(components, source, inst, 'WEAPON', caveat)
        comp['scheduled'].add(day)
        if 'err' in rec or 'trades' not in rec:
            comp['invalid'][day] = rec.get('err', 'error')
            continue
        comp['valid'].add(day)
        for trade in rec.get('trades', []):
            if int(trade.get('k', 0)) >= 5 and int(trade.get('hold', 0)) == 15:
                add_trade(comp, day, trade['t0'], trade['pnl'], 'WEAPON')
    for key, comp in list(components.items()):
        if comp['source'] == source and comp['kind'] == 'WEAPON':
            comp['trades'] = apply_cooldown(comp['trades'])


def load_dhan_weapon(components):
    source = 'Dhan rolling NIFTY 2021–2026'
    caveat = 'EXISTING_LOG_REANALYSIS from exp473; k>=5 red 1-min bars; next-bar-close ATM CE; +15-minute exit; 30-minute entry cooldown; no DIPCAP3/averaging; full V.cost; exp436 expiry calendar.'
    for rec in jsonl(f'{DATA}/exp473_dhan_progress.jsonl'):
        day = rec['date']
        if is_king('NIFTY', day):
            continue
        comp = component(components, source, 'NIFTY', 'WEAPON', caveat)
        comp['scheduled'].add(day)
        if rec.get('status') != 'ok':
            comp['invalid'][day] = rec.get('status', 'error')
            continue
        comp['valid'].add(day)
        for trade in rec.get('trades', []):
            if int(trade.get('k', 0)) >= 5 and int(trade.get('hold', 0)) == 15:
                add_trade(comp, day, trade['t0'], trade['pnl'], 'WEAPON')
    for comp in components.values():
        if comp['source'] == source and comp['kind'] == 'WEAPON':
            comp['trades'] = apply_cooldown(comp['trades'])


def load_stock_weapon(components):
    source = 'HF stock options 1-minute'
    caveat = 'EXISTING_LOG_REANALYSIS from exp473; k>=5 red 1-min bars; next-bar-close ATM CE; +15-minute exit; 30-minute entry cooldown; no DIPCAP3/averaging; full V.cost; parity-spot adaptation and lot 250; CC-BY-NC-4.0 educational/partial data.'
    king_map = {}
    for rec in jsonl(f'{DATA}/exp469_progress.jsonl'):
        stock, day = rec['key'].split('|')
        king_map[(stock, day)] = bool(rec.get('king'))
    progress = list(jsonl(f'{DATA}/exp473_stocks_progress.jsonl'))
    for rec in progress:
        stock, day = rec['stock'], rec['date']
        for trade in rec.get('trades', []):
            if 'king' in trade:
                king_map[(stock, day)] = bool(trade['king'])
    for rec in progress:
        stock, day = rec['stock'], rec['date']
        king = king_map.get((stock, day))
        comp = component(components, source, stock, 'WEAPON', caveat)
        if king is None:
            comp['unknown'].add(day)
            continue
        if king:
            continue
        comp['scheduled'].add(day)
        if rec.get('status') != 'ok':
            comp['invalid'][day] = rec.get('status', 'error')
            continue
        comp['valid'].add(day)
        for trade in rec.get('trades', []):
            if int(trade.get('k', 0)) >= 5 and int(trade.get('hold', 0)) == 15:
                add_trade(comp, day, trade['t0'], trade['pnl'], 'WEAPON')
    for comp in components.values():
        if comp['source'] == source and comp['kind'] == 'WEAPON':
            comp['trades'] = apply_cooldown(comp['trades'])


def stop3k(trades):
    by_day = defaultdict(list)
    for trade in trades:
        by_day[trade['date']].append(trade)
    kept = []
    for day in sorted(by_day):
        events = sorted(by_day[day], key=lambda row: (minutes(row['time']), 0 if row['system'] == 'BREAKOUT' else 1))
        cumulative = 0.0
        halted = False
        for trade in events:
            if halted:
                continue
            if cumulative <= -3000:
                halted = True
                continue
            kept.append(trade)
            cumulative += trade['pnl']
    return kept


def metrics(trades, valid_days):
    daily = {day: 0.0 for day in valid_days}
    for trade in trades:
        if trade['date'] in daily:
            daily[trade['date']] += trade['pnl']
    ordered = sorted(daily.items())
    net = sum(daily.values())
    cumulative = 0.0
    peak = 0.0
    max_dd = 0.0
    for _, pnl in ordered:
        cumulative += pnl
        peak = max(peak, cumulative)
        max_dd = max(max_dd, peak - cumulative)
    return {
        'valid_days': len(valid_days),
        'trades': len(trades),
        'net': round(net, 2),
        'per_day': round(net / len(valid_days), 2) if valid_days else None,
        'win_rate': round(100 * sum(t['pnl'] > 0 for t in trades) / len(trades), 2) if trades else None,
        'worst_day': round(min(daily.values()), 2) if daily else None,
        'max_dd': round(max_dd, 2),
        'daily': dict(ordered),
    }


def entity_results(components):
    entities = sorted({(key[0], key[1]) for key in components})
    results = {}
    for source, entity in entities:
        brk = components.get((source, entity, 'BREAKOUT'))
        weapon = components.get((source, entity, 'WEAPON'))
        available = {}
        if brk:
            available['BREAKOUT_ONLY'] = (brk['trades'], brk['valid'])
        if weapon:
            available['WEAPON_ONLY'] = (weapon['trades'], weapon['valid'])
        if brk and weapon:
            valid = brk['valid'] & weapon['valid']
            combined = [t for t in brk['trades'] + weapon['trades'] if t['date'] in valid]
            available['BREAKOUT_PLUS_WEAPON_NO_STOP'] = (combined, valid)
            available['BREAKOUT_PLUS_WEAPON_STOP3K'] = (stop3k(combined), valid)
        for variant in VARIANTS:
            if variant in available:
                trades, valid = available[variant]
                result = metrics(trades, valid)
                result['status'] = 'EXISTING_LOG_REANALYSIS'
            else:
                result = {
                    'valid_days': None,
                    'trades': None,
                    'net': None,
                    'per_day': None,
                    'win_rate': None,
                    'worst_day': None,
                    'max_dd': None,
                    'daily': {},
                    'status': 'N/A',
                }
            result.update({'source': source, 'entity': entity, 'variant': variant})
            results[(source, entity, variant)] = result
    return results


def aggregate_results(results, components):
    aggregates = {}
    groups = defaultdict(list)
    for (source, entity, variant), result in results.items():
        if result['status'] == 'EXISTING_LOG_REANALYSIS':
            groups[(source, variant)].append(entity)
    for (source, variant), entities in groups.items():
        if len(entities) < 2:
            continue
        daily = defaultdict(float)
        trades = []
        valid = set()
        invalid = 0
        unknown = 0
        coverage = []
        for entity in entities:
            result = results[(source, entity, variant)]
            for day, pnl in result['daily'].items():
                daily[day] += pnl
            valid.update(result['daily'])
            for kind in ('BREAKOUT', 'WEAPON'):
                comp = components.get((source, entity, kind))
                if comp:
                    invalid += len(comp['invalid'])
                    unknown += len(comp['unknown'])
                    coverage.extend(comp['scheduled'])
            if result['status'] == 'EXISTING_LOG_REANALYSIS':
                if variant == 'BREAKOUT_ONLY':
                    comp = components[(source, entity, 'BREAKOUT')]
                elif variant == 'WEAPON_ONLY':
                    comp = components[(source, entity, 'WEAPON')]
                else:
                    comp = None
                if comp:
                    trades.extend(t for t in comp['trades'] if t['date'] in result['daily'])
                elif variant == 'BREAKOUT_PLUS_WEAPON_NO_STOP':
                    brk = components[(source, entity, 'BREAKOUT')]
                    weapon = components[(source, entity, 'WEAPON')]
                    trades.extend(t for t in brk['trades'] + weapon['trades'] if t['date'] in result['daily'])
                else:
                    brk = components[(source, entity, 'BREAKOUT')]
                    weapon = components[(source, entity, 'WEAPON')]
                    valid_days = set(result['daily'])
                    combined = [t for t in brk['trades'] + weapon['trades'] if t['date'] in valid_days]
                    trades.extend(stop3k(combined))
        ordered = sorted(daily.items())
        net = sum(daily.values())
        cumulative = 0.0
        peak = 0.0
        max_dd = 0.0
        for _, pnl in ordered:
            cumulative += pnl
            peak = max(peak, cumulative)
            max_dd = max(max_dd, peak - cumulative)
        aggregates[(source, 'AGGREGATE', variant)] = {
            'source': source,
            'entity': f"AGGREGATE — {', '.join(entities)}",
            'variant': variant,
            'status': 'EXISTING_LOG_REANALYSIS_AGGREGATE',
            'valid_days': len(valid),
            'trades': len(trades),
            'net': round(net, 2),
            'per_day': round(net / len(valid), 2) if valid else None,
            'win_rate': round(100 * sum(t['pnl'] > 0 for t in trades) / len(trades), 2) if trades else None,
            'worst_day': round(min(daily.values()), 2) if daily else None,
            'max_dd': round(max_dd, 2),
            'invalid': invalid,
            'unknown': unknown,
            'coverage': f'{min(coverage)}..{max(coverage)}' if coverage else 'N/A',
            'caveat': 'AGGREGATE: unique calendar days across entities; invalid/unknown are summed component counts; no cross-source deduplication.',
            'daily': dict(ordered),
        }
    return aggregates


def hf_inventory():
    manifest = json.loads(git_text(f'{DATA}/hf_all_1min_package/manifest.json'))
    files = [item for part in manifest['parts'] for item in part['files']]
    stocks = defaultdict(list)
    indices = defaultdict(list)
    for item in files:
        path = item['path']
        if path.startswith('stocks_options/'):
            parts = path.split('/')
            if len(parts) >= 3:
                stocks[parts[1]].append(path)
        elif path.startswith('options/'):
            parts = path.split('/')
            if len(parts) >= 3:
                indices[parts[1]].append(path)
    return stocks, indices


def not_run_rows(stocks, indices):
    rows = []
    for inst, files in sorted(indices.items()):
        dates = sorted(Path(path).stem for path in files)
        for variant in VARIANTS:
            rows.append({
                'source': 'HF index options 1-minute',
                'entity': inst,
                'variant': variant,
                'status': 'NOT_RUN',
                'coverage': f'{dates[0]}..{dates[-1]} expiry files; {len(files)} files; partial trading coverage',
                'valid_days': None,
                'trades': None,
                'net': None,
                'per_day': None,
                'win_rate': None,
                'worst_day': None,
                'max_dd': None,
                'caveat': 'CC-BY-NC-4.0 educational/partial data; packaged 4.002GB HF parts not restored; no compatible committed trade log; sparse-premium rule would allow past-only maximum 5-minute forward-fill.',
            })
    for stock, files in sorted(stocks.items()):
        if any(key[0] == 'HF stock options 1-minute' and key[1] == stock for key in CURRENT_COMPONENTS):
            continue
        dates = sorted(Path(path).stem for path in files)
        for variant in VARIANTS:
            rows.append({
                'source': 'HF stock options 1-minute',
                'entity': stock,
                'variant': variant,
                'status': 'NOT_RUN',
                'coverage': f'{dates[0]}..{dates[-1]} expiry files; {len(files)} files; partial by symbol/month',
                'valid_days': None,
                'trades': None,
                'net': None,
                'per_day': None,
                'win_rate': None,
                'worst_day': None,
                'max_dd': None,
                'caveat': 'Packaged HF stock-options file present but no compatible committed trade log; raw package not restored in this pass; parity-spot adaptation and lot 250 normalization required.',
            })
    for variant in VARIANTS:
        rows.append({
            'source': 'BANKNIFTY full-chain 1-minute 2023',
            'entity': 'BANKNIFTY',
            'variant': variant,
            'status': 'NOT_RUN',
            'coverage': '2023; 12 monthly gzip files; 10.27M rows documented',
            'valid_days': None,
            'trades': None,
            'net': None,
            'per_day': None,
            'win_rate': None,
            'worst_day': None,
            'max_dd': None,
            'caveat': 'Committed raw dataset exists but no compatible committed non-king trade log; fresh backtest not run in this pass.',
        })
    return rows


def coverage(comp):
    if comp['scheduled']:
        return f"{min(comp['scheduled'])}..{max(comp['scheduled'])}"
    return 'N/A'


def gap_text(comp):
    return f"invalid={len(comp['invalid'])}; unknown_king={len(comp['unknown'])}; zero_trade_valid={len(comp['valid'])}"


def main():
    global CURRENT_COMPONENTS
    components = {}
    load_breakout_components(components)
    load_stock_breakout(components)
    load_kaggle_weapon(components)
    load_dhan_weapon(components)
    load_stock_weapon(components)
    CURRENT_COMPONENTS = components
    results = entity_results(components)
    aggregates = aggregate_results(results, components)
    stocks, indices = hf_inventory()
    rows = list(results.values()) + list(aggregates.values()) + not_run_rows(stocks, indices)
    for row in rows:
        if row['status'] in ('N/A', 'NOT_RUN'):
            if row['status'] == 'N/A':
                row['coverage'] = 'N/A — required component log unavailable'
                row['caveat'] = 'N/A is not zero; required breakout/weapon component or valid-day intersection is unavailable in committed logs.'
            row['invalid'] = None
            row['unknown'] = None
            continue
        if row['status'] == 'EXISTING_LOG_REANALYSIS_AGGREGATE':
            continue
        brk = components.get((row['source'], row['entity'], 'BREAKOUT'))
        weapon = components.get((row['source'], row['entity'], 'WEAPON'))
        if row['variant'] == 'BREAKOUT_ONLY':
            selected = [brk] if brk else []
        elif row['variant'] == 'WEAPON_ONLY':
            selected = [weapon] if weapon else []
        else:
            selected = [comp for comp in (brk, weapon) if comp]
        scheduled = set().union(*(comp['scheduled'] for comp in selected)) if selected else set()
        if 'coverage' not in row:
            row['coverage'] = f'{min(scheduled)}..{max(scheduled)}' if scheduled else 'N/A'
        row['caveat'] = ' '.join(dict.fromkeys(comp['caveat'] for comp in selected))
        if row['variant'] in ('BREAKOUT_PLUS_WEAPON_NO_STOP', 'BREAKOUT_PLUS_WEAPON_STOP3K') and brk and weapon:
            row['invalid'] = len(scheduled - set(row['daily']))
        else:
            row['invalid'] = len(set().union(*(comp['invalid'] for comp in selected))) if selected else None
        row['unknown'] = len(set().union(*(comp['unknown'] for comp in selected))) if selected else None
    fields = ['status', 'source', 'entity', 'variant', 'coverage', 'valid_days', 'invalid', 'unknown', 'trades', 'net', 'per_day', 'win_rate', 'worst_day', 'max_dd', 'caveat']
    with (OUT / 'report.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        for row in sorted(rows, key=lambda item: (item['source'], item['entity'], item['variant'])):
            writer.writerow({key: row.get(key) if row.get(key) is not None else 'N/A' for key in fields})
    serializable = []
    for row in rows:
        item = dict(row)
        item.pop('daily', None)
        serializable.append(item)
    (OUT / 'results.json').write_text(json.dumps(serializable, indent=2, ensure_ascii=False))
    progress = []
    for (source, entity, kind), comp in sorted(components.items()):
        progress.append({
            'source': source,
            'entity': entity,
            'component': kind,
            'status': 'EXISTING_LOG_REANALYSIS',
            'scheduled_non_king_days': len(comp['scheduled']),
            'valid_days': len(comp['valid']),
            'invalid_days': len(comp['invalid']),
            'unknown_king_days': len(comp['unknown']),
            'trades': len(comp['trades']),
            'coverage': coverage(comp),
        })
    with (OUT / 'progress.jsonl').open('w') as handle:
        for rec in progress:
            handle.write(json.dumps(rec, ensure_ascii=False) + '\n')
    metadata = {
        'mode': 'EXISTING_LOG_REANALYSIS only; no FRESH_BACKTEST and no raw package restore',
        'expiry_calendar': 'exp436 actual NIFTY/BANKNIFTY expiry dates; exp467 data-verified SENSEX weekdays; HF stock expiry-day from logged king flag',
        'variants': VARIANTS,
        'weapon_rules': 'k>=5 consecutive red 1-min bars; next-bar-close ATM CE; +15-minute exit; 30-minute cooldown; no DIPCAP3, averaging, or explicit trade cap',
        'stop3k': 'After cumulative daily combined pnl <= -3000, skip remaining trades that day; triggering trade is retained; same-time BREAKOUT before WEAPON',
        'combined_valid_days': 'Intersection of component valid days',
        'hf_stock_symbols_in_manifest': len(stocks),
        'hf_stocks_with_logs': len({entity for source, entity, _ in components if source == 'HF stock options 1-minute'}),
        'hf_stocks_not_run': len(stocks) - len({entity for source, entity, _ in components if source == 'HF stock options 1-minute'}),
        'rows': len(rows),
    }
    (OUT / 'run_metadata.json').write_text(json.dumps(metadata, indent=2, ensure_ascii=False))
    print(json.dumps(metadata, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
