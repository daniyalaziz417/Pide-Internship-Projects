import os
import re
import requests
from bs4 import BeautifulSoup 
from urllib.parse import urljoin

# Target PIDE publications page
TARGET_URL = "https://pide.org.pk/research-category/research-reports/"
DOWNLOAD_DIR = "./data"

# Ensure the output data directory exists
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# Standard browser User-Agent header to avoid basic scraping blocks
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
}

def download_pide_papers(max_papers=10):
    print(f"Scanning target URL: {TARGET_URL}...")
    
    try:
        response = requests.get(TARGET_URL, headers=HEADERS, timeout=15)
        response.raise_for_status()
    except Exception as e:
        print(f"Error accessing PIDE website: {e}")
        return

    soup = BeautifulSoup(response.content, "html.parser")
    
    # Extract all hyperlink tags
    links = soup.find_all("a", href=True)
    
    pdf_links = set()
    for link in links:
        href = link['href']
        # Filter links pointing directly to PDF files or PIDE file servers
        if href.lower().endswith(".pdf") or "file.pide.org.pk" in href:
            full_url = urljoin(TARGET_URL, href)
            pdf_links.add(full_url)

    print(f"Found {len(pdf_links)} PDF research papers.")

    downloaded_count = 0
    for url in pdf_links:
        if downloaded_count >= max_papers:
            break

        # Extract and sanitize filename
        raw_filename = url.split("/")[-1].split("?")[0]
        if not raw_filename.endswith(".pdf"):
            raw_filename += ".pdf"
            
        clean_filename = re.sub(r'[^\w\-_\.]', '_', raw_filename)
        filepath = os.path.join(DOWNLOAD_DIR, clean_filename)

        # Skip existing downloads
        if os.path.exists(filepath):
            print(f"Skipping (already downloaded): {clean_filename}")
            continue

        print(f"Downloading [{downloaded_count + 1}/{max_papers}]: {clean_filename}")
        try:
            pdf_res = requests.get(url, headers=HEADERS, timeout=30)
            with open(filepath, "wb") as f:
                f.write(pdf_res.content)
            downloaded_count += 1
        except Exception as e:
            print(f"Failed to download {url}: {e}")

    print(f"\nCompleted! {downloaded_count} paper(s) saved to '{DOWNLOAD_DIR}/'.")

if __name__ == "__main__":
    # Adjust max_papers to control how many files to download at once
    download_pide_papers(max_papers=5)