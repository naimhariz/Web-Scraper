from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.middleware.proxy_fix import ProxyFix

from scraper import ScrapeError, scrape

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10_000
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)  # real visitor IP behind the host's proxy
CORS(app, resources={r"/api/*": {"origins": "https://naimhariz.github.io"}})
limiter = Limiter(get_remote_address, app=app)


@app.errorhandler(429)
def too_many(_):
    return jsonify(error="Too many requests. Please wait a minute."), 429


@app.get("/")
def home():
    return send_file("index.html")


@app.post("/api/scrape")
@limiter.limit("10 per minute;100 per day")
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
