# verify_langchain.py
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

# Load environment variables
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("Please set OPENAI_API_KEY in the .env file")

# Initialize LangChain chat model
chat = ChatOpenAI(
    model="gpt-3.5-turbo",
    openai_api_key=OPENAI_API_KEY
)

# Test a simple message
message = [HumanMessage(content="Hello, testing LangChain integration for DevOps Copilot.")]
resp = chat.invoke(message)

print("LangChain test OK:", resp.content)
