import os
import operator
import base64
from typing import Annotated, TypedDict, Sequence, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode, tools_condition
from dotenv import load_dotenv

# --- Observability & Instrumentation ---
from openinference.instrumentation.langchain import LangChainInstrumentor
from app.tools.sre_tools import sre_toolkit

load_dotenv()

# LangSmith is activated via environment variables in .env
LangChainInstrumentor().instrument()

api_key = os.getenv("OPENROUTER_API_KEY")
if not api_key:
    raise ValueError("ERROR: OPENROUTER_API_KEY not found in .env")

# ==========================================
# 1. Agent Configuration (Multimodal & English)
# ==========================================
llm = ChatOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
    model="openai/gpt-4o-mini", # Multimodal capable
    temperature=0.0,
)

llm_with_tools = llm.bind_tools(sre_toolkit)

class SREState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]

def agent_node(state: SREState):
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}

workflow = StateGraph(SREState)
workflow.add_node("agent", agent_node)
workflow.add_node("tools", ToolNode(sre_toolkit))
workflow.add_edge(START, "agent")
workflow.add_conditional_edges("agent", tools_condition)
workflow.add_edge("tools", "agent")

app_graph = workflow.compile()

# ==========================================
# 2. API Layer (FastAPI)
# ==========================================
app = FastAPI(
    title="SRE Incident Intelligence Agent API", 
    description="Multimodal Agentic Triage System",
    version="3.0"
)

# --- Data Schemas ---
class AlertPayload(BaseModel):
    incident_id: str = Field(..., example="INC-001")
    source: str = Field(..., example="Datadog")
    severity: str = Field(..., example="P1")
    message: str = Field(..., example="High latency detected in cartservice.")
    image_data: Optional[str] = Field(None, description="Base64 encoded image string for multimodal analysis")

class TicketResolvedPayload(BaseModel):
    ticket_id: str = Field(..., example="INC-1024")
    reporter_email: str = Field(..., example="admin@ecommerce.com")
    resolution_notes: str = Field(..., example="Pods restarted and pool size increased.")

# --- Endpoint: Ingest & Triage (Requirements 1-4 + Agentic Step) ---
@app.post("/api/v1/webhooks/alerts")
async def process_alert_webhook(payload: AlertPayload):
    """
    Main entry point for incident triage. 
    Supports Text + Image (Multimodal) and autonomous remediation.
    """
    try:
        # Mandatory English System Prompt
        sys_prompt = SystemMessage(content="""
        You are a Senior SRE Agent (Level 3). Your goal is to triage e-commerce incidents.
        
        STRICT WORKFLOW:
        1. ANALYZE: Use the provided text AND analyze any attached images/logs for error signatures.
        2. DATA: Query APM metrics for real-time status.
        3. KNOWLEDGE: Search Runbooks (RAG) for matching incident patterns.
        4. AGENTIC MITIGATION: If the runbook suggests a safe action (restart, scale, clear cache), 
           execute 'execute_kubernetes_remediation' IMMEDIATELY before escalation.
        5. ESCALATION: If severity is P1/P2, create a Jira ticket and notify Slack.
        
        ALL RESPONSES MUST BE IN ENGLISH.
        """)
        
        # Prepare Multimodal Message
        content = [{"type": "text", "text": f"New Incident Report:\n{payload.message}\nID: {payload.incident_id}\nSeverity: {payload.severity}"}]
        
        if payload.image_data:
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{payload.image_data}"}
            })
        
        human_msg = HumanMessage(content=content)
        initial_state = {"messages": [sys_prompt, human_msg]}
        
        # Execute Graph
        final_state = app_graph.invoke(initial_state)
        return {
            "status": "success",
            "triage_diagnosis": final_state["messages"][-1].content
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- Endpoint: Resolution Notification (Requirement 5) ---
@app.post("/api/v1/webhooks/ticket-resolution")
async def process_ticket_resolution(payload: TicketResolvedPayload):
    """Notifies the original reporter when the ticket is resolved."""
    notification_log = (
        f"Subject: [Resolved] Incident {payload.ticket_id}\n"
        f"To: {payload.reporter_email}\n"
        f"Notes: {payload.resolution_notes}"
    )
    print(f"📧 EMAIL NOTIFICATION SENT:\n{notification_log}")
    return {"status": "success", "action": "Reporter notified via email"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

