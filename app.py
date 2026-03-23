from flask import Flask, Response
from datetime import datetime
import threading
import time
import os
import signal

app = Flask(__name__)

LOG_FILE = "logs.txt"
PORT = int(os.environ.get("PORT", 8000))


def write_log(message: str) -> None:
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | {message}\n")


def heartbeat() -> None:
    while True:
        write_log(f"HEARTBEAT current_time={datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        time.sleep(60)


@app.route("/")
def show_logs():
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
    write_log("KILL endpoint called. Service will stop.")
    os.kill(os.getpid(), signal.SIGTERM)
    return "Service killed"


if __name__ == "__main__":
    write_log("Service started")
    threading.Thread(target=heartbeat, daemon=True).start()

    app.run(
        host="0.0.0.0",
        port=PORT,
        debug=False
    )