import os
import pdfplumber
import difflib

pdfpaths = []
for x in os.listdir('ipm_handbooks'):
    if x.endswith('.pdf') and 'pop_for' not in x:
        plant_name = x.replace('.pdf', '')
        exists = any(
            fname.startswith(plant_name + '_') and fname.endswith('.txt')
            for fname in os.listdir('ipm_handbooks')
        )
        if not exists:
            pdfpaths.append(f'ipm_handbooks/{x}')

for PDF_PATH in pdfpaths:
    CONTENTS_PATH = PDF_PATH.replace('.pdf', '_contents.txt')

    contents_page_idx = None
    contents_text = ""
    with pdfplumber.open(PDF_PATH) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text and ("contents" in text.lower() or "table of contents" in text.lower()):
                contents_text += f"--- Page {i+1} ---\n{text}\n"
                contents_page_idx = i
                break
        if contents_text:
            with open(CONTENTS_PATH, "w", encoding="utf-8") as f:
                f.write(contents_text)
            print(f"Saved contents page to {CONTENTS_PATH}")
        else:
            print(f"No contents page found in {PDF_PATH.split('.')[0]}.pdf")

    section_headers = []
    if os.path.exists(CONTENTS_PATH):
        with open(CONTENTS_PATH, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.lower().startswith('page') and not line.startswith('---'):
                    tokens = line.split()
                    # Remove trailing page numbers
                    if tokens and tokens[-1].isdigit():
                        header = ' '.join(tokens[:-1])
                    else:
                        header = line
                    # Filter out very short lines
                    if len(header) > 5:
                        header = header.replace(".", '')
                        header = header.replace('/','_')
                        #filter everything that isnt text out the header
                        section_headers.append(header)

    # Step 3: For each header, find the start page and chunk
    with pdfplumber.open(PDF_PATH) as pdf:
        header_pages = {}
        # Only search for headers after the contents page
        start_search_page = contents_page_idx + 1 if contents_page_idx is not None else 0
        print("Section headers:")
        print('\n'.join([f for f in section_headers]))
        for header in section_headers:
            found = False
            best_score = 0
            best_page = None
            for i in range(start_search_page, len(pdf.pages)):
                text = pdf.pages[i].extract_text()
                if text:
                    # Use difflib for fuzzy matching
                    for line in text.splitlines():
                        score = difflib.SequenceMatcher(None, header.lower(), line.strip().lower()).ratio()
                        if score > 0.65 and score > best_score:
                            best_score = score
                            best_page = i
            if best_page is not None:
                header_pages[header] = best_page
                found = True
            if not found:
                print(f"Header not found in PDF: {header}")
        # Add end marker for last section
        sorted_headers = list(header_pages.items())
        sorted_headers.sort(key=lambda x: x[1])
        sorted_headers.append((None, len(pdf.pages)))
        # Chunk by detected section headers
        for idx in range(len(sorted_headers)-1):
            section, start_page = sorted_headers[idx]
            next_section, end_page = sorted_headers[idx+1]
            section_text = ""
            for page_num in range(start_page, end_page):
                page = pdf.pages[page_num]
                tables = page.extract_tables()
                if tables and len(tables) > 0:
                    for table in tables:
                        # Format as Markdown table
                        if table and len(table) > 0:
                            md_table = "\n--- Page {} (Table) ---\n".format(page_num+1)
                            # Header row
                            header = table[0]
                            md_table += "| " + " | ".join([str(cell).strip() for cell in header]) + " |\n"
                            md_table += "|" + "|".join(["---" for _ in header]) + "|\n"
                            # Data rows
                            for row in table[1:]:
                                md_table += "| " + " | ".join([str(cell).strip() for cell in row]) + " |\n"
                            section_text += md_table
                else:
                    text = page.extract_text()
                    if text:
                        section_text += f"\n--- Page {page_num+1} ---\n{text}"
            if section and len(section_text.strip()) > 200:
                out_path = PDF_PATH.replace('.pdf', f'_{section.replace(' ', '_')}.txt')
                with open(out_path, 'w', encoding='utf-8') as f:
                    f.write(section_text)
                print(f"Saved section '{section}' to {out_path}")
    print(f"{PDF_PATH.split('.')[0]} re-chunking with contents page done.")
