# main.py
# FastAPI app implementing an AI FAQ assistant with ChromaDB + Gemini (via OpenAI client).

import os
from typing import List, Optional
from fastapi import FastAPI, HTTPException,UploadFile,File
from pydantic import BaseModel
import pandas as pd
from sentence_transformers import SentenceTransformer
import chromadb
from dotenv import load_dotenv
from openai import OpenAI  # OpenAI-compatible client

# Load env vars
load_dotenv()

# -------------------------------
# Configuration
# -------------------------------
OPENAI_API_KEY = os.getenv("GEMINI_API_KEY") 
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL")  
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
TOP_K = int(os.getenv("TOP_K", "3"))

if not OPENAI_API_KEY:
    raise RuntimeError("Please set GEMINI_API_KEY in environment")

# Create OpenAI client (for Gemini)
client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)

# ChromaDB + Embedding model
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="faq_collection")
embed_model = SentenceTransformer("all-MiniLM-L6-v2")

# -------------------------------
# FastAPI app
# -------------------------------
app = FastAPI(title="AI FAQ Assistant (Gemini via OpenAI Client)")


# -------------------------------
# Corpus ingestion
# -------------------------------
def ingest_from_csv(path: str):
    df = pd.read_csv(path)
    if not all(col in df.columns for col in ["Question", "Answer"]):
        raise ValueError("CSV must contain 'Question' and 'Answer' columns")

    # clear old data
    collection.delete(where={})

    for i, row in df.iterrows():
        text = f"Q: {row['Question']} A: {row['Answer']}"
        emb = embed_model.encode(text).tolist()
        collection.add(
            documents=[text],
            embeddings=[emb],
            ids=[str(i)]
        )

    return len(df)


def retrieve(query: str, top_k: int = TOP_K):
    query_emb = embed_model.encode(query).tolist()
    results = collection.query(
        query_embeddings=[query_emb],
        n_results=top_k,
        include=["documents"]
    )
    return results["documents"][0] if results["documents"] else []


# -------------------------------
# Prompt + Gemini generation
# -------------------------------
def build_prompt(retrieved: List[str], user_question: str) -> str:
    ctx = "\n\n".join([f"FAQ {i+1}: {doc}" for i, doc in enumerate(retrieved)])

    prompt = f"""
        You are a helpful assistant. Use the provided FAQ context to answer the user's question.
        If the answer is not contained in the context, say you don't have that information
        and suggest contacting customer support.

        CONTEXT:
        {ctx}

        USER QUESTION: {user_question}

        Answer concisely in 2-5 sentences and, if possible, mention which FAQ(s) you used.
    """
    return prompt.strip()


def generate_with_gemini(prompt: str) -> str:
    resp = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300,
        temperature=0.0,
    )
    return resp.choices[0].message.content.strip()


# -------------------------------
# Pydantic models
# -------------------------------
class IngestResponse(BaseModel):
    status: str
    rows: int


class AskRequest(BaseModel):
    question: str
    top_k: Optional[int] = TOP_K


class AskResponse(BaseModel):
    answer: str
    retrieved: List[str]


# -------------------------------
# API Endpoints
# -------------------------------
@app.post("/ingest")
async def ingest_csv(file: UploadFile = File(...)):
    """
    Upload and ingest a CSV (faqs.csv) into ChromaDB.
    """
    # Read CSV content
    contents = await file.read()
    try:
        df = pd.read_csv(pd.io.common.BytesIO(contents), encoding="utf-8")
    except UnicodeDecodeError:
        # Fallback for Windows-1252 / smart quotes
        df = pd.read_csv(pd.io.common.BytesIO(contents), encoding="cp1252")

    # Clear old data safely
    existing = collection.get()
    if existing and "ids" in existing and len(existing["ids"]) > 0:
        collection.delete(ids=existing["ids"])

    # Add new data
    for i, row in df.iterrows():
        text = f"Q: {row['Question']} A: {row['Answer']}"
        emb = embed_model.encode(text).tolist()
        collection.add(
            documents=[text],
            embeddings=[emb],
            ids=[str(i)]
        )

    return {"status": "success", "rows_ingested": len(df)}


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    if collection.count() == 0:
        raise HTTPException(status_code=400, detail="Corpus not loaded. Call /ingest first with path to faqs.csv")

    retrieved = retrieve(req.question, top_k=req.top_k)
    prompt = build_prompt(retrieved, req.question)

    try:
        answer = generate_with_gemini(prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation error: {e}")

    return {"answer": answer, "retrieved": retrieved}


# -------------------------------
# Local run
# -------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
