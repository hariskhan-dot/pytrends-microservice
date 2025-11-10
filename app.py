from flask import Flask, request, jsonify
from flask_cors import CORS
from pytrends.request import TrendReq
import json
import os
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)

pytrends = TrendReq(hl='en-US', tz=360)
CACHE_FILE = 'trends_cache.json'
CACHE_DURATION = timedelta(hours=12)  # how long to keep data

def fetch_trends(keywords):
    kw_list = [k.strip() for k in keywords.split(',')]
    try:
        pytrends.build_payload(kw_list, cat=0, timeframe='now 7-d', geo='')
        interest_over_time_df = pytrends.interest_over_time()
        data = interest_over_time_df.fillna(0).to_dict(orient='records')
        return {"keywords": kw_list, "data": data, "fetched_at": str(datetime.utcnow())}
    except Exception as e:
        return {"error": str(e)}

def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, 'r') as f:
            return json.load(f)
    return None

def save_cache(data):
    with open(CACHE_FILE, 'w') as f:
        json.dump(data, f)

@app.route('/trends', methods=['GET'])
def get_trends():
    keywords = request.args.get('keywords')
    if not keywords:
        return jsonify({"error": "Provide keywords as comma-separated string"}), 400

    cache = load_cache()
    # use cached data if recent
    if cache and "fetched_at" in cache:
        fetched_time = datetime.fromisoformat(cache["fetched_at"])
        if datetime.utcnow() - fetched_time < CACHE_DURATION:
            return jsonify(cache)

    # otherwise fetch fresh data
    data = fetch_trends(keywords)
    if "error" not in data:
        save_cache(data)
    return jsonify(data)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
