"""Small dependency-free API and static server for the prototype dashboard."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"
INCIDENTS = [
    {
        "id": "INC-2048", "service": "payments", "severity": "SEV-1",
        "status": "Investigating", "title": "Payment requests timing out",
        "started_at": "2026-12-17T02:14:00Z", "deployment": "pay-2026.12.17.4",
        "symptoms": ["Elevated payment timeouts", "Redis p95 latency increased"],
        "evidence": [
            {"text": "Payment error rate rose shortly after deployment completed.", "kind": "Evidence", "source": "Deployment and alert timeline"},
            {"text": "Two earlier incidents also involved Redis latency and payment timeouts.", "kind": "Historical observation", "source": "INC-1902, INC-1987"},
        ],
        "hypotheses": [
            {"name": "Deployment changed Redis connection behavior", "confidence": "Medium", "basis": "Timing aligns with deployment; verify connection pool metrics and diff."},
            {"name": "Independent Redis capacity issue", "confidence": "Possible", "basis": "Latency is elevated; check neighboring services and Redis saturation."},
        ],
    },
    {
        "id": "INC-1987", "service": "payments", "severity": "SEV-2",
        "status": "Resolved", "title": "Checkout latency during Redis saturation",
        "started_at": "2026-11-28T23:40:00Z", "deployment": "No related deployment recorded",
        "symptoms": ["Checkout latency", "Redis connection pool saturation"],
        "evidence": [{"text": "Increasing the pool limit was followed by sustained recovery and operator review.", "kind": "Verified fix", "source": "Post-mortem INC-1987"}],
        "hypotheses": [],
    },
    {
        "id": "INC-1902", "service": "payments", "severity": "SEV-2",
        "status": "Resolved", "title": "Payment workers stalled on Redis latency",
        "started_at": "2026-10-09T01:05:00Z", "deployment": "Not recorded",
        "symptoms": ["Worker backlog", "Redis latency"],
        "evidence": [{"text": "Restarting workers restored service temporarily; no permanent cause was confirmed.", "kind": "Temporary workaround", "source": "Incident notes INC-1902"}],
        "hypotheses": [],
    },
]


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND), **kwargs)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self.send_json({"status": "ok"})
        if path == "/api/incidents":
            return self.send_json(INCIDENTS)
        if path.startswith("/api/incidents/"):
            incident = next((item for item in INCIDENTS if item["id"] == path.rsplit("/", 1)[-1]), None)
            return self.send_json(incident or {"error": "Incident not found"}, 200 if incident else 404)
        return super().do_GET()

    def send_json(self, value, status=200):
        body = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = 8000
    print(f"Dashboard: http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
