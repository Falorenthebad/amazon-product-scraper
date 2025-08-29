import re
import time
import random
import sys
import shutil
from dataclasses import dataclass
from typing import List, Optional, Tuple
from urllib.parse import urlencode, quote_plus
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.amazon.com"
SEARCH_PATH = "/s"

HEADERS_POOL = [
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    },
    {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Safari/605.1.15",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    },
]

RE_PRICE = re.compile(r"(\d+(?:[,\d]{0,3})*(?:\.\d{1,2})?)")

@dataclass
class Product:
    title: str
    url: str
    price: Optional[float]
    rating: Optional[float]
    reviews_count: Optional[int]
    asin: Optional[str]


def make_line(char: str = "─") -> str:
    width = shutil.get_terminal_size((80, 20)).columns
    return char * max(40, min(120, width))


def build_search_url(query: str,
                     page: int = 1,
                     min_price: Optional[float] = None,
                     max_price: Optional[float] = None) -> str:
    params = {"k": query}
    if page > 1:
        params["page"] = page
    if min_price is not None:
        params["low-price"] = int(min_price)
    if max_price is not None:
        params["high-price"] = int(max_price)
    query_str = urlencode(params, quote_via=quote_plus)
    return f"{BASE_URL}{SEARCH_PATH}?{query_str}"


def get_soup(url: str,
             session: requests.Session,
             attempt: int = 1,
             max_attempts: int = 3) -> Optional[BeautifulSoup]:
    try:
        headers = random.choice(HEADERS_POOL)
        resp = session.get(url, headers=headers, timeout=20)
        text_lower = resp.text.lower() if resp.text else ""
        if (resp.status_code != 200 or
            "automated access" in text_lower or
            "captcha" in text_lower):
            if attempt < max_attempts:
                time.sleep(random.uniform(2.0, 5.0) * attempt)
                return get_soup(url, session, attempt + 1, max_attempts)
            return None
        return BeautifulSoup(resp.text, "lxml")
    except requests.RequestException:
        if attempt < max_attempts:
            time.sleep(random.uniform(2.0, 5.0) * attempt)
            return get_soup(url, session, attempt + 1, max_attempts)
        return None


def extract_price(text: str) -> Optional[float]:
    m = RE_PRICE.search(text.replace(",", ""))
    if not m:
        return None
    try:
        return float(m.group(1))
    except ValueError:
        return None


def parse_price_from_container(container: BeautifulSoup) -> Optional[float]:
    offscreen = container.select_one("span.a-offscreen")
    if offscreen and offscreen.text.strip():
        val = extract_price(offscreen.text)
        if val is not None:
            return val
    whole = container.select_one("span.a-price > span.a-price-whole")
    fraction = container.select_one("span.a-price > span.a-price-fraction")
    if whole:
        whole_txt = whole.get_text(strip=True).replace(",", "")
        frac_txt = fraction.get_text(strip=True) if fraction else "00"
        val = extract_price(f"{whole_txt}.{frac_txt}")
        if val is not None:
            return val
    secondary = container.find(text=RE_PRICE)
    if secondary:
        val = extract_price(str(secondary))
        if val is not None:
            return val
    return None


def parse_rating_and_reviews(container: BeautifulSoup) -> Tuple[Optional[float], Optional[int]]:
    rating = None
    alt = container.select_one("span.a-icon-alt")
    if alt and "out of 5" in alt.get_text():
        num_match = RE_PRICE.search(alt.get_text())
        if num_match:
            try:
                rating = float(num_match.group(1))
            except ValueError:
                rating = None
    reviews_count = None
    reviews_el = container.select_one('[href*="#customerReviews"] .s-underline-text, a[href*="#customerReviews"] .s-underline-text')
    if not reviews_el:
        reviews_el = container.select_one(".s-underline-text")
    if reviews_el:
        digits = re.sub(r"[^\d]", "", reviews_el.get_text())
        if digits:
            try:
                reviews_count = int(digits)
            except ValueError:
                reviews_count = None
    return rating, reviews_count


def parse_results_classic(soup: BeautifulSoup) -> List[Product]:
    results: List[Product] = []
    items = soup.select("div.s-result-item[data-asin]")
    if not items:
        items = soup.select("div[data-component-type='s-search-result']")
    for item in items:
        asin = item.get("data-asin") or None
        title_anchor = item.select_one("h2 a.a-link-normal")
        if not title_anchor:
            title_anchor = item.select_one("a.a-link-normal.s-line-clamp-2")
        if not title_anchor:
            continue
        title = title_anchor.get_text(" ", strip=True)
        href = (title_anchor.get("href") or "").strip()
        if not href:
            continue
        if href.startswith("/"):
            url = BASE_URL + href.split("?")[0]
        elif href.startswith("http"):
            url = href.split("?")[0]
        else:
            url = BASE_URL + "/" + href.lstrip("/")
        price = parse_price_from_container(item)
        rating, reviews_count = parse_rating_and_reviews(item)
        results.append(Product(
            title=title, url=url, price=price,
            rating=rating, reviews_count=reviews_count, asin=asin
        ))
    return results


