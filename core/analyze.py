#!/usr/bin/env python
# core/analyze.py

import sys, os, json, subprocess, pathlib
from datetime import datetime, timezone

from score_utils import compute_score
from py_heuristics import analyze_python_readability
from ai_suggestions import generate_ai_suggestions  # optional (returns [] if no key)

# -----------------------------
# helpers
# -----------------------------

def run(cmd, fallback=None):
    """Run a command and capture stdout/stderr."""
    import shutil
    exe = cmd[0]
    if shutil.which(exe) is None and fallback:
        cmd = [sys.executable, "-m"] + fallback + cmd[1:]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()

def read_cfg():
    here = pathlib.Path(__file__).parent
    cfg_path = here / "cqrc.defaults.json"
    with open(cfg_path, "r", encoding="utf-8") as f:
        return json.load(f)

# ---- Radon key helpers (path-agnostic lookups) ----

def _radon_funcs_for(cc_json: dict, path_key: str):
    """Return function list for a given path; tolerant of absolute/basename keys."""
    if not isinstance(cc_json, dict):
        return []
    if path_key in cc_json:
        return cc_json[path_key]
    base = os.path.basename(path_key)
    for k, v in cc_json.items():
        if k.endswith("/" + base) or k.endswith("\\" + base) or k == base:
            return v
    merged = []
    for v in cc_json.values():
        if isinstance(v, list):
            merged.extend(v)
    return merged

def _radon_mi_for(mi_json: dict, path_key: str) -> float:
    """Return MI for a given path; fall back to average if needed."""
    if not isinstance(mi_json, dict):
        return 100.0
    if path_key in mi_json:
        try:
            return float(mi_json[path_key])
        except Exception:
            return 100.0
    base = os.path.basename(path_key)
    for k, v in mi_json.items():
        if k.endswith("/" + base) or k.endswith("\\" + base) or k == base:
            try:
                return float(v)
            except Exception:
                return 100.0
    vals = []
    for v in mi_json.values():
        try:
            vals.append(float(v))
        except Exception:
            pass
    return sum(vals)/len(vals) if vals else 100.0

_PYLINT_TYPE_LABEL = {
    "fatal": "Fatal",
    "error": "Error",
    "warning": "Warning",
    "refactor": "Refactor",
    "convention": "Convention",
    "info": "Info"
}

# -----------------------------
# analyzers
# -----------------------------

