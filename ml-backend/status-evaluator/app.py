import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from evaluator import evaluate_petition

app = Flask(__name__)
CORS(app)


@app.route('/decide-status', methods=['POST'])
@app.route('/evaluate-status', methods=['POST'])
def evaluate_status():
    data = request.get_json() or {}
    claims = data.get("claims", [])
    ipc_sections = data.get("ipc_sections", [])
    flaws = data.get("flaws", [])
    rating = data.get("rating", 0)
    complaint_text = data.get("complaintText", "")
    io_report = data.get("ioReport", "")

    result = evaluate_petition(
        claims=claims,
        ipc_sections=ipc_sections,
        flaws=flaws,
        rating=rating,
        complaint_text=complaint_text,
        io_report=io_report,
    )
    if isinstance(result, dict):
        return jsonify(result)
    try:
        return jsonify(json.loads(result))
    except Exception:
        return jsonify({"error": "AI did not return proper JSON", "raw": result})


if __name__ == '__main__':
    print("✅ Status Evaluator running on http://localhost:6005")
    app.run(port=6005)
