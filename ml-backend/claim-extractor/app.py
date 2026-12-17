from flask import Flask, request, jsonify
from extraction import extract_claims

app = Flask(__name__)

# ✅ Test route for browser
@app.route('/')
def index():
    return "✅ Claim Extractor API is running. Use POST /extract"

# ✅ Main route for POST request
@app.route('/extract', methods=['POST'])
def extract_route():
    data = request.get_json()
    text = data.get("complaintText", "")
    result = extract_claims(text)
    return jsonify(result)

if __name__ == "__main__":
    app.run(port=6001, debug=True)
