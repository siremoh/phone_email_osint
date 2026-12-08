
import re
import socket
import phonenumbers
import dns.resolver
import ipaddress
import requests
import webbrowser
import os
import json

from urllib.parse import quote
from datetime import datetime
from pathlib import Path
from ddgs import DDGS
from phonenumbers import geocoder, carrier

def phone_lookup(number):
    print("\n--- PHONE OSINT ---")

    try:
        parsed = phonenumbers.parse(number, "KE")

        if not phonenumbers.is_valid_number(parsed):
            print("Number: Invalid or not recognized")
            return

        international = phonenumbers.format_number(
            parsed,
            phonenumbers.PhoneNumberFormat.E164
        )

        print("International:", international)
        print("Country:", geocoder.description_for_number(parsed, "en"))
        print("Carrier:", carrier.name_for_number(parsed, "en"))
        print("Number type:", phonenumbers.number_type(parsed))

        search_url = (
            "https://www.google.com/search?q="
            + quote('"' + international + '"')
        )

        print("Public search:", search_url)

    except phonenumbers.NumberParseException:
        print("Could not parse this phone number.")



def email_social_search(email, results_folder):
    print("\n--- PUBLIC SOCIAL MEDIA SEARCH ---")

    queries = [
        f'"{email}"',
        f'"{email}" site:instagram.com',
        f'"{email}" site:facebook.com',
        f'"{email}" site:linkedin.com',
        f'"{email}" site:x.com',
        f'"{email}" site:tiktok.com',
        f'"{email}" site:github.com',
    ]

    if results_folder is None:
        timestamp = datetime.now().strftime(
            "%Y-%m-%d_%H-%M-%S"
        )

        results_folder = (
            Path("results") /
            f"{timestamp}_email_social_search"
        )

        results_folder.mkdir(
            parents=True,
            exist_ok=True
        )

def ip_geolocation(ip_address):
    print("\n--- IP GEOLOCATION ---")

    try:
        ip = ipaddress.ip_address(ip_address.strip())
        if not ip.is_global:
            print("This is not a public IP address.")
            print("Private/local IPs cannot be geolocated this way.")
            return

        url = f"http://ip-api.com/json/{ip}"

        params = {
            "fields": (
                "status,message,query,country,regionName,"
                "city,zip,lat,lon,timezone,isp,org,as,"
                "mobile,proxy,hosting"
            )
        }

        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        response.raise_for_status()
        data = response.json()

        if data.get("status") != "success":
            print("Lookup failed:", data.get("message"))
            return

        print("IP:", data.get("query"))
        print("Country:", data.get("country"))
        print("Region:", data.get("regionName"))
        print("City:", data.get("city"))
        print("Postal code:", data.get("zip"))
        print("Timezone:", data.get("timezone"))
        print("ISP:", data.get("isp"))
        print("Organization:", data.get("org"))
        print("Network:", data.get("as"))

        print("Latitude:", data.get("lat"))
        print("Longitude:", data.get("lon"))

        print("Mobile network:", data.get("mobile"))
        print("Proxy/VPN indicator:", data.get("proxy"))
        print("Hosting network:", data.get("hosting"))

        lat = data.get("lat")
        lon = data.get("lon")

        if lat is not None and lon is not None:
            map_url = (
                f"https://www.openstreetmap.org/"
                f"?mlat={lat}&mlon={lon}#map=12/{lat}/{lon}"
            )

            print("Map:", map_url)

        print("\nAccuracy: Approximate IP-based location")

    except ValueError:
        print("Invalid IP address.")

    except requests.RequestException as error:
        print("Network/API error:", error)


def phone_public_search(number):
    print("\n--- PHONE NUMBER PUBLIC SEARCH ---")

    try:
        parsed = phonenumbers.parse(number, "KE")

        if not phonenumbers.is_valid_number(parsed):
            print("Invalid phone number.")
            return

        e164 = phonenumbers.format_number(
            parsed,
            phonenumbers.PhoneNumberFormat.E164
        )

        national = phonenumbers.format_number(
            parsed,
            phonenumbers.PhoneNumberFormat.NATIONAL
        )

        digits = "".join(
            character for character in e164
            if character.isdigit()
        )

        queries = [
            f'"{e164}"',
            f'"{national}"',
            f'"{digits}"'
        ]

        queries = list(dict.fromkeys(queries))

        search_and_save(
            queries,
            "phone_" + digits
        )

    except phonenumbers.NumberParseException:
        print("Could not parse phone number.")

