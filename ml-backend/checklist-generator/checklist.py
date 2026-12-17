import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("OPENROUTER_API_KEY")
MODEL = "gpt-3.5-turbo"

DEFAULT_STEPS = {
    "Theft": [
        "Record detailed inventory of stolen items and estimated value",
        "Inspect CCTV footage near the incident location",
        "Interview nearby witnesses and verify alibis",
    ],
    "Harassment": [
        "Record complainant statement in detail",
        "Preserve call logs, messages, or threat evidence",
        "Issue preventive notice and verify accused identity",
    ],
    "Property Dispute": [
        "Verify land/property ownership and revenue records",
        "Conduct joint site survey and boundary measurement",
        "Record statements from adjoining landowners",
    ],
    "Domestic Violence": [
        "Ensure immediate safety and medical examination if needed",
        "Record statements of victim and family witnesses",
        "Coordinate with protection officer under DV Act",
    ],
    "Civic Issue": [
        "Conduct site inspection and photograph the issue",
        "Forward report to the concerned municipal department",
        "Track resolution timeline and confirm completion",
    ],
}


def _fallback_checklist(claims: list) -> dict:
    seen = set()
    checklists = []
    for item in claims:
        cat = item.get("category", "Civic Issue") if isinstance(item, dict) else "Civic Issue"
        if cat not in seen:
            seen.add(cat)
            steps = DEFAULT_STEPS.get(cat, DEFAULT_STEPS["Civic Issue"])
            checklists.append({"category": cat, "steps": steps})
    return {"checklists": checklists}


def generate_checklist(claims):
    if not claims or not isinstance(claims, list):
        return {"error": "No valid claims provided"}

    formatted_claims = "\n".join(
        [f"- {c.get('claim', '')} (Category: {c.get('category', 'General')})" for c in claims if isinstance(c, dict)]
    )
    prompt = f"""
You are an AI police assistant. Based on the following complaint claims, suggest a step-by-step investigation checklist for each category.

CLAIMS:
{formatted_claims}

Return strictly JSON:
{{
  "checklists": [
    {{
      "category": "Category Name",
      "steps": ["Step 1", "Step 2"]
    }}
  ]
}}
"""
    if API_KEY and not API_KEY.startswith("your_"):
        headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
        payload = {"model": MODEL, "messages": [{"role": "user", "content": prompt}], "temperature": 0.2}
        try:
            response = requests.post("https://openrouter.ai/api/v1/chat/completions", json=payload, headers=headers, timeout=10)
            if response.status_code == 200:
                ai_reply = response.json()["choices"][0]["message"]["content"]
                return json.loads(ai_reply.strip())
        except Exception as e:
            print("Fallback triggered in checklist-generator:", e)

    return _fallback_checklist(claims)
