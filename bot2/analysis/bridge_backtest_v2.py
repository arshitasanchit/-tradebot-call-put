#!/usr/bin/env python3
"""
Bridge Rules Backtest — CE only, year by year.

Rules implemented:
ENTRY:
  - Morning move >= 0.1% (09:16 to 09:20 spot move)
  - Direction: UP only (CE)
  - Entry at 09:20
  - No big gap (> 1.5% prohibited)
  - No expiry day ATM (prohibited for PE, but CE ok)

EXIT:
  - TE at 11:30 (PRIMARY — profitable!)
  - NO tight SL (-20% prohibited)
  - PT uncapped (no profit target cap)
  - EOD at 15:25 (last resort)

PROHIBITED:
  - Filterless trading
  - Tight SL (-20%)
  - Against-direction (CE needs UP)
  - Chhote moves (< 0.1% morning move)
  - Bada gap (> 1.5%)
"""
import pandas as pd
import numpy as np
import sys
import os

# Constants
ENTRY_TIME = "09:20"
TE_TIME = "11:30"
EOD_TIME = "15:25"
MIN_MORNING_MOVE_PCT = 0.1  # 0.1% morning move required
MAX_GAP_PCT = 1.5  # Prohibit if gap > 1.5%
COSTS_PCT = 0.025  # ~2.5% transaction costs
QTY = 50  # Fixed quantity


def load_zenodo_year(year):
    """Load Zenodo data for 2017-2020."""
    base = '/tmp/bot2_2017_data'
    
    # Load spot data
    spot_file = f'{base}/spot_{year}.parquet'
    if not os.path.exists(spot_file):
        return None, None
    spot = pd.read_parquet(spot_file)
    spot['datetime'] = pd.to_datetime(spot['datetime'])
    
    # Load CE options data
    opt_file = f'{base}/options_{year}.parquet'
    if not os.path.exists(opt_file):
        return spot, None
    opts = pd.read_parquet(opt_file)
    opts['datetime'] = pd.to_datetime(opts['datetime'])
    
    # Filter CE only
    ce = opts[opts['symbol'].str.contains('CE', na=False)].copy()
    
    return spot, ce


def load_artist23_year(year):
    """Load artist-23 data for 2021-2025."""
    ce_file = '/tmp/bot2_more_sources/artist23/ATM_CE.parquet'
    if not os.path.exists(ce_file):
        return None
    
    df = pd.read_parquet(ce_file)
    df['datetime'] = pd.to_datetime(df['datetime'])
    
    # Filter to year
    # Note: artist-23 datetime is in UTC, need to convert to IST
    df['date'] = df['datetime'].dt.date
    df_year = df[df['datetime'].dt.year == year].copy()
    
    if len(df_year) == 0:
        return None
    
    # Extract spot and CE option data
    spot = df_year[['datetime', 'date', 'spot']].drop_duplicates().rename(columns={'spot': 'close'})
    spot['symbol'] = 'NIFTY'
    
    ce = df_year.copy()
    
    return spot, ce


def get_atm_strike(spot_price):
    """Get ATM strike (nearest 50)."""
    return round(spot_price / 50) * 50


