import pdfplumber
import json

pdf_path = "ipm_handbooks/rice.pdf"
with pdfplumber.open(pdf_path) as pdf:
    full_text = ""
    tables_info = []

    for page_num, page in enumerate(pdf.pages):
        text = page.extract_text()
        if text:
            full_text += f"\n--- Page {page_num+1} ---\n" + text

        tables = page.extract_tables()
        if tables:
            tables_info.append({
                "page": page_num + 1,
                "num_tables": len(tables),
                "tables": tables
            })

plantname = pdf_path.rsplit(".", 1)[0]
text_filename = f"{plantname}.txt"
# Build a mapping from page number to tables for quick lookup
tables_by_page = {info["page"]: info["tables"] for info in tables_info}

continuous_text = ""
with pdfplumber.open(pdf_path) as pdf:
    for page_num, page in enumerate(pdf.pages):
        page_text = page.extract_text() or ""
        continuous_text += f"\n--- Page {page_num+1} ---\n{page_text}"

        tables = tables_by_page.get(page_num + 1, [])
        for idx, table in enumerate(tables, 1):
            continuous_text += f"\nTable {idx} (Page {page_num+1}):\n"
            if table:
                header = table[0]
                continuous_text += "| " + " | ".join(header) + " |\n"
                continuous_text += "| " + " | ".join(['---'] * len(header)) + " |\n"
                for row in table[1:]:
                    continuous_text += "| " + " | ".join(row) + " |\n"

with open(text_filename, "w", encoding="utf-8") as f:
    f.write(continuous_text)

print(f"Extracted full PDF text and tables (as markdown) to {text_filename}")
