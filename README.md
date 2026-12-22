# PageLens

A simple web scraping tool with a clean interface. Paste a URL and PageLens pulls the information from that page into organised tabs.

## Features
- Extracts headings, text, links, images, emails, phone links and tables
- Shows the page title and description
- Filters results within each tab
- Exports the current tab to CSV, or everything to JSON
- Supports light and dark mode
- Blocks requests to private and local addresses (basic protection)

## Built With
- Python and Flask
- Requests and Beautiful Soup
- HTML, CSS and JavaScript

## Getting Started
You need Python 3.10 or newer.

```bash
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000

## How to Use
1. Paste a website URL into the box.
2. Click **Scrape**.
3. Browse the tabs, filter the results or download them.

## Project Structure
```
├── app.py              # Flask server
├── scraper.py          # Fetching and extraction
├── requirements.txt    # Dependencies
└── templates/
    └── index.html      # User interface
```

## Limitations
- Reads one page at a time
- May find little on pages that load content with JavaScript
- Some websites block scrapers or require a login
- Intended for local use; add rate limiting and stronger security before hosting it publicly

## Responsible Use
Follow each website's terms of service and robots.txt, and handle personal data such as emails and phone numbers responsibly.
