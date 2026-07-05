"""ConstraintStore — manage domain invariants for prompt injection and vector search.

Constraints exist in two forms:
  - constraints.json  — human-readable (id, label, invariant). Edit this.
  - constraintVectors.json — embedding vectors. Build artifact, not for human editing.
  - ChromaDB          — vector index for search. Auto-built from constraintVectors.json.
"""

import json
from pathlib import Path

import chromadb
import requests
from chromadb.config import Settings


class ConstraintStore:
    """Manages the constraint knowledge base.

    Usage:
        store = ConstraintStore(api_key, embedding_url)
        store.ensure_index(
            constraints_json=Path("data/malt/constraints.json"),
            constraint_vectors=Path("data/malt/constraintVectors.json"),
        )
        # search mode: vector retrieval
        text = store.search("How to balance chassis capacity?")
        # all mode: load every constraint
        text = store.get_all()
    """

    def __init__(self, api_key: str, embedding_url: str,
                 chroma_dir: Path = Path("data/chroma")):
        self.api_key = api_key
        self.embedding_url = embedding_url
        self._collections: dict = {}
        self._chroma_dir = Path(chroma_dir)
        self._chroma_dir.mkdir(parents=True, exist_ok=True)
        self._constraints: list[dict] = []
        self._all_text: str | None = None

    # ── Embedding ──────────────────────────────────────────────────────
    def embed(self, text: str, dimensions: int = 1536) -> list[float]:
        resp = requests.post(
            self.embedding_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "text-embedding-v4",
                "input": text,
                "dimensions": dimensions,
                "encoding_format": "float",
            },
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()["data"][0]["embedding"]

    # ── Index ──────────────────────────────────────────────────────────
    def ensure_index(self, constraints_json: Path,
                     constraint_vectors: Path, force: bool = False):
        """Load human-readable constraints and build ChromaDB vector index."""
        self._load_constraints(constraints_json)
        client = chromadb.PersistentClient(
            path=str(self._chroma_dir),
            settings=Settings(anonymized_telemetry=False),
        )
        existing = {c.name for c in client.list_collections()}

        if "rag_constraints" in existing and not force:
            self._collections["constraints"] = client.get_collection(
                "rag_constraints")
        else:
            if "rag_constraints" in existing:
                client.delete_collection("rag_constraints")
            self._collections["constraints"] = self._build(
                client, constraint_vectors)

    def _load_constraints(self, path: Path):
        with open(path) as f:
            self._constraints = json.load(f)
        self._all_text = "\n".join(
            f"{i+1}. {c['invariant']}" for i, c in enumerate(self._constraints)
        )

    def _build(self, client, vec_path: Path):
        if not vec_path.exists():
            raise FileNotFoundError(
                f"Constraint vectors not found: {vec_path}")
        with open(vec_path) as f:
            data = json.load(f)
        col = client.create_collection(
            name="rag_constraints",
            metadata={"hnsw:space": "cosine"},
        )
        if data:
            col.add(
                ids=[item["id"] for item in data],
                documents=[item["constraint"] for item in data],
                embeddings=[item["constraintVector"] for item in data],
                metadatas=[{"label": item["label"]} for item in data],
            )
        return col

    # ── Public API ─────────────────────────────────────────────────────
    def get_all(self) -> str:
        """Return all constraint texts concatenated (for 'all' mode)."""
        if self._all_text is None:
            raise RuntimeError(
                "Constraints not loaded. Call ensure_index() first.")
        return self._all_text

    def get_constraints(self) -> list[dict]:
        """Return the full constraint objects (with validator filename references)."""
        if not self._constraints:
            raise RuntimeError(
                "Constraints not loaded. Call ensure_index() first.")
        return self._constraints

    def search(self, query: str, top_k: int = 13) -> str:
        """Return top-k constraint texts via vector search (for 'search' mode)."""
        col = self._collections.get("constraints")
        if col is None:
            raise RuntimeError(
                "Index not initialised. Call ensure_index() first.")
        embedding = self.embed(query)
        results = col.query(
            query_embeddings=[embedding],
            n_results=top_k,
            include=["documents"],
        )
        docs = results["documents"][0] if results["documents"] else []
        return " ".join(docs)
