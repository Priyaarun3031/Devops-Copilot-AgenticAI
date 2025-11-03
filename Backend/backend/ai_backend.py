import os
from dotenv import load_dotenv
import streamlit as st
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Pinecone
from pinecone import Pinecone
from datetime import datetime

# Load environment variables
load_dotenv()

# Initialize Pinecone client
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index_name = "devops-copilot-logs"
index = pc.Index(index_name)

# Initialize embeddings
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

st.set_page_config(page_title="DevOps Copilot AI", layout="wide")

st.title("🧠 DevOps Copilot — Jenkins Log Intelligence")

st.write("This backend receives logs from Jenkins and indexes them into Pinecone for RAG-powered insights.")

# API endpoint simulation (Jenkins POSTs here)
st.subheader("📥 Upload Jenkins Logs")

uploaded_log = st.file_uploader("Upload Jenkins log manually (for testing):", type=["txt", "log"])

if uploaded_log:
    log_text = uploaded_log.read().decode("utf-8")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Create document
    docs = [{"content": log_text, "metadata": {"timestamp": timestamp}}]

    # Embed and store
    Pinecone.from_texts(
    [d["content"] for d in docs],
    embedding=embeddings,
    index_name=index_name
)

    st.success(f"✅ Log uploaded and stored successfully! ({len(log_text)} characters)")

st.divider()
st.subheader("🤖 Ask questions from Jenkins logs")

query = st.text_input("Ask me anything about recent builds:")
if st.button("Ask"):
    if not query.strip():
        st.warning("Please enter a question.")
    else:
        from langchain.chains import RetrievalQA
        from langchain_openai import ChatOpenAI
        retriever = Pinecone(index_name=index_name, embedding=embeddings).as_retriever()
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
        qa_chain = RetrievalQA.from_chain_type(llm=llm, retriever=retriever)
        answer = qa_chain.run(query)
        st.success(answer)
