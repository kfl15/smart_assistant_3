from fastapi import FastAPI
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
from io import StringIO
import sys
from query_chroma import query_chroma


class ChatRequest(BaseModel):
    message: str


app = FastAPI(title="Smart Web Assistant AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def check_chroma():
    if os.path.exists("chroma_store/chroma.sqlite3"):
        print("✅ ChromaDB found — ready for retrieval.")
    else:
        print("⚠️ ChromaDB missing — run populate_chroma.py")


# ------------------ API ROUTES ------------------

@app.post("/api/chat")
async def chat_api(body: ChatRequest):
    msg = body.message

    buffer = StringIO()
    sys.stdout = buffer
    query_chroma(msg)
    sys.stdout = sys.__stdout__

    output = buffer.getvalue().strip()
    if not output:
        output = "No relevant context found."

    return JSONResponse({"reply": output})


@app.get("/healthz")
async def health_check():
    return {"status": "ok"}


# ------------------ FRONTEND STATIC FILES ------------------
# Mount ONLY ONCE, and AFTER all API routes
if os.path.exists("dist"):
    app.mount("/", StaticFiles(directory="dist", html=True), name="frontend")
