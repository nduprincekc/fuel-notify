"""
scraper.py - Web scraping module for fuely.ng/prices.
Targets exact HTML structure confirmed from fuely.ng live page.
"""

import logging
import random
import re
import time
from dataclasses import dataclass
from typing import List, Optional

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

FUELY_URL = "https://fuely.ng/prices"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
}

REQUEST_TIMEOUT = 20


@dataclass
class ScrapedPrice:
    location: str
    station: str
    price: float
    fuel_type: str = "Petrol"


def _extract_price(text: str) -> Optional[float]:
    if not text:
        return None
    cleaned = re.sub(r'[₦,\s]', '', text)
    cleaned = re.sub(r'/.*$', '', cleaned)
    try:
        value = float(cleaned)
        if 500 <= value <= 5000:
            return value
    except ValueError:
        pass
    return None


def fetch_page() -> Optional[str]:
    try:
        time.sleep(random.uniform(1, 2))
        session = requests.Session()
        session.headers.update(HEADERS)
        response = session.get(FUELY_URL, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        logger.info("Fetched fuely.ng — status: %s, size: %d bytes",
                    response.status_code, len(response.text))
        return response.text
    except requests.exceptions.ConnectionError as e:
        logger.error("Connection error: %s", e)
    except requests.exceptions.Timeout:
        logger.error("Timeout fetching fuely.ng")
    except requests.exceptions.RequestException as e:
        logger.error("Network error: %s", e)
    return None


def parse_prices(html: str) -> List[ScrapedPrice]:
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.find_all("div", class_="price-card")

    if not cards:
        logger.warning("No price cards found — page structure may have changed")
        return []

    logger.info("Found %d price cards on fuely.ng", len(cards))
    results = []

    for card in cards:
        try:
            # Fuel type
            chip = card.find("span", class_="chip")
            fuel_type = chip.get_text(strip=True) if chip else "Petrol"

            # Price
            price_el = card.find("h4", class_="price-value")
            if not price_el:
                continue
            price = _extract_price(price_el.get_text(strip=True))
            if not price:
                continue

            # Station name
            station_el = card.find("p", class_="mb-1")
            if station_el:
                for icon in station_el.find_all("i"):
                    icon.decompose()
                station = station_el.get_text(strip=True)
            else:
                station = "Unknown"

            # Location
            location_el = card.find("p", class_="mb-3")
            if location_el:
                for icon in location_el.find_all("i"):
                    icon.decompose()
                raw = location_el.get_text(strip=True)
                location = re.sub(r'\s+', ' ', raw).strip().strip(",").strip()
            else:
                location = "Nigeria"

            results.append(ScrapedPrice(
                location=location,
                station=station,
                price=price,
                fuel_type=fuel_type,
            ))

        except Exception as e:
            logger.warning("Error parsing card: %s", e)
            continue

    logger.info("Parsed %d fuel prices", len(results))
    return results


def scrape_fuel_prices() -> List[ScrapedPrice]:
    logger.info("Starting fuel price scrape from fuely.ng...")
    html = fetch_page()
    if not html:
        logger.error("Failed to fetch page")
        return []
    prices = parse_prices(html)
    if not prices:
        logger.error("No prices parsed")
        return []
    return prices


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print("\n=== Testing Fuel Price Scraper ===\n")
    prices = scrape_fuel_prices()
    if not prices:
        print("No prices found")
    else:
        print(f"\nFound {len(prices)} prices:\n")
        for p in prices:
            print(f"  {p.fuel_type:<8} | {p.location:<40} | {p.station[:35]:<35} | N{p.price:,.2f}")