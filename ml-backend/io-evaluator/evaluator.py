import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("OPENROUTER_API_KEY")


def _fallback_evaluate(complaint: str, io_report: str) -> dict:
    report_len = len((io_report or "").strip())
    lower = (io_report or "").lower()

    flaws = []
    if report_len < 60:
        flaws.append("Investigation report is too brief and lacks detailed findings.")
    if "witness" not in lower and "statement" not in lower:
        flaws.append("No witness or complainant statement verification documented.")
    if "evidence" not in lower and "spot" not in lower and "inspect" not in lower:
        flaws.append("Missing spot inspection or physical/documentary evidence details.")

    rating = max(3.5, round(9.0 - len(flaws) * 1.5, 1))
    suggested_status = "Close" if rating >= 7.5 and not flaws else "Reinvestigate"

    return {
        "rating": rating,
        "flaws": flaws or ["No major procedural flaws detected in the IO report."],
        "checklist": [
            "Verify complainant and accused statements",
            "Conduct and document spot inspection",
            "Attach supporting evidence or records",
        ],
        "suggested_status": suggested_status,
    }


def evaluate_report(complaint, io_report):
    prompt = f"""
You are an AI officer evaluating an investigation report filed by an Investigation Officer (IO) in response to a citizen complaint.

COMPLAINT:
{complaint}

IO REPORT:
{io_report}

Return strict JSON:
{{
  "rating": 7.5,
  "flaws": ["Flaw 1", "Flaw 2"],
  "checklist": ["Step 1", "Step 2"],
  "suggested_status": "Reinvestigate"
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
            print("Fallback triggered in io-evaluator:", e)

    return _fallback_evaluate(complaint, io_report)
