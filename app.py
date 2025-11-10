from flask import Flask, request, jsonify
from flask_cors import CORS
from pytrends.request import TrendReq
import time

app = Flask(__name__)
CORS(app)

pytrends = TrendReq(hl='en-US', tz=360)

# Simple cache
cached_data = None
cached_keywords = None
last_fetch_time = 0
CACHE_DURATION = 3600  # seconds, i.e. 1 hour

@app.route('/trends', methods=['GET'])
def get_trends():
    global cached_data, cached_keywords, last_fetch_time
    
    keywords = request.args.get('keywords')
    if not keywords:
        return jsonify({"error": "Provide keywords as comma-separated string"}), 400
    
    kw_list = [k.strip() for k in keywords.split(',')]
    
    # Check cache
    if cached_data and cached_keywords == kw_list and time.time() - last_fetch_time < CACHE_DURATION:
        return jsonify({"keywords": kw_list, "data": cached_data, "cached": True})
    
    try:
        pytrends.build_payload(kw_list, cat=0, timeframe='now 7-d', geo='')
        interest_over_time_df = pytrends.interest_over_time()
        data = interest_over_time_df.fillna(0).to_dict(orient='records')
        
        # Update cache
        cached_data = data
        cached_keywords = kw_list
        last_fetch_time = time.time()
        
        # Wait a few seconds to avoid rate limit
        time.sleep(5)  # small delay
        
        return jsonify({"keywords": kw_list, "data": data, "cached": False})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
