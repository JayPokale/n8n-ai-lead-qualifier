"""Send the test leads to the running workflow and score its answers.

    python3 test/run_demo.py [webhook_url]

While it runs, a local listener on 127.0.0.1:8788 stands in for the Slack webhook,
so the hot-lead alerts are recorded too. Writes out/results.csv and out/alerts.json.
"""
import csv
import json
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5678/webhook/new-lead"
alerts = []


class AlertCatcher(BaseHTTPRequestHandler):
    def do_POST(self):
        alerts.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *args):
        pass


def post(lead):
    req = urllib.request.Request(URL, json.dumps(lead).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.loads(resp.read())


def main():
    server = HTTPServer(("127.0.0.1", 8788), AlertCatcher)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    rows = []
    for case in json.loads((ROOT / "test" / "leads.json").read_text()):
        got = post(case["lead"])
        label = "duplicate" if got.get("status") == "duplicate" else got.get("label")
        rows.append({"id": case["id"], "expected": case["expected"], "got": label,
                     "correct": label == case["expected"], "score": got.get("score", ""),
                     "service": got.get("service_needed", ""), "reason": got.get("reason", "")})
        print(f"{case['id']}  expected {case['expected']:<9}  got {label!s:<9}  {got.get('score', '')}")

    time.sleep(3)  # alerts are sent after the webhook has answered
    server.shutdown()

    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    with open(out / "results.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (out / "alerts.json").write_text(json.dumps(alerts, indent=2, ensure_ascii=False) + "\n")

    correct = sum(r["correct"] for r in rows)
    hot = sum(r["got"] == "hot" for r in rows)
    print(f"\nlabels correct: {correct}/{len(rows)} · hot-lead alerts: {len(alerts)} (hot leads: {hot})")
    sys.exit(0 if correct == len(rows) and len(alerts) == hot else 1)


if __name__ == "__main__":
    main()
