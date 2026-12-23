#!/usr/bin/env python3
"""Analyze every profitable trade across all backtest strategies and categorize the specific profit reason."""
import pandas as pd
import glob
import os

RESULTS = []

def analyze_kingday_cap(filepath, year):
    df = pd.read_csv(filepath)
    for _, row in df.iterrows():
        if row['net'] <= 0:
            continue
        reason = row.get('reason', 'UNKNOWN')
        price_chg = ((row['exit'] - row['entry']) / row['entry'] * 100) if row['entry'] > 0 else 0
        gap = row.get('gap', 0)
        
        if reason == 'PT':
            cat = 'PT_HIT'  # Profit target hit
        elif reason == 'EOD':
            cat = 'EOD_PROFIT'  # Held till EOD, still profit
        else:
            cat = f'PROFIT_{reason}'
        
        RESULTS.append({
            'strategy': 'PE King Day (SL cap)',
            'year': year,
            'date': row['date'],
            'gap_pct': gap,
            'entry': row['entry'],
            'exit': row['exit'],
            'exit_reason': reason,
            'price_chg_pct': price_chg,
            'net_pnl': row['net'],
            'profit_category': cat,
        })

def analyze_kingday_fixed(filepath, year):
    df = pd.read_csv(filepath)
    for _, row in df.iterrows():
        net = row.get('net', row.get('net_pnl', 0))
        if net <= 0:
            continue
        reason = row.get('reason', 'UNKNOWN')
        entry = row.get('entry', 1)
        exitp = row.get('exit', 1)
        RESULTS.append({
            'strategy': 'PE King Day (fixed)',
            'year': year,
            'date': row['date'],
            'gap_pct': row.get('gap', 0),
            'entry': entry,
            'exit': exitp,
            'exit_reason': reason,
            'price_chg_pct': ((exitp - entry) / entry * 100) if entry > 0 else 0,
            'net_pnl': net,
            'profit_category': f'FIXED_{reason}',
        })

def analyze_ce_raw(filepath, year):
    df = pd.read_csv(filepath)
    for _, row in df.iterrows():
        if row['net'] <= 0:
            continue
        entry = row['entry']
        exitp = row['exit']
        price_chg = ((exitp - entry) / entry * 100) if entry > 0 else 0
        
        if price_chg >= 100:
            cat = 'CE_RAW_MASSIVE_GAIN'  # 100%+ gain
        elif price_chg >= 50:
            cat = 'CE_RAW_BIG_GAIN'  # 50-100% gain
        elif price_chg >= 20:
            cat = 'CE_RAW_GOOD_GAIN'  # 20-50% gain
        elif price_chg >= 10:
            cat = 'CE_RAW_MODERATE_GAIN'  # 10-20% gain
        elif price_chg >= 5:
            cat = 'CE_RAW_SMALL_GAIN'  # 5-10% gain
        else:
            cat = 'CE_RAW_TINY_GAIN'  # <5% gain (costs bhi cover kiye)
        
        RESULTS.append({
            'strategy': 'CE Raw (filterless)',
            'year': year,
            'date': row['date'],
            'gap_pct': 0,
            'entry': entry,
            'exit': exitp,
            'exit_reason': 'EOD',
            'price_chg_pct': price_chg,
            'net_pnl': row['net'],
            'profit_category': cat,
        })

def analyze_ce_dir(filepath, year):
    df = pd.read_csv(filepath)
    for _, row in df.iterrows():
        if row['net'] <= 0:
            continue
        reason = row.get('reason', 'UNKNOWN')
        move_pct = row.get('move_pct', 0)
        entry = row['entry']
        exitp = row['exit']
        price_chg = ((exitp - entry) / entry * 100) if entry > 0 else 0
        
        if reason == 'PT':
            cat = 'CE_DIR_PT_HIT'
        elif reason == 'TE':
            if move_pct > 0 and price_chg > 0:
                cat = 'CE_DIR_MORNING_MOVE_HELD'  # Morning up move held
            else:
                cat = 'CE_DIR_TE_PROFIT'
        elif reason == 'EOD':
            cat = 'CE_DIR_EOD_PROFIT'
        else:
            cat = f'CE_DIR_{reason}'
        
        RESULTS.append({
            'strategy': 'CE Directional',
            'year': year,
            'date': row['date'],
            'gap_pct': move_pct,
            'entry': entry,
            'exit': exitp,
            'exit_reason': reason,
            'price_chg_pct': price_chg,
            'net_pnl': row['net'],
            'profit_category': cat,
        })

