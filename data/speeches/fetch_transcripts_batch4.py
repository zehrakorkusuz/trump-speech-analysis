#!/usr/bin/env python3
"""Fetch Trump speech transcripts (batch 4: speeches 16-20) from Rev.com and save as JSON files."""
import json
import re
import urllib.request
import os
import html as html_module

SPEECHES = [
    {
        "id": "16_farewell_2021",
        "title": "Farewell Address",
        "date": "2021-01-19",
        "location": "The White House (pre-recorded)",
        "context": "Trump's farewell address as the 45th President, delivered one day before Biden's inauguration. Trump did not attend the inauguration.",
        "url": "https://www.rev.com/transcripts/donald-trump-farewell-address-transcript",
        "filename": "16_farewell_2021.json"
    },
    {
        "id": "17_cpac_2021",
        "title": "CPAC 2021 Speech",
        "date": "2021-02-28",
        "location": "Hyatt Regency, Orlando, Florida",
        "context": "Trump's first public speech after leaving office, addressing CPAC and hinting at a political comeback.",
        "url": "https://www.rev.com/transcripts/donald-trump-cpac-2021-speech-transcript",
        "filename": "17_cpac_2021.json"
    },
    {
        "id": "18_2024_announcement",
        "title": "2024 Presidential Campaign Announcement",
        "date": "2022-11-15",
        "location": "Mar-a-Lago, Palm Beach, Florida",
        "context": "Trump announces his candidacy for the 2024 presidential election from his Mar-a-Lago estate.",
        "url": "https://www.rev.com/transcripts/donald-trump-announces-2024-presidential-run-transcript",
        "filename": "18_2024_announcement.json"
    },
    {
        "id": "19_rnc_acceptance_2024",
        "title": "Republican National Convention Acceptance Speech 2024",
        "date": "2024-07-18",
        "location": "Fiserv Forum, Milwaukee, Wisconsin",
        "context": "Trump accepts the Republican nomination for a third time, days after surviving an assassination attempt in Butler, PA.",
        "url": "https://www.rev.com/transcripts/donald-trump-2024-rnc-acceptance-speech-transcript",
        "filename": "19_rnc_acceptance_2024.json"
    },
    {
        "id": "20_inauguration_2025",
        "title": "Second Inaugural Address",
        "date": "2025-01-20",
        "location": "United States Capitol Rotunda, Washington D.C.",
        "context": "Trump is inaugurated as the 47th President, the first president to serve non-consecutive terms since Grover Cleveland.",
        "url": "https://www.rev.com/transcripts/donald-trump-2025-inauguration-speech-transcript",
        "filename": "20_inauguration_2025.json"
    }
]

# Alternative URLs to try if Rev.com doesn't work
ALT_URLS = {
    "16_farewell_2021": [
        "https://trumpwhitehouse.archives.gov/farewell-address-of-president-donald-j-trump/",
        "https://www.presidency.ucsb.edu/documents/farewell-address-the-nation-0",
    ],
    "17_cpac_2021": [
        "https://www.rev.com/blog/transcripts/donald-trump-cpac-2021-speech-transcript",
    ],
    "18_2024_announcement": [
        "https://www.rev.com/blog/transcripts/donald-trump-announces-2024-presidential-run-transcript",
    ],
    "19_rnc_acceptance_2024": [
        "https://www.rev.com/blog/transcripts/donald-trump-2024-rnc-acceptance-speech-transcript",
    ],
    "20_inauguration_2025": [
        "https://www.whitehouse.gov/presidential-actions/inaugural-address/",
        "https://www.presidency.ucsb.edu/documents/inaugural-address-19",
    ],
}

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))


