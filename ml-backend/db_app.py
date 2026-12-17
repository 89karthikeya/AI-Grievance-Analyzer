"""Flask API for SQLite Grievance Store (port 6006)."""

from __future__ import annotations

from flask import Flask, jsonify, request
from flask_cors import CORS

from sql_store import (
    add_io_evaluation,
    create_complaint_record,
    delete_complaint,
    get_category_summary,
    get_complaint_by_id,
    get_joined_complaints,
    get_reinvestigation_queue_subquery,
    init_db,
    update_complaint_severity,
)

app = Flask(__name__)
CORS(app)
init_db()


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "database": "sqlite3"})


@app.route("/sql/complaints", methods=["GET", "POST"])
def complaints_collection():
    if request.method == "GET":
        return jsonify({"complaints": get_joined_complaints()})

    data = request.get_json() or {}
    text = (data.get("complaintText") or "").strip()
    if not text:
        return jsonify({"error": "complaintText is required"}), 400

    complaint_id = create_complaint_record(
        complaint_text=text,
        case_nature=data.get("case_nature", "Pending"),
        crime_degree=data.get("crime_degree", "Pending"),
        ipc_sections=data.get("ipc_sections", []),
        claims=data.get("claims", []),
        victim=data.get("victim", "Complainant"),
        accused=data.get("accused", "Unknown"),
    )
    return jsonify({"id": complaint_id, "complaint": get_complaint_by_id(complaint_id)}), 201


@app.route("/sql/complaints/<int:complaint_id>", methods=["GET", "PATCH", "DELETE"])
def complaint_item(complaint_id: int):
    if request.method == "GET":
        record = get_complaint_by_id(complaint_id)
        return (jsonify(record), 200) if record else (jsonify({"error": "Not found"}), 404)

    if request.method == "PATCH":
        data = request.get_json() or {}
        degree = data.get("crime_degree")
        if not degree:
            return jsonify({"error": "crime_degree is required"}), 400
        updated = update_complaint_severity(complaint_id, degree)
        return (jsonify({"updated": True}), 200) if updated else (jsonify({"error": "Not found"}), 404)

    deleted = delete_complaint(complaint_id)
    return (jsonify({"deleted": True}), 200) if deleted else (jsonify({"error": "Not found"}), 404)


@app.route("/sql/evaluations", methods=["POST"])
def save_evaluation():
    data = request.get_json() or {}
    complaint_id = data.get("complaint_id")
    io_report = (data.get("ioReport") or "").strip()
    if not complaint_id or not io_report:
        return jsonify({"error": "complaint_id and ioReport are required"}), 400
    eval_id = add_io_evaluation(
        complaint_id=int(complaint_id),
        io_report=io_report,
        rating=float(data.get("rating", 0)),
        suggested_status=data.get("suggested_status", "Reinvestigate"),
    )
    return jsonify({"evaluation_id": eval_id}), 201


@app.route("/sql/analytics/reinvestigations", methods=["GET"])
def reinvestigations():
    return jsonify({"reinvestigations": get_reinvestigation_queue_subquery()})


@app.route("/sql/analytics/categories", methods=["GET"])
def categories():
    return jsonify({"categories": get_category_summary()})


if __name__ == "__main__":
    print("✅ SQL Store Service running on http://localhost:6006")
    app.run(port=6006)
