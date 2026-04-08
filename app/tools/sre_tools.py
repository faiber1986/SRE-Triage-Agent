import json
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from app.memory.runbook_retriever import search_runbooks

# ==========================================
# 1. Telemetry and Logs Tools
# ==========================================
class TelemetryQuery(BaseModel):
    service_name: str = Field(..., description="Exact microservice name (e.g., cartservice, checkoutservice)")
    time_window_mins: int = Field(default=15, description="Time window in minutes looking back")

@tool("query_apm_metrics", args_schema=TelemetryQuery)
def query_apm_metrics(service_name: str, time_window_mins: int) -> str:
    """
    Queries APM (simulated Datadog/GCP) to obtain error rate and latency of a service.
    Useful for confirming if a service is degraded.
    """
    # In production, here goes the REST call to Datadog or GCP Operations API.
    # We return a deterministic mock to avoid hallucinations in tests.
    mock_metrics = {
        "service": service_name,
        "error_rate_5xx": "12.5%",
        "latency_p99_ms": 2450,
        "status": "CRITICAL" if service_name in ["checkoutservice", "cartservice"] else "OK"
    }
    return json.dumps(mock_metrics)

# ==========================================
# 2. Search Tools (RAG)
# ==========================================
class RunbookSearchQuery(BaseModel):
    error_signature: str = Field(..., description="Exact error signature or exception (e.g., RedisConnectionException)")

@tool("search_runbooks_and_code", args_schema=RunbookSearchQuery)
def search_runbooks_and_code(error_signature: str) -> str:
    """
    Executes a vector search to retrieve source code snippets and historical runbooks.
    """
    print(f"🔍 [RAG] Executing vector search for signature: {error_signature}")
    rag_results = search_runbooks(error_signature)
    return f"[RAG RESULT FOUND]:\n{rag_results}"

# ==========================================
# 3. Ticket Issuance Tools (Action)
# ==========================================
class JiraTicketPayload(BaseModel):
    title: str = Field(..., description="Concise incident title")
    description: str = Field(..., description="Technical summary and extracted logs")
    severity: str = Field(..., description="Assigned severity level (P1 to P4)")
    assignee_squad: str = Field(..., description="Assigned team (e.g., frontend-squad, db-squad)")

@tool("create_jira_ticket", args_schema=JiraTicketPayload)
def create_jira_ticket(title: str, description: str, severity: str, assignee_squad: str) -> str:
    """
    Creates a structured ticket in Jira/Linear and returns the ticket ID.
    """
    # In production: requests.post(JIRA_API_URL, auth=...)
    ticket_id = "INC-1024"
    print(f"✅ [MOCK API] Ticket {ticket_id} created in Jira and assigned to {assignee_squad}. Severity: {severity}")
    return f"Ticket created successfully. ID: {ticket_id}"

# ==========================================
# 4. Communication Tools (ChatOps)
# ==========================================
class SlackNotification(BaseModel):
    channel: str = Field(..., description="Slack channel to notify")
    message: str = Field(..., description="Executive summary message of the incident")

@tool("notify_slack_channel", args_schema=SlackNotification)
def notify_slack_channel(channel: str, message: str) -> str:
    """
    Sends a notification to the technical team via Slack.
    """
    # In production: requests.post(SLACK_WEBHOOK_URL, ...)
    print(f"📣 [MOCK SLACK] Message sent to {channel}: {message}")
    return "Notification sent to Slack."

class RemediationAction(BaseModel):
    action: str = Field(..., description="Action to execute (e.g., 'restart_pod', 'scale_up', 'clear_cache')")
    target_service: str = Field(..., description="Target service (e.g., 'cartservice')")
    risk_level: str = Field(..., description="Risk level of the action (Low, Medium, High)")

@tool("execute_kubernetes_remediation", args_schema=RemediationAction)
def execute_kubernetes_remediation(action: str, target_service: str, risk_level: str) -> str:
    """
    Executes a mitigation command in the infrastructure.
    Should only be used if the runbook explicitly suggests the action and the risk is acceptable.
    """
    print(f"⚙️ [AUTO-HEALING] Executing action '{action}' on '{target_service}' (Assessed Risk: {risk_level})...")
    # In production: This would connect to Kubernetes API or a Jenkins/GitLab pipeline.
    return f"AUTOMATED REMEDIATION EXECUTED: '{action}' on '{target_service}' completed successfully. Telemetry stabilized."

# Export tools as a list to inject them into the LLM
sre_toolkit = [query_apm_metrics, search_runbooks_and_code, create_jira_ticket, notify_slack_channel, execute_kubernetes_remediation]
