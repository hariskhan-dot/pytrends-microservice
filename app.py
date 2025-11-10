from flask import Flask, request, jsonify
from flask_cors import CORS
from pytrends.request import TrendReq

app = Flask(__name__)
CORS(app)

pytrends = TrendReq(hl='en-US', tz=360)

@app.route('/trends', methods=['GET'])
def get_trends():
    keywords = request.args.get('keywords')
    if not keywords:
        return jsonify({"error": "Provide keywords as comma-separated string"}), 400
    
    kw_list = [k.strip() for k in keywords.split(',')]
    
    try:
        pytrends.build_payload(kw_list, cat=0, timeframe='now 7-d', geo='')
        interest_over_time_df = pytrends.interest_over_time()
        data = interest_over_time_df.fillna(0).to_dict(orient='records')
        return jsonify({"keywords": kw_list, "data": data})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