def analyze_python(path: str, cfg: dict) -> dict:
    p = pathlib.Path(path).resolve()
    abs_posix = p.as_posix()

    # ---------- pylint ----------
    rc, out, err = run(["pylint", "--output-format=json", str(path)], fallback=["pylint"])
    try:
        pylint_json = json.loads(out or "[]")
    except Exception:
        pylint_json = []

    errors = sum(1 for i in pylint_json if (i.get("type") or "").lower() == "error")
    warnings = sum(1 for i in pylint_json if (i.get("type") or "").lower() != "error")

    py_msgs = []
    for m in pylint_json[:5]:
        ln = m.get("line")
        msg = m.get("message")
        sym = m.get("symbol")
        raw_type = (m.get("type") or "warning").lower()
        label = _PYLINT_TYPE_LABEL.get(raw_type, raw_type.capitalize())
        prefix = f"[{label}]"
        if sym:
            py_msgs.append(f"{prefix} {sym}: {msg} (line {ln})")
        else:
            py_msgs.append(f"{prefix} {msg} (line {ln})")

    # ---------- radon ----------
    rc, cc_out, _ = run(["radon", "cc", abs_posix, "-j"], fallback=["radon"])
    try:
        cc_json = json.loads(cc_out or "{}")
    except Exception:
        cc_json = {}
    funcs = _radon_funcs_for(cc_json, abs_posix)
    avg_cc = round(sum(f.get("complexity", 0) for f in funcs) / len(funcs), 2) if funcs else 0.0

    rc, mi_out, _ = run(["radon", "mi", abs_posix, "-j"], fallback=["radon"])
    try:
        mi_json = json.loads(mi_out or "{}")
        mi = round(float(_radon_mi_for(mi_json, abs_posix)), 2)
    except Exception:
        mi = 100.0

    src = p.read_text(encoding="utf-8", errors="ignore")
    hcfg = cfg["heuristics"]
    feedback_objs = analyze_python_readability(src, hcfg)

    fb_lines = []
    for f in feedback_objs[:5]:
        rule = f.get("rule")
        where = f.get("where")
        if rule == "long-function" and where:
            fb_lines.append(f"Function '{where}' is lengthy; consider splitting.")
        elif rule == "missing-doc" and where:
            fb_lines.append(f"Missing docstring in function '{where}'.")
        elif rule == "deep-nesting" and where:
            fb_lines.append(f"Deep nesting in '{where}'; simplify control flow.")
        elif rule == "too-many-params" and where:
            fb_lines.append(f"Function '{where}' has too many parameters.")
        elif rule == "long-line":
            fb_lines.append("Line exceeds recommended length.")

    heur_count = len(feedback_objs)

    score = compute_score(
        mi, errors, warnings, avg_cc, heur_count,
        weights={
            "error": cfg["weights"]["error"],
            "warning": cfg["weights"]["warning"],
            "complexity": cfg["weights"]["complexity"],
            "heur": hcfg.get("penalizeHeuristicCount", 0.5)
        }
    )

    analysis = {
        "lint": {"errors": errors, "warnings": warnings, "messages": py_msgs},
        "readability": {
            "complexity": avg_cc,
            "maintainability_index": mi,
            "feedback": fb_lines[:5]
        }
    }

    final_obj = {
        "file": os.path.basename(path),
        "language": "python",
        "analysis": analysis,
        "quality_score": score,
        "ai_suggestions": generate_ai_suggestions(
            {
                "file": os.path.basename(path),
                "language": "python",
                "analysis": analysis,
                "quality_score": score,
                "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            },
            src,
        ),
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    return final_obj


def analyze_js(path: str, cfg: dict) -> dict:
    # ---------- eslint ----------
    eslint_path = pathlib.Path(__file__).parent.parent / "node_modules" / ".bin" / ("eslint.cmd" if os.name == "nt" else "eslint")
    eslint_cmd = [str(eslint_path), path, "-f", "json"] if eslint_path.exists() else ["npx", "eslint", path, "-f", "json"]

    rc, out, err = run(eslint_cmd)
    try:
        eslint = json.loads(out or "[]")
    except Exception:
        eslint = []
    msgs = eslint[0]["messages"] if eslint else []
    errors = sum(1 for m in msgs if m.get("severity") == 2)
    warnings = sum(1 for m in msgs if m.get("severity") == 1)
    js_msgs = [f"{(m.get('ruleId') or 'rule')}: {m.get('message')} (line {m.get('line')})" for m in msgs[:5]]

    # ---------- escomplex ----------
    node_snippet = f"""
const fs=require('fs'), escomplex=require('escomplex');
const src=fs.readFileSync('{path}'.replace(/\\\\/g,'/'),'utf8');
const r=escomplex.analyse(src);
const funcs=(r.functions||[]).map(f=>({{
 name:f.name||'anonymous',
 cyclomatic:f.cyclomatic||0,
 params:(Array.isArray(f.params)?f.params.length:0),
 line:f.line||1,
 sloc:(f.sloc&&f.sloc.logical)||0
}}));
const avgCc=funcs.length?funcs.reduce((a,f)=>a+f.cyclomatic,0)/funcs.length:0;
const mi=r.aggregate?Math.max(0,Math.min(100,(171-5.2*Math.log((r.aggregate.halstead.volume||1))-0.23*(r.aggregate.cyclomatic||0)-16.2*Math.log((r.aggregate.sloc.logical||1)))*100/171)):80;
console.log(JSON.stringify({{avgCc,mi,funcs}}));
"""
    rc, js_out, _ = run(["node", "-e", node_snippet])
    try:
        stats = json.loads(js_out or "{}")
    except Exception:
        stats = {}
    avg_cc = round(float(stats.get("avgCc", 0)), 2)
    mi = round(float(stats.get("mi", 80)), 2)
    funcs = stats.get("funcs", []) or []

    # ---------- JS readability feedback ----------
    fb = []
    rule_ids = [(m.get("ruleId") or "").lower() for m in msgs]
    if "no-eval" in rule_ids:
        fb.append("Avoid using eval; it's unsafe.")
    if "no-var" in rule_ids:
        fb.append("Use let/const instead of var.")
    if "camelcase" in rule_ids:
        fb.append("Use consistent naming (camelCase).")
    if any("max-len" in (m.get("ruleId") or "").lower() for m in msgs):
        fb.append("Line exceeds recommended length.")

    for f in funcs:
        name = f.get("name", "function")
        cc = f.get("cyclomatic", 0)
        sloc = f.get("sloc", 0)
        params = f.get("params", 0)
        if cc >= 10:
            fb.append(f"Function '{name}' has high cyclomatic complexity (>=10).")
        if sloc >= 50:
            fb.append(f"Function '{name}' is lengthy; consider splitting.")
        if params > 6:
            fb.append(f"Function '{name}' has too many parameters.")

    seen = set()
    js_feedback = []
    for x in fb:
        if x not in seen:
            js_feedback.append(x)
            seen.add(x)
        if len(js_feedback) == 5:
            break

    score = compute_score(mi, errors, warnings, avg_cc, len(js_feedback))

    analysis = {
        "lint": {"errors": errors, "warnings": warnings, "messages": js_msgs},
        "readability": {
            "complexity": avg_cc,
            "maintainability_index": mi,
            "feedback": js_feedback
        },
    }

    src = pathlib.Path(path).read_text(encoding="utf-8", errors="ignore")
    final_obj = {
        "file": os.path.basename(path),
        "language": "javascript",
        "analysis": analysis,
        "quality_score": score,
        "ai_suggestions": generate_ai_suggestions({
            "file": os.path.basename(path),
            "language": "javascript",
            "analysis": analysis,
            "quality_score": score,
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        }, src),
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    return final_obj

# -----------------------------
# entrypoint
# -----------------------------

def main():
    if len(sys.argv) < 2:
        print("Usage: analyze.py <file> [--output report.json]", file=sys.stderr)
        sys.exit(2)

    target = sys.argv[1]
    output_file = None
    if len(sys.argv) > 3 and sys.argv[2] == "--output":
        output_file = sys.argv[3]

    cfg = read_cfg()
    ext = pathlib.Path(target).suffix.lower()

    if ext == ".py":
        final = analyze_python(target, cfg)
    elif ext in (".js", ".mjs", ".cjs", ".ts"):
        final = analyze_js(target, cfg)
    else:
        print(json.dumps({"error": "Unsupported file type", "file": os.path.basename(target)}))
        return

    out_path = pathlib.Path(output_file or pathlib.Path(target).with_suffix(".analysis.json"))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(final, f, indent=2)
    print(f"✅ Analysis complete! Report saved at: {out_path}")

if __name__ == "__main__":
    main()
