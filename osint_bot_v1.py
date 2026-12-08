#!/usr/bin/env python3
"""
Phone & Email Public OSINT Helper
- Uses public search results only; does not access private accounts.
- IP location is approximate and is not device GPS.
- Use only for lawful, authorized research.
"""

import ipaddress
import json
import os
import re
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

import phonenumbers
import requests
from ddgs import DDGS
from phonenumbers import carrier, geocoder


# ---------------- CONFIG ----------------
DEFAULT_REGION = "KE"
RESULTS_DIR = Path("results")
SEARCH_RESULTS_PER_QUERY = 5
SEARCH_DELAY_SECONDS = 0.4
REQUEST_TIMEOUT = 15
USER_AGENT = "PublicOSINTHelper/1.0 (public web search)"
SOCIAL_PLATFORMS = [
    ("Instagram", "instagram.com"),
    ("Facebook", "facebook.com"),
    ("LinkedIn", "linkedin.com"),
    ("X", "x.com"),
    ("TikTok", "tiktok.com"),
    ("GitHub", "github.com"),
    ("YouTube", "youtube.com"),
    ("Snapchat", "snapchat.com"),
    ("WeChat", "wechat.com"),
    ("Weixin", "weixin.qq.com"),
    ("Truecaller", "truecaller.com"),
    ("Discord", "discord.com"),
    ("Telegram", "t.me"),
    ("Telegram", "telegram.org"),
    ("Reddit", "reddit.com"),
    ("Pinterest", "pinterest.com"),
    ("Threads", "threads.net"),
    ("Tumblr", "tumblr.com"),
    ("Medium", "medium.com"),
    ("Quora", "quora.com"),
    ("Mastodon", "mastodon.social"),
    ("Bluesky", "bsky.app"),
    ("Twitch", "twitch.tv"),
    ("Steam", "steamcommunity.com"),
    ("Microsoft", "microsoft.com"),
    ("Google", "google.com"),
    ("Apple", "apple.com"),
    ("Gravatar", "gravatar.com"),
    ("Keybase", "keybase.io"),
    ("Behance", "behance.net"),
    ("Dribbble", "dribbble.com"),
]


