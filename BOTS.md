# BOTS — Multi-Tab Setup (FIXED, user order 2026-12-19)

| Bot | Kahan | Kya | Paisa |
|---|---|---|---|
| **Bot 1** | repo ROOT | SPY 0DTE options bot — Sharpe 1.67/12y, UNDEFEATED, 55.8M series, 0 beats | Asli (paper abhi, keys pending) |
| **Bot 2** | `bot2/` | India platform — Nifty/BankNifty, Angel One-style premium buying | ₹1,000-7,000 target start |

- Same machine, same repo, do tabs. Ek waqt me jo chalana ho chalao — dono independent.
- Bot 2 = Bot 1 ka poora code copy (a-to-z) + shared data (`../harness/data/`). Books duplicate nahi.
- Har bot apna STATE khud rakhta hai: Bot 1 = `harness/STATE.json`, Bot 2 = `bot2/harness/STATE.json`.
- Bot 1 ka baseline Bot 2 ke experiments se KABHI nahi chhuega.
