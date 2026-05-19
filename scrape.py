import requests
from bs4 import BeautifulSoup
import os
import time
from urllib.parse import urljoin, urlparse, parse_qs
import re

BASE_URL = "https://www.wiskunde-examens.nl"
LEVELS = {
    "0": "vmbo_bb",
    "1": "vmbo_kb",
    "2": "vmbo_tl_gl",
    "3": "havo_wiskunde_a",
    "4": "havo_wiskunde_b",
    "5": "vwo_wiskunde_a",
    "6": "vwo_wiskunde_b",
    "7": "vwo_wiskunde_c"
}

def get_soup(url):
    response = requests.get(url)
    response.raise_for_status()
    return BeautifulSoup(response.text, 'html.parser')

def download_file(url, dest_folder, filename):
    if not os.path.exists(dest_folder):
        os.makedirs(dest_folder)
    
    file_path = os.path.join(dest_folder, filename)
    if os.path.exists(file_path):
        print(f"Skipping (already exists): {filename}")
        return

    print(f"Downloading: {filename} ...")
    response = requests.get(url)
    if response.status_code == 200:
        with open(file_path, "wb") as f:
            f.write(response.content)
    else:
        print(f"Failed to download {url}, status: {response.status_code}")

def extract_pdf_url(iframe_src):
    parsed_url = urlparse(iframe_src)
    query_params = parse_qs(parsed_url.query)
    pdf_paths = query_params.get('file')
    if pdf_paths:
        pdf_path = pdf_paths[0].split('?')[0] # remove version query param
        return urljoin(BASE_URL, pdf_path)
    return None

def scrape_level(level_id, level_name):
    print(f"=== Scraping Level: {level_name} ({level_id}) ===")
    url = f"{BASE_URL}/e/{level_id}/"
    soup = get_soup(url)
    
    # Find all exam links (ttie class)
    exam_links = soup.find_all('a', class_='ttie')
    print(f"Found {len(exam_links)} exams for {level_name}")

    for link in exam_links:
        exam_title = link.get_text(strip=True)
        exam_href = link.get('href')
        exam_url = urljoin(BASE_URL, exam_href)
        
        # Determine year and session from title or href
        # Example href: /static/e/0/2024-1.html
        # Example title: 2024 eerste tijdvak
        match = re.search(r'(\d{4})-(\d)', exam_href)
        if match:
            year_session = f"{match.group(1)}_tijdvak_{match.group(2)}"
        else:
            year_session = exam_title.replace(" ", "_")

        print(f"  Exam: {exam_title} ({year_session})")
        
        try:
            exam_soup = get_soup(exam_url)
            iframes = exam_soup.find_all('iframe', class_='tab-i')
            
            for iframe in iframes:
                iframe_id = iframe.get('id')
                iframe_title = iframe.get('title', '')
                iframe_src = iframe.get('src')
                
                pdf_url = extract_pdf_url(iframe_src)
                if pdf_url:
                    # Categorize type
                    if "opgaven" in iframe_title.lower() or "opgave" in iframe_title.lower():
                        doc_type = "opgaven"
                    elif "beoordeling" in iframe_title.lower():
                        doc_type = "beoordeling"
                    elif "normering" in iframe_title.lower():
                        doc_type = "normering"
                    else:
                        doc_type = iframe_id # fallback to pb1, pb2 etc
                    
                    filename = f"{level_name}_{year_session}_{doc_type}.pdf"
                    dest_folder = os.path.join("output", level_name, year_session)
                    download_file(pdf_url, dest_folder, filename)
        except Exception as e:
            print(f"Error scraping exam {exam_url}: {e}")

def main():
    if not os.path.exists("output"):
        os.makedirs("output")
        
    for level_id, level_name in LEVELS.items():
        scrape_level(level_id, level_name)
        time.sleep(1) # Be nice

if __name__ == "__main__":
    main()
