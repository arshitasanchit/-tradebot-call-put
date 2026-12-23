"""exp198 — BOOK PAGE-LEVEL READER (user order: har book har page, kuch nahi chhorna).

Har PDF ka har page: text extract, headings/chapters detect, rule-sentences,
numbers, figure/image detection, candle/chart/table keyword hits.
Output (staged): harness/data/book_pages/<slug>.json.gz per book
                 + master CSV + master Markdown table.
Scanned-page honest flag: page_chars < 40 = no-text-layer (OCR pending).
"""
import csv, glob, gzip, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pypdf import PdfReader

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(REPO, "harness", "data", "book_pages")
os.makedirs(OUTDIR, exist_ok=True)

RULE_PAT = re.compile(
    r"(?:should|must|never|always|only if|if .{3,60}(?:then|enter|exit|buy|sell|avoid)|"
    r"rule|confirm|invalidat|stop.?loss|target|risk|at least|no more than|do not|don't)",
    re.I)
NUM_PAT = re.compile(r"\b\d+(?:\.\d+)?\s?(?:%|percent|points?|rs|rupees|dollars?|:1|times|x)\b", re.I)
CANDLE_PAT = re.compile(r"(doji|hammer|marubozu|engulf|harami|star|tweezer|candle|wick|shadow|body)", re.I)
CHART_PAT = re.compile(r"(chart|trend ?line|support|resistance|pattern|breakout|breakdown|gap|volume|"
                       r"head and shoulders|double (?:top|bottom)|triangle|wedge|flag|channel|pivot)", re.I)
TABLE_HINT = re.compile(r"(?:\s\d+(?:\.\d+)?\s){3,}|(?:\s\|\s){2,}", re.I)

HEADING_PAT = re.compile(r"^(?:chapter\s+\d+|CHAPITER|part\s+[ivx\d]+|appendix|([A-Z][A-Z0-9 ,:&'\-]{6,80}))\s*$", re.M)


def page_entry(reader, i):
    try:
        pg = reader.pages[i]
        txt = (pg.extract_text() or "").strip()
    except Exception as ex:
        txt = ""
        err = str(ex)[:80]
    else:
        err = ""
    n_img = 0
    try:
        xo = pg.get("/Resources", {}).get("/XObject", {})
        if xo:
            n_img = sum(1 for k in xo.keys())
    except Exception:
        pass
    e = {"page": i + 1, "chars": len(txt), "images": n_img}
    if err:
        e["err"] = err
    if len(txt) >= 40:
        heads = [h.strip() for h in HEADING_PAT.findall(txt) if isinstance(h, str) and h.strip()]
        if not heads:
            heads = [h.strip() for h in HEADING_PAT.findall("chapter " + txt.lower() if False else txt)]
        sentences = re.split(r"(?<=[.!?])\s+", txt.replace("\n", " "))
        rules = [s.strip()[:220] for s in sentences if RULE_PAT.search(s)][:6]
        nums = list({m.group(0).strip() for m in NUM_PAT.finditer(txt)})[:10]
        e.update({
            "heading": (heads[0][:90] if heads else ""),
            "rules": rules,
            "numbers": nums,
            "candles": 1 if CANDLE_PAT.search(txt) else 0,
            "chart_terms": 1 if CHART_PAT.search(txt) else 0,
            "table_like": 1 if TABLE_HINT.search(txt) else 0,
        })
    else:
        e["no_text_layer"] = True
    return e


def read_book(pdf_path):
    slug = os.path.basename(pdf_path).replace(".pdf", "")
    out = os.path.join(OUTDIR, slug + ".json.gz")
    if os.path.exists(out):
        return slug, "cached"
    t0 = time.time()
    try:
        reader = PdfReader(pdf_path)
        n = len(reader.pages)
    except Exception as ex:
        return slug, f"FAIL open: {str(ex)[:60]}"
    pages = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for e in ex.map(lambda i: page_entry(reader, i), range(n)):
            pages.append(e)
    tot_chars = sum(p["chars"] for p in pages)
    no_text = sum(1 for p in pages if p.get("no_text_layer"))
    doc = {"book": slug, "pdf": os.path.basename(pdf_path), "pages": n,
           "tot_chars": tot_chars, "no_text_layer_pages": no_text,
           "images_total": sum(p["images"] for p in pages), "page_data": pages}
    with gzip.open(out, "wt") as f:
        json.dump(doc, f)
    return slug, f"{n}p {tot_chars}c no-text:{no_text} img:{doc['images_total']} {time.time()-t0:.0f}s"


if __name__ == "__main__":
    pdfs = sorted(glob.glob(os.path.join(REPO, "books", "*.pdf")))
    print(f"{len(pdfs)} books", flush=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        for slug, msg in ex.map(read_book, pdfs):
            print(f"{slug}: {msg}", flush=True)
    print("ALL-DONE", flush=True)
