import csv
import datetime as dt
import os
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(os.environ.get('STRANGLE_ROOT', '/tmp/strangle')) / 'kaggle_futures/kaggle_2020_2024/nifty_data/nifty_fut'
daily = {}
for path in ROOT.rglob('*.csv'):
    match = re.search(r'nifty_fut_(\d{2})_(\d{2})_(\d{4})\.csv$', path.name)
    if not match:
        continue
    day = dt.date(int(match.group(3)), int(match.group(2)), int(match.group(1)))
    rows = []
    with path.open(newline='') as handle:
        for row in csv.DictReader(handle):
            if row['date'] == day.isoformat() and '09:15:00' <= row['time'] < '15:30:00':
                try:
                    rows.append(tuple(float(row[key]) for key in ('open', 'high', 'low', 'close')))
                except (ValueError, TypeError):
                    pass
    if rows:
        daily[day] = {
            'Open': rows[0][0],
            'High': max(row[1] for row in rows),
            'Low': min(row[2] for row in rows),
            'Close': rows[-1][3],
        }
weeks = defaultdict(list)
for day, values in daily.items():
    friday = day + dt.timedelta(days=(4 - day.weekday()) % 7)
    weeks[friday].append((day, values))
weekly = {}
for friday, items in weeks.items():
    items.sort()
    weekly[friday] = {
        'Open': items[0][1]['Open'],
        'High': max(values['High'] for _, values in items),
        'Low': min(values['Low'] for _, values in items),
        'Close': items[-1][1]['Close'],
    }
atr = {}
previous_close = None
previous_atr = None
for friday in sorted(weekly):
    values = weekly[friday]
    if previous_close is not None:
        true_range = max(
            values['High'] - values['Low'],
            abs(values['High'] - previous_close),
            abs(values['Low'] - previous_close),
        )
        previous_atr = true_range if previous_atr is None else previous_atr + (true_range - previous_atr) / 5
        atr[friday] = previous_atr
    previous_close = values['Close']
