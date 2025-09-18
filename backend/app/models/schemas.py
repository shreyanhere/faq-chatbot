from typing import List, Optional
from pydantic import BaseModel

class IngestResponse(BaseModel):
    status: str
    rows: int

class AskRequest(BaseModel):
    question: str
    top_k: Optional[int] = 3

class AskResponse(BaseModel):
    answer: str
    retrieved: List[str]