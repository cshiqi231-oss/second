# -*- coding: utf-8 -*-
"""Complete syllabus extraction with OCR"""
import fitz, os, json, base64, time, io, sys, re
import urllib.request, urllib.parse

PDF_PATH = r"E:\aiworkspace\数据结构\_教学大纲-2026spring.pdf"
IMG_DIR = r"E:\aiworkspace\数据结构\_syllabus_images"
OUT_FILE = r"E:\aiworkspace\数据结构\_syllabus_COMPLETE.txt"

os.makedirs(IMG_DIR, exist_ok=True)
doc = fitz.open(PDF_PATH)
total = doc.page_count
print(f"Total pages: {total}")

# Render all pages at 200 DPI
print("\nRendering all pages...")
for i in range(total):
    page = doc[i]
    mat = fitz.Matrix(200/72, 200/72)
    pix = page.get_pixmap(matrix=mat)
    jpg = os.path.join(IMG_DIR, "pg{:02d}.jpg".format(i+1))
    pix.save(jpg)
    sz = os.path.getsize(jpg)
    print(f"  Page {i+1}: {pix.width}x{pix.height}, {sz} bytes")

def ocr_page(jpg_path, language="chs"):
    with open(jpg_path, "rb") as f:
        fb = f.read()
    if len(fb) > 900000:
        # Extract page number using regex
        fname = os.path.basename(jpg_path)
        m = re.search(r'(\d+)', fname)
        if m:
            page_num = int(m.group(1))
            page = doc[page_num - 1]
            mat = fitz.Matrix(120/72, 120/72)
            pix = page.get_pixmap(matrix=mat)
            small = jpg_path.replace(".jpg", "_small.jpg")
            pix.save(small)
            with open(small, "rb") as f:
                fb = f.read()
            print("    Compressed: {} bytes".format(len(fb)))
            if len(fb) > 900000:
                return "[TOO LARGE]"
        else:
            return "[PARSE ERR]"
    b64 = base64.b64encode(fb).decode("utf-8")
    payload = {
        "apikey": "helloworld",
        "language": language,
        "isOverlayRequired": "false",
        "base64Image": "data:image/jpeg;base64," + b64,
        "OCREngine": "2",
    }
    data = urllib.parse.urlencode(payload).encode("utf-8")
    req = urllib.request.Request("https://api.ocr.space/parse/image", data=data)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            if result.get("IsErroredOnProcessing"):
                return "[ERR: {}]".format(result.get("ErrorMessage",""))
            pr = result.get("ParsedResults", [])
            if pr:
                return pr[0].get("ParsedText", "")
            return "[NO RESULT]"
    except Exception as e:
        return "[EXC: {}]".format(str(e))

# OCR all pages
OCR_PAGES = list(range(1, total+1))
print("\nRunning OCR on all pages...")
ocr_results = {}
for pg in OCR_PAGES:
    jpg = os.path.join(IMG_DIR, "pg{:02d}.jpg".format(pg))
    sys.stdout.write("  OCR page {}... ".format(pg))
    sys.stdout.flush()
    txt = ocr_page(jpg)
    ocr_results[pg] = txt
    preview = txt[:150] if txt else "EMPTY"
    print("({}c): {}".format(len(txt) if txt else 0, preview))
    time.sleep(1.5)

# Write complete report
print("\nWriting report...")
with open(OUT_FILE, "w", encoding="utf-8") as f:
    f.write("="*100 + "\n")
    f.write("DATA STRUCTURES & ALGORITHMS SYLLABUS - COMPLETE EXTRACTION\n")
    f.write("2026 Spring Semester | UCAS School of AI\n")
    f.write("Instructor: Dong Weiming (weiming.dong@ia.ac.cn)\n")
    f.write("="*100 + "\n\n")
    
    for i in range(total):
        page = doc[i]
        pg = i + 1
        text = page.get_text("text", sort=True)
        tabs = page.find_tables()
        ocr_txt = ocr_results.get(pg, "")
        
        f.write("\n" + "="*100 + "\n")
        f.write("=== PAGE {}/{} ===\n".format(pg, total))
        f.write("Text chars: {} | Tables: {} | Has OCR: {}\n".format(len(text), len(tabs.tables), bool(ocr_txt)))
        f.write("="*100 + "\n\n")
        
        if text.strip():
            f.write("--- PyMuPDF TEXT ---\n")
            f.write(text.strip())
            f.write("\n\n")
        
        if tabs.tables:
            for ti, tab in enumerate(tabs.tables):
                df = tab.extract()
                f.write("--- TABLE {} ---\n".format(ti+1))
                for row in df:
                    f.write("| " + " | ".join([str(c or "") for c in row]) + " |\n")
                f.write("\n")
        
        if ocr_txt and len(ocr_txt) > 20 and ocr_txt[:5] not in ["[ERR:", "[EXC:", "[TOO ", "[NO R", "[PARS"]:
            f.write("--- OCR TEXT ---\n")
            f.write(ocr_txt)
            f.write("\n\n")
    
    f.write("\n\n" + "="*100 + "\n")
    f.write("END OF COMPLETE EXTRACTION\n")
    f.write("="*100 + "\n")

print("Done! Output: " + OUT_FILE)
