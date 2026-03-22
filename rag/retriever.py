# rag/retriever.py

import json
import faiss
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent
INDEX_DIR = BASE_DIR / "index"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


class LegalRetriever:
    def __init__(self):
        self.index = faiss.read_index(str(INDEX_DIR / "faiss.index"))

        with open(INDEX_DIR / "metadata.json", "r", encoding="utf-8") as f:
            self.metadata = json.load(f)

        self.model = SentenceTransformer(MODEL_NAME)

    def search(self, query, k=3):
        q_emb = self.model.encode([query]).astype("float32")

        distances, indices = self.index.search(q_emb, k)

        results = []
        for idx in indices[0]:
            results.append(self.metadata[idx])

        return results