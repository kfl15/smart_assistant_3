import os
import argparse
from chromadb import PersistentClient
from pdf_loader import extract_text_from_pdf
from get_openai_embedding import get_embedding

PDF_PATH = "knowledge_base/Atomic_Habits.pdf"
CHROMA_PATH = "chroma_store"
COLLECTION_NAME = "atomic_habits"

def chunk_text(text, chunk_size=1000, overlap=200):
    """
    Splits large text into overlapping chunks for embedding.
    """
    chunks, start = [], 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

def main(rebuild=False):
    os.makedirs(CHROMA_PATH, exist_ok=True)
    client = PersistentClient(path=CHROMA_PATH)

    # Optional: rebuild collection
    # if rebuild and os.path.exists(f"{CHROMA_PATH}/chroma.sqlite3"):
    #     os.remove(f"{CHROMA_PATH}/chroma.sqlite3")

    if rebuild:
        import shutil
        if os.path.exists(CHROMA_PATH):
            try:
                shutil.rmtree(CHROMA_PATH)
                print("🧹 Old Chroma store deleted successfully.")
            except Exception as e:
                print(f"⚠️ Could not delete Chroma store: {e}")


    collection = client.get_or_create_collection(COLLECTION_NAME)

    print("📖 Extracting text from PDF...")
    text = extract_text_from_pdf(PDF_PATH)

    print("✂ Splitting into chunks...")
    chunks = chunk_text(text)
    print(f"Total chunks: {len(chunks)}")

    for i, chunk in enumerate(chunks):
        emb = get_embedding(chunk)
        collection.add(ids=[f"chunk_{i}"], documents=[chunk], embeddings=[emb])
    print("✅ ChromaDB population complete.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rebuild", action="store_true")
    args = parser.parse_args()
    main(rebuild=args.rebuild)
