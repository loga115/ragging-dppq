import os
import pdfplumber
from fuzzywuzzy import fuzz

DOWNLOAD_DIR = "ipm_handbooks"
SECTION_KEYWORDS = [
    "description of diseases",
    "integrated pest management",
    "crop stage-wise ipm",
    "table of contents",
    "contents",
    "diseases",
    "pest management",
    "recommended practices",
    "major pests",
    "control measures"
]

PDFS_TO_RERUN = [
    "coffee.pdf",
    "clove.pdf",
    "drumstick_0.pdf",
    "groundnut.pdf",
    "lentil.pdf",
    "phalsa.pdf"
]

# Helper: fuzzy match section title
def find_section(line):
    line_lower = line.lower()
    for keyword in SECTION_KEYWORDS:
        if fuzz.partial_ratio(keyword, line_lower) > 80:
            return keyword
    return None

no_sections_found = []

for filename in PDFS_TO_RERUN:
    pdf_path = os.path.join(DOWNLOAD_DIR, filename)
    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}")
        continue
    print(f"Processing {pdf_path}")
    with pdfplumber.open(pdf_path) as pdf:
        section_starts = []
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text:
                for line in text.split('\n'):
                    section = find_section(line)
                    if section:
                        section_starts.append((section, i))
        if not section_starts:
            print(f"No sections found in {filename}")
            no_sections_found.append(filename)
            continue
        # Add end marker for last section
        section_starts.append((None, len(pdf.pages)))
        # Chunk by detected section headers
        for idx in range(len(section_starts)-1):
            section, start_page = section_starts[idx]
            next_section, end_page = section_starts[idx+1]
            section_text = ""
            for page_num in range(start_page, end_page):
                text = pdf.pages[page_num].extract_text()
                if text:
                    section_text += f"\n--- Page {page_num+1} ---\n{text}"
            if section and len(section_text.strip()) > 200:  # Only save if enough content
                out_path = pdf_path.replace('.pdf', f'_{section.replace(' ', '_')}.txt')
                if not os.path.exists(out_path):  # Avoid overwriting
                    with open(out_path, 'w', encoding='utf-8') as f:
                        f.write(section_text)
                    print(f"Saved section '{section}' to {out_path}")
                else:
                    print(f"Section file already exists: {out_path}")
print("Upgrade complete.")
if no_sections_found:
    print("PDFs with no sections found:", no_sections_found)
