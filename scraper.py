"""Fetch a public web page and pull out its information."""
import ipaddress
import re
import socket
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

MAX_BYTES = 5 * 1024 * 1024
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; PageScraper/1.0)"}


class ScrapeError(Exception):
    pass


def check_url(url):
    """Allow only public http(s) addresses, so the server can't be used to reach private ones."""
    parts = urlparse(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ScrapeError("Please enter a valid web address.")
    try:
        if parts.port not in (None, 80, 443):
            raise ScrapeError("Only standard web ports are allowed.")
    except ValueError:
        raise ScrapeError("Please enter a valid web address.")
    try:
        infos = socket.getaddrinfo(parts.hostname, None)
    except (socket.gaierror, UnicodeError):
        raise ScrapeError("That website could not be found.")
    if any(not ipaddress.ip_address(i[4][0]).is_global for i in infos):
        raise ScrapeError("Private or local addresses are not allowed.")


def fetch(url):
    for _ in range(6):  # follow redirects by hand so each hop is checked
        check_url(url)
        with requests.get(url, headers=HEADERS, timeout=15, stream=True, allow_redirects=False) as r:
            # Check the address actually connected to (guards against DNS tricks).
            sock = getattr(r.raw.connection, "sock", None)
            if sock and not ipaddress.ip_address(sock.getpeername()[0]).is_global:
                raise ScrapeError("Private or local addresses are not allowed.")
            if r.is_redirect:
                url = urljoin(url, r.headers["location"])
                continue
            if r.status_code >= 400:
                raise ScrapeError(f"The website refused the request (HTTP {r.status_code}).")
            if "html" not in r.headers.get("content-type", ""):
                raise ScrapeError("That link is not a web page.")
            body = b""
            for chunk in r.iter_content(65536):
                body += chunk
                if len(body) > MAX_BYTES:
                    raise ScrapeError("That page is too large (over 5 MB).")
            return url, body
    raise ScrapeError("Too many redirects.")


def clean(text):
    return " ".join(text.split())


def extract(html, url):
    soup = BeautifulSoup(html, "html.parser")

    def meta(*names):
        for n in names:
            tag = soup.find("meta", attrs={"name": n}) or soup.find("meta", attrs={"property": n})
            if tag and tag.get("content"):
                return clean(tag["content"])
        return ""

    title = clean(soup.title.get_text()) if soup.title else ""
    description = meta("description", "og:description")

    links, seen, emails, phones = [], set(), set(), set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        low = href.lower()
        if low.startswith("mailto:"):
            emails.add(href[7:].split("?")[0])
        elif low.startswith("tel:"):
            phones.add(href[4:])
        else:
            full = urljoin(url, href)
            if full.startswith(("http://", "https://")) and full not in seen:
                seen.add(full)
                links.append({"text": clean(a.get_text()), "url": full})

    images, seen = [], set()
    for img in soup.find_all("img"):
        src = img.get("data-src") or img.get("src")
        if not src:
            continue
        full = urljoin(url, src)
        if full.startswith(("http://", "https://")) and full not in seen:
            seen.add(full)
            images.append({"alt": clean(img.get("alt", "")), "url": full})

    headings = [{"level": h.name.upper(), "text": clean(h.get_text(" "))}
                for h in soup.find_all(re.compile(r"^h[1-6]$")) if clean(h.get_text())]

    tables = []
    for t in soup.find_all("table"):
        rows = [[clean(c.get_text(" ")) for c in tr.find_all(["td", "th"])] for tr in t.find_all("tr")]
        rows = [r for r in rows if any(r)]
        if rows:
            tables.append(rows)

    for tag in soup(["script", "style", "noscript", "template"]):
        tag.decompose()
    paragraphs = [clean(p.get_text(" ")) for p in soup.find_all(["p", "li"])]
    paragraphs = list(dict.fromkeys(p for p in paragraphs if p))
    emails.update(re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,24}\b", soup.get_text(" ")))
    emails = {e for e in emails if e and not e.lower().endswith((".png", ".jpg", ".webp", ".svg"))}

    return {
        "url": url, "title": title, "description": description,
        "headings": headings, "text": paragraphs, "links": links, "images": images,
        "emails": sorted(emails), "phones": sorted(phones), "tables": tables,
    }


def scrape(url):
    url = url.strip()
    if "://" not in url:
        url = "https://" + url
    try:
        final, body = fetch(url)
    except requests.RequestException:
        raise ScrapeError("Could not connect to that website.")
    return extract(body, final)
