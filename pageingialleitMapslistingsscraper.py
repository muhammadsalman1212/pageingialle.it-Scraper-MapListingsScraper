#!/usr/bin/env python3
import re
import csv
import time
import os
import json
from urllib.parse import urlparse, urlunparse, urlencode, parse_qs, urljoin
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from parsel import Selector

# =========================================================
# === 1️⃣ FIRST SCRAPER (COLLECT LISTING URLs) ============
# =========================================================

# ====== CONFIG ======
BASE_URLS = [
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=8.7074&ytop=45.29546&xbot=7.51538&ybot=44.80453",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=8.65721&ytop=44.62295&xbot=7.46519&ybot=44.12626",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=8.9935&ytop=44.67891&xbot=7.80148&ybot=44.1827",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=8.3803&ytop=44.56371&xbot=7.7843&ybot=44.31564",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=9.06777&ytop=45.67372&xbot=6.68373&ybot=44.6942",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=8.68028&ytop=46.06203&xbot=8.08428&ybot=45.82042",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=8.62917&ytop=45.55314&xbot=8.33117&ybot=45.43136",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=10.94515&ytop=45.09329&xbot=9.75313&ybot=44.60062",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=10.15518&ytop=45.80719&xbot=9.55918&ybot=45.56447",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=9.97093&ytop=46.20819&xbot=9.37493&ybot=45.96722",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=9.81887&ytop=46.43299&xbot=9.22287&ybot=46.19301",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=9.827&ytop=45.72466&xbot=9.529&ybot=45.60325",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=10.00427&ytop=45.31461&xbot=9.40827&ybot=45.06976",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=10.00446&ytop=44.82084&xbot=9.40846&ybot=44.57387",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=9.32587&ytop=45.03512&xbot=9.02787&ybot=44.91222",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=10.1043&ytop=44.79073&xbot=8.91228&ybot=44.29548",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=10.43743&ytop=44.33148&xbot=9.84143&ybot=44.08242",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.23335&ytop=44.57024&xbot=10.63735&ybot=44.3222",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=10.58105&ytop=44.65793&xbot=10.28305&ybot=44.53423",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=10.41909&ytop=44.42355&xbot=10.12109&ybot=44.29935",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.99999&ytop=44.43021&xbot=10.80797&ybot=43.93188",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.49796&ytop=43.79813&xbot=10.30594&ybot=43.29447",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.5272&ytop=43.65961&xbot=11.2292&ybot=43.5338",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=10.45809&ytop=43.561&xbot=10.30909&ybot=43.49802",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.31128&ytop=43.46885&xbot=11.01328&ybot=43.34264",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.37289&ytop=43.2724&xbot=10.77689&ybot=43.0189",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.02702&ytop=43.40397&xbot=10.72902&ybot=43.27762",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.74315&ytop=43.23415&xbot=10.55113&ybot=42.72578",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.8653&ytop=43.19762&xbot=11.2693&ybot=42.94381",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.92937&ytop=42.86352&xbot=11.33337&ybot=42.60833",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=12.67439&ytop=43.05948&xbot=12.07839&ybot=42.8051",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=12.91225&ytop=43.47886&xbot=12.31625&ybot=43.22622",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=13.7986&ytop=43.81845&xbot=12.60658&ybot=43.31496",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=13.44343&ytop=43.54807&xbot=13.14543&ybot=43.42203",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=12.90888&ytop=43.74878&xbot=12.61088&ybot=43.62316",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=12.86156&ytop=44.08335&xbot=11.66954&ybot=43.58209",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=12.56831&ytop=44.13593&xbot=12.27031&ybot=44.01112",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=12.43228&ytop=44.24939&xbot=12.13428&ybot=44.12482",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=12.3525&ytop=44.34821&xbot=12.0545&ybot=44.22385",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=12.38248&ytop=44.42046&xbot=12.08448&ybot=44.29625",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=12.29896&ytop=44.56527&xbot=12.00096&ybot=44.44137",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=12.50739&ytop=45.10126&xbot=11.31537&ybot=44.60867",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=12.98471&ytop=46.11636&xbot=10.60067&ybot=45.14455",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=12.5604&ytop=46.02401&xbot=11.9644&ybot=45.78223",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=13.20317&ytop=46.02993&xbot=12.60717&ybot=45.78818",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=13.40279&ytop=46.06805&xbot=12.80679&ybot=45.82647",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=13.57143&ytop=45.87102&xbot=13.42243&ybot=45.81051",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=13.62127&ytop=45.93606&xbot=13.47227&ybot=45.87562",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=13.34242&ytop=46.55113&xbot=12.74642&ybot=46.31167",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=12.76809&ytop=46.74085&xbot=11.57607&ybot=46.26254",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.12562&ytop=46.39309&xbot=10.52962&ybot=46.15293",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=10.6198&ytop=46.28391&xbot=10.0238&ybot=46.04327",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=10.65058&ytop=46.49677&xbot=10.05458&ybot=46.25707",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.59808&ytop=46.0515&xbot=11.00208&ybot=45.80984",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.61928&ytop=46.29834&xbot=11.02328&ybot=46.05776",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.83788&ytop=46.63771&xbot=11.24188&ybot=46.39863",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=11.99184&ytop=46.34385&xbot=11.39584&ybot=46.10347",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=12.69978&ytop=46.17036&xbot=10.31574&ybot=45.19949",
    "https://www.paginegialle.it/mappa/Impresa%20di%20costruzioni/Italia?xtop=10.39347&ytop=45.49528&xbot=9.79747&ybot=45.25121"

]

