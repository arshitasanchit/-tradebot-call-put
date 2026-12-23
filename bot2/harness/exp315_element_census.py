"""exp315 element-level census: har page ka har element (raster img + vector structure).

Usage: python3 harness/exp315_element_census.py <stem> [--ocr]
Stage 1 (default): census pass - per page raster images + vector-drawing clusters,
  classified (bar-chart / table / diagram / figure), resume-safe.
Stage 2 (--ocr): render structure pages at 170 DPI + RapidOCR in-chart text.
Output: books/exp315_element_registry_<stem>.json
"""
import sys, os, json, time
import pymupdf

T0 = time.time()
BUDGET = int(os.environ.get("EXP315_BUDGET", "260"))
STATE_DIR = "/tmp/viz315"
os.makedirs(STATE_DIR, exist_ok=True)

stem = sys.argv[1]
do_ocr = "--ocr" in sys.argv
reg_path = f"books/exp315_element_registry_{stem}.json"
st_path = f"{STATE_DIR}/census_{stem}.json"

reg = json.load(open(reg_path)) if os.path.exists(reg_path) else {
    "stem": stem, "method": "exp315 full-element census (pymupdf get_images + get_drawings clustering)"
}
st = json.load(open(st_path)) if os.path.exists(st_path) else {"done_until": 0, "pages": []}
if "pages" not in reg:
    reg["pages"] = st["pages"]

doc = pymupdf.open(f"books/{stem}.pdf")
total = doc.page_count
reg["meta"] = reg.get("meta", {"total_pages": total})


def classify_cluster(prims, bbox):
    """Rough structure classifier from primitive mix inside a cluster bbox."""
    n_rect = sum(1 for p in prims if p[0] == "re")
    n_line = sum(1 for p in prims if p[0] == "l")
    n_curve = sum(1 for p in prims if p[0] in ("c", "qu"))
    n = len(prims)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    if n_rect >= 6 and n_line <= n_rect * 0.5:
        return "bars"
    if n_rect >= 4 and n_line >= n_rect:
        return "table_grid"
    if n_curve >= 8 and n_curve > n_line:
        return "diagram_curves"
    if n_line >= 6 and n_curve >= 2:
        return "chart_axes"
    if n_line >= 4:
        return "diagram_lines"
    return "figure_small"


def cluster_drawings(draws, page_w, page_h):
    """Merge drawing bboxes into structure clusters (proximity merge)."""
    boxes = []
    for d in draws:
        r = d["rect"]
        if r.is_empty or r.width > page_w * 1.2 or r.height > page_h * 1.2:
            continue
        if r.width < 0.5 and r.height < 0.5:
            continue
        boxes.append([r.x0, r.y0, r.x1, r.y1, d["type"]])
    if not boxes:
        return []
    boxes.sort(key=lambda b: (b[1], b[0]))
    PAD = 12.0
    clusters = []
    cur = None
    for b in boxes:
        if cur is None:
            cur = [b[0] - PAD, b[1] - PAD, b[2] + PAD, b[3] + PAD, [b[4]]]
            continue
        if b[0] <= cur[2] and b[1] <= cur[3] and b[2] >= cur[0] and b[3] >= cur[1]:
            cur[0] = min(cur[0], b[0] - PAD)
            cur[1] = min(cur[1], b[1] - PAD)
            cur[2] = max(cur[2], b[2] + PAD)
            cur[3] = max(cur[3], b[3] + PAD)
            cur[4].append(b[4])
        else:
            clusters.append(cur)
            cur = [b[0] - PAD, b[1] - PAD, b[2] + PAD, b[3] + PAD, [b[4]]]
    if cur:
        clusters.append(cur)
    out = []
    for c in clusters:
        n = len(c[4])
        area = (c[2] - c[0]) * (c[3] - c[1])
        if n >= 8 and area > 0.02 * page_w * page_h:
            out.append({
                "bbox": [round(v, 1) for v in c[:4]],
                "n_prims": n,
                "type": classify_cluster(c[4], c[:4]),
            })
    return out[:6]


start = st["done_until"]
if start >= total:
    print(f"{stem}: census already complete {total}/{total}")
    sys.exit(0)

for i in range(start, total):
    pg = doc[i]
    pw, ph = pg.rect.width, pg.rect.height
    entry = {"p": i + 1}
    rimgs = []
    for im in pg.get_images(full=True):
        a = im[2] * im[3]
        if a >= 120000:
            rimgs.append({"w": im[2], "h": im[3]})
    entry["raster"] = len(rimgs)
    try:
        draws = pg.get_drawings()
    except Exception:
        draws = []
    entry["vec_prims"] = len(draws)
    clusters = cluster_drawings(draws, pw, ph)
    if clusters:
        entry["structures"] = clusters
    if rimgs:
        entry["raster_dims"] = rimgs[:4]
    is_fig_page = bool(rimgs) or bool(clusters)
    entry["fig_page"] = is_fig_page
    st["pages"].append(entry)
    st["done_until"] = i + 1
    if (i + 1) % 25 == 0 or i == total - 1:
        json.dump(st, open(st_path, "w"))
        nfig = sum(1 for e in st["pages"] if e.get("fig_page"))
        print(f"{stem}: census {i+1}/{total}, fig_pages {nfig}", flush=True)
    if time.time() - T0 > BUDGET:
        break

json.dump(st, open(st_path, "w"))
nfig = sum(1 for e in st["pages"] if e.get("fig_page"))
nstruct = sum(1 for e in st["pages"] for s in e.get("structures", []))
print(f"{stem}: census STOP {st['done_until']}/{total}, fig_pages {nfig}, structures {nstruct}")
