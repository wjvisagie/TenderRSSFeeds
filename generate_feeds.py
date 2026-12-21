#!/usr/bin/env python3
"""Generate three Eskom RSS feeds from the publicly accessible tender JSON endpoint."""
import json, re, urllib.request
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, ElementTree

API = "https://tenderbulletin.eskom.co.za/webapi/api/Lookup/GetTender?TENDER_ID="
BASE = "https://tenderbulletin.eskom.co.za"
OUT = Path("docs")

def get_records():
    req = urllib.request.Request(API, headers={"User-Agent": "EskomTenderRSS/1.0 (public tender feed)", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as response:
        data = json.load(response)
    if isinstance(data, list):
        records = data
    elif isinstance(data, dict):
        records = next((data[k] for k in ("$values", "data", "Data", "items", "Items") if isinstance(data.get(k), list)), None)
    else:
        records = None
    if not isinstance(records, list) or not records:
        raise ValueError("API did not return a nonempty list of tenders; refusing to overwrite feeds")
    records = [r for r in records if isinstance(r, dict) and r.get("TENDER_ID")]
    if not records:
        raise ValueError("No valid TENDER_ID fields found")
    return records

def date_of(record):
    value = str(record.get("PUBLISHEDDATE") or "").strip()
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=timezone.utc) if "+" not in value and not value.endswith("Z") else datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
    except ValueError:
        return datetime(1970, 1, 1, tzinfo=timezone.utc)

def text(record, key):
    return str(record.get(key) or "").strip()

def make_feed(records, title, filename):
    rss = Element("rss", {"version": "2.0"})
    channel = SubElement(rss, "channel")
    for tag, value in (("title", title), ("link", BASE), ("description", "Eskom tender notices sourced from the Eskom Tender Bulletin"), ("language", "en-za"), ("lastBuildDate", format_datetime(datetime.now(timezone.utc)))):
        SubElement(channel, tag).text = value
    for r in sorted(records, key=lambda x: (date_of(x), str(x.get("TENDER_ID"))), reverse=True)[:200]:
        ident = str(r["TENDER_ID"])
        url = f"{BASE}/tender/{ident}"
        item = SubElement(channel, "item")
        SubElement(item, "title").text = f"{text(r, 'REFERENCE') or ident}: {text(r, 'HEADER_DESC') or text(r, 'SUMMARY')}"[:500]
        SubElement(item, "link").text = url
        SubElement(item, "guid", {"isPermaLink": "true"}).text = url
        description = "\n".join(f"{label}: {text(r, field)}" for label, field in (("Division", "DESCRIPTION"), ("Summary", "SUMMARY"), ("Scope", "SCOPE_DETAILS"), ("Location", "OFFICE_LOCATION"), ("Published", "PUBLISHEDDATE"), ("Closing", "CLOSING_DATE")) if text(r, field))
        SubElement(item, "description").text = description
        if date_of(r).year > 1970:
            SubElement(item, "pubDate").text = format_datetime(date_of(r))
    OUT.mkdir(exist_ok=True)
    ElementTree(rss).write(OUT / filename, encoding="utf-8", xml_declaration=True)

def main():
    records = get_records()
    enterprise = [r for r in records if text(r, "DESCRIPTION").casefold() == "eskom enterprises"]
    purchase = [r for r in records if re.search(r"\bpurchase\b", " ".join(text(r, k) for k in ("HEADER_DESC", "SUMMARY", "SCOPE_DETAILS")), flags=re.I)]
    make_feed(records, "Eskom - All New Tenders", "all-tenders.xml")
    make_feed(enterprise, "Eskom - Enterprises", "enterprises.xml")
    make_feed(purchase, "Eskom - Purchase", "purchase.xml")
    print(f"Generated feeds from {len(records)} records: {len(enterprise)} enterprises, {len(purchase)} purchase")

if __name__ == "__main__":
    main()
