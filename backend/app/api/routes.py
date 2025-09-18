from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import List
from app.models.schemas import IngestResponse, AskRequest, AskResponse
from app.services.chroma import ingest_from_csv, retrieve
from app.services.gemini import generate_with_gemini
from app.utils.prompt import build_prompt

router = APIRouter()

@router.post("/ingest", response_model=IngestResponse)
async def ingest_csv(file: UploadFile = File(...)):
    contents = await file.read()
    rows_ingested = ingest_from_csv(contents)
    return {"status": "success", "rows": rows_ingested}

@router.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    retrieved = retrieve(req.question, top_k=req.top_k)
    if not retrieved:
        raise HTTPException(status_code=404, detail="No relevant FAQs found.")
    
    prompt = build_prompt(retrieved, req.question)
    answer = generate_with_gemini(prompt)
    
    return {"answer": answer, "retrieved": retrieved}