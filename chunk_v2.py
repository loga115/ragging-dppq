import pdfplumber

pdf_path = "tomato.pdf"
output_file = "crop_stage_ipm.txt"

# Section V. Crop Stage-Wise IPM is usually before Section VI and after Section IV
# We'll extract all pages between IV and VI, excluding IV and VI themselves
# This assumes the section starts after a page containing 'IV. ' and ends before a page containing 'VI. '

start_page = None
end_page = None

with pdfplumber.open(pdf_path) as pdf:
    for i, page in enumerate(pdf.pages):
        text = page.extract_text()
        if text:
            if start_page is None and "V. CROP STAGE-WISE IPM" in text:
                start_page = i
            elif start_page is not None and "VI. " in text:
                end_page = i
                break

    if start_page is not None and end_page is not None:
        section_text = ""
        for page_num in range(start_page, end_page):
            page = pdf.pages[page_num]
            text = page.extract_text()
            if text:
                section_text += f"\n--- Page {page_num+1} ---\n" + text
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(section_text)
        print(f"Extracted Section V (pages {start_page+1}-{end_page}) to {output_file}")
    else:
        print("Section V. Crop Stage-Wise IPM not found or could not determine page range.")
