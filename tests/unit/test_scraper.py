import sys
from pathlib import Path
import pytest

root_dir = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root_dir / "services" / "stream-ingestion-service" / "src"))

from connectors.news_scraper import NewsWebScraper


def test_rss_xml_parsing():
    cache_path = root_dir / "data" / "news_cache" / "scraped_news_seed.json"
    scraper = NewsWebScraper(cache_path)

    sample_rss = """<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0">
      <channel>
        <title>Regional Crime Wire</title>
        <item>
          <title>Armed robbery reported at Downtown Central plaza</title>
          <description>Suspect fled after a holdup involving a firearm near Downtown Central.</description>
          <link>https://example.org/robbery-1</link>
          <pubDate>Tue, 09 Dec 2026 22:00:00 GMT</pubDate>
        </item>
      </channel>
    </rss>
    """
    parsed = scraper._parse_rss_xml(sample_rss, "Test Wire", max_items=5)
    assert len(parsed) == 1
    assert parsed[0]["crime_type"] == "Armed Robbery"
    assert parsed[0]["sector_code"] == "SEC-01"
    assert parsed[0]["severity_tier"] == "Critical"


def test_raw_text_nlp_extraction():
    cache_path = root_dir / "data" / "news_cache" / "scraped_news_seed.json"
    scraper = NewsWebScraper(cache_path)

    res = scraper.process_raw_text(
        "Cyber intrusion blocked at data center in East Tech Corridor.\n"
        "Vehicle theft recovered near University Heights parking deck."
    )
    assert res["mode"] == "text_nlp"
    assert res["count"] == 2
    assert res["articles"][0]["crime_type"] == "Cyber Infrastructure Intrusion"
    assert res["articles"][0]["sector_code"] == "SEC-05"
    assert res["articles"][1]["crime_type"] == "Vehicle Theft"
    assert res["articles"][1]["sector_code"] == "SEC-04"
