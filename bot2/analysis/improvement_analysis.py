#!/usr/bin/env python3
import pandas as pd
import glob

# Load all TE trades
dir_files = sorted(glob.glob('/tmp/bot2_2017_data/ce_dir_*.csv'))
dir_df = pd.concat([pd.read_csv(f) for f in dir_files], ignore_index=True)
pc_files = sorted(glob.glob('/tmp/bot2_2017_data/ce_profitcond_*.csv'))
pc_df = pd.concat([pd.read_csv(f) for f in pc_files], ignore_index=True)

# Combine TE trades
dir_te = dir_df[dir_df.reason == 'TE'].copy()
pc_te = pc_df[pc_df.reason == 'TE'].copy()

print('='*80)
print('BASELINE ANALYSIS — TE trades only')
print('='*80)

combined = pd.concat([dir_te, pc_te], ignore_index=True)
print(f'Total TE trades: {len(combined)}')
print(f'Total Net: Rs {combined.net.sum():,.0f}')
print(f'Win Rate: {(combined.net > 0).sum()/len(combined)*100:.1f}%')
print()

print('='*80)
print('MOVE_PCT / GAP THRESHOLD OPTIMIZATION')
print('='*80)

print()
print('CE Directional — move_pct threshold test:')
for threshold in [0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5]:
    sub = dir_te[dir_te.move_pct >= threshold]
    if len(sub) == 0:
        continue
    wr = (sub.net > 0).sum() / len(sub) * 100
    net = sub.net.sum()
    print(f'  move_pct >= {threshold:.2f}: {len(sub)} trades | Net Rs {net:,.0f} | WR {wr:.1f}%')

print()
print('CE Profit Cond — gap threshold test:')
for threshold in [0.5, 0.7, 1.0, 1.2, 1.5]:
    sub = pc_te[pc_te.gap >= threshold]
    if len(sub) == 0:
        continue
    wr = (sub.net > 0).sum() / len(sub) * 100
    net = sub.net.sum()
    print(f'  gap >= {threshold:.1f}%: {len(sub)} trades | Net Rs {net:,.0f} | WR {wr:.1f}%')

print()
print('='*80)
print('WEAK YEARS ANALYSIS (2024, 2025)')
print('='*80)

for year in [2024, 2025]:
    sub = combined[combined.year == year]
    print(f'\n{year}:')
    print(f'  Total trades: {len(sub)}')
    print(f'  Net: Rs {sub.net.sum():,.0f}')
    print(f'  WR: {(sub.net > 0).sum()/len(sub)*100:.1f}%')
    if 'move_pct' in sub.columns:
        print(f'  Avg move_pct: {sub.move_pct.mean():.3f}')
    else:
        print(f'  Avg gap: {sub.gap.mean():.3f}')
    
    print(f'  Exit reasons:')
    for reason in sub.reason.unique():
        r_sub = sub[sub.reason == reason]
        print(f'    {reason}: {len(r_sub)} trades | Net Rs {r_sub.net.sum():,.0f}')

print()
print('='*80)
print('PROFIT vs LOSS TRADE CHARACTERISTICS')
print('='*80)

winners = combined[combined.net > 0]
losers = combined[combined.net <= 0]

print(f'Winners: {len(winners)} trades')
if 'move_pct' in winners.columns:
    print(f'  Avg move_pct: {winners.move_pct.mean():.3f}')
else:
    print(f'  Avg gap: {winners.gap.mean():.3f}')
print(f'  Avg net: Rs {winners.net.mean():,.0f}')
print()
print(f'Losers: {len(losers)} trades')
if 'move_pct' in losers.columns:
    print(f'  Avg move_pct: {losers.move_pct.mean():.3f}')
else:
    print(f'  Avg gap: {losers.gap.mean():.3f}')
print(f'  Avg net: Rs {losers.net.mean():,.0f}')

print()
print('='*80)
print('IMPROVEMENT HYPOTHESIS')
print('='*80)
print()

if 'move_pct' in combined.columns:
    print(f'Winners avg move_pct: {winners.move_pct.mean():.3f}')
    print(f'Losers avg move_pct:  {losers.move_pct.mean():.3f}')
    print(f'Difference: {winners.move_pct.mean() - losers.move_pct.mean():.3f}')
else:
    print(f'Winners avg gap: {winners.gap.mean():.3f}')
    print(f'Losers avg gap:  {losers.gap.mean():.3f}')
    print(f'Difference: {winners.gap.mean() - losers.gap.mean():.3f}')
