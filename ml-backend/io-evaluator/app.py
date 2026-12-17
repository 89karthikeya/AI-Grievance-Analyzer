import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from evaluator import evaluate_report

app = Flask(__name__)
CORS(app)


@app.route('/evaluate', methods=['POST'])
def evaluate():
    data = request.get_json() or {}
    complaint = data.get("complaintText")
    report = data.get("ioReport")

    if not complaint or not report:
        return jsonify({"error": "Missing complaintText or ioReport"}), 400

    result = evaluate_report(complaint, report)
    if isinstance(result, dict):
        return jsonify(result)
    try:
        return jsonify(json.loads(result))
    except Exception:
        return jsonify({"error": "AI response not in correct JSON format", "raw": result})


if __name__ == '__main__':
    app.run(port=6003)
