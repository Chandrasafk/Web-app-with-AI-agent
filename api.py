import os
from flask import Flask, request, jsonify
from agent import run_agent

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.post("/chat")
def chat():
    payload = request.get_json(silent=True) or {}
    message = (payload.get("message") or "").strip()

    if not message:
        return jsonify({"error": "message is required"}), 400

    try:
        reply = run_agent(message)
        return jsonify({"reply": reply}), 200
    except Exception as exc:
        return jsonify({"error": str(exc)}), 502


if __name__ == "__main__":
    port = int(os.environ.get("AGENT_PORT", "8001"))
    app.run(host="0.0.0.0", port=port)
