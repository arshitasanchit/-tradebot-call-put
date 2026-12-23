"""exp199 — SCANNED-PAGE OCR (rapidocr+pymupdf, resume-safe per book)."""
import glob, gzip, json, os, re, sys, time
import numpy as np, pymupdf
from concurrent.futures import ThreadPoolExecutor
from rapidocr_onnxruntime import RapidOCR

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDIR = os.path.join(REPO, "harness", "data", "book_pages")
os.environ["OMP_NUM_THREADS"] = "2"

def ocr_book(slug):
    out = os.path.join(PDIR, slug + ".ocr.json.gz")
    jf = os.path.join(PDIR, slug + ".json.gz")
    d = json.load(gzip.open(jf, "rt"))
    todo = [p["page"] for p in d["page_data"] if p.get("no_text_layer")]
    if not todo:
        return slug, "no-scanned"
    if os.path.exists(out):
        have = set(json.load(gzip.open(out, "rt"))["ocr"].keys())
        todo = [p for p in todo if str(p) not in have]
        if not todo:
            return slug, "cached"
    ocr = RapidOCR()
    doc = pymupdf.open(os.path.join(REPO, "books", slug + ".pdf"))
    res = {}
    if os.path.exists(out):
        res = json.load(gzip.open(out, "rt"))["ocr"]
    t0 = time.time()
    for pgno in todo:
        pg = doc[pgno - 1]
        pix = pg.get_pixmap(dpi=150)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        if img.shape[2] == 4:
            img = img[:, :, :3]
        r, _ = ocr(img)
        txt = " / ".join(x[1] for x in (r or []))
        res[str(pgno)] = {"chars": len(txt), "text": txt[:1500]}
        if pgno % 25 == 0:
            print(f"{slug} {pgno} done ({time.time()-t0:.0f}s)", flush=True)
            with gzip.open(out, "wt") as f:
                json.dump({"ocr": res}, f)
    with gzip.open(out, "wt") as f:
        json.dump({"ocr": res}, f)
    return slug, f"{len(todo)} pages ocr'd {time.time()-t0:.0f}s"

if __name__ == "__main__":
    slugs = sys.argv[1:] or [os.path.basename(f)[:-8] for f in sorted(glob.glob(os.path.join(PDIR, "*.json.gz")))]
    with ThreadPoolExecutor(max_workers=3) as ex:
        for slug, msg in ex.map(ocr_book, slugs):
            print(f"DONE {slug}: {msg}", flush=True)
    print("OCR-ALL-DONE", flush=True)
