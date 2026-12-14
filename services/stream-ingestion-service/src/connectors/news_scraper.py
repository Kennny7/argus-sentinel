"""
Autonomous Internet News & Web Scraper + Text Crime Extractor.
Supports multiple scraping modes:
- rss_auto: Autonomous scraping of public-safety & crime RSS/Atom feeds
- web_url: Direct HTML article/page scraping from target URLs
- text_nlp: Direct unstructured text / blotter extraction
"""
import hashlib
import html
import json
import logging
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import quote_plus

import httpx

logger = logging.getLogger("argus-news-scraper")

SECTOR_COORDS = {
    "SEC-01": ("Downtown Central", 34.0522, -118.2437, ["downtown", "central", "city hall", "los angeles", "metro"]),
    "SEC-02": ("West Harbor District", 33.7432, -118.2673, ["harbor", "port", "wharf", "san pedro", "dock"]),
    "SEC-03": ("North Industrial Ring", 34.1808, -118.3090, ["industrial", "burbank", "warehouse", "factory", "north"]),
    "SEC-04": ("University Heights", 34.0689, -118.4452, ["university", "campus", "westwood", "college"]),
    "SEC-05": ("East Tech Corridor", 34.1478, -118.1445, ["pasadena", "tech", "data center", "cyber", "east"]),
    "SEC-06": ("South Transit Hub", 33.9416, -118.4085, ["transit", "airport", "lax", "station", "south"]),
    "SEC-07": ("Metro Core Square", 34.0488, -118.2518, ["square", "plaza", "station", "financial"]),
}

CRIME_RULES = [
    ("Armed Robbery", 90, "Critical", "Firearm", ["robbery", "armed", "gunpoint", "holdup", "heist", "shooting", "shot"]),
    ("Weapons Trafficking", 94, "Critical", "Automatic Rifle", ["weapons", "rifle", "munitions", "ghost gun", "arsenal", "trafficking"]),
    ("Aggravated Assault", 82, "High", "Blunt Object", ["assault", "attack", "stabbing", "battery", "injured", "violence"]),
    ("Cyber Infrastructure Intrusion", 75, "High", "Hardware Injector", ["cyber", "ransomware", "breach", "hack", "intrusion", "data center"]),
    ("Narcotics Distribution", 68, "Medium", "Concealed Weapon", ["narcotics", "drug", "fentanyl", "seizure", "cartel", "traffick"]),
    ("Financial Extortion", 63, "Medium", "Digital Exploit", ["fraud", "extortion", "scam", "embezzlement", "laundering"]),
    ("Commercial Burglary", 58, "Medium", "Pry Tool", ["burglary", "break-in", "looting", "shoplifting", "smash-and-grab"]),
    ("Vehicle Theft", 46, "Medium", "None", ["carjack", "vehicle theft", "stolen car", "stolen vehicle", "auto theft"]),
    ("Vandalism / Infrastructure Tampering", 36, "Low", "Tool Kit", ["vandalism", "tampering", "arson", "graffiti", "sabotage"]),
]


class _HTMLTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self._skip_depth = 0
        self.title_parts: List[str] = []
        self.in_title = False
        self.paragraphs: List[str] = []
        self.in_p = False
        self.current_p: List[str] = []

    def handle_starttag(self, tag: str, attrs):
        tag_l = tag.lower()
        if tag_l in ("script", "style", "noscript", "svg"):
            self._skip_depth += 1
        elif tag_l == "title":
            self.in_title = True
        elif tag_l in ("p", "h1", "h2", "article"):
            self.in_p = True
            self.current_p = []

    def handle_endtag(self, tag: str):
        tag_l = tag.lower()
        if tag_l in ("script", "style", "noscript", "svg") and self._skip_depth > 0:
            self._skip_depth -= 1
        elif tag_l == "title":
            self.in_title = False
        elif tag_l in ("p", "h1", "h2", "article") and self.in_p:
            text = re.sub(r"\s+", " ", "".join(self.current_p)).strip()
            if len(text) > 25:
                self.paragraphs.append(text)
            self.in_p = False
            self.current_p = []

    def handle_data(self, data: str):
        if self._skip_depth > 0:
            return
        if self.in_title:
            self.title_parts.append(data)
        if self.in_p:
            self.current_p.append(data)