def analyze_ce_profitcond(filepath, year):
    df = pd.read_csv(filepath)
    for _, row in df.iterrows():
        if row['net'] <= 0:
            continue
        reason = row.get('reason', 'UNKNOWN')
        gap = row.get('gap', 0)
        entry = row['entry']
        exitp = row['exit']
        price_chg = ((exitp - entry) / entry * 100) if entry > 0 else 0
        
        if reason == 'PT':
            cat = 'CE_PC_PT_HIT'
        elif reason == 'TE':
            if gap > 0 and price_chg > 0:
                cat = 'CE_PC_GAP_HELD'  # Gap-up held throughout day
            else:
                cat = 'CE_PC_TE_PROFIT'
        elif reason == 'EOD':
            cat = 'CE_PC_EOD_PROFIT'
        else:
            cat = f'CE_PC_{reason}'
        
        RESULTS.append({
            'strategy': 'CE Profit Condition',
            'year': year,
            'date': row['date'],
            'gap_pct': gap,
            'entry': entry,
            'exit': exitp,
            'exit_reason': reason,
            'price_chg_pct': price_chg,
            'net_pnl': row['net'],
            'profit_category': cat,
        })

# Process all files
for filepath in sorted(glob.glob('/tmp/bot2_2017_data/*.csv')):
    fname = os.path.basename(filepath)
    
    if fname.startswith('kingday_cap_'):
        year = int(fname.split('_')[2].replace('.csv', ''))
        analyze_kingday_cap(filepath, year)
    elif fname.startswith('kingday_fixed_'):
        year = int(fname.split('_')[2].replace('.csv', ''))
        analyze_kingday_fixed(filepath, year)
    elif fname.startswith('ce_raw_'):
        year = int(fname.split('_')[2].replace('.csv', ''))
        analyze_ce_raw(filepath, year)
    elif fname.startswith('ce_dir_'):
        year = int(fname.split('_')[2].replace('.csv', ''))
        analyze_ce_dir(filepath, year)
    elif fname.startswith('ce_profitcond_'):
        year = int(fname.split('_')[2].replace('.csv', ''))
        analyze_ce_profitcond(filepath, year)

# Create summary DataFrame
df = pd.DataFrame(RESULTS)
if len(df) > 0:
    df = df.sort_values(['strategy', 'year', 'date'])
    df.to_csv('/tmp/bot2_2017_data/EVERY_PROFITABLE_TRADE_REASON.csv', index=False)
    
    print("\n" + "="*80)
    print("EVERY PROFITABLE TRADE - PROFIT REASON ANALYSIS")
    print("="*80)
    print(f"\nTotal profitable trades analyzed: {len(df)}")
    
    print("\n" + "-"*80)
    print("PROFITS BY STRATEGY:")
    print("-"*80)
    strat_summary = df.groupby('strategy').agg({
        'net_pnl': ['count', 'sum', 'mean'],
        'price_chg_pct': 'mean'
    }).round(2)
    print(strat_summary)
    
    print("\n" + "-"*80)
    print("PROFITS BY CATEGORY (ALL):")
    print("-"*80)
    cat_summary = df.groupby('profit_category').agg({
        'net_pnl': ['count', 'sum', 'mean'],
        'price_chg_pct': 'mean'
    }).round(2).sort_values(('net_pnl', 'sum'), ascending=False)
    print(cat_summary)
    
    print("\n" + "-"*80)
    print("PROFITS BY YEAR:")
    print("-"*80)
    year_summary = df.groupby('year').agg({
        'net_pnl': ['count', 'sum', 'mean']
    }).round(2)
    print(year_summary)
    
    print("\n" + "-"*80)
    print("DETAILED PROFIT REASONS BY STRATEGY:")
    print("-"*80)
    for strategy in df['strategy'].unique():
        print(f"\n{strategy}:")
        print("  " + "-"*60)
        sub = df[df['strategy'] == strategy]
        cat_counts = sub['profit_category'].value_counts()
        for cat, count in cat_counts.items():
            cat_data = sub[sub['profit_category'] == cat]
            avg_profit = cat_data['net_pnl'].mean()
            avg_chg = cat_data['price_chg_pct'].mean()
            total_profit = cat_data['net_pnl'].sum()
            print(f"  {cat}: {count} trades | total: Rs {total_profit:,.0f} | avg profit: Rs {avg_profit:.0f} | avg price chg: {avg_chg:.1f}%")
else:
    print("No profitable trades found!")
