"""exp315 OCR stage: render structure/fig pages + RapidOCR in-chart text.
Usage: python3 harness/exp315_element_ocr.py <stem> [--all]
--all: OCR every page (scan books). Default: only fig_pages from census.
"""
import sys, os, json, time
import pymupdf
import numpy as np

T0 = time.time()
BUDGET = int(os.environ.get("EXP315_BUDGET", "240"))
STATE_DIR = "/tmp/viz315"

stem = sys.argv[1]
all_pages = "--all" in sys.argv
st_path = f"{STATE_DIR}/census_{stem}.json"
ocr_state_path = f"{STATE_DIR}/ocr_{stem}.json"
st = json.load(open(st_path))
pages = st["pages"]
targets = [e["p"] for e in pages if all_pages or e.get("fig_page")]
total_t = len(targets)

ost = json.load(open(ocr_state_path)) if os.path.exists(ocr_state_path) else {
    "stem": stem, "mode": "all" if all_pages else "fig", "done": [], "ocr": {}}
done = set(ost["done"])
todo = [p for p in targets if p not in done]
if not todo:
    print(f"{stem}: OCR already complete {len(done)}/{total_t}")
    sys.exit(0)

from rapidocr_onnxruntime import RapidOCR
ocr = RapidOCR()
doc = pymupdf.open(f"books/{stem}.pdf")
for p in todo:
    try:
        pg = doc[p - 1]
        pix = pg.get_pixmap(dpi=170)
        arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        if pix.n == 4:
            arr = arr[:, :, :3]
        r, _ = ocr(arr)
        txt = " | ".join(x[1] for x in (r or []))[:900]
        ost["ocr"][str(p)] = txt
    except Exception as e:
        ost["ocr"][str(p)] = f"ERR {e}"
    ost["done"].append(p)
    if len(ost["done"]) % 15 == 0 or p == todo[-1]:
        json.dump(ost, open(ocr_state_path, "w"))
        print(f"{stem}: OCR {len(ost['done'])}/{total_t}", flush=True)
    if time.time() - T0 > BUDGET:
        break
json.dump(ost, open(ocr_state_path, "w"))
print(f"{stem}: OCR STOP {len(ost['done'])}/{total_t}")
