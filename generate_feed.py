#!/usr/bin/env python3
"""Generate a 30-entry daily KJV RSS feed using the YouVersion Platform API."""
import datetime as dt
import html
import os
import xml.etree.ElementTree as ET
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import quote

import requests

API = "https://api.youversion.com/v1"
SITE = "https://k7zcfz6c54-hub.github.io/daily-kjv-verse-rss/"
VOTD_LINK = "https://www.bible.com/verse-of-the-day"
APP_KEY = os.environ.get("YVP_APP_KEY", "")
OUT = Path("feed.xml")

def api_get(path, params=None):
    if not APP_KEY:
        raise RuntimeError("Missing YVP_APP_KEY environment variable / Actions secret.")
    response = requests.get(
        API + path,
        headers={"X-YVP-App-Key": APP_KEY},
        params=params,
        timeout=30,
    )
    response.raise_for_status()
    return response.json()

def get_kjv_bible_id():
    page_token = None
    while True:
        params = {"language_ranges[]": "en", "page_size": 99}
        if page_token:
            params["page_token"] = page_token
        data = api_get("/bibles", params)
        for bible in data.get("data", []):
            abbreviation = (bible.get("abbreviation") or "").upper()
            title = (bible.get("title") or "").upper()
            if abbreviation == "KJV" or "KING JAMES VERSION" in title:
                return bible["id"]
        page_token = data.get("next_page_token")
        if not page_token:
            break
    raise RuntimeError("KJV was not returned for this app. Check the KJV license in YouVersion Platform.")

def read_previous_items():
    if not OUT.exists():
        return []
    try:
        root = ET.parse(OUT).getroot()
        entries = []
        for item in root.findall("./channel/item"):
            entries.append({tag: item.findtext(tag, "") for tag in
                            ("title", "link", "guid", "description", "pubDate")})
        return entries
    except ET.ParseError:
        return []

def main():
    today = dt.datetime.now(dt.timezone.utc).date()
    day_of_year = today.timetuple().tm_yday
    votd = api_get(f"/verse-of-the-days/{day_of_year}")
    passage_id = votd["passage_id"]

    bible_id = get_kjv_bible_id()
    passage = api_get(
        f"/bibles/{bible_id}/passages/{quote(passage_id, safe='.-')}",
        {"format": "text"},
    )
    reference = passage["reference"]
    verse_text = passage["content"].strip()

    date_label = today.strftime("%B %d, %Y")
    guid = f"{today.isoformat()}:{passage_id}:KJV"
    description = (
        f"<p><strong>{html.escape(reference)} (King James Version)</strong></p>"
        f"<p>{html.escape(verse_text)}</p>"
        f'<p><a href="{VOTD_LINK}">Verse of the Day at Bible.com</a></p>'
    )
    current = {
        "title": f"{reference} — KJV — {date_label}",
        "link": VOTD_LINK,
        "guid": guid,
        "description": description,
        "pubDate": format_datetime(dt.datetime.combine(
            today, dt.time(13, 15), tzinfo=dt.timezone.utc
        )),
    }

    entries = [current] + [entry for entry in read_previous_items() if entry["guid"] != guid]
    entries = entries[:30]

    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    for tag, value in (
        ("title", "Daily KJV Verse of the Day"),
        ("link", SITE),
        ("description", "Daily YouVersion Verse of the Day reference with full King James Version text; 30-day archive."),
        ("language", "en-us"),
        ("lastBuildDate", format_datetime(dt.datetime.now(dt.timezone.utc))),
    ):
        ET.SubElement(channel, tag).text = value

    for entry in entries:
        item = ET.SubElement(channel, "item")
        for tag in ("title", "link", "guid", "description", "pubDate"):
            element = ET.SubElement(item, tag)
            if tag == "guid":
                element.set("isPermaLink", "false")
            element.text = entry[tag]

    ET.indent(rss, space="  ")
    OUT.write_bytes(
        b'<?xml version="1.0" encoding="utf-8"?>\n'
        + ET.tostring(rss, encoding="utf-8")
    )
    Path("index.html").write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width">'
        '<title>Daily KJV Verse RSS</title><h1>Daily KJV Verse RSS</h1>'
        '<p>Subscribe to the <a href="feed.xml">RSS feed</a>.</p>'
        '<p>Daily Verse of the Day reference with full King James Version text; 30-day archive.</p>'
        '</html>',
        encoding="utf-8",
    )
    print(f"Generated {len(entries)} RSS entries.")

if __name__ == "__main__":
    main()
