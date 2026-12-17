"""Automated pytest suite for AI-Grievance-Analyzer (SQLite + AI Agents + Flask API)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ML_DIR = Path(__file__).resolve().parent.parent


def _load_module(name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(name, str(file_path))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def test_sqlite_crud_joins_and_subqueries(tmp_path: Path) -> None:
    import sys

    sys.path.insert(0, str(ML_DIR))
    import sql_store

    db_file = tmp_path / "test_grievance.db"
    sql_store.init_db(db_file)

    # CREATE
    cid = sql_store.create_complaint_record(
        complaint_text="Ramesh reported land encroachment and threats by Suresh",
        case_nature="Criminal",
        crime_degree="Moderate",
        ipc_sections=["506", "447"],
        claims=[
            {"claim": "Land encroachment", "category": "Property Dispute"},
            {"claim": "Criminal intimidation", "category": "Harassment"},
        ],
        victim="Ramesh",
        accused="Suresh",
        db_path=db_file,
    )
    assert cid > 0

    # READ
    rec = sql_store.get_complaint_by_id(cid, db_file)
    assert rec is not None
    assert rec["case_nature"] == "Criminal"

    # UPDATE
    assert sql_store.update_complaint_severity(cid, "Severe", db_file) is True
    assert sql_store.get_complaint_by_id(cid, db_file)["crime_degree"] == "Severe"

    # ADD IO Evaluation + JOIN + Subquery + GROUP BY
    eval_id = sql_store.add_io_evaluation(
        complaint_id=cid,
        io_report="Short report",
        rating=5.5,
        suggested_status="Reinvestigate",
        db_path=db_file,
    )
    assert eval_id > 0

    joined = sql_store.get_joined_complaints(db_file)
    assert len(joined) == 2
    assert joined[0]["io_status"] == "Reinvestigate"

    reinvestigations = sql_store.get_reinvestigation_queue_subquery(db_file)
    assert len(reinvestigations) == 1
    assert reinvestigations[0]["id"] == cid

    categories = sql_store.get_category_summary(db_file)
    assert {c["category"] for c in categories} == {"Property Dispute", "Harassment"}

    # DELETE (and verify cascade)
    assert sql_store.delete_complaint(cid, db_file) is True
    assert sql_store.get_complaint_by_id(cid, db_file) is None
    assert sql_store.get_reinvestigation_queue_subquery(db_file) == []


def test_python_ai_agents_fallbacks() -> None:
    extraction = _load_module("extraction", ML_DIR / "claim-extractor" / "extraction.py")
    classifier = _load_module("classifier", ML_DIR / "legal-classifier" / "classifier.py")
    io_eval = _load_module("io_eval", ML_DIR / "io-evaluator" / "evaluator.py")
    checklist = _load_module("checklist", ML_DIR / "checklist-generator" / "checklist.py")
    status_eval = _load_module("status_eval", ML_DIR / "status-evaluator" / "evaluator.py")

    text = "I am Ramesh. My neighbor Suresh encroached on my land and threatened me."
    claims_res = extraction.extract_claims(text)
    assert claims_res["victim"] == "Ramesh"
    assert len(claims_res["claims"]) >= 1

    legal_res = classifier.classify_complaint(text)
    assert legal_res["case_nature"] == "Criminal"
    assert "506" in legal_res["ipc_sections"]

    eval_res = io_eval.evaluate_report(text, "Brief note.")
    assert eval_res["suggested_status"] == "Reinvestigate"

    chk_res = checklist.generate_checklist(claims_res["claims"])
    assert "checklists" in chk_res and len(chk_res["checklists"]) >= 1

    st_res = status_eval.evaluate_petition(
        claims=claims_res["claims"],
        ipc_sections=legal_res["ipc_sections"],
        flaws=eval_res["flaws"],
        rating=eval_res["rating"],
        complaint_text=text,
        io_report="Brief note.",
    )
    assert st_res["suggested_status"] in ("Closed", "Reinvestigate", "Escalate")


def test_sql_flask_api(tmp_path: Path, monkeypatch) -> None:
    import sys

    sys.path.insert(0, str(ML_DIR))
    import sql_store
    import db_app

    test_db = tmp_path / "api_test.db"
    monkeypatch.setattr(sql_store, "DEFAULT_DB_PATH", test_db)
    sql_store.init_db(test_db)

    client = db_app.app.test_client()
    assert client.get("/health").status_code == 200

    bad = client.post("/sql/complaints", json={"complaintText": ""})
    assert bad.status_code == 400

    created = client.post(
        "/sql/complaints",
        json={
            "complaintText": "Theft reported at shop",
            "case_nature": "Criminal",
            "crime_degree": "Moderate",
            "ipc_sections": ["379"],
            "claims": [{"claim": "Shop theft", "category": "Theft"}],
        },
    )
    assert created.status_code == 201
    cid = created.get_json()["id"]

    assert client.patch(f"/sql/complaints/{cid}", json={"crime_degree": "Severe"}).status_code == 200
    assert client.get("/sql/analytics/categories").status_code == 200
    assert client.delete(f"/sql/complaints/{cid}").status_code == 200
