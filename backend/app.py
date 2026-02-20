import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
from model import SentimentModel
from database import init_db, add_message, get_history, clear_history, get_stats


def create_app():
    app = Flask(__name__)
    CORS(app)

    init_db()

    model = None
    try:
        model = SentimentModel()
    except Exception:
        model = None

    @app.route("/predict", methods=["POST"])
    def predict():
        try:
            data = request.get_json(force=True)
            text = data.get("message", "")
            if not text:
                return jsonify({"error": "Empty message"}), 400
            if not model or not model.model:
                return jsonify({"error": "Model not available. Train the model first."}), 500
            label, confidence = model.predict(text)
            timestamp = datetime.utcnow().isoformat() + "Z"
            add_message(text, label, timestamp)
            return jsonify({"sentiment": label, "confidence": round(confidence, 4), "timestamp": timestamp})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @app.route("/history", methods=["GET"])
    def history():
        try:
            rows = get_history()
            return jsonify(rows)
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @app.route("/stats", methods=["GET"])
    def stats():
        try:
            s = get_stats()
            return jsonify(s)
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @app.route("/history", methods=["DELETE"])
    def delete_history():
        try:
            clear_history()
            return jsonify({"status": "cleared"})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
