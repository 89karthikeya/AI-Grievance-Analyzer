import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = "mistralai/mistral-7b-instruct"


def build_prompt(text):
    return f"""
You are a legal AI assistant trained to process police complaints in India.

TASK: Analyze the complaint below and return:
- ipc_sections: List of Indian Penal Code sections (in quotes)
- case_nature: "Civil" or "Criminal"
- crime_degree: "Minor", "Moderate", or "Severe"
- summary: One-sentence legal summary of the issue

Example JSON output:
{{
  "ipc_sections": ["498A", "323"],
  "case_nature": "Criminal",
  "crime_degree": "Severe",
  "summary": "This involves domestic violence and physical assault, which requires legal action under 498A and 323 IPC."
}}

Complaint:
\"\"\"{text}\"\"\"
"""


def _fallback_classify(text: str) -> dict:
    lower = text.lower()
    sections = []
    if any(k in lower for k in ("threat", "intimidat", "kill", "harm")):
        sections.append("506")
    if any(k in lower for k in ("encroach", "trespass", "land", "property")):
        sections.append("447")
    if any(k in lower for k in ("theft", "stole", "rob")):
        sections.append("379")
    if any(k in lower for k in ("assault", "hit", "beat", "hurt")):
        sections.append("323")
    if any(k in lower for k in ("domestic", "dowry", "husband")):
        sections.append("498A")

    if not sections:
        return {
            "ipc_sections": ["N/A"],
            "case_nature": "Civil",
            "crime_degree": "Minor",
            "summary": "The grievance appears administrative or civil in nature and should be reviewed by the concerned officer.",
        }

    severe = any(s in sections for s in ("498A", "379", "506"))
    return {
        "ipc_sections": sections,
        "case_nature": "Criminal",
        "crime_degree": "Severe" if severe else "Moderate",
        "summary": f"Complaint indicates potential offences under IPC {', '.join(sections)} requiring preliminary inquiry.",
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
            print("Fallback triggered in legal-classifier:", e)
    return _fallback_classify(original_text)


def classify_complaint(text):
    prompt = build_prompt(text)
    return call_model(prompt, text)
