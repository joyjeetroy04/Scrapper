import requests
from bs4 import BeautifulSoup, Tag
from bs4.element import PageElement  # ✅ correct import
from typing import List, Dict
import time
import random

BASE_URL = "http://books.toscrape.com/catalogue/page-{}.html"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}


class ScraperError(Exception):
    pass


def get_soup(url: str) -> BeautifulSoup:
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")
    except requests.exceptions.RequestException as e:
        raise ScraperError(f"Failed to fetch {url}: {e}")


def extract_rating(star_classes: List[str]) -> int:
    mapping = {
        "One": 1,
        "Two": 2,
        "Three": 3,
        "Four": 4,
        "Five": 5,
    }
    for cls in star_classes:
        if cls in mapping:
            return mapping[cls]
    return 0


def safe_get_text(element: PageElement | None) -> str:
    if element and hasattr(element, "get_text"):
        return element.get_text(strip=True)
    return ""


def scrape_book_details(book_url: str) -> Dict:
    soup = get_soup(book_url)

    try:
        title = safe_get_text(soup.find("h1"))

        # Description
        description = "No description available"
        description_header = soup.find("div", id="product_description")
        if description_header:
            desc_p = description_header.find_next_sibling("p")
            description = safe_get_text(desc_p)

        # Availability
        availability = safe_get_text(
            soup.find("p", class_="instock availability")
        )

        # Rating
        rating = 0
        rating_tag = soup.find("p", class_="star-rating")
        if isinstance(rating_tag, Tag):
            classes = rating_tag.get("class")
            if isinstance(classes, list):
                rating = extract_rating(classes)

        return {
            "title": title,
            "review_text": description,
            "rating": rating,
            "availability": availability,
            "author": "Unknown",
            "date": "N/A"
        }

    except Exception as e:
        raise ScraperError(f"Error parsing {book_url}: {e}")


def scrape_books(pages: int = 2) -> List[Dict]:
    all_data = []

    for page in range(1, pages + 1):
        url = BASE_URL.format(page)
        print(f"Scraping page {page}...")

        soup = get_soup(url)
        books = soup.find_all("article", class_="product_pod")

        for book in books:
            try:
                if not isinstance(book, Tag):
                    continue

                link_tag = book.find("a")
                if not isinstance(link_tag, Tag):
                    continue

                href = link_tag.get("href")
                if not isinstance(href, str):
                    continue

                clean_href = href.replace("../", "")
                book_url = f"http://books.toscrape.com/catalogue/{clean_href}"

                data = scrape_book_details(book_url)
                all_data.append(data)

                time.sleep(random.uniform(0.5, 1.5))

            except Exception as e:
                print(f"⚠️ Skipping book: {e}")
                continue

    return all_data


if __name__ == "__main__":
    data = scrape_books(pages=1)
    print(f"Scraped {len(data)} items")
    print(data[:2])