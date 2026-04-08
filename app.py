from flask import Flask, Response
from datetime import datetime
import threading
import time
import os
import signal

from prometheus_client import Counter, Gauge, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

LOG_FILE = "logs.txt"
PORT = int(os.environ.get("PORT", 8000))

homepage_requests_total = Counter(
    "homepage_requests_total",
    "Total number of requests to the homepage"
)

kill_requests_total = Counter(
    "kill_requests_total",
    "Total number of requests to the /kill endpoint"
)

heartbeat_total = Counter(
    "heartbeat_total",
    "Total number of heartbeat events"
)

app_uptime_seconds = Gauge(
    "app_uptime_seconds",
    "Application uptime in seconds"
)

last_heartbeat_timestamp = Gauge(
    "last_heartbeat_timestamp",
    "Unix timestamp of the last heartbeat"
)

service_start_time = time.time()


def write_log(message: str) -> None:
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | {message}\n")


def heartbeat() -> None:
    while True:
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        write_log(f"HEARTBEAT current_time={current_time}")
        heartbeat_total.inc()
        last_heartbeat_timestamp.set(time.time())
        time.sleep(60)


@app.before_request
def update_uptime():
    app_uptime_seconds.set(time.time() - service_start_time)


@app.route("/")
def show_logs():
    homepage_requests_total.inc()

    if not os.path.exists(LOG_FILE):
        return "<h2>No logs yet</h2>"

    with open(LOG_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()[-100:]

    html = f"""
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Crypto Heartbeat Logs</title>
    </head>
    <body>
        <h1>Last 100 logs</h1>
        <pre>{''.join(lines)}</pre>
    </body>
    </html>
    """
    return Response(html, mimetype="text/html")


@app.route("/kill")
def kill_service():
    kill_requests_total.inc()
    write_log("KILL endpoint called. Service will stop.")
    os.kill(os.getpid(), signal.SIGTERM)
    return "Service killed"


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    write_log("Service started")
    threading.Thread(target=heartbeat, daemon=True).start()

    app.run(
        host="0.0.0.0",
        port=PORT,
        debug=False
    )