def make_results_folder(case_name):
    """Create a unique, safe case folder and return it as a Path."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", case_name).strip("_")[:48]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder = RESULTS_DIR / f"{timestamp}_{safe_name or 'case'}"
    # Avoid collisions if two cases start in the same second.
    suffix = 1
    while folder.exists():
        folder = RESULTS_DIR / f"{timestamp}_{safe_name}_{suffix}"
        suffix += 1
    folder.mkdir(parents=True, exist_ok=False)
    return folder


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def save_search_report(results_folder, results, case_name):
    save_json(results_folder / "search_results.json", results)
    text_path = results_folder / "search_results.txt"
    with open(text_path, "w", encoding="utf-8") as file:
        file.write("PUBLIC WEB SEARCH REPORT\n")
        file.write("=" * 60 + "\n")
        file.write(f"Generated: {datetime.now().isoformat(timespec='seconds')}\n")
        file.write(f"Case: {case_name}\n")
        file.write(f"Unique results: {len(results)}\n")
        file.write("Note: Search results are leads, not identity verification.\n")
        for index, item in enumerate(results, 1):
            file.write("\n" + "-" * 60 + "\n")
            file.write(f"RESULT {index}\n")
            file.write(f"Query: {item.get('query', '')}\n")
            file.write(f"Title: {item.get('title', '')}\n")
            file.write(f"URL: {item.get('url', '')}\n")
            file.write(f"Snippet: {item.get('snippet', '')}\n")
    return text_path


def search_and_save(queries, case_name, results_folder=None, max_results=SEARCH_RESULTS_PER_QUERY):
    """Run deduplicated public web searches and save JSON + text reports."""
    if results_folder is None:
        results_folder = make_results_folder(case_name)
    else:
        results_folder = Path(results_folder)
        results_folder.mkdir(parents=True, exist_ok=True)

    results = []
    seen_urls = set()
    unique_queries = list(dict.fromkeys(q.strip() for q in queries if q and q.strip()))
    print(f"\n--- PUBLIC WEB SEARCH ({len(unique_queries)} queries) ---")

    try:
        with DDGS() as engine:
            for number, query in enumerate(unique_queries, 1):
                print(f"[{number}/{len(unique_queries)}] Searching: {query}")
                try:
                    rows = engine.text(
                        query,
                        max_results=max_results,
                        region="wt-wt",
                        safesearch="moderate",
                    )
                    for row in rows or []:
                        url = row.get("href") or row.get("url") or ""
                        if not url:
                            continue
                        normalized = url.rstrip("/").lower()
                        if normalized in seen_urls:
                            continue
                        seen_urls.add(normalized)
                        results.append({
                            "query": query,
                            "title": row.get("title", ""),
                            "url": url,
                            "snippet": row.get("body", ""),
                        })
                except Exception as error:
                    # Some engines return "no results" as an exception; keep other queries running.
                    print(f"  Query skipped ({type(error).__name__}): {error}")
                if number < len(unique_queries):
                    time.sleep(SEARCH_DELAY_SECONDS)
    except Exception as error:
        print(f"Search provider unavailable: {error}")

    text_path = save_search_report(results_folder, results, case_name)
    print(f"\nSearch complete: {len(results)} unique results")
    print(f"Folder: {results_folder}")
    print(f"Text report: {text_path}")
    print(f"JSON report: {results_folder / 'search_results.json'}")
    return results_folder


def phone_lookup(number):
    print("\n--- PHONE NUMBER DETAILS ---")
    try:
        parsed = phonenumbers.parse(number.strip(), DEFAULT_REGION)
        if not phonenumbers.is_valid_number(parsed):
            print("Number is not valid according to the numbering plan.")
            return

        e164 = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        national = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.NATIONAL)
        print("International:", e164)
        print("National:", national)
        print("Country/region:", geocoder.description_for_number(parsed, "en") or "Unknown")
        print("Carrier metadata:", carrier.name_for_number(parsed, "en") or "Unavailable")
        print("Number type:", phonenumbers.number_type(parsed))
        print("Note: carrier/region metadata may be incomplete or outdated.")
        print("Public search URL:", "https://www.google.com/search?q=" + quote(f'"{e164}"'))
    except phonenumbers.NumberParseException:
        print("Could not parse the phone number. Include country code, e.g. +254...")


def phone_public_search(number):
    try:
        parsed = phonenumbers.parse(number.strip(), DEFAULT_REGION)
        if not phonenumbers.is_valid_number(parsed):
            print("Invalid phone number.")
            return
        e164 = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        national = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.NATIONAL)
        digits = "".join(ch for ch in e164 if ch.isdigit())
        queries = [
            f'"{e164}"',
            f'"{national}"',
            f'"{digits}"',
        ]
        search_and_save(queries, f"phone_{digits}")
    except phonenumbers.NumberParseException:
        print("Could not parse the phone number.")


def email_queries(email):
    """Create one public search query per platform, plus broad exact-match queries."""
    queries = [
        f'"{email}"',
        f'"{email}" profile',
        f'"{email}" contact',
        f'"{email}" username',
    ]
    for platform_name, domain in SOCIAL_PLATFORMS:
        queries.append(f'"{email}" site:{domain}')
    return queries


def email_lookup(email):
    email = email.strip()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        print("Please enter a valid-looking email address.")
        return

    print("\n--- EMAIL PUBLIC OSINT LOOKUP ---")
    print("Searching public indexed pages. Results do not prove account ownership.")
    results_folder = search_and_save(email_queries(email), "email_lookup")
    check_email_breach(email, results_folder)
    print("\nEmail lookup finished.")
    print(f"Case folder: {results_folder}")


def check_email_breach(email, results_folder):
    """HIBP account breach lookup; requires a valid authorized API key."""
    print("\n--- HAVE I BEEN PWNED BREACH CHECK ---")
    api_key = os.getenv("HIBP_API_KEY")
    report = {"email": email, "status": "not_checked", "breaches": []}

    if not api_key:
        print("Skipped: HIBP_API_KEY is not configured.")
        report["status"] = "api_key_not_configured"
        save_json(Path(results_folder) / "breach_report.json", report)
        return

    url = "https://haveibeenpwned.com/api/v3/breachedAccount/" + quote(email, safe="")
    headers = {
        "hibp-api-key": api_key,
        "user-agent": USER_AGENT,
    }
    try:
        response = requests.get(
            url,
            headers=headers,
            params={"truncateResponse": "false"},
            timeout=REQUEST_TIMEOUT,
        )
        if response.status_code == 200:
            breaches = response.json()
            report = {"email": email, "status": "breaches_found",
                      "count": len(breaches), "breaches": breaches}
            print(f"Breaches returned: {len(breaches)}")
            for breach in breaches:
                print("-", breach.get("Name"), breach.get("BreachDate"),
                      "| exposed categories:", ", ".join(breach.get("DataClasses", [])))
        elif response.status_code == 404:
            report = {"email": email, "status": "no_publicly_disclosable_breaches", "count": 0, "breaches": []}
            print("No publicly disclosable breach results returned.")
        else:
            report = {"email": email, "status": "api_error",
                      "http_status": response.status_code, "breaches": []}
            print("HIBP returned HTTP", response.status_code)
    except requests.RequestException as error:
        report = {"email": email, "status": "connection_error", "error": str(error), "breaches": []}
        print("HIBP connection error:", error)

    save_json(Path(results_folder) / "breach_report.json", report)
    print("Breach report saved.")


def ip_geolocation(ip_text):
    print("\n--- PUBLIC IP GEOLOCATION ---")
    try:
        ip = ipaddress.ip_address(ip_text.strip())
        if not ip.is_global:
            print("This is not a globally routable public IP address.")
            return
    except ValueError:
        print("Invalid IP address.")
        return

    # ip-api's free endpoint is HTTP; data is approximate network geolocation.
    url = f"http://ip-api.com/json/{ip}"
    fields = "status,message,query,country,regionName,city,zip,lat,lon,timezone,isp,org,as,mobile,proxy,hosting"
    try:
        response = requests.get(url, params={"fields": fields}, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        if data.get("status") != "success":
            print("Lookup failed:", data.get("message", "Unknown error"))
            return
        for label, key in [
            ("IP", "query"), ("Country", "country"), ("Region", "regionName"),
            ("City", "city"), ("Postal code", "zip"), ("Timezone", "timezone"),
            ("ISP", "isp"), ("Organization", "org"), ("ASN", "as"),
            ("Mobile network", "mobile"), ("Proxy/VPN indicator", "proxy"),
            ("Hosting network", "hosting"),
        ]:
            print(f"{label}: {data.get(key)}")
        lat, lon = data.get("lat"), data.get("lon")
        if lat is not None and lon is not None:
            print(f"Map: https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=10/{lat}/{lon}")
        print("Accuracy: approximate IP/network location, not device GPS.")
    except requests.RequestException as error:
        print("IP geolocation request failed:", error)


def check_wayback(url):
    print("\n--- WAYBACK ARCHIVE CHECK ---")
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        print("Enter a full http:// or https:// URL.")
        return
    try:
        response = requests.get(
            "https://archive.org/wayback/available",
            params={"url": url},
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        closest = response.json().get("archived_snapshots", {}).get("closest")
        if closest:
            print("Snapshot date:", closest.get("timestamp"))
            print("Archive URL:", closest.get("url"))
        else:
            print("No snapshot returned for this URL.")
    except requests.RequestException as error:
        print("Archive lookup failed:", error)


def main():
    print("=" * 42)
    print(" PHONE & EMAIL PUBLIC OSINT HELPER")
    print("=" * 42)
    print("1. Phone number details")
    print("2. Email public search + breach check")
    print("3. Public IP geolocation")
    print("4. Search public web for phone number")
    print("5. Check archived webpage")
    choice = input("\nChoose option: ").strip()

    if choice == "1":
        phone_lookup(input("Enter phone number (e.g. +254712345678): "))
    elif choice == "2":
        email_lookup(input("Enter email address: "))
    elif choice == "3":
        ip_geolocation(input("Enter public IP address: "))
    elif choice == "4":
        phone_public_search(input("Enter phone number: "))
    elif choice == "5":
        check_wayback(input("Enter webpage URL: "))
    else:
        print("Invalid choice.")


if __name__ == "__main__":
    main()
