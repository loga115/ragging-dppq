import os
import requests
from bs4 import BeautifulSoup
import pdfplumber

BASE_URL = "https://ppqs.gov.in"
PAGE_URL = f"{BASE_URL}/en/ipm-packages"
DOWNLOAD_DIR = "ipm_handbooks"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# Step 1: Scrape the page for links containing 'ipm-packages'
resp = requests.get(PAGE_URL)
soup = BeautifulSoup(resp.text, "html.parser")

# Collect links from current page
links = [a['href'] for a in soup.find_all('a', href=True) if 'ipm-packages' in a['href']]

# Optionally, you can navigate to other pages by requesting their URLs from page_urls dict
# For example, to get links from all pages:
# all_links = []
# for page_title, page_href in page_urls.items():
#     page_resp = requests.get(BASE_URL + page_href)
#     page_soup = BeautifulSoup(page_resp.text, "html.parser")
#     page_links = [a['href'] for a in page_soup.find_all('a', href=True) if 'ipm-packages' in a['href']]
#     all_links.extend(page_links)
# links = all_links

pdf_links = []
for link in links:
    # Step 2: Find downloadable PDF links on each handbook page
    full_url = link if link.startswith('http') else BASE_URL + link
    sub_resp = requests.get(full_url)
    sub_soup = BeautifulSoup(sub_resp.text, "html.parser")
    for a in sub_soup.find_all('a', href=True):
        href = a['href']
        if href.lower().endswith('.pdf'):
            pdf_links.append(href if href.startswith('http') else BASE_URL + href)
    # Check for pagination: find max page number
    pagination_links = sub_soup.find_all('a', title=True)
    page_numbers = []
    for a in pagination_links:
        title = a['title']
        if title.startswith('Go to page'):
            try:
                num = int(title.split()[-1])
                page_numbers.append(num)
            except ValueError:
                continue
    max_page = max(page_numbers) if page_numbers else 1
    # For each additional page, scrape for PDF links
    for page_num in range(2, max_page + 1):
        paged_url = f"{full_url}?page={page_num}"
        paged_resp = requests.get(paged_url)
        paged_soup = BeautifulSoup(paged_resp.text, "html.parser")
        for a in paged_soup.find_all('a', href=True):
            href = a['href']
            if href.lower().endswith('.pdf'):
                pdf_links.append(href if href.startswith('http') else BASE_URL + href)
# Step 3: Download each PDF
for pdf_url in pdf_links:
    filename = os.path.join(DOWNLOAD_DIR, os.path.basename(pdf_url))
    if os.path.exists(filename):
        print(f"Skipping existing file: {filename}")
        continue
    print(f"Downloading {pdf_url} -> {filename}")
    r = requests.get(pdf_url)
    with open(filename, 'wb') as f:
        f.write(r.content)
print("Done.")