def _strip_html(raw: str) -> str:
    unescaped = html.unescape(raw or "")
    cleaned = re.sub(r"<[^>]+>", " ", unescaped)
    return re.sub(r"\s+", " ", cleaned).strip()


class NewsWebScraper:
    """Autonomous news RSS/HTML scraper and NLP crime extractor."""

    DEFAULT_FEEDS = [
        {
            "name": "Google News - Urban Crime & Public Safety",
            "url": "https://news.google.com/rss/search?q=urban+crime+OR+robbery+OR+assault+OR+cyber+intrusion&hl=en-US&gl=US&ceid=US:en",
            "category": "crime_news",
        },
        {
            "name": "Google News - Regional Policing & Incidents",
            "url": "https://news.google.com/rss/search?q=police+burglary+OR+theft+OR+fraud+investigation&hl=en-US&gl=US&ceid=US:en",
            "category": "policing",
        },
    ]

    def __init__(self, cache_path: Path):
        self.cache_path = cache_path
        self.last_scrape_stats: Dict[str, Any] = {
            "last_run": None,
            "mode": "idle",
            "articles_scraped": 0,
            "live_network_used": False,
        }

    def get_configured_sources(self) -> List[Dict[str, str]]:
        return self.DEFAULT_FEEDS

    def _extract_crime_fields(self, title: str, summary: str, sector_hint: Optional[str] = None) -> Dict[str, Any]:
        combined = f"{title} {summary}".lower()

        best_rule = CRIME_RULES[-1]
        best_hits: List[str] = []
        for rule in CRIME_RULES:
            hits = [kw for kw in rule[4] if kw in combined]
            if len(hits) > len(best_hits):
                best_hits = hits
                best_rule = rule

        crime_type, base_sev, tier, weapon, _ = best_rule
        if not best_hits:
            base_sev = 52
            tier = "Medium"

        # Deterministic sector assignment based on geographic hints or stable hash
        chosen_code = sector_hint if sector_hint in SECTOR_COORDS else None
        if not chosen_code:
            for code, (_, _, _, kws) in SECTOR_COORDS.items():
                if any(kw in combined for kw in kws):
                    chosen_code = code
                    break
        if not chosen_code:
            sector_keys = list(SECTOR_COORDS.keys())
            digest = int(hashlib.sha256(combined.encode("utf-8")).hexdigest(), 16)
            chosen_code = sector_keys[digest % len(sector_keys)]

        sector_name, lat_c, lon_c, _ = SECTOR_COORDS[chosen_code]
        digest_lat = int(hashlib.md5((title + "lat").encode("utf-8")).hexdigest()[:6], 16) / 0xFFFFFF
        digest_lon = int(hashlib.md5((title + "lon").encode("utf-8")).hexdigest()[:6], 16) / 0xFFFFFF
        lat = round(lat_c + (digest_lat - 0.5) * 0.025, 6)
        lon = round(lon_c + (digest_lon - 0.5) * 0.025, 6)

        confidence = round(min(0.96, 0.62 + 0.09 * len(best_hits)), 4)

        return {
            "crime_type": crime_type,
            "severity_score": base_sev,
            "severity_tier": tier,
            "weapon_type": weapon,
            "premise_type": "Commercial Plaza" if "plaza" in combined or "store" in combined else "Street Intersection",
            "sector_code": chosen_code,
            "sector_name": sector_name,
            "latitude": lat,
            "longitude": lon,
            "confidence": confidence,
            "matched_keywords": best_hits,
            "needs_hitl_review": confidence < 0.78 or tier == "Critical",
        }

    def _normalize_article(
        self,
        title: str,
        summary: str,
        source_name: str,
        source_url: str,
        published_at: str,
        mode: str,
        sector_hint: Optional[str] = None,
    ) -> Dict[str, Any]:
        extracted = self._extract_crime_fields(title, summary, sector_hint=sector_hint)
        art_id = "NEWS-" + hashlib.sha1(f"{title}{source_url}".encode("utf-8")).hexdigest()[:8].upper()
        return {
            "article_id": art_id,
            "title": title,
            "summary": summary or title,
            "source_name": source_name,
            "source_url": source_url,
            "published_at": published_at,
            "scrape_mode": mode,
            **extracted,
        }

    def _parse_rss_xml(self, xml_text: str, source_name: str, max_items: int) -> List[Dict[str, Any]]:
        articles: List[Dict[str, Any]] = []
        root = ET.fromstring(xml_text)

        # RSS 2.0 <item>
        items = root.findall(".//item")
        if items:
            for item in items[:max_items]:
                title = _strip_html(item.findtext("title") or "Crime Safety Report")
                desc = _strip_html(item.findtext("description") or title)
                link = (item.findtext("link") or "").strip()
                pub = (item.findtext("pubDate") or datetime.utcnow().isoformat() + "Z").strip()
                src_el = item.find("source")
                src = src_el.text.strip() if src_el is not None and src_el.text else source_name
                articles.append(self._normalize_article(title, desc, src, link, pub, "rss_auto"))
            return articles

        # Atom <entry>
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        entries = root.findall(".//atom:entry", ns) or root.findall(".//entry")
        for entry in entries[:max_items]:
            title = _strip_html(
                entry.findtext("atom:title", namespaces=ns) or entry.findtext("title") or "Crime Safety Report"
            )
            desc = _strip_html(
                entry.findtext("atom:summary", namespaces=ns)
                or entry.findtext("summary")
                or title
            )
            link_el = entry.find("atom:link", ns) or entry.find("link")
            link = link_el.attrib.get("href", "") if link_el is not None else ""
            pub = (
                entry.findtext("atom:updated", namespaces=ns)
                or entry.findtext("updated")
                or datetime.utcnow().isoformat() + "Z"
            ).strip()
            articles.append(self._normalize_article(title, desc, source_name, link, pub, "rss_auto"))
        return articles

    async def scrape_rss_feeds(
        self,
        query: Optional[str] = None,
        feed_urls: Optional[List[str]] = None,
        max_items: int = 8,
    ) -> Dict[str, Any]:
        urls_to_fetch: List[Dict[str, str]] = []
        if feed_urls:
            urls_to_fetch = [{"name": "Custom RSS Feed", "url": u} for u in feed_urls if u.strip()]
        elif query and query.strip():
            encoded = quote_plus(query.strip())
            urls_to_fetch = [{
                "name": f"Google News Search ({query.strip()})",
                "url": f"https://news.google.com/rss/search?q={encoded}&hl=en-US&gl=US&ceid=US:en",
            }]
        else:
            urls_to_fetch = self.DEFAULT_FEEDS

        scraped: List[Dict[str, Any]] = []
        errors: List[str] = []
        live_ok = False

        headers = {"User-Agent": "ARGUS-Sentinel-OSINT-Scraper/3.0 (+https://localhost)"}
        async with httpx.AsyncClient(timeout=8.0, follow_redirects=True, headers=headers) as client:
            for feed in urls_to_fetch:
                try:
                    resp = await client.get(feed["url"])
                    if resp.status_code == 200 and resp.text.strip():
                        parsed = self._parse_rss_xml(resp.text, feed["name"], max_items=max_items)
                        if parsed:
                            scraped.extend(parsed)
                            live_ok = True
                except Exception as exc:
                    errors.append(f"{feed['name']}: {exc}")

        fallback_used = False
        if not scraped and self.cache_path.exists():
            with open(self.cache_path, "r", encoding="utf-8") as f:
                cached = json.load(f)
            for item in cached[:max_items]:
                scraped.append(
                    self._normalize_article(
                        item.get("title", "Cached Crime Report"),
                        item.get("summary", ""),
                        item.get("source", "Cached Wire"),
                        item.get("url", "https://localhost/cache"),
                        item.get("published_at", datetime.utcnow().isoformat() + "Z"),
                        "rss_cache_fallback",
                    )
                )
            fallback_used = True

        self.last_scrape_stats = {
            "last_run": datetime.utcnow().isoformat() + "Z",
            "mode": "rss_auto",
            "articles_scraped": len(scraped),
            "live_network_used": live_ok,
            "fallback_cache_used": fallback_used,
        }
        return {
            "mode": "rss_auto",
            "live_network_used": live_ok,
            "fallback_cache_used": fallback_used,
            "count": len(scraped),
            "errors": errors,
            "articles": scraped[:max_items],
        }

    async def scrape_web_url(self, url: str, sector_hint: Optional[str] = None) -> Dict[str, Any]:
        headers = {"User-Agent": "ARGUS-Sentinel-OSINT-Scraper/3.0 (+https://localhost)"}
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True, headers=headers) as client:
                resp = await client.get(url)
                resp.raise_for_status()
                parser = _HTMLTextExtractor()
                parser.feed(resp.text)
                title = re.sub(r"\s+", " ", "".join(parser.title_parts)).strip() or url
                summary = " ".join(parser.paragraphs[:3])[:600] or title
                article = self._normalize_article(
                    title=title,
                    summary=summary,
                    source_name=url.split("/")[2] if "://" in url else "Web Scrape",
                    source_url=url,
                    published_at=datetime.utcnow().isoformat() + "Z",
                    mode="web_url",
                    sector_hint=sector_hint,
                )
                self.last_scrape_stats = {
                    "last_run": datetime.utcnow().isoformat() + "Z",
                    "mode": "web_url",
                    "articles_scraped": 1,
                    "live_network_used": True,
                }
                return {"mode": "web_url", "live_network_used": True, "count": 1, "articles": [article]}
        except Exception as exc:
            logger.warning(f"Web URL scrape failed for {url}: {exc}")
            return {
                "mode": "web_url",
                "live_network_used": False,
                "count": 0,
                "errors": [str(exc)],
                "articles": [],
            }

    def process_raw_text(self, text: str, source_name: str = "Direct Text / Blotter", sector_hint: Optional[str] = None) -> Dict[str, Any]:
        lines = [ln.strip() for ln in re.split(r"[\r\n]+", text or "") if ln.strip()]
        articles: List[Dict[str, Any]] = []
        if len(lines) > 1 and all(len(ln) < 220 for ln in lines):
            for ln in lines[:10]:
                articles.append(
                    self._normalize_article(
                        title=ln[:120],
                        summary=ln,
                        source_name=source_name,
                        source_url="internal://text-blotter",
                        published_at=datetime.utcnow().isoformat() + "Z",
                        mode="text_nlp",
                        sector_hint=sector_hint,
                    )
                )
        elif lines:
            full = " ".join(lines)
            articles.append(
                self._normalize_article(
                    title=full[:120],
                    summary=full[:600],
                    source_name=source_name,
                    source_url="internal://text-blotter",
                    published_at=datetime.utcnow().isoformat() + "Z",
                    mode="text_nlp",
                    sector_hint=sector_hint,
                )
            )

        self.last_scrape_stats = {
            "last_run": datetime.utcnow().isoformat() + "Z",
            "mode": "text_nlp",
            "articles_scraped": len(articles),
            "live_network_used": False,
        }
        return {"mode": "text_nlp", "live_network_used": False, "count": len(articles), "articles": articles}
