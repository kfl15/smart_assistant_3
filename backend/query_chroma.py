from chromadb import PersistentClient
from get_openai_embedding import get_embedding
import openai
import os
from dotenv import load_dotenv

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

CHROMA_PATH = "chroma_store"
COLLECTION_NAME = "atomic_habits"

def query_chroma(question: str):
    """
    Retrieves relevant chunks and summarizes them into 5 concise bullet points.
    """
    client = PersistentClient(path=CHROMA_PATH)
    collection = client.get_or_create_collection(COLLECTION_NAME)

    q_emb = get_embedding(question)
    results = collection.query(query_embeddings=[q_emb], n_results=5)
    docs = (results.get("documents") or [[]])[0]
    if not docs:
        print("No relevant context found.")
        return

    # Combine retrieved text into context
    context = " ".join(docs)

    # Prompt engineering for precision and bullet formatting
    prompt = f"""
    You are a precise summarizer. Based only on the following context, answer the question
    in exactly 5 short, numbered bullet points. Each point must be crisp and factual.

    Context:
    {context}

    Question:
    {question}

    Answer:
    """

    # Generate concise summary
    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
        max_tokens=250,
    )

    content = response.choices[0].message.content
    if content is not None:
        answer = content.strip()
        print(answer)
    else:
        print("No content returned in the response.")
