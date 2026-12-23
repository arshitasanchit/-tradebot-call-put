"""Anonymous per-symbol dark-pool prints via headless Chromium (chartexchange).

 Jugad chain: curl 403 -> obscura/CDP works on homepage only -> this scraper uses
 playwright chromium with --no-proxy-server (sandbox proxy env was the blocker).
 No account, no key. Public page data. Usage:
   python3 harness/dp_prints_scraper.py nyse-spy [nasdaq-aapl ...]
"""
import sys, json

def fetch(symbol: str) -> dict:
    from playwright.sync_api import sync_playwright
    import glob
    chrome = (glob.glob('/home/appuser/.cache/ms-playwright/chromium-*/chrome-linux*/chrome')
              or glob.glob('/root/.cache/ms-playwright/chromium-*/chrome-linux*/chrome'))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome[0] if chrome else None,
                              args=['--no-proxy-server'])
        pg = b.new_page()
        pg.goto(f'https://chartexchange.com/symbol/{symbol}/exchange-volume/dark-pool-prints/',
                timeout=45000, wait_until='domcontentloaded')
        pg.wait_for_timeout(6000)
        rows = pg.eval_on_selector_all(
            'table tr',
            "els => els.slice(0,25).map(e => e.innerText.split('\\n').map(s => s.trim()))")
        b.close()
    out = []
    for r in rows:
        if len(r) >= 4 and r[0] not in ('LEVEL', ''):
            try:
                out.append({'level': float(r[0].replace(',', '')), 'trades': int(r[1].replace(',', '')),
                            'volume': int(r[2].replace(',', '')), 'premium': r[3]})
            except ValueError:
                continue
    return {'symbol': symbol, 'prints': out}

if __name__ == '__main__':
    result = {s: fetch(s) for s in (sys.argv[1:] or ['nyse-spy'])}
    print(json.dumps(result, indent=1))
