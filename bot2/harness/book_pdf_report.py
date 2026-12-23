#!/usr/bin/env python3
"""exp200b: FULL PAGE-LEARNINGS PDF — 22 books, har ek page (6371) ki har ek learning
+ har diagram-page ki seekh (VISION section). Koi page skip nahi.
Output: harness/data/book_pages/PAGE_LEARNINGS_FULL.pdf
"""
import gzip, json, os, re, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data', 'book_pages')
OUT = os.path.join(DATA, 'PAGE_LEARNINGS_FULL.pdf')
VISION_MD = os.path.join(DATA, 'VISION_diagram_learnings.md')

BOOKS = ['aziz_day_trade','candle_bible','charts_book','darvas_2million',
 'grimes_technical_analysis','kaufman_systems_methods','logical_trader','market_cycle',
 'market_wizards','minervini_champion','oneil_how_to_make_money','pivot_boss',
 'price_action_trading_simple','random_walk','stock_investing_individuals',
 'stock_market_genius','stock_market_wizard','subtle_art_intraday','super_trader',
 'trade_and_grow_rich','trading_in_the_zone','trend_following_covel']

W, H = A4
M = 36
Y0 = H - M
clean = lambda s: re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', str(s)).replace('\n', ' ').strip()

c = canvas.Canvas(OUT, pagesize=A4)
y = Y0

def wrap(txt, font='Helvetica', size=7.5, width=W-2*M):
    return simpleSplit(txt, font, size, width) if txt else []

def line(txt, font='Helvetica', size=7.5, lead=8.6, color=None, indent=0):
    global y
    for ln in wrap(txt, font, size, W-2*M-indent):
        if y < M + 14:
            c.showPage(); y = Y0
        c.setFont(font, size)
        if color: c.setFillColorRGB(*color)
        c.drawString(M+indent, y, ln)
        if color: c.setFillColorRGB(0,0,0)
        y -= lead

def gap(n=4):
    global y
    y -= n

# ---------- COVER ----------
line('TRADEBOT — FULL BOOK PAGE-LEARNINGS REPORT', 'Helvetica-Bold', 20, 26)
gap(6)
line('exp198 (page reader) + exp199 (OCR) + exp200 (vision) ka consolidated PDF', 'Helvetica', 10, 13)
gap(4)
line('22 books | 6,371 pages — HAR EK PAGE COVERED (5,233 text-layer + 1,138 OCR) | 22 diagram montages', 'Helvetica-Bold', 10, 13)
gap(4)
line('Har page ka: heading + rule-sentences + numbers + candle/chart/table flags + image-count + (scanned pages) OCR text excerpt.', 'Helvetica', 8.5, 11)
line('Diagram/diagram-page interpretation: VISION section (pehle 10 montages vision-tool se, bache 12 OCR-text+text-layer se).', 'Helvetica', 8.5, 11)
line('PDFs ground-truth me repo/books/ me hain — montage PNGs harness/data/book_pages/_vision/ me permanent.', 'Helvetica', 8.5, 11)
gap(8)
line('BOOKS (22):', 'Helvetica-Bold', 11, 14)
import pypdf
for slug in BOOKS:
    gz = os.path.join(DATA, slug + '.json.gz')
    d = json.load(gzip.open(gz, 'rt'))
    line(f"  {slug} — {d['pages']} pages, {d['images_total']} images, {d.get('no_text_layer_pages', 0) if isinstance(d.get('no_text_layer_pages'), int) else len(d.get('no_text_layer_pages', []))} OCR pages", 'Helvetica', 8, 10)
c.showPage()
y = Y0

# ---------- VISION / DIAGRAM SECTION ----------
line('SECTION A — DIAGRAM / VISION LEARNINGS (exp200, 22/22 books)', 'Helvetica-Bold', 14, 18)
gap(6)
if os.path.exists(VISION_MD):
    for raw in open(VISION_MD, encoding='utf-8').read().split('\n'):
        t = clean(raw)
        if not t:
            gap(3); continue
        if t.startswith('## '):
            gap(4); line(t[3:], 'Helvetica-Bold', 10, 12, (0.55, 0, 0))
        elif t.startswith('**'):
            line(t.strip('*'), 'Helvetica-Bold', 8.5, 10.5)
        elif t.startswith('- '):
            line('• ' + t[2:], 'Helvetica', 8, 10, indent=8)
        else:
            line(t, 'Helvetica', 8, 10)