def fetch_page(url):
    """Fetch a page and return its HTML."""
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def extract_rev_transcript(html_text):
    """Extract transcript from Rev.com page."""
    # Remove script and style tags
    clean = re.sub(r'<script[^>]*>.*?</script>', '', html_text, flags=re.DOTALL | re.IGNORECASE)
    clean = re.sub(r'<style[^>]*>.*?</style>', '', clean, flags=re.DOTALL | re.IGNORECASE)
    clean = re.sub(r'<nav[^>]*>.*?</nav>', '', clean, flags=re.DOTALL | re.IGNORECASE)
    clean = re.sub(r'<header[^>]*>.*?</header>', '', clean, flags=re.DOTALL | re.IGNORECASE)
    clean = re.sub(r'<footer[^>]*>.*?</footer>', '', clean, flags=re.DOTALL | re.IGNORECASE)

    transcript_text = ""

    # Strategy 1: JSON-LD structured data
    json_ld_matches = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html_text, flags=re.DOTALL)
    for match in json_ld_matches:
        try:
            data = json.loads(match)
            if isinstance(data, dict) and "articleBody" in data:
                transcript_text = data["articleBody"]
                break
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, dict) and "articleBody" in item:
                        transcript_text = item["articleBody"]
                        break
        except (json.JSONDecodeError, KeyError):
            pass

    # Strategy 2: Look for transcript container divs
    if not transcript_text or len(transcript_text) < 200:
        # Look for common Rev.com transcript patterns
        # Rev.com often has transcript in specific divs
        transcript_section = re.search(
            r'<div[^>]*class="[^"]*transcript[^"]*"[^>]*>(.*?)</div>\s*</div>',
            clean, flags=re.DOTALL | re.IGNORECASE
        )
        if transcript_section:
            section_html = transcript_section.group(1)
            paragraphs = re.findall(r'<p[^>]*>(.*?)</p>', section_html, flags=re.DOTALL)
            texts = []
            for p in paragraphs:
                text = re.sub(r'<[^>]+>', '', p).strip()
                if text:
                    texts.append(text)
            if texts:
                candidate = "\n\n".join(texts)
                if len(candidate) > len(transcript_text):
                    transcript_text = candidate

    # Strategy 3: Extract from all <p> tags, filtering for speech-like content
    if not transcript_text or len(transcript_text) < 200:
        paragraphs = re.findall(r'<p[^>]*>(.*?)</p>', clean, flags=re.DOTALL)
        transcript_paragraphs = []
        for p in paragraphs:
            text = re.sub(r'<[^>]+>', '', p).strip()
            # Remove timestamps like (00:00), (01:23:45)
            text = re.sub(r'\(\d{1,2}:\d{2}(?::\d{2})?\)', '', text).strip()
            # Skip very short or navigation-like text
            if len(text) > 40:
                transcript_paragraphs.append(text)
        if transcript_paragraphs:
            candidate = "\n\n".join(transcript_paragraphs)
            if len(candidate) > len(transcript_text):
                transcript_text = candidate

    return clean_text(transcript_text)


def extract_archives_transcript(html_text):
    """Extract transcript from government archive sites."""
    clean = re.sub(r'<script[^>]*>.*?</script>', '', html_text, flags=re.DOTALL | re.IGNORECASE)
    clean = re.sub(r'<style[^>]*>.*?</style>', '', clean, flags=re.DOTALL | re.IGNORECASE)
    clean = re.sub(r'<nav[^>]*>.*?</nav>', '', clean, flags=re.DOTALL | re.IGNORECASE)
    clean = re.sub(r'<header[^>]*>.*?</header>', '', clean, flags=re.DOTALL | re.IGNORECASE)
    clean = re.sub(r'<footer[^>]*>.*?</footer>', '', clean, flags=re.DOTALL | re.IGNORECASE)

    # Look for article/main content
    content_match = re.search(
        r'<(?:article|main|div[^>]*class="[^"]*(?:content|entry|body|article)[^"]*")[^>]*>(.*?)</(?:article|main|div)>',
        clean, flags=re.DOTALL | re.IGNORECASE
    )
    if content_match:
        section = content_match.group(1)
    else:
        section = clean

    paragraphs = re.findall(r'<p[^>]*>(.*?)</p>', section, flags=re.DOTALL)
    texts = []
    for p in paragraphs:
        text = re.sub(r'<[^>]+>', '', p).strip()
        if len(text) > 20:
            texts.append(text)

    return clean_text("\n\n".join(texts))


def clean_text(text):
    """Clean HTML entities and normalize whitespace."""
    if not text:
        return ""
    # Decode HTML entities
    text = html_module.unescape(text)
    # Remove any remaining HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    # Remove speaker labels like "Donald Trump: " at start of paragraphs
    text = re.sub(r'(?m)^(?:Donald\s+(?:J\.\s+)?Trump|President\s+Trump|Trump)\s*:\s*', '', text)
    # Remove timestamps
    text = re.sub(r'\(\d{1,2}:\d{2}(?::\d{2})?\)', '', text)
    # Normalize whitespace
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def fetch_transcript(speech):
    """Try to fetch transcript from primary URL, then alternatives."""
    urls_to_try = [speech["url"]] + ALT_URLS.get(speech["id"], [])

    for url in urls_to_try:
        try:
            print(f"  Trying: {url}")
            page_html = fetch_page(url)
            print(f"  Page fetched: {len(page_html)} chars")

            if "rev.com" in url:
                transcript = extract_rev_transcript(page_html)
            else:
                transcript = extract_archives_transcript(page_html)

            if transcript and len(transcript) > 200:
                return transcript, url
            else:
                print(f"  Transcript too short ({len(transcript)} chars), trying next URL...")
        except Exception as e:
            print(f"  Failed: {e}")

    return "", ""


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for speech in SPEECHES:
        print(f"\nFetching: {speech['title']}...")

        transcript, source_url = fetch_transcript(speech)
        print(f"  Final transcript length: {len(transcript)} chars")
        if transcript:
            print(f"  Source: {source_url}")
            print(f"  Preview: {transcript[:150]}...")
        else:
            print("  WARNING: Could not fetch transcript!")

        result = {
            "id": speech["id"],
            "title": speech["title"],
            "date": speech["date"],
            "location": speech["location"],
            "context": speech["context"],
            "transcript": transcript
        }

        filepath = os.path.join(OUTPUT_DIR, speech["filename"])
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        print(f"  Saved to: {filepath}")


if __name__ == "__main__":
    main()
