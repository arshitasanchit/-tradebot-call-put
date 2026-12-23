# BOT 2 — India Platform (₹1,000-7,000 start)

## Pehchan (FIXED, user order 2026-12-19)
- **Bot 1** = repo ROOT (SPY 0DTE options bot, Sharpe 1.67/12y, UNDEFEATED). Asli paisa wala.
- **Bot 2** = ye folder (`bot2/`) — India platform (Nifty/BankNifty, Angel One-style option buying, sirf premium, ₹1,000-7,000 start).
- Multi-tab setup: jab Bot 1 chalana hai Bot 1 chalao, jab Bot 2 chalana hai Bot 2 chalao. Same machine, do bhai, alag-alag.

## Kya copy hua (Bot 1 se, a-to-z code)
- `bot2/harness/` = Bot 1 ke saare 281 harness scripts (engine exp189_batch, chunkkit, saare exps) — Bot 2 ka hunting lab.
- `bot2/tradebot/` = poora engine package (SmartExit, PaperBroker, risk, strategy).
- `bot2/run.py` + `config.example.yaml` + `config.livepaper.yaml` = launcher + configs.
- **Data SHARED hai** (duplicate nahi): `../harness/data/` se read karo — India 1min data (Nifty/BankNifty 2015-2026) wahi hai. Books 1.1GB duplicate NAHI — reference ke liye root `books/` hi use karo.

## Bot 2 ka abhi ka SACH (exp424-426 reality)
- India 12y data unlocked (durable). Simple signals DEAD (0.1-0.3 bps untradable).
- SPY engine dip-buy skeleton India pe NO TRANSFER (gross negative dono eras) — India close-run bounce absent.
- India stream ka asli unlock abhi bhi khula: options-premium-level data chahiye ya bilkul naya architecture idea. Koi bhi "India me paisa banega" dawa = fantasy jab tak proof na mile.

## Rules (Bot 1 jaisi hi)
- SACH-only, chunkkit STATE-CARRY har parallel backtest me, MAHA-SEEKH ledger, HINGLISH chhote answers.
- Bot 2 ke results Bot 2 ke hi STATE me likho — Bot 1 ka baseline UNTOUCHED rehna chahiye.
