from flask import Flask, request, jsonify
from flask_cors import CORS

from amazon_scraper import scrape_amazon
from myntra_scraper import scrape_myntra
from snapdeal_scraper import scrape_snapdeal
from nykaa_scraper import scrape_nykaa
from tata_cliq_scraper import scrape_tata_cliq

app = Flask(__name__)
CORS(app)

@app.route("/search", methods=["POST"])
def search():
    data = request.json
    query = data.get("query")
    if not query:
        return jsonify({"error": "Query not provided"}), 400

    all_results = []
    errors = []

    scrapers = [
        ("Amazon", scrape_amazon),
        ("Myntra", scrape_myntra),
        ("Snapdeal", scrape_snapdeal),
        ("Nykaa", scrape_nykaa),
        ("Tata CLiQ", scrape_tata_cliq)
    ]

    for name, scraper in scrapers:
        try:
            print(f"🔍 Scraping from {name}...")
            results = scraper(query)
            all_results.extend(results)
        except Exception as e:
            print(f"❌ {name} scraper failed:", e)
            errors.append({name: str(e)})

    print(f"✅ Total products scraped: {len(all_results)}")
    if errors:
        print("⚠️ Scraper errors:", errors)

    return jsonify(all_results)

if __name__ == "__main__":
    app.run(debug=True)
