import streamlit as st
import requests
import base64
import os

# --- Page Config ---
st.set_page_config(page_title="SRE Incident Intelligence", layout="wide")

st.title("🛡️ SRE Incident Intelligence Agent")
st.markdown("""
This agent performs automated triage using **Multimodal LLMs**, **RAG (Runbooks)**, and **Autonomous Remediation**.
*Upload a screenshot of the error or a log file to begin.*
""")

# --- Sidebar: Integration Testing (Requirement #5) ---
with st.sidebar:
    st.header("Phase 2: Resolution")
    st.info("Use this to simulate a Ticket being resolved in Jira/Linear.")
    res_ticket_id = st.text_input("Ticket ID", value="INC-1024")
    res_email = st.text_input("Reporter Email", value="faiber.montes@example.com")
    res_notes = st.text_area("Resolution Notes", value="Scaling applied to Redis cluster. Latency stabilized.")
    
    if st.button("Notify Reporter"):
        res_payload = {
            "ticket_id": res_ticket_id,
            "reporter_email": res_email,
            "resolution_notes": res_notes
        }
        api_url = os.environ.get("API_URL", "http://127.0.0.1:8000")
        res_resp = requests.post(f"{api_url}/api/v1/webhooks/ticket-resolution", json=res_payload)
        if res_resp.status_code == 200:
            st.success("Notification Sent!")

# --- Main UI Layout ---
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Incident Input")
    incident_id = st.text_input("Incident ID", value="INC-HACK-01")
    severity = st.selectbox("Severity", ["P1 - Critical", "P2 - High", "P3 - Medium", "P4 - Low"])
    source = st.selectbox("Source", ["Datadog", "PagerDuty", "Manual Report"])
    
    message = st.text_area("Incident Description", 
                          placeholder="e.g., RedisConnectionException in cartservice. High p99 latency.")
    
    # Requirement: Multimodal Input (Image/Log)
    uploaded_file = st.file_uploader("Attach Error Screenshot or Log Snippet", type=["png", "jpg", "jpeg", "txt", "log"])

if st.button("🚀 Run Automated Triage"):
    if not message:
        st.warning("Please provide a description.")
    else:
        # 1. Handle Multimodal Data
        image_b64 = None
        if uploaded_file:
            if uploaded_file.type in ["image/png", "image/jpeg"]:
                image_b64 = base64.b64encode(uploaded_file.read()).decode('utf-8')
            else:
                # If it's a text/log file, we append it to the message
                log_content = uploaded_file.read().decode('utf-8')
                message += f"\n\n--- ATTACHED LOG CONTENT ---\n{log_content}"

        # 2. Prepare Payload
        payload = {
            "incident_id": incident_id,
            "source": source,
            "severity": severity[:2], # Send only 'P1', 'P2', etc.
            "message": message,
            "image_data": image_b64
        }

        # 3. Call Agent API
        with st.spinner("Agent is analyzing telemetry, runbooks, and logs..."):
            try:
                api_url = os.environ.get("API_URL", "http://127.0.0.1:8000")
                response = requests.post(f"{api_url}/api/v1/webhooks/alerts", json=payload)
                
                if response.status_code == 200:
                    result = response.json()
                    with col2:
                        st.subheader("Agent Output (Triage)")
                        st.markdown(result["triage_diagnosis"])
                        
                        st.divider()
                        st.caption("Detailed Execution Trace available in LangSmith.")
                else:
                    st.error(f"API Error: {response.text}")
            except Exception as e:
                st.error(f"Connection failed: {str(e)}")

