from flask import Flask, jsonify, render_template, request

from scraper import ScrapeError, scrape

app = Flask(__name__)


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/api/scrape")
def api_scrape():
    url = (request.get_json(silent=True) or {}).get("url", "")
    if not isinstance(url, str) or not url.strip():
        return jsonify(error="Please enter a URL."), 400
    try:
        return jsonify(scrape(url))
    except ScrapeError as e:
        return jsonify(error=str(e)), 400
    except Exception:
        app.logger.exception("Scrape failed")
        return jsonify(error="Something went wrong while reading that page."), 500


if __name__ == "__main__":
    app.run(port=5000)
