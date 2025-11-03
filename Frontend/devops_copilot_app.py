# Frontend/devops_copilot_app.py
import streamlit as st
import requests
import sys
import os
from pathlib import Path

# --- Path setup to access backend modules ---
root_path = Path(__file__).resolve().parent.parent
backend_path = root_path / "Backend" / "backend"
if backend_path.exists():
    sys.path.append(str(backend_path))
else:
    sys.path.append(str(root_path / "backend"))

from retrieval_qa import query_logs  # Core QA function

# --- Streamlit page config ---
st.set_page_config(page_title="🤖 DevOps Copilot AI", layout="wide")

st.title("🚀 DevOps Copilot – Smart Jenkins Log Assistant")
st.caption("Built with LangChain + OpenAI + Pinecone + Streamlit")

st.markdown("""
This unified interface lets you:
1️⃣ Upload Jenkins logs (manually or via Jenkins job)  
2️⃣ Ask questions about your builds, failures, and trends  
""")

# ------------------------------
# SECTION 1: Upload Jenkins Logs
# ------------------------------
st.header("📂 Upload Jenkins Logs")

uploaded_file = st.file_uploader("Upload Jenkins log file", type=["txt", "log"])

if uploaded_file is not None:
    with st.spinner("Uploading and indexing logs into Pinecone... ⏳"):
        try:
            # Save uploaded file temporarily
            save_path = Path("Data/raw_logs") / uploaded_file.name
            os.makedirs(save_path.parent, exist_ok=True)
            with open(save_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            # Send to backend upload endpoint (optional, if backend is running)
            backend_url = "http://localhost:8501/upload_log"
            try:
                files = {"file": open(save_path, "rb")}
                r = requests.post(backend_url, files=files)
                if r.status_code == 200:
                    st.success("✅ Log successfully indexed into Pinecone!")
                else:
                    st.warning(f"⚠️ Backend responded with status: {r.status_code}")
            except Exception:
                st.info("Backend not running – file saved locally only.")

        except Exception as e:
            st.error(f"❌ Upload failed: {e}")

st.markdown("---")

# ------------------------------
# SECTION 2: Ask AI Questions
# ------------------------------
st.header("💬 Ask questions from Jenkins logs")

user_input = st.text_input("Ask me anything about your recent builds:", 
                           placeholder="e.g. Why did build #452 fail?")

if st.button("Ask Copilot"):
    if user_input:
        with st.spinner("Analyzing logs and generating insights... 🤔"):
            try:
                answer = query_logs(user_input)
                st.success("🧠 Answer:")
                st.write(answer)
            except Exception as e:
                st.error(f"⚠️ Something went wrong: {e}")
    else:
        st.warning("Please enter a question first.")

st.markdown("---")
st.caption("© 2025 DevOps Copilot | Powered by LangChain + Pinecone + OpenAI")