OUTPUT_CSV = "paginegialle_all_urls_all_northitalyconstruction.csv"
BROWSER_HEADLESS = True
NAV_TIMEOUT_MS = 20000
PAGE_DELAY = 2
MAX_EMPTY_PAGES = 3
# =====================

def make_page_url(base_url, page_num):
    """Convert a base map URL into a paginated URL with p-{page_num}."""
    parsed = urlparse(base_url)
    path = parsed.path.rstrip("/") + f"/p-{page_num}"
    return urlunparse((parsed.scheme, parsed.netloc, path, "", parsed.query, ""))

def scrape_links_from_page(html, page_url):
    sel = Selector(text=html)
    results = []
    anchors = sel.css("a.bttn.bttn--sm.bttn-minisito")
    for a in anchors:
        href = a.attrib.get("href")
        title = a.attrib.get("title", "")
        text = a.xpath("string(.)").get() or ""
        text = re.sub(r"\s+", " ", text).strip()
        if href:
            full = urljoin(page_url, href)
            results.append({
                "href": href,
                "full_url": full,
                "title": title.strip(),
                "text": text
            })
    return results

def write_csv(rows, base_url, page_num):
    fieldnames = ["base_url", "page", "scraped_at", "href", "full_url", "title", "text"]
    write_header = not os.path.exists(OUTPUT_CSV)
    with open(OUTPUT_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        for r in rows:
            writer.writerow({
                "base_url": base_url,
                "page": page_num,
                "scraped_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "href": r["href"],
                "full_url": r["full_url"],
                "title": r["title"],
                "text": r["text"],
            })

def scrape_for_base_url(base_url, page, context):
    page_num = 1
    empty_count = 0

    while True:
        url = make_page_url(base_url, page_num)
        print(f"[+] {base_url} → Page {page_num} | {url}")

        try:
            page.goto(url, timeout=70000)
            time.sleep(1)
            html = page.content()
            links = scrape_links_from_page(html, url)

            seen = set()
            deduped = []
            for item in links:
                if item["full_url"] not in seen:
                    seen.add(item["full_url"])
                    deduped.append(item)

            print(f"    Found {len(deduped)} listings")
            if deduped:
                write_csv(deduped, base_url, page_num)
                empty_count = 0
            else:
                empty_count += 1
                print(f"    Empty page ({empty_count}/{MAX_EMPTY_PAGES})")

            if empty_count >= MAX_EMPTY_PAGES:
                print(f"[!] No more results for {base_url}, stopping.")
                break

            page_num += 1
            time.sleep(PAGE_DELAY)

        except PlaywrightTimeoutError:
            print(f"[!] Timeout on {url}, skipping.")
            break
        except Exception as e:
            print(f"[!] Error on {url}: {e}")
            break

def run_first_scraper(context, page):
    print("[*] Starting FIRST SCRAPER (collecting all URLs)")
    for base_url in BASE_URLS:
        print(f"\n==============================\nScraping BASE URL: {base_url}\n==============================")
        scrape_for_base_url(base_url, page, context)
    print(f"[*] Done! All results saved in {OUTPUT_CSV}")

# =========================================================
# === 2️⃣ SECOND SCRAPER (DETAILS for each listing) =======
# =========================================================

URLS_CSV = OUTPUT_CSV
RESULTS_CSV = "paginegialle_northitaly-Construction-listings.csv"

def extract_jsonld_from_html(html):
    sel = Selector(text=html)
    scripts = sel.css('script[type="application/ld+json"]::text').getall()
    out = []
    for s in scripts:
        try:
            data = json.loads(s)
            if isinstance(data, list):
                out.extend(data)
            else:
                out.append(data)
        except json.JSONDecodeError:
            continue
    return out

def flatten_jsonld_object(j):
    out = {
        "name": j.get("name", ""),
        "url": j.get("url", ""),
        "description": j.get("description", ""),
        "logo": j.get("logo", ""),
        "image": j.get("image", ""),
        "vatID": j.get("vatID", ""),
        "telephone": j.get("telephone", ""),
        "faxNumber": j.get("faxNumber", ""),
        "email": j.get("email", ""),
        "address_street": "",
        "address_locality": "",
        "address_region": "",
        "postalCode": "",
        "latitude": "",
        "longitude": "",
        "raw_jsonld": json.dumps(j, ensure_ascii=False)
    }
    addr = j.get("address") or {}
    if isinstance(addr, dict):
        out["address_street"] = addr.get("streetAddress", "")
        out["address_locality"] = addr.get("addressLocality", "")
        out["address_region"] = addr.get("addressRegion", "")
        out["postalCode"] = addr.get("postalCode", "")
    geo = j.get("geo") or {}
    if isinstance(geo, dict):
        out["latitude"] = geo.get("latitude", "")
        out["longitude"] = geo.get("longitude", "")
    return out

def find_emails_and_phones(html):
    emails = set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", html))
    phones = set(re.findall(r"\+?\d[\d\s().-]{6,}\d", html))
    return list(emails), list(phones)

def safe_text(val):
    if val is None:
        return ""
    return str(val).replace("\n", " ").replace("\r", " ").strip()

def load_urls_from_csv(file_path):
    urls = []
    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header:
            try:
                url_index = header.index("full_url")
            except ValueError:
                url_index = 0
        else:
            url_index = 0
        for row in reader:
            if len(row) > url_index and row[url_index].strip():
                urls.append(row[url_index].strip())
    return urls

def scrape_listing_details(page, listing_url):
    try:
        page.goto(listing_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(0.8)
        listing_html = page.content()
    except PlaywrightTimeoutError:
        print(f"❌ Timeout on listing {listing_url}, skipping.")
        return None
    except Exception as e:
        print(f"⚠️ Error loading {listing_url}: {e}")
        return None

    jsonlds = extract_jsonld_from_html(listing_html)
    json_row = None
    for j in jsonlds:
        if isinstance(j, dict) and j.get("@type") and ("LocalBusiness" in str(j.get("@type")) or "Organization" in str(j.get("@type"))):
            json_row = flatten_jsonld_object(j)
            break
    if not json_row and jsonlds:
        json_row = flatten_jsonld_object(jsonlds[0])
    if not json_row:
        json_row = {
            "name": "",
            "url": listing_url,
            "description": "",
            "logo": "",
            "image": "",
            "vatID": "",
            "telephone": "",
            "faxNumber": "",
            "email": "",
            "address_street": "",
            "address_locality": "",
            "address_region": "",
            "postalCode": "",
            "latitude": "",
            "longitude": "",
            "raw_jsonld": ""
        }

    emails, phones = find_emails_and_phones(listing_html)
    if emails and not json_row.get("email"):
        json_row["email"] = " | ".join(emails)
    if phones and not json_row.get("telephone"):
        json_row["telephone"] = " | ".join(phones)

    sel = Selector(text=listing_html)
    if not json_row.get("name"):
        name = sel.css("h1::text, h2::text").get()
        if name:
            json_row["name"] = name.strip()
    if not json_row.get("description"):
        desc = sel.css(".search-itm__dsc::text, .description::text, .desc::text").get()
        if desc:
            json_row["description"] = desc.strip()

    json_row["source_url"] = listing_url
    return json_row

def run_second_scraper(context, page):
    print("\n[*] Starting SECOND SCRAPER (listing details)\n")
    all_listing_urls = load_urls_from_csv(URLS_CSV)
    print(f"📄 Total URLs to process: {len(all_listing_urls)}")

    rows = []
    for idx, listing in enumerate(all_listing_urls, start=1):
        print(f"[{idx}/{len(all_listing_urls)}] Visiting {listing}")
        data = scrape_listing_details(page, listing)
        if data:
            rows.append(data)
        time.sleep(0.4)

    if rows:
        keys = [
            "source_url", "name", "url", "description", "logo", "image", "vatID",
            "telephone", "faxNumber", "email", "address_street", "address_locality",
            "address_region", "postalCode", "latitude", "longitude", "raw_jsonld"
        ]
        with open(RESULTS_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            for r in rows:
                out = {k: safe_text(r.get(k, "")) for k in keys}
                writer.writerow(out)
        print(f"✅ Saved {len(rows)} listings to {RESULTS_CSV}")
    else:
        print("⚠️ No rows scraped.")
    print("🎯 Done with second scraper!")

# =========================================================
# === 🚀 Combined Main Runner ============================
# =========================================================

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        # Run first scraper (collect URLs)
        run_first_scraper(context, page)

        # Run second scraper (scrape details)
        run_second_scraper(context, page)

        context.close()
        browser.close()

    print("\n✅ All scraping completed successfully!\n")

if __name__ == "__main__":
    main()