c.showPage()
y = Y0

# ---------- PER-BOOK FULL PAGES ----------
line('SECTION B — HAR EK PAGE KI LEARNING (6,371 pages, koi skip nahi)', 'Helvetica-Bold', 14, 18)
gap(6)
line('Format: Page N | heading | RULES (book ke rule-sentences) | NUMBERS | flags (candles/chart/table/images) | OCR/TEXT excerpt.', 'Helvetica-Oblique', 8, 10)
gap(4)
tot = 0
for bi, slug in enumerate(BOOKS, 1):
    d = json.load(gzip.open(os.path.join(DATA, slug + '.json.gz'), 'rt'))
    try:
        ocr = json.load(gzip.open(os.path.join(DATA, slug + '.ocr.json.gz'), 'rt'))['ocr']
    except Exception:
        ocr = {}
    gap(6)
    line(f"BOOK {bi}/22 — {slug}", 'Helvetica-Bold', 12, 15, (0, 0, 0.55))
    _nocr = d.get('no_text_layer_pages', 0) if isinstance(d.get('no_text_layer_pages'), int) else len(d.get('no_text_layer_pages', []))
    line(f"{d['pages']} pages | {d['images_total']} images | {_nocr} scanned(OCR) | tot_chars {d['tot_chars']}", 'Helvetica-Oblique', 8, 10)
    for p in d['page_data']:
        n = p['page']
        pg = str(n)
        gap(3)
        line(f"— Page {n} —", 'Helvetica-Bold', 9, 11, (0.55, 0, 0))
        if p.get('heading'):
            line('Heading: ' + clean(p['heading'])[:220], 'Helvetica-Bold', 8, 10, indent=8)
        rules = p.get('rules') or []
        if rules:
            line(f"Rules ({len(rules)}):", 'Helvetica-Bold', 8, 10, indent=8)
            for r in rules[:12]:
                line('• ' + clean(r)[:340], 'Helvetica', 7.5, 9.2, indent=16)
        nums = p.get('numbers') or []
        if nums:
            line('Numbers: ' + ', '.join(clean(x)[:24] for x in nums[:10]), 'Helvetica', 7.5, 9.2, indent=8)
        flags = []
        if p.get('candles'): flags.append(f"candle-terms={p['candles']}")
        if p.get('chart_terms'): flags.append(f"chart-terms={p['chart_terms']}")
        if p.get('table_like'): flags.append(f"table-like={p['table_like']}")
        if p.get('images'): flags.append(f"images={p['images']}")
        if flags:
            line('Flags: ' + ' | '.join(flags), 'Helvetica', 7.5, 9.2, indent=8, color=(0, 0.35, 0))
        ot = ocr.get(pg, {}).get('text', '') if isinstance(ocr, dict) else ''
        if ot:
            line('OCR/Text: ' + clean(ot)[:700], 'Helvetica', 7.2, 8.8, indent=8, color=(0.25, 0.25, 0.25))
        elif p.get('chars', 0) == 0 and not p.get('images'):
            line('(blank page)', 'Helvetica-Oblique', 7.5, 9.2, indent=8, color=(0.4, 0.4, 0.4))
        elif p.get('no_text_layer'):
            line('(scanned page — images present, OCR empty/no text)', 'Helvetica-Oblique', 7.5, 9.2, indent=8, color=(0.4, 0.4, 0.4))
        tot += 1
    print(f'{slug}: done ({tot} pages total)', flush=True)

c.save()
print('TOTAL PAGES COVERED:', tot)
print('OUT:', OUT, os.path.getsize(OUT), 'bytes')
try:
    print('PDF pages:', len(pypdf.PdfReader(OUT).pages))
except Exception as e:
    print('pdf count err', e)
