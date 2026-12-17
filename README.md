# Amnesic On-Call Engineer

An incident triage agent designed to preserve operational knowledge, connect evidence across incidents, and maintain living troubleshooting guides for microservices. See [PROJECT_BRIEF.md](PROJECT_BRIEF.md) for the project architecture and proposed scope.

## Development status

The first local prototype is available: a dependency-free Python API serves a sample incident feed and a web dashboard with evidence, historical observations, and clearly labeled candidate explanations. The incident data is currently illustrative and stored in the backend source; Hindsight, Slack, live telemetry, and persistent storage are not connected yet.

## Run locally

Requires Python 3. Run from the project root:

```powershell
python backend/server.py
```

Open <http://localhost:8000>. The API exposes `GET /api/health`, `GET /api/incidents`, and `GET /api/incidents/{id}`.
"# amnesic-oncall-agent" 
