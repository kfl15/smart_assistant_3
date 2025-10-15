from chromadb import PersistentClient
from get_openai_embedding import get_embedding
import openai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

CHROMA_PATH = "chroma_store"
COLLECTION_NAME = "atomic_habits"


# ----------------------------------------------------------
# Helper function: Generate friendly, precise answers
# ----------------------------------------------------------
def generate_answer(context: str, question: str) -> str:
    """
    Uses OpenAI to generate a friendly, factual, and concise answer
    without introductions, conclusions, or filler words.
    """
    prompt = f"""
You are a helpful assistant.
Use only the context provided below to answer clearly and naturally.
Be friendly, factual, and concise.
Avoid introductions, conclusions, or filler words.
Do not use phrases like "based on the context" or "in summary".
Focus only on the facts.

Context:
{context}

Question:
{question}

Answer:
""".strip()

    try:
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=350,
        )
        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"[OpenAI API Error] {e}"


# ----------------------------------------------------------
# Main Chroma query function (used by FastAPI & CLI)
# ----------------------------------------------------------
def query_chroma(question: str):
    """
    Retrieves relevant chunks from ChromaDB and generates
    a friendly, factual, and precise answer — no intros/conclusions.
    """
    try:
        client = PersistentClient(path=CHROMA_PATH)
        collection = client.get_or_create_collection(COLLECTION_NAME)

        q_emb = get_embedding(question)
        results = collection.query(query_embeddings=[q_emb], n_results=5)
        docs = (results.get("documents") or [[]])[0]

        if not docs:
            print("No relevant context found.")
            return "No relevant context found."

        context = " ".join(docs)
        answer = generate_answer(context, question)

        print(answer)
        return answer

    except Exception as e:
        print(f"[Error] {e}")
        return f"[Error] {e}"


# ----------------------------------------------------------
# Allow direct testing from CLI (safe for local dev only)
# ----------------------------------------------------------
if __name__ == "__main__":
    while True:
        user_input = input("\nAsk a question (or type 'exit'): ").strip()
        if user_input.lower() in ["exit", "quit"]:
            print("Exiting local test mode.")
            break
        query_chroma(user_input)
