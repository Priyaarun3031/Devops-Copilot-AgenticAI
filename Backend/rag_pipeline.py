# backend/rag_pipeline.py

import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Pinecone as PineconeStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader
from pinecone import Pinecone, ServerlessSpec

# ✅ Load environment variables (pointing to .env in project root)
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

# Initialize Pinecone client (v4+)
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

# Define index name
index_name = "devops-copilot-logs"

# Create index if it doesn't exist
if index_name not in [idx.name for idx in pc.list_indexes()]:
    pc.create_index(
        name=index_name,
        dimension=1536,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1")
    )

print(f"Using index: {index_name}")

# Initialize embeddings
embeddings = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))

# Load sample log file
log_path = Path(__file__).resolve().parent.parent / "data" / "raw_logs" / "sample_jenkins.log"
print(f"Loading logs from: {log_path}")

loader = TextLoader(str(log_path))
documents = loader.load()

# --- existing code above remains same ---

# Split logs into chunks
text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
docs = text_splitter.split_documents(documents)
print(f"Split into {len(docs)} chunks for embedding...")

# ✅ Embed and upsert manually (modern Pinecone SDK)
embeddings_model = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))

# Generate embeddings for each chunk
texts = [doc.page_content for doc in docs]
embeddings = embeddings_model.embed_documents(texts)

# Prepare items for Pinecone upsert
items = [
    {
        "id": f"doc-{i}",
        "values": embeddings[i],
        "metadata": {"text": texts[i]},
    }
    for i in range(len(texts))
]

# Get the index
index = pc.Index(index_name)

# Upsert vectors
index.upsert(vectors=items)
print("✅ Logs embedded and stored successfully in Pinecone (manual method)!")