def search_and_save(queries, case_name):
    print("\n--- AUTOMATED PUBLIC SEARCH ---")

    # Create a safe folder name
    safe_name = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        case_name
    )[:50]

    timestamp = datetime.now().strftime(
        "%Y-%m-%d_%H-%M-%S"
    )

    results_folder = (
        Path("results") /
        f"{timestamp}_{safe_name}"
    )

    results_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    all_results = []
    seen_urls = set()

    try:
        with DDGS() as search_engine:

            for query in queries:
                print("\nSearching:", query)

                try:
                    results = search_engine.text(
                        query,
                        max_results=10,
                        region="wt-wt",
                        safesearch="moderate"
                    )

                    for result in results:
                        url = result.get("href", "")

                        if url and url not in seen_urls:
                            seen_urls.add(url)

                            all_results.append({
                                "search_query": query,
                                "title": result.get("title", ""),
                                "url": url,
                                "snippet": result.get("body", "")
                            })

                except Exception as error:
                    print("Search failed:", error)

    except Exception as error:
        print("Search engine error:", error)

    # Save JSON results
    json_file = results_folder / "search_results.json"

    with open(json_file, "w", encoding="utf-8") as file:
        json.dump(
            all_results,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Save readable text results
    text_file = results_folder / "search_results.txt"

    with open(text_file, "w", encoding="utf-8") as file:
        file.write("OSINT PUBLIC SEARCH REPORT\n")
        file.write("=" * 50 + "\n")
        file.write(f"Search date: {timestamp}\n")
        file.write(f"Case: {case_name}\n")
        file.write(f"Total unique results: {len(all_results)}\n")

        for index, result in enumerate(all_results, 1):
            file.write("\n" + "=" * 50 + "\n")
            file.write(f"RESULT {index}\n")
            file.write(f"Query: {result['search_query']}\n")
            file.write(f"Title: {result['title']}\n")
            file.write(f"URL: {result['url']}\n")
            file.write(f"Snippet: {result['snippet']}\n")

    print("\nSearch finished.")
    print("Total results:", len(all_results))
    print("Saved folder:", results_folder)
    print("Text report:", text_file)
    print("JSON report:", json_file)

def check_wayback(url):
    print("\n--- WAYBACK ARCHIVE CHECK ---")

    if not url.startswith(("http://", "https://")):
        print("Please enter a valid HTTP or HTTPS URL.")
        return

    api_url = "https://archive.org/wayback/available"

    try:
        response = requests.get(
            api_url,
            params={"url": url},
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        archived = data.get(
            "archived_snapshots", {}
        ).get("closest")

        if archived:
            print("Archived snapshot found!")
            print("Date:", archived.get("timestamp"))
            print("Archive URL:", archived.get("url"))
        else:
            print("No archived snapshot found.")

    except requests.RequestException as error:
        print("Archive lookup failed:", error)

def check_email_breach(email, results_folder):
    print("\n--- EMAIL BREACH CHECK ---")

    api_key = os.getenv("HIBP_API_KEY")

    if not api_key:
        print("HIBP API key not configured.")
        print("Set HIBP_API_KEY in your environment.")
        return

    url = (
        "https://haveibeenpwned.com/api/v3/"
        "breachedAccount/" + quote(email, safe="")
    )

    headers = {
        "hibp-api-key": api_key,
        "user-agent": "PhoneEmailOSINT/1.0"
    }

    params = {
        "truncateResponse": "false"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=20
        )

        if response.status_code == 200:
            breaches = response.json()

            print("Breaches found:", len(breaches))

            for breach in breaches:
                print("\nBreach:", breach.get("Name"))
                print("Domain:", breach.get("Domain"))
                print("Date:", breach.get("BreachDate"))
                print("Data exposed:", breach.get("DataClasses"))

            report = {
                "email": email,
                "status": "breaches_found",
                "count": len(breaches),
                "breaches": breaches
            }

        elif response.status_code == 404:
            print("No publicly disclosable breaches found.")

            report = {
                "email": email,
                "status": "no_public_breach_results",
                "count": 0,
                "breaches": []
            }

        elif response.status_code == 401:
            print("Invalid HIBP API key.")

            report = {
                "email": email,
                "status": "invalid_api_key"
            }

        elif response.status_code == 403:
            print("HIBP access denied.")
            print("Check API permissions and User-Agent.")

            report = {
                "email": email,
                "status": "access_denied"
            }

        elif response.status_code == 429:
            print("HIBP rate limit reached.")

            report = {
                "email": email,
                "status": "rate_limited"
            }

        else:
            print("HIBP error:", response.status_code)

            report = {
                "email": email,
                "status": "api_error",
                "http_status": response.status_code
            }

        file_path = results_folder / "breach_report.json"

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("Breach report saved:", file_path)

    except requests.RequestException as error:
        print("Breach API connection error:", error)


def email_social_search(email, results_folder):
    print("\n--- PUBLIC SOCIAL MEDIA SEARCH ---")

    platforms = [
        "instagram.com",
        "facebook.com",
        "linkedin.com",
        "x.com",
        "tiktok.com",
        "github.com",
        "youtube.com"
    ]

    queries = [f'"{email}"']

    for platform in platforms:
        queries.append(
            f'"{email}" site:{platform}'
        )

    all_results = []
    seen_urls = set()

    try:
        with DDGS() as search_engine:

            for query in queries:
                print("Searching:", query)

                try:
                    results = search_engine.text(
                        query,
                        max_results=5
                    )

                    for result in results:
                        url = result.get("href", "")

                        if url and url not in seen_urls:
                            seen_urls.add(url)

                            all_results.append({
                                "query": query,
                                "title": result.get("title", ""),
                                "url": url,
                                "snippet": result.get("body", "")
                            })

                except Exception as error:
                    print("Search error:", error)

    except Exception as error:
        print("Search engine error:", error)

    file_path = results_folder / "social_search.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(
            all_results,
            file,
            indent=4,
            ensure_ascii=False
        )

    text_path = results_folder / "social_search.txt"

    with open(text_path, "w", encoding="utf-8") as file:
        file.write("PUBLIC SOCIAL SEARCH REPORT\n")
        file.write("=" * 40 + "\n")

        for index, result in enumerate(all_results, 1):
            file.write(f"\nRESULT {index}\n")
            file.write(f"Title: {result['title']}\n")
            file.write(f"URL: {result['url']}\n")
            file.write(f"Snippet: {result['snippet']}\n")

    print("Public results found:", len(all_results))
    print("Social report saved:", text_path)

def email_lookup(email):
    print("\n--- EMAIL OSINT LOOKUP ---")

    queries = [
        f'"{email}"',
        f'"{email}" profile',
        f'"{email}" contact',

        f'"{email}" site:instagram.com',
        f'"{email}" site:facebook.com',
        f'"{email}" site:linkedin.com',
        f'"{email}" site:x.com',
        f'"{email}" site:tiktok.com',
        f'"{email}" site:github.com',
        f'"{email}" site:youtube.com',

        f'"{email}" site:snapchat.com',
        f'"{email}" site:wechat.com',
        f'"{email}" site:weixin.qq.com',
        f'"{email}" site:truecaller.com',
    ]

    results_folder = search_and_save(
        queries,
        case_name="email_lookup"
    )

    if results_folder is None:
        print("Could not create results folder.")
        return

    check_email_breach(email, results_folder)

    email_social_search(
        email,
        results_folder
    )

    print("\nEmail lookup completed.")
    print(f"Results saved in: {results_folder}")

def main():
    print("=" * 35)
    print(" PHONE & EMAIL OSINT BOT")
    print("=" * 35)

    print("1. Phone number")
    print("2. Email address")
    print("3. IP geolocation")
    print("4. Public phone number search")
    print("5. Check archived webpage")
    choice = input("\nChoose option: ").strip()

    if choice == "1":
        number = input(
            "Enter phone number (e.g. +254712345678): "
        )
        phone_lookup(number)

    elif choice == "2":
        email = input("Enter email address: ")
        email_lookup(email)

    elif choice == "3":
        ip = input("Enter public IP address:(e.g. 100.127.122.37): ")
        ip_geolocation(ip)

    elif choice == "4":
        number = input("Enter phone number: ")
        phone_public_search(number)

    elif choice == "5":
        url = input("Enter webpage URL: ")
        check_wayback(url)
    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()
