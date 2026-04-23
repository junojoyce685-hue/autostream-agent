import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")


def generate_response_llm(query: str, rag_data: str) -> str:
    prompt = f"""You are a helpful assistant for AutoStream.
Answer the user's question using only the information below. Be concise.

Information:
{rag_data}

User: {query}"""

    response = model.generate_content(prompt)
    return response.text.strip()