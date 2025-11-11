from selenium import webdriver
from urllib.parse import urljoin, urlparse, parse_qs
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time
import os
import requests

def open_wiskunde_examens():
    options = Options()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')

    service = Service('/usr/bin/chromedriver')

    driver = webdriver.Chrome(service=service, options=options)

    print('Tijd om te schrapen, Vincent')

    examens =  ['https://www.wiskunde-examens.nl/e/0/',
    'https://www.wiskunde-examens.nl/e/1/',
    'https://www.wiskunde-examens.nl/e/2/',
    'https://www.wiskunde-examens.nl/e/3/',
    'https://www.wiskunde-examens.nl/e/4/',
    'https://www.wiskunde-examens.nl/e/5/',
    'https://www.wiskunde-examens.nl/e/6/',
    'https://www.wiskunde-examens.nl/e/7/']

    for examen in examens:
        driver.get(examen)

        container_element = WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((
                By.XPATH, 
                "//div[contains(@class, 'container') and not(ancestor::nav)]"
            ))
        )

        links = container_element.find_elements(By.TAG_NAME, "a")

        for link in links:
            href = link.get_attribute("href")
            print("Found href:", href)

        all_links = [link.get_attribute("href") for link in links if "/static/e" in link.get_attribute("href")]

        print(len(all_links), ' klikbare linkjes gevonden')
        for link in all_links:
            print('----------------------------------------')
            print('1. Linkje openen: ', link)
            driver.get(link)

            time.sleep(2)

            iframe_element = WebDriverWait(driver, 30).until(
                EC.visibility_of_element_located((By.ID, "pb1"))
            )

            iframe_src = iframe_element.get_attribute("src")
            print("2. Iframe src op pagina:", iframe_src)

            base_url = "https://www.wiskunde-examens.nl"

            parsed_url = urlparse(iframe_src)
            query_params = parse_qs(parsed_url.query)
            pdf_paths = query_params.get('file')

            if pdf_paths:
                pdf_path = pdf_paths[0]  # Example: '/static/opgaven/vmbobb2024-1v6..8opgave.pdf?v=1748785652.7585795'
                pdf_url = urljoin(base_url, pdf_path)  # Make full absolute URL

                # Define target directory to save PDF
                target_folder = "downloaded_pdfs"
                if not os.path.exists(target_folder):
                    os.makedirs(target_folder)

                # Extract file name from pdf_url (strip query parameters)
                filename = os.path.basename(urlparse(pdf_url).path)

                # Path to save file
                file_path = os.path.join(target_folder, filename)

                # Download the PDF file
                response = requests.get(pdf_url)
                if response.status_code == 200:
                    with open(file_path, "wb") as f:
                        f.write(response.content)
                    print(f"3. PDF downloaded to {file_path}")
                else:
                    print(f"3. Failed to download PDF, status code: {response.status_code}")
            else:
                print("3. No PDF 'file' parameter found in iframe src URL.")

    time.sleep(3)

    driver.quit()

if __name__ == "__main__":
    open_wiskunde_examens()