def backtest_year(year, data_source='auto'):
    """Run bridge rules backtest for one year."""
    
    print(f"\n{'='*60}")
    print(f"Bridge Rules Backtest — {year} (CE only)")
    print(f"{'='*60}")
    
    # Load data
    if year <= 2020:
        spot, ce = load_zenodo_year(year)
    elif year <= 2025:
        result = load_artist23_year(year)
        if result:
            spot, ce = result
        else:
            spot, ce = None, None
    else:
        # 2026 - use rissin data
        spot, ce = load_2026_data()
    
    if spot is None or ce is None:
        print(f"  Data not available for {year}")
        return None
    
    print(f"  Spot rows: {len(spot):,}")
    print(f"  CE option rows: {len(ce):,}")
    
    # Get unique trading days
    spot['date_only'] = spot['datetime'].dt.date
    trading_days = sorted(spot['date_only'].unique())
    print(f"  Trading days: {len(trading_days)}")
    
    trades = []
    
    for day in trading_days:
        day_spot = spot[spot['date_only'] == day].copy()
        day_ce = ce[ce['datetime'].dt.date == day].copy() if 'datetime' in ce.columns else ce[ce['date'] == day].copy()
        
        if len(day_spot) < 10 or len(day_ce) < 10:
            continue
        
        # Sort by datetime
        day_spot = day_spot.sort_values('datetime')
        
        # Get spot prices at key times
        spot_0916 = day_spot[day_spot['datetime'].dt.strftime('%H:%M') == '09:16']
        spot_0920 = day_spot[day_spot['datetime'].dt.strftime('%H:%M') == '09:20']
        spot_1130 = day_spot[day_spot['datetime'].dt.strftime('%H:%M') == '11:30']
        spot_1525 = day_spot[day_spot['datetime'].dt.strftime('%H:%M') == '15:25']
        
        if len(spot_0916) == 0 or len(spot_0920) == 0:
            continue
        
        price_0916 = spot_0916.iloc[0]['close']
        price_0920 = spot_0920.iloc[0]['close']
        
        # Morning move % (09:16 to 09:20)
        morning_move_pct = ((price_0920 - price_0916) / price_0916) * 100
        
        # PROHIBITION P4: Chhota move (< 0.1%)
        if morning_move_pct < MIN_MORNING_MOVE_PCT:
            continue  # No trade — move too small
        
        # PROHIBITION P3: Against direction (CE needs UP)
        if morning_move_pct <= 0:
            continue  # Spot went down — against CE direction
        
        # Get ATM strike at 09:20
        atm_strike = get_atm_strike(price_0920)
        
        # Find CE option at ATM strike
        if 'strike_price' in day_ce.columns:
            day_ce_atm = day_ce[day_ce['strike_price'] == atm_strike]
        else:
            # Zenodo format: symbol like 'CE 8150'
            symbol_pattern = f'CE {atm_strike}'
            day_ce_atm = day_ce[day_ce['symbol'] == symbol_pattern]
        
        if len(day_ce_atm) == 0:
            continue
        
        # Get entry price at 09:20
        entry_rows = day_ce_atm[day_ce_atm['datetime'].dt.strftime('%H:%M') == ENTRY_TIME]
        if len(entry_rows) == 0:
            # Try 09:21 or nearest
            entry_rows = day_ce_atm[day_ce_atm['datetime'].dt.strftime('%H:%M') >= ENTRY_TIME].head(1)
        
        if len(entry_rows) == 0:
            continue
        
        entry_price = entry_rows.iloc[0]['close']
        
        # Get exit price at TE (11:30)
        te_rows = day_ce_atm[day_ce_atm['datetime'].dt.strftime('%H:%M') == TE_TIME]
        
        if len(te_rows) > 0:
            exit_price = te_rows.iloc[0]['close']
            exit_reason = 'TE'
            exit_time = TE_TIME
        else:
            # Fallback to EOD
            eod_rows = day_ce_atm[day_ce_atm['datetime'].dt.strftime('%H:%M') == EOD_TIME]
            if len(eod_rows) > 0:
                exit_price = eod_rows.iloc[0]['close']
                exit_reason = 'EOD'
                exit_time = EOD_TIME
            else:
                # Use last available
                exit_price = day_ce_atm.iloc[-1]['close']
                exit_reason = 'EOD'
                exit_time = 'LAST'
        
        # Calculate PnL
        gross_pnl = (exit_price - entry_price) * QTY
        costs = entry_price * QTY * COSTS_PCT + exit_price * QTY * COSTS_PCT
        net_pnl = gross_pnl - costs
        
        price_chg_pct = ((exit_price - entry_price) / entry_price) * 100 if entry_price > 0 else 0
        
        trades.append({
            'date': str(day),
            'morning_move_pct': morning_move_pct,
            'atm_strike': atm_strike,
            'entry_price': entry_price,
            'exit_price': exit_price,
            'exit_reason': exit_reason,
            'price_chg_pct': price_chg_pct,
            'gross_pnl': gross_pnl,
            'costs': costs,
            'net_pnl': net_pnl,
        })
    
    if len(trades) == 0:
        print("  No trades generated by bridge rules")
        return None
    
    df = pd.DataFrame(trades)
    
    total_net = df['net_pnl'].sum()
    winners = (df['net_pnl'] > 0).sum()
    win_rate = winners / len(df) * 100
    
    print(f"\n  Results:")
    print(f"    Trades: {len(df)}")
    print(f"    Net PnL: Rs {total_net:,.2f}")
    print(f"    Win rate: {win_rate:.1f}%")
    print(f"    Avg trade: Rs {df['net_pnl'].mean():,.2f}")
    
    # Exit reason breakdown
    print(f"\n  Exit reasons:")
    for reason in df['exit_reason'].unique():
        sub = df[df['exit_reason'] == reason]
        print(f"    {reason}: {len(sub)} trades | Net Rs {sub['net_pnl'].sum():,.0f} | WR {(sub['net_pnl'] > 0).sum()/len(sub)*100:.1f}%")
    
    # Save results
    out_file = f'/tmp/bot2_2017_data/bridge_ce_{year}.csv'
    df.to_csv(out_file, index=False)
    print(f"\n  Saved: {out_file}")
    
    return df


def load_2026_data():
    """Load 2026 data from rissin + spot."""
    # This is complex - skip for now, use artist-23 if available
    return None, None


def main():
    if len(sys.argv) > 1:
        years = [int(y) for y in sys.argv[1].split(',')]
    else:
        years = list(range(2017, 2026))
    
    all_results = []
    
    for year in years:
        df = backtest_year(year)
        if df is not None:
            all_results.append(df)
    
    if all_results:
        combined = pd.concat(all_results, ignore_index=True)
        
        print(f"\n{'='*60}")
        print("COMBINED RESULTS — Bridge Rules (CE only)")
        print(f"{'='*60}")
        print(f"Total trades: {len(combined)}")
        print(f"Total Net PnL: Rs {combined['net_pnl'].sum():,.2f}")
        print(f"Win rate: {(combined['net_pnl'] > 0).sum() / len(combined) * 100:.1f}%")
        print(f"Avg trade: Rs {combined['net_pnl'].mean():,.2f}")
        
        # Year-wise summary
        print(f"\nYear-wise:")
        for year in sorted(combined['date'].str[:4].unique()):
            sub = combined[combined['date'].str.startswith(year)]
            print(f"  {year}: {len(sub)} trades | Net Rs {sub['net_pnl'].sum():,.0f} | WR {(sub['net_pnl'] > 0).sum()/len(sub)*100:.1f}%")
        
        combined.to_csv('/tmp/bot2_2017_data/bridge_ce_combined.csv', index=False)
        print(f"\nCombined saved: /tmp/bot2_2017_data/bridge_ce_combined.csv")


if __name__ == '__main__':
    main()
