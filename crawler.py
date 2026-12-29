from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import requests

def crawl_website(start_url, max_pages=10):
    visited = set()
    to_visit = [start_url]
    domain = urlparse(start_url).netloc
    results = []

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    while to_visit and len(visited) < max_pages:
        url = to_visit.pop(0)
        if url in visited:
            continue

        print(f"Crawling: {url}")
        visited.add(url)

        try:
            # download the webpage with browser headers
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code != 200:
                continue

            # parse HTML and remove messy scripts/styles
            soup = BeautifulSoup(response.text, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()

            # extract clean text
            clean_text = " ".join(soup.stripped_strings)
            if clean_text:
                results.append({"url": url, "content": clean_text})

            # find more links on this page to crawl next
            for link in soup.find_all("a", href=True):
                full_url = urljoin(url, link["href"]).split("#")[0]
                if urlparse(full_url).netloc == domain and full_url not in visited:
                    to_visit.append(full_url)

        except Exception as e:
            print(f"Failed to crawl {url}: {e}")

    return results
