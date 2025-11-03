    # backend/retrieval_qa.py
import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from pinecone import Pinecone
from langchain_core.prompts import PromptTemplate

# ✅ Load environment variables from project root
from pathlib import Path
load_dotenv(dotenv_path=Path(__file__).resolve().parents[2] / ".env")
  

# Initialize Pinecone client
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index_name = "devops-copilot-logs"
index = pc.Index(index_name)

# Initialize models
embedding_model = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))
chat_model = ChatOpenAI(model="gpt-3.5-turbo", openai_api_key=os.getenv("OPENAI_API_KEY"))

# Prompt template for QA
template = """You are a DevOps assistant analyzing Jenkins build logs.
Answer the question using only the information from the logs below.

Logs:
{context}

Question:
{question}

Answer clearly and briefly as a DevOps engineer.
"""
qa_prompt = PromptTemplate(template=template, input_variables=["context", "question"])

def query_logs(question):
    # 1️⃣ Create embedding for the question
    question_embedding = embedding_model.embed_query(question)

    # 2️⃣ Query Pinecone
    results = index.query(vector=question_embedding, top_k=3, include_metadata=True)
    contexts = [m["metadata"]["text"] for m in results["matches"]]

    # 3️⃣ Combine top contexts
    context_text = "\n".join(contexts)

    # 4️⃣ Build prompt
    prompt = qa_prompt.format(context=context_text, question=question)

    # 5️⃣ Get model response
    response = chat_model.invoke(prompt)
    return response.content

# --- Test run ---
if __name__ == "__main__":
    question = "Why did the Jenkins build #452 fail?"
    answer = query_logs(question)
    print("\n🧠 DevOps Copilot Answer:\n", answer)
