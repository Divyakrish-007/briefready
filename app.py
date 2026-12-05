from flask import Flask, jsonify, render_template, request

from analyser import analyse

MAX_CHARS = 6000

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html", max_chars=MAX_CHARS)


@app.post("/api/analyse")
def api_analyse():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    if not isinstance(text, str) or not text.strip():
        return jsonify(error="Paste a project request first."), 400
    if len(text) > MAX_CHARS:
        return jsonify(error=f"The request is too long. Keep it under {MAX_CHARS} characters."), 413
    return jsonify(analyse(text))


@app.get("/healthz")
def healthz():
    return jsonify(status="ok")


if __name__ == "__main__":
    app.run(debug=True)