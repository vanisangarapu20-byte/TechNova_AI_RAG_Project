import pandas as pd
from langchain_core.tools import tool
from backend.config import DATA_DIR
from backend.rag import search_knowledge

def _read_csv(filename):
    path = DATA_DIR / filename
    if not path.exists():
        return None
    return pd.read_csv(path)

@tool
def search_company_knowledge(question: str) -> str:
    """Search the PDF runbooks for technical troubleshooting and company procedures."""
    try:
        return search_knowledge(question)
    except Exception as exc:
        return f"Knowledge search error: {exc}"

@tool
def find_incident(incident_id: str) -> str:
    """Find one incident by its exact incident ID, such as INC0007."""
    df = _read_csv("incidents.csv")
    if df is None:
        return "incidents.csv was not found in the data folder."
    match = df[df["incident_id"].astype(str).str.upper() == incident_id.strip().upper()]
    return "Incident not found." if match.empty else match.head(1).to_json(orient="records", indent=2)

@tool
def find_servers_by_status(status: str = "Critical") -> str:
    """Find servers by status, for example Critical, Warning, or Healthy."""
    df = _read_csv("servers.csv")
    if df is None:
        return "servers.csv was not found in the data folder."
    match = df[df["status"].astype(str).str.lower() == status.strip().lower()]
    if match.empty:
        return f"No servers found with status {status}."
    return match.to_json(orient="records", indent=2)

@tool
def analyze_server_logs(level: str = "ERROR", service: str = "") -> str:
    """Search server_logs.csv by log level and optional service name."""
    df = _read_csv("server_logs.csv")
    if df is None:
        return "server_logs.csv was not found in the data folder."
    match = df[df["level"].astype(str).str.upper().isin(
        [x.strip().upper() for x in level.split(",")]
    )]
    if service.strip():
        match = match[match["service"].astype(str).str.contains(service, case=False, na=False)]
    if match.empty:
        return "No matching logs found."
    return match.sort_values("timestamp", ascending=False).head(20).to_json(orient="records", indent=2)

@tool
def check_sla(priority: str) -> str:
    """Look up response and resolution targets for P1, P2, P3, or P4."""
    df = _read_csv("sla_rules.csv")
    if df is None:
        return "sla_rules.csv was not found in the data folder."
    match = df[df["priority"].astype(str).str.upper() == priority.strip().upper()]
    return "Priority not found. Use P1, P2, P3, or P4." if match.empty else match.to_json(orient="records", indent=2)

TOOLS = [
    search_company_knowledge,
    find_incident,
    find_servers_by_status,
    analyze_server_logs,
    check_sla,
]
TOOL_MAP = {tool.name: tool for tool in TOOLS}
