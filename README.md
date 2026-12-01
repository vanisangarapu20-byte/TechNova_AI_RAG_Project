# TechNova AI Operations Assistant — Source Code Starter

This ZIP contains the source-code scaffold for the TechNova RAG + Agentic AI project.

## 1. Folder setup

Extract this ZIP. Put the `backend` folder, `requirements.txt`, and `.env.example` in your
`TechNova_AI` project folder. Put the dataset ZIP's extracted contents in `TechNova_AI/data/`.

Expected layout:

```text
TechNova_AI/
├── backend/
├── data/
│   ├── documents/             # five PDF runbooks
│   ├── employees.csv
│   ├── incidents.csv
│   ├── servers.csv
│   ├── tickets.csv
│   ├── sla_rules.csv
│   └── server_logs.csv
├── chroma_db/                 # created automatically
├── .env
└── requirements.txt
```

## 2. Create and activate a virtual environment (Windows PowerShell)

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks activation, use Command Prompt:
```bat
venv\Scripts\activate.bat
```

## 3. Configure Groq

Copy `.env.example` to `.env` and add your Groq API key.
Never share or commit `.env`.

## 4. Build the RAG index

From the project root:

```powershell
python -m backend.ingest
```

## 5. Start the API

```powershell
uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

## 6. Example requests

POST `/ask`:
```json
{"question":"What should I check when a VPN connection fails?"}
```

POST `/ask` can also answer operational questions using tools, for example:
- "Find incident INC0007"
- "Show critical server records"
- "Analyze recent critical database logs"
- "What is the escalation path for P1?"

POST `/tickets/request`:
```json
{
  "incident_id":"INC0007",
  "requested_by":"EMP001",
  "short_description":"VPN is unavailable for the user"
}
```

Ticket creation is intentionally approval-gated. The endpoint creates a **pending request**, not an operational change.

## Important notes

- All supplied dataset records are synthetic training data.
- The agent only has read access to CSV data. Ticket requests are stored in a local SQLite database.
- This starter uses a lightweight tool-calling loop. We will upgrade it to a LangGraph multi-agent workflow in a later project phase.
- Do not connect this demo to production systems without authentication, authorization, audit logging, input validation, and human approval.