def parse_results_alternate(soup: BeautifulSoup) -> List[Product]:
    results: List[Product] = []
    anchors = soup.select(
        'div[data-cy="title-recipe"] a.a-link-normal.s-link-style.a-text-normal'
    )
    if not anchors:
        anchors = soup.select(
            'a.a-link-normal.s-link-style.a-text-normal.s-line-clamp-4, '
            'a.a-link-normal.s-link-style.a-text-normal.s-line-clamp-2'
        )
    for a in anchors:
        title = a.get_text(" ", strip=True)
        href = (a.get("href") or "").strip()
        if not href or not title:
            continue
        if href.startswith("/"):
            url = BASE_URL + href.split("?")[0]
        elif href.startswith("http"):
            url = href.split("?")[0]
        else:
            url = BASE_URL + "/" + href.lstrip("/")
        container = a
        for _ in range(5):
            parent = container.parent
            if not parent:
                break
            container = parent
            if (container.select_one('div[data-cy="price-recipe"], .s-price-instructions-style, span.a-offscreen')
                or container.select_one('div[data-cy="reviews-block"], .a-icon-alt')):
                break
        asin = None
        holder = container
        for _ in range(5):
            if hasattr(holder, "get") and holder.get("data-asin"):
                asin = holder.get("data-asin")
                break
            holder = holder.parent if holder else None
            if holder is None:
                break
        price = parse_price_from_container(container)
        rating, reviews_count = parse_rating_and_reviews(container)
        results.append(Product(
            title=title, url=url, price=price,
            rating=rating, reviews_count=reviews_count, asin=asin
        ))
    return dedupe_products(results)


def dedupe_products(products: List[Product]) -> List[Product]:
    seen = set()
    out = []
    for p in products:
        if p.url in seen:
            continue
        seen.add(p.url)
        out.append(p)
    return out


def parse_results(soup: BeautifulSoup) -> List[Product]:
    classic = parse_results_classic(soup)
    if len(classic) >= 5:
        return classic
    alt = parse_results_alternate(soup)
    merged = dedupe_products(classic + alt)
    return merged


def human_sleep(low: float = 1.2, high: float = 2.8):
    time.sleep(random.uniform(low, high))


def main():
    try:
        query = input("Search item: ").strip()
        if not query:
            print("Search term is required.")
            sys.exit(1)
        min_price_in = input("Min price USD (Optional): ").strip()
        max_price_in = input("Max price USD (Optional): ").strip()
        count_in = input("How many items to fetch (Default 10): ").strip()
        min_price = float(min_price_in) if min_price_in else None
        max_price = float(max_price_in) if max_price_in else None
        try:
            target_count = int(count_in) if count_in else 10
            if target_count <= 0:
                raise ValueError()
        except ValueError:
            print("Invalid count.")
            sys.exit(1)
        session = requests.Session()
        collected: List[Product] = []
        page = 1
        MAX_PAGES = 20
        while len(collected) < target_count and page <= MAX_PAGES:
            url = build_search_url(query, page=page, min_price=min_price, max_price=max_price)
            print(f"\nFetching page {page}: {url}")
            soup = get_soup(url, session)
            if soup is None:
                print("Failed to load (possibly blocked). Stopping.")
                break
            products = parse_results(soup)
            if not products:
                print("No products found on this page.")
                break
            seen_urls = set(p.url for p in collected)
            for p in products:
                if p.url not in seen_urls:
                    collected.append(p)
                    seen_urls.add(p.url)
                if len(collected) >= target_count:
                    break
            page += 1
            human_sleep()
        if not collected:
            print("\nNo products matched your criteria.")
            return
        thin = make_line("─")
        thick = make_line("═")
        show_n = min(len(collected), target_count)
        print(f"\n{thick}")
        title = f"RESULTS (showing up to {show_n} items)"
        print(title.center(len(thick)))
        print(f"{thick}")
        for i, p in enumerate(collected[:target_count], start=1):
            price_str = f"${p.price:.2f}" if p.price is not None else "N/A"
            rating_str = f"{p.rating:.1f}/5" if p.rating is not None else "N/A"
            reviews_str = f"{p.reviews_count:,}" if p.reviews_count is not None else "N/A"
            print(thin)
            print(f"{i:02d} | {p.title}")
            print(thin)
            print(f"Price   : {price_str}")
            print(f"Rating  : {rating_str}")
            print(f"Reviews : {reviews_str}")
            if p.asin:
                print(f"ASIN    : {p.asin}")
            print(f"URL     : {p.url}")
        print(thin)
        print("End of list".center(len(thin)))
        print(thick)
    except KeyboardInterrupt:
        print("\nInterrupted by user.")

if __name__ == "__main__":
    main()
