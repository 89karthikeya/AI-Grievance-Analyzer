import json
import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = "mistralai/mistral-7b-instruct"


def build_prompt(text):
    return f"""
You are an AI trained to analyze police complaints.

Extract the following:
- Victim's full name
- Accused person's full name
- A list of claims with short titles
- Assign each claim to one of these 5 categories:
  ["Theft", "Harassment", "Property Dispute", "Civic Issue", "Domestic Violence"]

Return a JSON like:
{{
  "victim": "name",
  "accused": "name",
  "claims": [
    {{
      "claim": "short text",
      "category": "category name"
    }}
  ]
}}

Text: {text}
"""


def _fallback_extract(text: str) -> dict:
    lower = text.lower()
    claims = []
    rules = [
        (("stole", "theft", "snatch", "rob", "missing"), "Theft", "Reported theft or loss of property"),
        (("threat", "harass", "abuse", "stalk", "intimidat"), "Harassment", "Reported harassment or criminal intimidation"),
        (("land", "property", "encroach", "boundary", "trespass"), "Property Dispute", "Reported land or property encroachment dispute"),
        (("domestic", "dowry", "husband", "in-laws", "cruelty"), "Domestic Violence", "Reported domestic violence or cruelty"),
        (("water", "road", "garbage", "drain", "electric", "civic"), "Civic Issue", "Reported civic or municipal infrastructure issue"),
    ]
    for keywords, category, summary in rules:
        if any(k in lower for k in keywords):
            claims.append({"claim": summary, "category": category})
    if not claims:
        claims.append({"claim": text[:120].strip() or "General grievance reported", "category": "Civic Issue"})

    victim_match = re.search(r"\b(?:I am|My name is|complainant)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)", text)
    accused_match = re.search(r"\b(?:against|accused|neighbor|neighbour)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)", text)
    return {
        "victim": victim_match.group(1) if victim_match else "Complainant",
        "accused": accused_match.group(1) if accused_match else "Unknown / Named Respondent",
        "claims": claims,
    }


def call_model(prompt, original_text=""):
    if API_KEY and not API_KEY.startswith("your_"):
        headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
        body = {"model": MODEL, "messages": [{"role": "user", "content": prompt}]}
        try:
            response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=body, timeout=10)
            if response.status_code == 200:
                content = response.json()["choices"][0]["message"]["content"]
                return json.loads(content.strip())
        except Exception as e:
            print("Fallback triggered in claim-extractor:", e)
    return _fallback_extract(original_text)


def extract_claims(text):
    prompt = build_prompt(text)
    return call_model(prompt, text)
