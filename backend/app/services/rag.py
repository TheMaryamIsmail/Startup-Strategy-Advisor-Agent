"""FAISS-backed Retrieval-Augmented Generation (RAG) over startup knowledge base."""

import hashlib
import logging
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

try:
    import faiss  # type: ignore
except ImportError:  # pragma: no cover - fallback when faiss-cpu is not installed
    faiss = None
import numpy as np

from app.config import Settings

logger = logging.getLogger("strategy_advisor.rag")


@dataclass
class KnowledgeChunk:
    source: str
    section: str
    content: str


def _local_hash_embedding(text: str, dim: int = 384) -> np.ndarray:
    """Deterministic normalized n-gram hashing embedding for offline/fallback FAISS search."""
    vec = np.zeros(dim, dtype=np.float32)
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    if not tokens:
        return vec

    features: list[str] = list(tokens)
    features.extend(f"{tokens[i]}_{tokens[i + 1]}" for i in range(len(tokens) - 1))
    for feat in features:
        digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
        idx = int.from_bytes(digest[:4], "little") % dim
        sign = 1.0 if (digest[4] & 1) == 0 else -1.0
        vec[idx] += sign

    norm = float(np.linalg.norm(vec))
    if norm > 0:
        vec /= norm
    return vec


class KnowledgeBaseRAG:
    """Loads markdown playbooks, indexes chunks in FAISS, and retrieves top-k context."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.kb_dir = Path(settings.knowledge_base_dir)
        self.chunks: list[KnowledgeChunk] = []
        self.index: Optional[Any] = None
        self._vectors: Optional[np.ndarray] = None
        self._gemini_embeddings = None
        self._use_gemini_embeddings = False
        self._build_index()

    def _load_chunks(self) -> list[KnowledgeChunk]:
        chunks: list[KnowledgeChunk] = []
        if not self.kb_dir.exists():
            logger.warning("Knowledge base directory not found: %s", self.kb_dir)
            return chunks

        for md_file in sorted(self.kb_dir.glob("*.md")):
            text = md_file.read_text(encoding="utf-8")
            sections = re.split(r"(?m)^##\s+", text)
            doc_title = md_file.stem.replace("_", " ").title()
            for idx, sec in enumerate(sections):
                cleaned = sec.strip()
                if not cleaned:
                    continue
                lines = cleaned.splitlines()
                heading = lines[0].lstrip("# ").strip() if idx > 0 else doc_title
                body = "\n".join(lines).strip()
                if len(body) > 40:
                    chunks.append(
                        KnowledgeChunk(
                            source=md_file.name,
                            section=heading,
                            content=body,
                        )
                    )
        return chunks

    def _embed_texts(self, texts: list[str]) -> np.ndarray:
        if self._use_gemini_embeddings and self._gemini_embeddings is not None:
            try:
                vectors = self._gemini_embeddings.embed_documents(texts)
                arr = np.array(vectors, dtype=np.float32)
                norms = np.linalg.norm(arr, axis=1, keepdims=True)
                norms[norms == 0] = 1.0
                return arr / norms
            except Exception as exc:
                logger.warning("Gemini embeddings failed, falling back to local FAISS embeddings: %s", exc)
                self._use_gemini_embeddings = False

        return np.vstack([_local_hash_embedding(t) for t in texts]).astype(np.float32)

    def _embed_query(self, query: str) -> np.ndarray:
        if self._use_gemini_embeddings and self._gemini_embeddings is not None:
            try:
                vec = np.array(self._gemini_embeddings.embed_query(query), dtype=np.float32)
                norm = float(np.linalg.norm(vec))
                return (vec / norm if norm > 0 else vec).reshape(1, -1)
            except Exception as exc:
                logger.warning("Gemini query embedding failed, falling back to local embeddings: %s", exc)
                self._use_gemini_embeddings = False

        return _local_hash_embedding(query).reshape(1, -1)

    def _build_index(self) -> None:
        self.chunks = self._load_chunks()
        if not self.chunks:
            logger.warning("No knowledge base chunks loaded; RAG retrieval will return empty.")
            return

        if not self.settings.is_demo_mode:
            try:
                from langchain_google_genai import GoogleGenerativeAIEmbeddings

                self._gemini_embeddings = GoogleGenerativeAIEmbeddings(
                    model=self.settings.gemini_embedding_model,
                    google_api_key=self.settings.google_api_key,
                )
                self._use_gemini_embeddings = True
            except Exception as exc:
                logger.warning("Could not initialize Gemini embeddings, using local embeddings: %s", exc)
                self._use_gemini_embeddings = False

        vectors = self._embed_texts([f"{c.section}\n{c.content}" for c in self.chunks])
        dim = vectors.shape[1]
        self._vectors = vectors
        if faiss is not None:
            index = faiss.IndexFlatIP(dim)
            index.add(vectors)
            self.index = index
        else:
            self.index = "numpy_fallback"
        logger.info(
            "Indexed %d knowledge base chunks (%s, dim=%d, gemini_embeddings=%s)",
            len(self.chunks),
            "FAISS" if faiss is not None else "NumPy cosine",
            dim,
            self._use_gemini_embeddings,
        )

    def retrieve(self, query: str, top_k: int = 3) -> list[dict[str, str | float]]:
        if self.index is None or not self.chunks:
            return []
        k = min(top_k, len(self.chunks))
        query_vec = self._embed_query(query)
        if faiss is not None and not isinstance(self.index, str):
            scores, indices = self.index.search(query_vec, k)
            pairs = list(zip(scores[0], indices[0]))
        elif self._vectors is not None:
            sims = (self._vectors @ query_vec.T).reshape(-1)
            top_indices = np.argsort(-sims)[:k]
            pairs = [(float(sims[i]), int(i)) for i in top_indices]
        else:
            return []

        results: list[dict[str, str | float]] = []
        for score, idx in pairs:
            if idx < 0 or idx >= len(self.chunks):
                continue
            chunk = self.chunks[idx]
            results.append(
                {
                    "source": chunk.source,
                    "section": chunk.section,
                    "content": chunk.content,
                    "score": round(float(score), 4),
                }
            )
        return results
