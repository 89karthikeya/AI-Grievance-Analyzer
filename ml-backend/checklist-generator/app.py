import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from checklist import generate_checklist

app = Flask(__name__)
CORS(app)


@app.route('/checklist', methods=['POST'])
def checklist():
    data = request.get_json() or {}
    claims = data.get("claims")

    if not claims or not isinstance(claims, list):
        return jsonify({"error": "Please send a valid 'claims' list"}), 400

    result = generate_checklist(claims)
    if isinstance(result, dict):
        return jsonify(result)
    try:
        return jsonify(json.loads(result))
    except Exception:
        return jsonify({"error": "AI response not in JSON format", "raw": result})


if __name__ == '__main__':
    app.run(port=6004)
