import streamlit as st
import ollama
import pandas as pd
import subprocess
from pathlib import Path
from datetime import datetime
from streamlit_autorefresh import st_autorefresh
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# -----------------------------
# CREATE REQUIRED FOLDERS
# -----------------------------
LOGS_DIR = Path("logs")
REPORTS_DIR = Path("reports")

LOGS_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="EdgeMind",
    page_icon="🏭",
    layout="wide"
)

# -----------------------------
# CUSTOM CSS
# -----------------------------
st.markdown("""
<style>
.main {
    background-color: #0E1117;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
.edge-title {
    font-size: 2.5rem;
    font-weight: 800;
    color: #F8FAFC;
    margin-bottom: 0.2rem;
}
.edge-subtitle {
    font-size: 1.05rem;
    color: #CBD5E1;
    margin-bottom: 1.5rem;
}
.section-card {
    background-color: #111827;
    padding: 1.2rem;
    border-radius: 16px;
    border: 1px solid #1F2937;
    margin-bottom: 1rem;
}
.metric-card {
    background-color: #111827;
    padding: 1rem;
    border-radius: 14px;
    border: 1px solid #1F2937;
    text-align: center;
}
.metric-title {
    font-size: 0.9rem;
    color: #94A3B8;
}
.metric-value {
    font-size: 1.2rem;
    font-weight: 700;
    color: white;
}
.severity-high {
    background-color: #3b0d0d;
    color: #fecaca;
    padding: 0.9rem 1rem;
    border-radius: 12px;
    font-weight: 700;
    border: 1px solid #7f1d1d;
}
.severity-medium {
    background-color: #3b2f0d;
    color: #fde68a;
    padding: 0.9rem 1rem;
    border-radius: 12px;
    font-weight: 700;
    border: 1px solid #92400e;
}
.severity-low {
    background-color: #0f2e1b;
    color: #bbf7d0;
    padding: 0.9rem 1rem;
    border-radius: 12px;
    font-weight: 700;
    border: 1px solid #166534;
}
.small-note {
    color: #94A3B8;
    font-size: 0.9rem;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# SIDEBAR
# -----------------------------
with st.sidebar:
    st.title("🏭 EdgeMind")
    st.caption("AI + RAG + UiPath for industrial incident automation")

    st.markdown("### Project Overview")
    st.write(
        """
EdgeMind is an industrial incident intelligence system that:
- retrieves similar past incidents using **RAG**
- generates a maintenance recommendation using **Llama 3**
- logs structured incidents to CSV
- triggers **UiPath automation** for report generation and escalation workflows
        """
    )

    st.markdown("### Workflow")
    st.write(
        """
1. Ask a maintenance / machine issue  
2. Retrieve similar incidents from the vector store  
3. Generate AI recommendation  
4. Log incident + classify severity  
5. Launch UiPath workflow  
6. Generate maintenance reports / escalation outputs  
        """
    )

    st.markdown("### Sample Queries")
    sample_queries = [
        "Why is the conveyor motor vibrating abnormally?",
        "What caused the hydraulic press pressure drop?",
        "Why is the industrial pump overheating?"
    ]
    for q in sample_queries:
        st.code(q, language=None)

# -----------------------------
# HEADER
# -----------------------------
st.markdown('<div class="edge-title">🏭 EdgeMind</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="edge-subtitle">AI-Powered Industrial Incident Analysis & Enterprise Automation Assistant</div>',
    unsafe_allow_html=True
)

# -----------------------------
# LOAD VECTOR STORE
# -----------------------------
@st.cache_resource
def load_vectorstore():
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vectorstore = FAISS.load_local(
        "vectorstore",
        embeddings,
        allow_dangerous_deserialization=True
    )
    return vectorstore

vectorstore = load_vectorstore()

# -----------------------------
# HELPER FUNCTIONS
# -----------------------------
def extract_field(text, field_name):
    lines = text.splitlines()

    for i, line in enumerate(lines):
        if line.strip().startswith(field_name + ":"):
            value = line.split(":", 1)[1].strip()
            if value:
                return value

            collected = []
            for next_line in lines[i+1:]:
                next_line = next_line.strip()
                if not next_line:
                    continue
                if next_line.endswith(":"):
                    break
                collected.append(next_line)

            return " ".join(collected)

    return "Not Found"


def get_severity(downtime_text):
    try:
        hours = int(downtime_text.split()[0])
        if hours >= 4:
            return "High"
        elif hours >= 2:
            return "Medium"
        else:
            return "Low"
    except:
        return "Unknown"


def log_incident(data):
    incident_log_file = LOGS_DIR / "incident_log.csv"
    latest_incident_file = LOGS_DIR / "latest_incident.csv"

    df_new = pd.DataFrame([data])

    if incident_log_file.exists():
        df_existing = pd.read_csv(incident_log_file)
        df_updated = pd.concat([df_existing, df_new], ignore_index=True)
        df_updated.to_csv(incident_log_file, index=False)
    else:
        df_new.to_csv(incident_log_file, index=False)

    df_new.to_csv(latest_incident_file, index=False)


def get_report_files():
    """
    Returns only the report files created after the current UiPath launch.
    If no UiPath run timestamp exists, returns all report files.
    """
    files = sorted(REPORTS_DIR.glob("*.txt"), key=lambda x: x.stat().st_mtime, reverse=True)

    run_time = st.session_state.get("uipath_run_time")

    if run_time is None:
        return files

    new_files = [file for file in files if file.stat().st_mtime >= run_time]
    return new_files


def run_uipath_automation():
    try:
        workflow_path = r"C:\Users\teaja\OneDrive\Documents\UiPath\EdgeMind_Automation\Main.xaml"

        result = subprocess.run(
            ["cmd", "/c", "start", "", workflow_path],
            capture_output=True,
            text=True,
            shell=True
        )

        if result.returncode == 0:
            return True, "UiPath workflow launched."
        else:
            stdout_text = result.stdout.strip() if result.stdout else "No stdout output."
            stderr_text = result.stderr.strip() if result.stderr else "No stderr output."

            return False, (
                "UiPath workflow launch failed.\n\n"
                f"STDOUT:\n{stdout_text}\n\n"
                f"STDERR:\n{stderr_text}"
            )

    except Exception as e:
        return False, f"Error running UiPath automation: {str(e)}"

# -----------------------------
# SESSION STATE
# -----------------------------
if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False

if "incident_data" not in st.session_state:
    st.session_state.incident_data = None

if "retrieved_docs" not in st.session_state:
    st.session_state.retrieved_docs = []

if "uipath_running" not in st.session_state:
    st.session_state.uipath_running = False

if "uipath_run_time" not in st.session_state:
    st.session_state.uipath_run_time = None
# -----------------------------
# SAMPLE QUERIES
# -----------------------------
sample_queries = {
    "Conveyor / Motor": [
        "Why is the conveyor motor vibrating abnormally?",
        "Why did the conveyor belt drift to one side?",
        "Why did the conveyor suddenly stop during material transfer?",
        "Why is the conveyor motor overheating?"
    ],
    "Hydraulic Press": [
        "Why is the hydraulic press losing pressure?",
        "Why is there oil leakage near the hydraulic press?",
        "Why is the press actuation delayed after the start command?",
        "Why is the hydraulic press not maintaining full compression force?"
    ],
    "Industrial Pump": [
        "Why is the industrial pump overheating?",
        "Why is the pump making a rattling noise during operation?",
        "Why did the pump discharge pressure drop significantly?"
    ],
    "Cooling / Fan Unit": [
        "Why did the cooling fan stop unexpectedly?",
        "Why has cooling efficiency reduced in the production area?"
    ],
    "CNC / Spindle": [
        "Why is the CNC spindle motor overheating?",
        "Why is the spindle making a grinding noise?"
    ]
}
# -----------------------------
# QUERY INPUT + SAMPLE QUERIES
# -----------------------------
st.markdown("### Ask a Maintenance Question")
st.caption("Use a natural language query or click one of the sample incident prompts below.")

if "selected_query" not in st.session_state:
    st.session_state.selected_query = ""

sample_queries = {
    "Conveyor / Motor": [
        "Why is the conveyor motor vibrating abnormally?",
        "Why did the conveyor belt drift to one side?",
        "Why did the conveyor suddenly stop during material transfer?",
        "Why is the conveyor motor overheating?"
    ],
    "Hydraulic Press": [
        "Why is the hydraulic press losing pressure?",
        "Why is there oil leakage near the hydraulic press?",
        "Why is the press actuation delayed after the start command?",
        "Why is the hydraulic press not maintaining full compression force?"
    ],
    "Industrial Pump": [
        "Why is the industrial pump overheating?",
        "Why is the pump making a rattling noise during operation?",
        "Why did the pump discharge pressure drop significantly?"
    ],
    "Cooling / Fan Unit": [
        "Why did the cooling fan stop unexpectedly?",
        "Why has cooling efficiency reduced in the production area?"
    ],
    "CNC / Spindle": [
        "Why is the CNC spindle motor overheating?",
        "Why is the spindle making a grinding noise?"
    ]
}

for category, queries in sample_queries.items():
    with st.expander(category):
        cols = st.columns(2)
        for idx, q in enumerate(queries):
            with cols[idx % 2]:
                if st.button(q, key=f"{category}_{idx}"):
                    st.session_state.selected_query = q

query = st.text_input(
    "Enter your maintenance query",
    value=st.session_state.selected_query,
    placeholder="e.g. Why is the conveyor motor vibrating abnormally?"
)

# IMPORTANT: define this variable
analyze_clicked = st.button("Analyze", use_container_width=True)

# -----------------------------
# ANALYZE BUTTON LOGIC
# -----------------------------
if analyze_clicked:
    if query.strip():

        # Retrieve relevant incidents
        docs = vectorstore.similarity_search(query, k=2)

        top_doc = docs[0]
        top_text = top_doc.page_content

        incident_id = extract_field(top_text, "Incident ID")
        machine = extract_field(top_text, "Machine")
        root_cause = extract_field(top_text, "Root Cause")
        resolution = extract_field(top_text, "Resolution")
        downtime = extract_field(top_text, "Downtime")
        severity = get_severity(downtime)

        context = "\n\n".join([doc.page_content for doc in docs])

        prompt = f"""
You are an industrial maintenance assistant.

Use only the provided context to answer the user's question.

Context:
{context}

Question:
{query}

Answer:
"""

        response = ollama.chat(
            model="llama3",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        ai_answer = response["message"]["content"]

        log_data = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "user_query": query,
            "incident_id": incident_id,
            "machine": machine,
            "root_cause": root_cause,
            "resolution": resolution,
            "downtime": downtime,
            "severity": severity,
            "ai_answer": ai_answer
        }

        log_incident(log_data)

        st.session_state.analysis_done = True
        st.session_state.incident_data = log_data
        st.session_state.retrieved_docs = docs

    else:
        st.warning("Please enter a maintenance question.")

# -----------------------------
# SHOW RESULTS
# -----------------------------
if st.session_state.analysis_done and st.session_state.incident_data is not None:
    data = st.session_state.incident_data

    st.markdown("---")
    st.markdown("## Incident Analysis Result")

    # Top metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Incident ID</div>
            <div class="metric-value">{data['incident_id']}</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Machine</div>
            <div class="metric-value">{data['machine']}</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Downtime</div>
            <div class="metric-value">{data['downtime']}</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Severity</div>
            <div class="metric-value">{data['severity']}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("")

    # Severity banner
    severity = data["severity"].lower()
    if severity == "high":
        st.markdown(
            f'<div class="severity-high">🚨 HIGH PRIORITY INCIDENT — Immediate attention required for {data["machine"]}</div>',
            unsafe_allow_html=True
        )
    elif severity == "medium":
        st.markdown(
            f'<div class="severity-medium">⚠️ MEDIUM PRIORITY INCIDENT — Planned maintenance action recommended for {data["machine"]}</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f'<div class="severity-low">✅ LOW PRIORITY INCIDENT — Monitor and resolve during routine maintenance for {data["machine"]}</div>',
            unsafe_allow_html=True
        )

    st.markdown("")

    # Detailed cards
    left, right = st.columns(2)

    with left:
        st.markdown("### Root Cause")
        st.info(data["root_cause"])

        st.markdown("### User Query")
        st.write(data["user_query"])

    with right:
        st.markdown("### Recommended Resolution")
        st.success(data["resolution"])

        st.markdown("### Incident Logged")
        st.caption("Saved to logs/incident_log.csv and logs/latest_incident.csv")

    # AI recommendation
    st.markdown("### AI Recommendation")
    st.success(data["ai_answer"])

    # UiPath block
    st.markdown("---")
    st.markdown("### Enterprise Automation")
    st.caption("Trigger UiPath workflow to generate maintenance reports / escalation outputs")

    if st.button("Launch UiPath Workflow", use_container_width=True):
        with st.spinner("Opening UiPath workflow..."):
            success, message = run_uipath_automation()

        if success:
            st.session_state.uipath_running = True
            st.session_state.uipath_run_time = datetime.now().timestamp()
            st.success(message)
            st.info("UiPath workflow opened successfully. Run it in UiPath — EdgeMind will automatically check for new output files.")
        else:
            st.error(message)

    # Retrieved incidents
    st.markdown("---")
    with st.expander("Retrieved Incidents / Context Used for RAG"):
        for i, doc in enumerate(st.session_state.retrieved_docs, start=1):
            st.markdown(f"**Incident Source {i}:** {doc.metadata['source']}")
            st.write(doc.page_content)
            st.divider()
# Auto-refresh while waiting for UiPath outputs
if st.session_state.uipath_running:
    st_autorefresh(interval=3000, key="uipath_reports_refresh")

# Automation outputs
st.markdown("---")
st.markdown("## Automation Outputs")
st.caption("Generated maintenance reports / escalation logs from UiPath")

report_files = get_report_files()

if report_files and st.session_state.uipath_running:
    st.session_state.uipath_running = False

if report_files:
    selected_file = st.selectbox(
        "Select a generated report/log file to view",
        [file.name for file in report_files]
    )

    selected_path = REPORTS_DIR / selected_file

    with open(selected_path, "r", encoding="utf-8") as f:
        file_content = f.read()

    st.text_area(
        "File Content",
        file_content,
        height=320
    )
else:
    st.info("No automation output files found yet in the reports folder.")