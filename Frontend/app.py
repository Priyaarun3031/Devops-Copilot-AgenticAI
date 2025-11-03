# frontend/app.py
import streamlit as st
import sys
import os
from pathlib import Path

# --- Fix import path to access backend modules ---
root_path = Path(__file__).resolve().parent.parent
backend_path = root_path / "Backend" / "backend"
if backend_path.exists():
    sys.path.append(str(backend_path))
else:
    sys.path.append(str(root_path / "backend"))  # fallback for flat structure


from retrieval_qa import query_logs  # our core QA function

st.set_page_config(page_title="🤖 DevOps Copilot", layout="wide")

st.title("🚀 DevOps Copilot – AI Log Assistant")
st.markdown("Ask anything about your CI/CD pipelines, Jenkins builds, or deployment logs!")

# --- Chat UI ---
user_input = st.text_input("💬 Your question:", placeholder="e.g. Why did build #452 fail?")
submit = st.button("Ask Copilot")

if submit and user_input:
    with st.spinner("Analyzing logs and thinking... 🤔"):
        try:
            answer = query_logs(user_input)
            st.success("🧠 Answer:")
            st.write(answer)
        except Exception as e:
            st.error(f"❌ Something went wrong: {e}")

st.markdown("---")
st.caption("Built with LangChain + OpenAI + Pinecone + Streamlit")
