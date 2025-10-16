from flask import Flask, request, jsonify
from blue_green import call_service


# Initialize Flask app
app = Flask(__name__)


# === Routes ===
@app.route("/grade", methods=["POST"])
def grade():
    try:
        payload = request.json
        score = call_service(payload.get("url"))
        return jsonify({"status": "success", "score": score}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# === Start server ===
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)