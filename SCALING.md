# SCALING.md - Strategic Growth & Risk Assessment

## Technical Scalability
- **Horizontal Scaling:** The FastAPI application is stateless, allowing it to scale across multiple containers behind a load balancer (Nginx/ALB).
- **Vector Database:** Moving from local ChromaDB to a managed service like **Pinecone** or **Milvus** would allow sub-second retrieval across millions of runbooks.
- **Asynchronous Processing:** For production, the LangGraph execution should be moved to a task queue (**Celery/RabbitMQ**) to prevent blocking the webhook reception during high-cardinality incidents.

## Risk & Financial Optimization (SRE Perspective)
As a specialist in financial risk, this architecture prioritizes **ROI on Token Usage**:
1. **Model Routing:** We use `gpt-4o-mini` for 90% of tasks, reserving larger models only for complex root-cause analysis, reducing operational costs by ~80%.
2. **Latency vs. Accuracy:** The use of local embeddings ensures zero-latency for runbook retrieval, minimizing the Mean Time to Detect (MTTD).
3. **Automated Mitigation Risk:** Scaling this agent involves a "Human-in-the-loop" threshold. High-risk actions (e.g., database schema changes) are flagged for manual approval, mitigating the risk of automated cascading failures.

## Assumptions
- We assume a microservices architecture where services follow standard naming conventions.
- We assume logs and screenshots follow a semi-structured format recognizable by multimodal vision models.