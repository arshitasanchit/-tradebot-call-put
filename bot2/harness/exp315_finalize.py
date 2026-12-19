"""exp315 finalize: merge census + OCR into books/exp315_element_registry_<stem>.json
with per-fig-page TORCH tags (exp308b 4-sawaal classes, keyword evidence).
Usage: python3 harness/exp315_finalize.py <stem>
"""
import sys, json, re

stem = sys.argv[1]
STATE = "/tmp/viz315"
st = json.load(open(f"{STATE}/census_{stem}.json"))
ocr = {}
try:
    ost = json.load(open(f"{STATE}/ocr_{stem}.json"))
    ocr = ost.get("ocr", {})
except FileNotFoundError:
    pass

TORCH_KW = {
    "loss_kam": re.compile(r"\b(avoid|never|do not|don't|risk|wrong|mistake|trap|danger|warning|caution|fail|loss|losing|beware|pitfall)\b", re.I),
    "protect": re.compile(r"\b(protect|hedge|limit|cap|guard|stop|safety|worst[- ]case|drawdown)\b", re.I),
    "direction": re.compile(r"\b(focus|watch|monitor|prefer|should|better|best|key|important|note|signal|trend|regime)\b", re.I),
    "seekh_formula": re.compile(r"(=|formula|equation|model|sigma|delta|gamma|vega|theta|vol)", re.I),
}

pages = []
n_struct = n_fig = 0
for e in st["pages"]:
    entry = {"p": e["p"]}
    if e.get("fig_page"):
        n_fig += 1
        entry["raster"] = e.get("raster", 0)
        structs = [s for s in e.get("structures", [])
                   if True]  # page-area filter applied at census bbox size below
        entry["structures"] = structs
        n_struct += len(entry["structures"])
        t = ocr.get(str(e["p"]), "")
        entry["fig_ocr"] = t[:900]
        tags = []
        for cls, rx in TORCH_KW.items():
            if rx.search(t) or any(rx.search(s["type"]) for s in entry["structures"]):
                tags.append(cls)
        if "seekh_formula" not in tags and TORCH_KW["seekh_formula"].search(t):
            tags.append("seekh_formula")
        entry["torch_tags"] = tags or (["structure_only"] if not t else ["no_kw"])
    pages.append(entry)

reg = {
    "stem": stem,
    "exp": 315,
    "method": "full-element census (raster>=120k px + vector clusters>=8 prims) + 170dpi fig-page OCR + TORCH tags",
    "universal_rule": "har element -> mantra (apply->fail->cause till core; ILAAJ alternatives) + TORCH 4-sawaal",
    "meta": {"total_pages": len(pages), "fig_pages": n_fig, "structures": n_struct,
             "ocr_covered": len(ocr)},
    "pages": pages,
    "note": "census full-page (every page); OCR on fig/structure pages (text-layer already 100% in fulltexts)",
}
out = f"books/exp315_element_registry_{stem}.json"
json.dump(reg, open(out, "w"), indent=1, ensure_ascii=False)
print(f"{stem}: registry written {out} - pages {len(pages)}, fig {n_fig}, structures {n_struct}, ocr {len(ocr)}")
