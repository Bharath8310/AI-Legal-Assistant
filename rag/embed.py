# rag/embed.py

import json
from pathlib import Path
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "corpus" / "processed"
INDEX_DIR = BASE_DIR / "index"

INDEX_DIR.mkdir(exist_ok=True)

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def load_chunks():
    chunks = []

    for file in PROCESSED_DIR.glob("*_chunks.json"):
        with open(file, "r", encoding="utf-8") as f:
            chunks.extend(json.load(f))

    return chunks


def build_index():
    print("Loading chunks...")
    chunks = load_chunks()

    texts = [c["text"] for c in chunks]

    print(f"Total chunks: {len(texts)}")

    print("Loading embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    print("Encoding embeddings...")
    embeddings = model.encode(texts, show_progress_bar=True)

    embeddings = np.array(embeddings).astype("float32")

    dim = embeddings.shape[1]

    print("Building FAISS index...")
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    print("Saving index...")
    faiss.write_index(index, str(INDEX_DIR / "faiss.index"))

    print("Saving metadata...")
    with open(INDEX_DIR / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)

    print("Done.")


if __name__ == "__main__":
    build_index()