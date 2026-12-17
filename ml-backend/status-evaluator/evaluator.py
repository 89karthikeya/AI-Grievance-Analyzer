import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("OPENROUTER_API_KEY")


def _fallback_status(claims, ipc_sections, flaws, rating, complaint_text="", io_report="") -> dict:
    report_len = len((io_report or "").strip())
    lower_report = (io_report or "").lower()
    lower_complaint = (complaint_text or "").lower()

    if any(k in lower_complaint for k in ("murder", "kidnap", "severe", "dowry", "weapon")):
        return {
            "suggested_status": "Escalate",
            "reason": "Complaint involves serious allegations that require senior supervisory review.",
        }

    if flaws or (rating and float(rating) < 3.5) or (io_report and report_len < 60) or (
        io_report and "witness" not in lower_report and "inspect" not in lower_report
    ):
        return {
            "suggested_status": "Reinvestigate",
            "reason": "Investigation report lacks complete witness/evidence verification and needs further inquiry.",
        }

    return {
        "suggested_status": "Closed",
        "reason": "Investigation report addresses the reported grievance with adequate supporting details.",
    }


def evaluate_petition(claims=None, ipc_sections=None, flaws=None, rating=0, complaint_text="", io_report=""):
    prompt = f"""
You are a senior police officer AI supervisor. Decide the overall petition status as "Closed", "Reinvestigate", or "Escalate".

- Complaint: {complaint_text}
- IO Report: {io_report}
- Extracted Claims: {claims}
- IPC Sections: {ipc_sections}
- IO Report Flaws: {flaws}
- IO Report Rating: {rating}/5

Return strictly JSON:
{{
  "suggested_status": "...",
  "reason": "..."
}}
"""
    if API_KEY and not API_KEY.startswith("your_"):
        headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
        payload = {"model": "gpt-3.5-turbo", "messages": [{"role": "user", "content": prompt}], "temperature": 0.3}
        try:
            response = requests.post("https://openrouter.ai/api/v1/chat/completions", json=payload, headers=headers, timeout=10)
            if response.status_code == 200:
                return json.loads(response.json()["choices"][0]["message"]["content"].strip())
        except Exception as e:
            print("Fallback triggered in status-evaluator:", e)

    return _fallback_status(claims, ipc_sections, flaws, rating, complaint_text, io_report)
