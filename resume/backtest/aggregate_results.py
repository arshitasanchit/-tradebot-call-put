import json
import sys
from pathlib import Path

RESULTS_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / 'results'
YEARS = [2020, 2021, 2022, 2023, 2024]
VARIANTS = {
    'baseline': 'baseline',
    'time_15:00:00': 'time_15:00:00',
    'sl_5.0': 'sl_5.0',
}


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
    peak = 0
    max_dd = 0
    for trade in trades:
        equity += trade['pnl']
        peak = max(peak, equity)
        max_dd = max(max_dd, peak - equity)
    return {
        'trades': len(trades),
        'wins': wins,
        'losses': losses,
        'zero': zero,
        'win_rate_pct': round(100 * wins / len(trades), 2),
        'net_pnl': round(net, 2),
        'profit_factor': round(gross_profit / gross_loss, 4) if gross_loss else None,
        'max_drawdown': round(max_dd, 2),
        'worst_trade': round(min(trade['pnl'] for trade in trades), 2),
    }


def load(year, variant):
    path = RESULTS_DIR / f'expiry_put_results_{year}_{variant.replace(":", "_")}.json'
    if not path.exists():
        path = RESULTS_DIR / f'expiry_put_results_{year}_{variant}.json'
    return json.loads(path.read_text())


def main():
    output = {'years': YEARS, 'variants': {}, 'position_sizing': {}}
    for name, variant in VARIANTS.items():
        trades = []
        for year in YEARS:
            trades.extend(load(year, variant))
        output['variants'][name] = metrics(trades)
    baseline = []
    for year in YEARS:
        baseline.extend(load(year, 'baseline'))
    for scale in [0.5, 0.25]:
        scaled = [dict(trade, pnl=trade['pnl'] * scale) for trade in baseline]
        output['position_sizing'][f'baseline_x_{scale}'] = metrics(scaled)
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
