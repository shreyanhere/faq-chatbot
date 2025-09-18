from sentence_transformers import SentenceTransformer
import chromadb
import pandas as pd
from fastapi import HTTPException
import io

class ChromaService:
    def __init__(self, db_path: str, embed_model_name: str):
        self.chroma_client = chromadb.PersistentClient(path=db_path)
        self.collection = self.chroma_client.get_or_create_collection(name="faq_collection")
        self.embed_model = SentenceTransformer(embed_model_name)

    def ingest_from_df(self, df: pd.DataFrame):
        if not all(col in df.columns for col in ["Question", "Answer"]):
            raise ValueError("CSV must contain 'Question' and 'Answer' columns")
        # Delete all existing documents
        existing = self.collection.get()
        if existing and "ids" in existing and len(existing["ids"]) > 0:
            self.collection.delete(ids=existing["ids"])
        for i, row in df.iterrows():
            text = f"Q: {row['Question']} A: {row['Answer']}"
            emb = self.embed_model.encode(text).tolist()
            self.collection.add(
                documents=[text],
                embeddings=[emb],
                ids=[str(i)]
            )
        return len(df)

    def retrieve(self, query: str, top_k: int):
        query_emb = self.embed_model.encode(query).tolist()
        results = self.collection.query(
            query_embeddings=[query_emb],
            n_results=top_k,
            include=["documents"]
        )
        return results["documents"][0] if results["documents"] else []

# Singleton instance for use in API
chroma_service = ChromaService(db_path="./chroma_db", embed_model_name="all-MiniLM-L6-v2")

def ingest_from_csv(contents: bytes):
    try:
        df = pd.read_csv(io.BytesIO(contents), encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(io.BytesIO(contents), encoding="cp1252")
    return chroma_service.ingest_from_df(df)

def retrieve(query: str, top_k: int):
    return chroma_service.retrieve(query, top_k)