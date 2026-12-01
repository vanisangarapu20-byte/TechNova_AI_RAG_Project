
import pandas as pd

from langchain_core.tools import tool
from backend.config import DATA_DIR
from backend.rag import search_knowledge


def _read_csv(filename):
    path = DATA_DIR / filename

    if not path.exists():
        return None

    try:
        return pd.read_csv(path)
    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        return None


def _check_columns(df, columns):
    return all(column in df.columns for column in columns)


@tool
def search_company_knowledge(question: str) -> str:
    """Search PDF runbooks for technical troubleshooting and company procedures."""
    try:
        return search_knowledge(question)
    except Exception as exc:
        return f"Knowledge search error: {exc}"


@tool
def find_incident(incident_id: str) -> str:
    """Find one incident using its exact incident ID."""
    df = _read_csv("incidents.csv")

    if df is None:
        return "Incident data unavailable."

    if not _check_columns(df, ["incident_id"]):
        return "Incident data has an invalid structure."

    match = df[
        df["incident_id"].astype(str).str.upper()
        == incident_id.strip().upper()
    ]

    if match.empty:
        return "Incident not found."

    return match.head(1).to_json(orient="records", indent=2)


@tool
def find_servers_by_status(status: str = "Critical") -> str:
    """Find servers by Critical, Warning, or Healthy status."""
    df = _read_csv("servers.csv")

    if df is None:
        return "Server data unavailable."

    if not _check_columns(df, ["status"]):
        return "Server data has an invalid structure."

    match = df[
        df["status"].astype(str).str.lower()
        == status.strip().lower()
    ]

    if match.empty:
        return f"No servers found with status {status}."

    return match.head(20).to_json(orient="records", indent=2)


@tool
def analyze_server_logs(level: str = "ERROR", service: str = "") -> str:
    """Search server logs by level and optional service."""
    df = _read_csv("server_logs.csv")

    if df is None:
        return "Server logs unavailable."

    if not _check_columns(df, ["level", "service", "timestamp"]):
        return "Server log data has an invalid structure."

    levels = [item.strip().upper() for item in level.split(",")]

    match = df[
        df["level"].astype(str).str.upper().isin(levels)
    ]

    if service.strip():
        match = match[
            match["service"].astype(str).str.contains(
                service, case=False, na=False, regex=False
            )
        ]

    if match.empty:
        return "No matching logs found."

    return match.sort_values(
        "timestamp", ascending=False
    ).head(20).to_json(orient="records", indent=2)


@tool
def check_sla(priority: str) -> str:
    """Look up response and resolution targets for P1, P2, P3, or P4."""
    df = _read_csv("sla_rules.csv")

    if df is None:
        return "SLA data unavailable."

    if not _check_columns(df, ["priority"]):
        return "SLA data has an invalid structure."

    match = df[
        df["priority"].astype(str).str.upper()
        == priority.strip().upper()
    ]

    if match.empty:
        return "Priority not found. Use P1, P2, P3, or P4."

    return match.head(1).to_json(orient="records", indent=2)


TOOLS = [
    search_company_knowledge,
    find_incident,
    find_servers_by_status,
    analyze_server_logs,
    check_sla,
]

TOOL_MAP = {item.name: item for item in TOOLS}
