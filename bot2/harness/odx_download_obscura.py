from playwright.sync_api import sync_playwright
import time, os, re, json, base64, html as H

DLDIR = '/tmp/odx_eod2'
os.makedirs(DLDIR, exist_ok=True)

JS_START = """
async (u) => {
  const r = await fetch(u);
  if (!r.ok) return {err: 'HTTP ' + r.status};
  const ct = r.headers.get('content-type') || '';
  if (ct.includes('html')) { const t = await r.text(); return {err: 'HTML', head: t.slice(0,150)}; }
  const blob = await r.blob();
  window.__blob = blob;
  return {ct: ct, size: blob.size};
}
"""
JS_CHUNK = """
async (o) => {
  const CH = 4194304;
  const blob = window.__blob;
  const part = blob.slice(o, Math.min(o + CH, blob.size));
  const buf = await part.arrayBuffer();
  const u = new Uint8Array(buf);
  let s = '';
  for (let i = 0; i < u.length; i += 0x8000) {
    s += String.fromCharCode.apply(null, u.subarray(i, Math.min(i + 0x8000, u.length)));
  }
  return btoa(s);
}
"""

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp('http://127.0.0.1:9222')
    ctx = browser.contexts[0]
    page = ctx.pages[0] if ctx.pages else ctx.new_page()

    page.goto('https://www.optionsdx.com/cart/?cb=%d' % int(time.time()*1000), timeout=90000, wait_until='domcontentloaded')
    page.wait_for_timeout(2500)
    n = len(page.query_selector_all('.woocommerce-cart-form__cart-item'))
    print('cart items:', n, flush=True)
    if n < 7:
        for y in range(2016, 2024):
            page.goto('https://www.optionsdx.com/product/spy-option-chains/?v=%d' % y, timeout=90000, wait_until='domcontentloaded')
            page.wait_for_timeout(1000)
            page.select_option('select[name="attribute_year"]', str(y)); page.wait_for_timeout(700)
            page.select_option('select[name="attribute_quote-frequency"]', 'End of Day'); page.wait_for_timeout(1100)
            btn = page.query_selector('form.cart button[type="submit"]')
            if btn: btn.click()
            page.wait_for_timeout(1800)

    html = None
    for attempt in range(15):
        page.goto('https://www.optionsdx.com/checkout/?oc=%d' % int(time.time()*1000), timeout=90000, wait_until='domcontentloaded')
        page.wait_for_timeout(2500)
        items = page.query_selector_all('.woocommerce-checkout-review-order-table .cart_item')
        print('checkout att', attempt, 'items:', len(items), flush=True)
        if len(items) > 0:
            page.fill('#billing_first_name', 'Sandbox')
            page.fill('#billing_last_name', 'Research')
            page.fill('#billing_email', 'sandbox.research7@example.com')
            try: page.check('#terms')
            except Exception: page.evaluate("var e=document.getElementById('terms'); if(e) e.checked=true")
            page.wait_for_timeout(1200)
            page.query_selector('#place_order').click()
            for w in range(25):
                page.wait_for_timeout(1500)
                if 'order-received' in page.url: break
            print('ORDER URL:', page.url[:130], flush=True)
            html = page.content()
            break
    if not html or 'order-received' not in page.url:
        print('ORDER FAILED', flush=True); browser.close(); raise SystemExit(1)

    pat = re.compile(r'<a[^>]+href="(https://www\.optionsdx\.com/\?download_file=[^"]+)"[^>]*>(.*?)</a>', re.S)
    seen = {}
    for url, label in pat.findall(html):
        label = re.sub(r'<[^>]+>',' ',label); label = re.sub(r'\s+',' ',H.unescape(label)).strip()
        if label not in seen: seen[label] = H.unescape(url)
    print('files:', len(seen), flush=True)
    json.dump(seen, open('/tmp/odx_dlF3.json','w'))

    fp = ctx.new_page()
    fp.goto('about:blank')

    results = {}
    for label, url in seen.items():
        out = os.path.join(DLDIR, '%s.7z' % label)
        if os.path.exists(out) and os.path.getsize(out) > 100000:
            results[label] = 'cached'; continue
        got = False
        for att in range(3):
            try:
                res = fp.evaluate(JS_START, url)
                if 'err' in res:
                    print(label, 'ERR:', res.get('err'), res.get('head',''), flush=True)
                    results[label] = 'ERR ' + str(res.get('err'))
                    break
                total = res['size']; off = 0
                chunks = []
                while off < total:
                    b64 = fp.evaluate(JS_CHUNK, off)
                    chunks.append(base64.b64decode(b64))
                    off += 4194304
                data = b''.join(chunks)
                open(out, 'wb').write(data)
                print(label, 'SAVED', total//1024, 'KB ct:', res['ct'], flush=True)
                results[label] = 'OK %dKB' % (total//1024)
                got = True
                break
            except Exception as e:
                print(label, 'att', att, 'EXC:', str(e)[:120], flush=True)
                time.sleep(4)
                try: fp.goto('about:blank')
                except Exception: fp = ctx.new_page(); fp.goto('about:blank')
        if not got and label not in results:
            results[label] = 'FAILED'
    print(json.dumps(results, indent=1), flush=True)
    browser.close()
print('ALL-FETCH3-DONE', flush=True)
