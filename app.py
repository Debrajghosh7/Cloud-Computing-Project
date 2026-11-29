import os
from flask import Flask, request, jsonify, render_template
from datetime import datetime

app = Flask(__name__)

# Pre-populated baseline data so charts render immediately when opened
history = {
    "local_vm": [
        {"timestamp": "10:00:00", "cpu": 18.5, "ram": 46.2, "disk": 34.0, "net_sent_mb": 12.4, "net_recv_mb": 45.1},
        {"timestamp": "10:00:04", "cpu": 22.1, "ram": 46.5, "disk": 34.0, "net_sent_mb": 12.6, "net_recv_mb": 45.8},
        {"timestamp": "10:00:08", "cpu": 19.8, "ram": 46.4, "disk": 34.0, "net_sent_mb": 12.9, "net_recv_mb": 46.3},
        {"timestamp": "10:00:12", "cpu": 25.4, "ram": 47.0, "disk": 34.0, "net_sent_mb": 13.2, "net_recv_mb": 47.0},
        {"timestamp": "10:00:16", "cpu": 21.0, "ram": 46.8, "disk": 34.0, "net_sent_mb": 13.5, "net_recv_mb": 47.6}
    ],
    "aws_ec2": [
        {"timestamp": "10:00:00", "cpu": 4.2, "ram": 28.1, "disk": 18.5, "net_sent_mb": 8.1, "net_recv_mb": 22.0},
        {"timestamp": "10:00:04", "cpu": 5.8, "ram": 28.3, "disk": 18.5, "net_sent_mb": 8.3, "net_recv_mb": 22.4},
        {"timestamp": "10:00:08", "cpu": 3.9, "ram": 28.2, "disk": 18.5, "net_sent_mb": 8.5, "net_recv_mb": 22.9},
        {"timestamp": "10:00:12", "cpu": 6.4, "ram": 28.5, "disk": 18.5, "net_sent_mb": 8.7, "net_recv_mb": 23.3},
        {"timestamp": "10:00:16", "cpu": 4.7, "ram": 28.4, "disk": 18.5, "net_sent_mb": 9.0, "net_recv_mb": 23.8}
    ]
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
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
