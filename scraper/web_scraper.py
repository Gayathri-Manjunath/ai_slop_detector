"""
Web scraper module for AI Slop Detector.
Fetches a URL and extracts the main readable text (paragraph content)
from the page, stripping out navigation, scripts, and other noise.
"""

import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/125.0 Safari/537.36"
    )
}

NOISE_TAGS = ["script", "style", "nav", "footer", "header", "aside", "form", "iframe", "noscript"]


def scrape_text_from_url(url: str, timeout: int = 10) -> str:
    """
    Fetches a web page and extracts readable paragraph text.

    Args:
        url: The target page URL.
        timeout: Request timeout in seconds.

    Returns:
        Cleaned plain text extracted from <p> tags.

    Raises:
        requests.exceptions.RequestException: on network/HTTP errors.
    """
    response = requests.get(url, headers=HEADERS, timeout=timeout)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup(NOISE_TAGS):
        tag.decompose()

    paragraphs = soup.find_all("p")
    text = " ".join(p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True))

    # Fallback: if no <p> tags found, grab all visible text
    if not text:
        text = soup.get_text(separator=" ", strip=True)

    return text.strip()
