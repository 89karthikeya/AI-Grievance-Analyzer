from flask import Flask, request, jsonify
from classifier import classify_complaint

app = Flask(__name__)

@app.route('/')
def health():
    return "✅ Legal Classifier API is live. Use POST /classify"

@app.route('/classify', methods=['POST'])
def classify():
    data = request.get_json()
    complaint = data.get("complaintText", "")
    result = classify_complaint(complaint)
    return jsonify(result)

if __name__ == "__main__":
    app.run(port=6002, debug=True)
