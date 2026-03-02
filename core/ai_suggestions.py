# core/ai_suggestions.py
import os
from typing import List

# Load .env if present
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

def _fallback_suggestions(report_dict: dict) -> List[str]:
    """Synthesize short, actionable tips from the analysis when AI is unavailable."""
    tips = []
    an = report_dict.get("analysis", {})
    lint = an.get("lint", {})
    read = an.get("readability", {})
    errors = int(lint.get("errors", 0) or 0)
    warnings = int(lint.get("warnings", 0) or 0)
    cc = float(read.get("complexity", 0) or 0)
    mi = float(read.get("maintainability_index", 100) or 100)
    fb = an.get("readability", {}).get("feedback", []) or []

    if errors > 0:
        tips.append("Fix lint errors with highest severity first.")
    if warnings > 0:
        tips.append("Address common warnings and remove unused imports.")
    if cc >= 8:
        tips.append("Reduce cyclomatic complexity via smaller functions.")
    if mi < 75:
        tips.append("Improve maintainability with clearer structure and docs.")
    # look for docstring hints in feedback
    if any("Missing docstring" in str(x) for x in fb):
        tips.append("Add concise docstrings to key functions.")
    if any("Deep nesting" in str(x) for x in fb):
        tips.append("Flatten deep nesting using early returns.")
    if any("lengthy" in str(x).lower() for x in fb):
        tips.append("Split lengthy functions into logical helpers.")

    # Ensure max 3, concise
    uniq = []
    for t in tips:
        if t not in uniq:
            uniq.append(t if len(t) <= 120 else t[:117] + "...")
        if len(uniq) == 3:
            break
    # Always return 3 lines if possible
    if not uniq:
        uniq = ["Add docstrings and consistent naming.", "Reduce nesting and long lines.", "Refactor large functions into smaller units."]
    return uniq[:3]

def get_gemini_client():
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        return None
    try:
        import google.generativeai as genai
        genai.configure(api_key=key)
        return genai
    except Exception:
        return None

def build_prompt(report_json: str, code: str, language: str):
    return f"""
You are a senior {language} reviewer. Read the analysis JSON and source code.
Return 3 very short, actionable suggestions (bullet-style, no numbering, max ~12 words each)
focused on readability, structure, and naming.

Analysis JSON:
{report_json}

Code:
{code[:6000]}
"""

def generate_ai_suggestions(report_dict: dict, code: str) -> List[str]:
    # Try Gemini first
    genai = get_gemini_client()
    if not genai:
        return _fallback_suggestions(report_dict)

    import json
    prompt = build_prompt(json.dumps(report_dict, ensure_ascii=False, indent=2),
                          code, report_dict.get("language", "python"))

    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        resp = model.generate_content(prompt)
        text = (getattr(resp, "text", "") or "").strip()
        if not text:
            return _fallback_suggestions(report_dict)
        # Normalize lines
        lines = [l.strip("-• ").strip() for l in text.splitlines() if l.strip()]
        out = []
        for l in lines:
            if l and len(out) < 3:
                out.append(l if len(l) <= 120 else l[:117] + "...")
        return out if out else _fallback_suggestions(report_dict)
    except Exception:
        return _fallback_suggestions(report_dict)
