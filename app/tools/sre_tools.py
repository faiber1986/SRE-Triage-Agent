import json
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from app.memory.runbook_retriever import search_runbooks

# ==========================================
# 1. Herramientas de Telemetría y Logs
# ==========================================
class TelemetryQuery(BaseModel):
    service_name: str = Field(..., description="Nombre exacto del microservicio (ej. cartservice, checkoutservice)")
    time_window_mins: int = Field(default=15, description="Ventana de tiempo en minutos hacia atrás")

@tool("query_apm_metrics", args_schema=TelemetryQuery)
def query_apm_metrics(service_name: str, time_window_mins: int) -> str:
    """
    Consulta el APM (simulado Datadog/GCP) para obtener la tasa de error y latencia de un servicio.
    Útil para confirmar si un servicio está degradado.
    """
    # En producción, aquí va la llamada REST al API de Datadog o GCP Operations.
    # Retornamos un mock determinista para evitar alucinaciones en las pruebas.
    mock_metrics = {
        "service": service_name,
        "error_rate_5xx": "12.5%",
        "latency_p99_ms": 2450,
        "status": "CRITICAL" if service_name in ["checkoutservice", "cartservice"] else "OK"
    }
    return json.dumps(mock_metrics)

# ==========================================
# 2. Herramientas de Búsqueda (RAG)
# ==========================================
class RunbookSearchQuery(BaseModel):
    error_signature: str = Field(..., description="Firma del error o excepción exacta (ej. RedisConnectionException)")

@tool("search_runbooks_and_code", args_schema=RunbookSearchQuery)
def search_runbooks_and_code(error_signature: str) -> str:
    """
    Ejecuta una búsqueda vectorial para recuperar fragmentos de código fuente y runbooks históricos.
    """
    print(f"🔍 [RAG] Ejecutando búsqueda vectorial para la firma: {error_signature}")
    resultados_rag = search_runbooks(error_signature)
    return f"[RESULTADO RAG ENCONTRADO]:\n{resultados_rag}"

# ==========================================
# 3. Herramientas de Emisión de Tickets (Acción)
# ==========================================
class JiraTicketPayload(BaseModel):
    title: str = Field(..., description="Título conciso del incidente")
    description: str = Field(..., description="Resumen técnico y logs extraídos")
    severity: str = Field(..., description="Nivel de severidad asignado (P1 a P4)")
    assignee_squad: str = Field(..., description="Equipo asignado (ej. frontend-squad, db-squad)")

@tool("create_jira_ticket", args_schema=JiraTicketPayload)
def create_jira_ticket(title: str, description: str, severity: str, assignee_squad: str) -> str:
    """
    Crea un ticket estructurado en Jira/Linear y retorna el ID del ticket.
    """
    # En producción: requests.post(JIRA_API_URL, auth=...)
    ticket_id = "INC-1024"
    print(f"✅ [MOCK API] Ticket {ticket_id} creado en Jira para {assignee_squad}. Severidad: {severity}")
    return f"Ticket creado exitosamente. ID: {ticket_id}"

# ==========================================
# 4. Herramientas de Comunicación (ChatOps)
# ==========================================
class SlackNotification(BaseModel):
    channel: str = Field(..., description="Canal de slack a notificar")
    message: str = Field(..., description="Mensaje ejecutivo del incidente")

@tool("notify_slack_channel", args_schema=SlackNotification)
def notify_slack_channel(channel: str, message: str) -> str:
    """
    Envía una notificación al equipo técnico a través de Slack.
    """
    # En producción: requests.post(SLACK_WEBHOOK_URL, ...)
    print(f"📣 [MOCK SLACK] Mensaje enviado a {channel}: {message}")
    return "Notificación enviada a Slack."

class RemediationAction(BaseModel):
    action: str = Field(..., description="Acción a ejecutar (ej. 'restart_pod', 'scale_up', 'clear_cache')")
    target_service: str = Field(..., description="Servicio objetivo (ej. 'cartservice')")
    risk_level: str = Field(..., description="Nivel de riesgo de la acción (Low, Medium, High)")

@tool("execute_kubernetes_remediation", args_schema=RemediationAction)
def execute_kubernetes_remediation(action: str, target_service: str, risk_level: str) -> str:
    """
    Ejecuta un comando de mitigación en la infraestructura. 
    Solo debe usarse si el runbook explícitamente sugiere la acción y el riesgo es aceptable.
    """
    print(f"⚙️ [AUTO-HEALING] Ejecutando acción '{action}' en '{target_service}' (Riesgo evaluado: {risk_level})...")
    # En producción: Aquí se conecta a la API de Kubernetes o un pipeline de Jenkins/GitLab.
    return f"REMEDIACIÓN AUTOMÁTICA EJECUTADA: '{action}' en '{target_service}' completada con éxito. Telemetría estabilizada."

# Exportar las herramientas como una lista para inyectarlas al LLM
sre_toolkit = [query_apm_metrics, search_runbooks_and_code, create_jira_ticket, notify_slack_channel, execute_kubernetes_remediation]

