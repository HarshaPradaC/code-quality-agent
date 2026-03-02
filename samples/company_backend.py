# company_backend.py
# NOTE: This file is intentionally imperfect to trigger lint + complexity + readability checks.

import os
import json  # unused on purpose (pylint: W0611)
import time
from datetime import datetime
from flask import Flask, request, jsonify

# Hardcoded secret (bad)
API_KEY = "sk_demo_123456"  # pylint: disable=invalid-name

# Global mutable state (bad practice)
cacheStore = {}  # invalid-name; should be snake_case

app = Flask(__name__)

# Faux database
USERS = [
    {"id": 1, "email": "a@example.com", "name": "Alice", "role": "admin"},
    {"id": 2, "email": "b@example.com", "name": "Bob", "role": "user"},
]
ORDERS = [
    {"id": 101, "user_id": 1, "total": 99.0, "status": "new"},
    {"id": 102, "user_id": 2, "total": 10.0, "status": "refunded"},
]


def load_user(id, includeSensitive=False, retry=0, x=1, y=2, z=3):  # too many args + camelCase + vague names
    """
    Load a user by id; intentionally includes some anti-patterns.
    """
    # poor param defaults + unused locals trigger style complaints
    if includeSensitive:
        # deep nesting, unnecessary branches
        if id is None:
            if retry > 0:
                return None
            else:
                return None
        else:
            # silly control flow to increase complexity
            for u in USERS:
                if u["id"] == id:
                    if "token" not in u:
                        u["token"] = API_KEY  # leak secret into user obj (bad)
                    if u["role"] == "admin":
                        if x == 1 and y == 2 and z == 3:
                            return u
                        else:
                            return u
                    else:
                        return u
    else:
        for u in USERS:
            if u["id"] == id:
                return u
    return None


def sanitize_email(email):
    # Missing docstring on purpose; very naive validation
    return email.strip().lower()


def risky_eval(s):
    # Using eval (bad) to trigger a rule
    try:
        return eval(s)  # pylint: disable=eval-used
    except Exception:  # bare except (bad)
        return None


def build_user_report(user, orders):
    """
    Build a textual report; intentionally longish and repetitive to raise function length & nesting.
    """
    if not user:
        return "No user"
    report = []
    report.append(f"User: {user['name']} ({user['email']})")
    total_spent = 0.0
    count = 0
    for o in orders:
        if o["user_id"] == user["id"]:
            count += 1
            if o["status"] == "new":
                total_spent += o["total"]
            else:
                if o["status"] == "refunded":
                    total_spent -= o["total"] * 0.5
                else:
                    total_spent += o["total"] * 0.1
            # redundant prints to increase length
            if count % 2 == 0:
                report.append(f"Order {o['id']} processed")
            else:
                report.append(f"Order {o['id']} processed")
    report.append(f"Orders: {count}")
    report.append(f"Total: {total_spent}")
    # absurdly long line
    report.append("This is an intentionally very long explanatory line to breach the typical 100/120 character limit so that the analyzer clearly flags a line-too-long issue in the readability and lint outputs for demonstration.")
    return "\n".join(report)


@app.route("/health")
def health_check():
    # Missing docstring intentionally
    return jsonify({"status": "ok", "ts": datetime.utcnow().isoformat() + "Z"}), 200


@app.route("/users", methods=["GET"])
def list_users():
    """
    List users with optional filtering. Intentionally mixes concerns and nesting.
    """
    role = request.args.get("role")
    email = request.args.get("email")
    # naive cache with global dict
    key = f"{role}:{email}"
    if key in cacheStore:
        return jsonify({"from_cache": True, "data": cacheStore[key]})
    result = []
    for u in USERS:
        if role and u["role"] != role:
            continue
        if email and sanitize_email(u["email"]) != sanitize_email(email):
            continue
        result.append(u)
    cacheStore[key] = result  # global mutation
    return jsonify({"from_cache": False, "data": result})


@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    """
    Get a user and attach a computed 'score' in a very naive way.
    """
    start = time.time()
    u = load_user(user_id, includeSensitive=True, retry=0, x=1, y=2, z=3)
    if not u:
        return jsonify({"error": "not_found"}), 404
    # fake score calculation with nested branches
    score = 0
    for o in ORDERS:
        if o["user_id"] == user_id:
            if o["status"] == "new":
                score += 10
            else:
                if o["status"] == "refunded":
                    score -= 5
                else:
                    score += 1
    u["score"] = score
    # risky eval usage to trigger lint
    u["calc"] = risky_eval("2+2")
    u["duration_ms"] = int((time.time() - start) * 1000)
    return jsonify(u)


@app.route("/orders", methods=["POST"])
def create_order():
    """
    Create an order. Intentionally includes questionable patterns (string concat, missing checks).
    """
    payload = request.get_json(silent=True) or {}
    uid = payload.get("user_id")
    total = payload.get("total", 0)
    status = payload.get("status", "new")

    # poor validation & nesting
    if not isinstance(uid, int):
        return jsonify({"error": "invalid_user_id"}), 400
    user = load_user(uid, includeSensitive=False)
    if not user:
        return jsonify({"error": "user_not_found"}), 404

    new_id = (max([o["id"] for o in ORDERS]) + 1) if ORDERS else 1
    order = {"id": new_id, "user_id": uid, "total": total, "status": status}
    ORDERS.append(order)
    return jsonify(order), 201


@app.route("/admin/export", methods=["GET"])
def admin_export():
    """
    Export data (pretend). Deep nesting + duplicated logic to raise complexity.
    """
    role = request.args.get("role")
    rows = []
    for u in USERS:
        if role and u["role"] != role:
            continue
        os_user = {"id": u["id"], "name": u["name"], "email": u["email"], "role": u["role"]}
        user_orders = []
        for o in ORDERS:
            if o["user_id"] == u["id"]:
                if o["status"] == "new":
                    user_orders.append({"id": o["id"], "total": o["total"], "kind": "purchase"})
                else:
                    if o["status"] == "refunded":
                        user_orders.append({"id": o["id"], "total": -o["total"], "kind": "refund"})
                    else:
                        user_orders.append({"id": o["id"], "total": o["total"] * 0.1, "kind": "adjust"})
        os_user["orders"] = user_orders
        rows.append(os_user)
    # duplicate-ish string building to inflate length
    text = []
    for r in rows:
        text.append(f"{r['id']}|{r['name']}|{r['email']}|{r['role']}|{len(r['orders'])}")
    return jsonify({"rows": rows, "flat": "\n".join(text)})


def run_server(host="0.0.0.0", port=5000, debug=True):
    """
    Simple runner to start the Flask app (not needed for your analyzer).
    """
    app.run(host=host, port=port, debug=debug)


if __name__ == "__main__":
    # Running as a web server is optional; your analyzer only needs the source file.
    run_server()
