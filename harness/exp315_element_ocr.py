"""exp315 OCR stage v2: structure-crop OCR (text books) + full-page OCR (scan books).
- vector structures (bars/table_grid/diagram/chart_axes) -> crop render per cluster (dpi 170)
- raster-only fig pages (scans) -> full page at dpi 130
Usage: python3 harness/exp315_element_ocr.py <stem> [--all] [--full]
--all: every page full-page (scan books). --full: force full-page render on fig pages.
"""
import sys, os, json, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import pymupdf
import numpy as np

T0 = time.time()
BUDGET = int(os.environ.get("EXP315_BUDGET", "240"))
STATE_DIR = "/tmp/viz315"

stem = sys.argv[1]
all_pages = "--all" in sys.argv
force_full = "--full" in sys.argv
st_path = f"{STATE_DIR}/census_{stem}.json"
ocr_state_path = f"{STATE_DIR}/ocr_{stem}.json"
st = json.load(open(st_path))
pages = st["pages"]
targets = [e for e in pages if all_pages or e.get("fig_page")]
total_t = len(targets)

ost = json.load(open(ocr_state_path)) if os.path.exists(ocr_state_path) else {
    "stem": stem, "mode": "all" if all_pages else "fig", "done": [], "ocr": {}}
if force_full:
    ost["mode"] = "full"
done = set(ost["done"])
todo = [e["p"] for e in targets if e["p"] not in done]
if not todo:
    print(f"{stem}: OCR already complete {len(done)}/{total_t}")
    sys.exit(0)

from rapidocr_onnxruntime import RapidOCR
ocr = RapidOCR()
doc = pymupdf.open(f"books/{stem}.pdf")
pmap = {e["p"]: e for e in targets}
STRUCT_PAD = 15.0
HAS_FULLTEXT = os.path.exists(f"books/{stem}_fulltext.txt") and os.path.getsize(f"books/{stem}_fulltext.txt") > 200000


def _run(arr):
    r, _ = ocr(arr)
    return " | ".join(x[1] for x in (r or []))[:1500]


for p in todo:
    e = pmap[p]
    txts = []
    try:
        pg = doc[p - 1]
        structs = e.get("structures", []) or []
        page_area = pg.rect.width * pg.rect.height
        real = [s for s in structs
                if (s["bbox"][2] - s["bbox"][0]) * (s["bbox"][3] - s["bbox"][1]) <= 0.9 * page_area]
        structs = real
        raster_only = e.get("raster", 0) > 0 and not structs
        frame_only = not structs and e.get("raster", 0) == 0
        if raster_only and HAS_FULLTEXT and not force_full:
            ost["ocr"][str(p)] = "COVERED_BY_FULLTEXT (page raster; page-text in books/%s_fulltext.txt)" % stem
        elif frame_only and HAS_FULLTEXT and not force_full:
            ost["ocr"][str(p)] = "COVERED_BY_FULLTEXT (page-frame vector only; page-text in fulltext)"
        elif ost["mode"] in ("all", "full") or raster_only or frame_only or force_full:
            dpi = 130 if (e.get("raster", 0) > 0) else 170
            pix = pg.get_pixmap(dpi=dpi)
            arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
            if pix.n == 4:
                arr = arr[:, :, :3]
            txts.append(_run(arr))
        else:
            pw, ph = pg.rect.width, pg.rect.height
            for s in structs:
                b = s["bbox"]
                clip = pymupdf.Rect(max(0, b[0] - STRUCT_PAD), max(0, b[1] - STRUCT_PAD),
                                    min(pw, b[2] + STRUCT_PAD), min(ph, b[3] + STRUCT_PAD))
                pix = pg.get_pixmap(dpi=170, clip=clip)
                arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
                if pix.n == 4:
                    arr = arr[:, :, :3]
                txts.append(_run(arr))
            if not txts:
                pix = pg.get_pixmap(dpi=130)
                arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
                if pix.n == 4:
                    arr = arr[:, :, :3]
                txts.append(_run(arr))
        ost["ocr"][str(p)] = " /// ".join(t for t in txts if t)[:1500]
    except Exception as ex:
        ost["ocr"][str(p)] = f"ERR {ex}"
    ost["done"].append(p)
    if len(ost["done"]) % 20 == 0 or p == todo[-1]:
        json.dump(ost, open(ocr_state_path, "w"))
        print(f"{stem}: OCR {len(ost['done'])}/{total_t}", flush=True)
    if time.time() - T0 > BUDGET:
        break
json.dump(ost, open(ocr_state_path, "w"))
print(f"{stem}: OCR STOP {len(ost['done'])}/{total_t}")
