# AGENTS_USE.md - SRE Incident Intelligence Agent

## Use Cases
The SRE Incident Intelligence Agent is designed to automate the initial 15 minutes of an incident response.
- **Automated Triage:** Extracts service names, error signatures, and severity from multimodal inputs (text + logs/images).
- **Autonomous Remediation:** Executes low-risk infrastructure actions (pod restarts, cache clearing) based on verified runbooks.
- **Incident Lifecycle Management:** Synchronizes Jira ticketing, Slack notifications, and reporter updates.

## Implementation Details
- **Framework:** Built with **LangGraph** to manage the ReAct (Reasoning and Action) cycle.
- **Model:** `gpt-4o-mini` via **OpenRouter** for multimodal analysis and tool-calling determinism.
- **Memory:** Local RAG using **ChromaDB** and `all-MiniLM-L6-v2` embeddings for runbook retrieval.
- **Tools:** Custom Python toolset for APM querying (mocked), Kubernetes remediation (mocked), and Slack/Jira integration.

## Observability
- **Tracing:** Full integration with **LangSmith** for trace auditing.
- **Monitoring:** OpenInference instrumentation provides detailed spans for LLM latency, tool execution, and RAG retrieval accuracy.
- **Evidence:** Traces demonstrate a clear transition from *diagnostic* to *action* nodes within the graph.

## Safety & Guardrails
- **Input Validation:** Pydantic models strictly enforce data types for all incoming webhooks.
- **Risk-Aware Tooling:** The `execute_kubernetes_remediation` tool requires a `risk_level` parameter. The agent is programmed via System Prompt to only execute "Low" and "Medium" risk actions autonomously.
- **Prompt Integrity:** System instructions are isolated from user inputs to mitigate basic prompt injection.