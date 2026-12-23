"""Extract per-page fulltext from library PDFs (===PAGE n=== convention,
same as existing *_fulltext.txt). Zero-loss import rule: extracted text is
committed; PDFs stay in books/ as raw bytes.

Usage: python3 books/extract_fulltext.py name.pdf [name2.pdf ...]
Output: books/<stem>_fulltext.txt
"""
import sys
import os
import pypdf

HERE = os.path.dirname(os.path.abspath(__file__))


def extract(name):
    src = os.path.join(HERE, name)
    stem = os.path.splitext(name)[0]
    dst = os.path.join(HERE, stem + "_fulltext.txt")
    r = pypdf.PdfReader(src)
    n = len(r.pages)
    parts = []
    nonempty = 0
    for i in range(n):
        try:
            t = r.pages[i].extract_text() or ""
        except Exception as ex:
            t = ""
            print(f"page {i+1} ERR {str(ex)[:60]}", file=sys.stderr)
        t = t.strip()
        if t:
            nonempty += 1
        parts.append(f"===PAGE {i+1}===\n{t}")
    with open(dst, "w") as f:
        f.write("\n\n".join(parts) + "\n")
    print(f"{name}: {n} pages, {nonempty} non-empty -> {os.path.basename(dst)}")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        extract(a)
