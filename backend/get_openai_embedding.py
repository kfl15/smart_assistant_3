import openai
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Set API key
openai.api_key = os.getenv("OPENAI_API_KEY")

def get_embedding(text: str):
    """
    Generates an OpenAI embedding for the given text.
    """
    response = openai.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding

if __name__ == "__main__":
    sample_text = "This is a test."
    print("Embedding length:", len(get_embedding(sample_text)))
