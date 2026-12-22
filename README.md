# PageLens: web page scraper

Paste a URL and get headings, text, links, images, emails, phone links and tables. Export as CSV or JSON.

## Run it
1. Install Python 3.10 or newer.
2. In this folder: `pip install -r requirements.txt`
3. `python app.py`
4. Open http://127.0.0.1:5000

## Limits
- Reads one page at a time.
- Pages that build their content with JavaScript may come back almost empty.
- Some sites block scrapers or need a login.
- Follow each site's terms and robots.txt, and handle personal data (emails, phones) responsibly.
- For local use. Before hosting it publicly, add rate limiting, stronger protection against requests to internal addresses, and a production server.
