# -*- coding: utf-8 -*-
import fitz
import os, sys, json, base64, time
import urllib.request, urllib.parse

PDF_PATH = r"E:\aiworkspace\数据结构\_教学大纲-2026spring.pdf"
IMG_DIR = r"E:\aiworkspace\数据结构\_syllabus_images"
OUTPUT_FILE = r"E:\aiworkspace\数据结构\_syllabus_full_extraction.txt"

os.makedirs(IMG_DIR, exist_ok=True)

doc = fitz.open(PDF_PATH)
total_pages = doc.page_count

print(f"Total pages: {total_pages}")
print("="*80)

all_results = []

for i in range(total_pages):
    page = doc[i]
    text = page.get_text("text", sort=True)
    blocks = page.get_text("blocks")
    imgs_on_page = page.get_images(full=True)

    tabs = page.find_tables()
    table_data = []
    if tabs.tables:
        for ti, tab in enumerate(tabs.tables):
            df = tab.extract()
            table_data.append({"rows": tab.row_count, "cols": tab.col_count, "data": df})

    result = {
        "page": i+1,
        "text_len": len(text),
        "block_count": len(blocks),
        "image_count": len(imgs_on_page),
        "table_count": len(table_data),
        "text": text.strip(),
        "tables": table_data,
        "needs_ocr": len(text.strip()) < 100
    }
    all_results.append(result)

    print(f"Page {i+1}: text={len(text)}c, blocks={len(blocks)}, imgs={len(imgs_on_page)}, tables={len(table_data)}, needs_ocr={result['needs_ocr']}")

# Step 2: Render image-heavy pages
ocr_pages = [r for r in all_results if r["needs_ocr"]]
print(f"\nPages needing OCR: {[r['page'] for r in ocr_pages]}")

for r in ocr_pages:
    page_num = r["page"]
    page = doc[page_num - 1]
    mat = fitz.Matrix(300/72, 300/72)
    pix = page.get_pixmap(matrix=mat)
    img_path = os.path.join(IMG_DIR, f"page_{page_num:02d}.png")
    pix.save(img_path)
    r["img_path"] = img_path
    print(f"  Rendered page {page_num} -> {img_path} ({pix.width}x{pix.height})")

# Step 3: OCR
print("\n--- OCR via OCR.space API ---")

def ocr_space(image_path, language="chs"):
    with open(image_path, "rb") as f:
        file_bytes = f.read()

    if len(file_bytes) > 900000:
        pix = fitz.Pixmap(image_path)
        jpg_path = image_path + ".jpg"
        pix.save(jpg_path)
        with open(jpg_path, "rb") as f:
            file_bytes = f.read()
        os.remove(jpg_path)
        if len(file_bytes) > 900000:
            return f"[Image too large for free OCR: {len(file_bytes)} bytes]"

    payload = {
        "apikey": "helloworld",
        "language": language,
        "isOverlayRequired": "false",
        "base64Image": "data:image/jpeg;base64," + base64.b64encode(file_bytes).decode("utf-8"),
        "OCREngine": "2",
    }

    data = urllib.parse.urlencode(payload).encode("utf-8")
    req = urllib.request.Request("https://api.ocr.space/parse/image", data=data)

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            if result.get("IsErroredOnProcessing"):
                return f"[OCR Error: {result.get('ErrorMessage', 'unknown')}]"
            parsed = result.get("ParsedResults", [])
            if parsed:
                text = parsed[0].get("ParsedText", "")
                return text
            return "[OCR returned no results]"
    except Exception as e:
        return f"[OCR Exception: {e}]"

for r in ocr_pages:
    page_num = r["page"]
    img_path = r.get("img_path")
    if not img_path or not os.path.exists(img_path):
        r["ocr_text"] = "[No image available]"
        continue

    print(f"  OCR-ing page {page_num}...")
    ocr_result = ocr_space(img_path, language="chs")
    r["ocr_text"] = ocr_result
    preview = ocr_result[:300] if ocr_result else "None"
    print(f"  Page {page_num} OCR: {preview}...")
    time.sleep(1.5)

# Step 4: Write report
print("\n--- Writing report ---")
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write("="*80 + "\n")
    f.write("Data Structures & Algorithms - Syllabus Full Extraction\n")
    f.write("2026 Spring Semester\n")
    f.write("="*80 + "\n\n")

    for r in all_results:
        page_num = r["page"]
        f.write(f"\n{'='*80}\n")
        f.write(f"=== PAGE {page_num} ===\n")
        f.write(f"Text: {r['text_len']} chars | Blocks: {r['block_count']} | Images: {r['image_count']} | Tables: {r['table_count']}\n")
        f.write(f"{'='*80}\n\n")

        if r["text"]:
            f.write("--- PyMuPDF TEXT ---\n")
            f.write(r["text"])
            f.write("\n\n")

        if r["tables"]:
            for ti, tab in enumerate(r["tables"]):
                f.write(f"--- TABLE {ti+1} ({tab['rows']}x{tab['cols']}) ---\n")
                for row in tab["data"]:
                    f.write("| " + " | ".join([str(c or "") for c in row]) + " |\n")
                f.write("\n")

        if r.get("ocr_text"):
            f.write("--- OCR RESULT ---\n")
            f.write(r["ocr_text"])
            f.write("\n\n")

        if not r["text"] and not r["tables"] and not r.get("ocr_text"):
            f.write("[NO CONTENT EXTRACTED - Image-only page]\n\n")

    f.write("\n\n" + "="*80 + "\n")
    f.write("SUMMARY: Image-heavy pages:\n")
    for r in all_results:
        if r.get("needs_ocr"):
            ocr_len = len(r.get("ocr_text", "")) if r.get("ocr_text") else 0
            f.write(f"  Page {r['page']}: text={r['text_len']}c, OCR={ocr_len}c\n")
    f.write("="*80 + "\n")

print(f"\nReport written to: {OUTPUT_FILE}")
print("Done!")
