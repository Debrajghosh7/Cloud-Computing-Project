from flask import Flask, request, jsonify, render_template
from datetime import datetime

app = Flask(__name__)

# Store up to 20 recent data points for each VM
history = {
    "local_vm": [],
    "aws_ec2": []
}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/metrics", methods=["POST"])
def receive_metrics():
    data = request.json
    source = data.get("source")
    if source in history:
        payload = {
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "cpu": data.get("cpu", 0),
            "ram": data.get("ram", 0),
            "disk": data.get("disk", 0),
            "net_sent_mb": data.get("net_sent_mb", 0),
            "net_recv_mb": data.get("net_recv_mb", 0)
        }
        history[source].append(payload)
        if len(history[source]) > 20:
            history[source].pop(0)
        return jsonify({"status": "success"}), 200
    return jsonify({"error": "Unknown source"}), 400

@app.route("/api/metrics/latest", methods=["GET"])
def get_metrics():
    return jsonify(history)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)