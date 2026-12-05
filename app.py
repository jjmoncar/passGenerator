import time
from flask import Flask, jsonify, render_template, request
from flask import make_response
import os

from core.generator import GenerationError, generate_passwords
from core.strength import strength_result
from core.crack_time import crack_times
from core.patterns import password_warnings


def get_language(raw_language=None):
    if raw_language in ("es", "pt_BR", "en"):
        return raw_language
    return "es"


def load_translations(lang):
    import json

    path = os.path.join(os.path.dirname(__file__), "translations", f"{lang}.json")
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


app = Flask(__name__)
RATE_LIMIT = {}


def rate_limited(remote_addr):
    now = time.time()
    window = RATE_LIMIT.setdefault(remote_addr, [])
    window[:] = [stamp for stamp in window if now - stamp < 60]
    if len(window) >= 60:
        return True
    window.append(now)
    return False


@app.after_request
def security_headers(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.route("/")
def index():
    lang = get_language(request.args.get("lang") or request.cookies.get("lang"))
    translations = load_translations(lang)
    response = make_response(render_template("index.html", t=translations, lang=lang))
    response.set_cookie("lang", lang, max_age=31536000, httponly=True, samesite="Lax")
    return response


@app.route("/api/translations/<lang>")
def translations(lang):
    lang = get_language(lang)
    return jsonify(load_translations(lang))


@app.route("/api/generate", methods=["POST"])
def generate():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400
    if rate_limited(request.remote_addr or "unknown"):
        return jsonify({"error": "Too many requests"}), 429

    lang = get_language(data.get("lang"))
    try:
        results = generate_passwords(data, lang)
    except GenerationError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify({"passwords": results})


@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400
    value = data.get("password")
    if not isinstance(value, str) or not value:
        return jsonify({"error": "Password is required"}), 400
    lang = get_language(data.get("lang"))
    strength = strength_result(value)
    return jsonify({
        "entropy_bits": strength["entropy_bits"],
        "effective_entropy": strength["effective_entropy"],
        "strength": strength["strength"],
        "crack_time": crack_times(strength["effective_entropy"], lang),
        "warnings": password_warnings(value, lang),
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
