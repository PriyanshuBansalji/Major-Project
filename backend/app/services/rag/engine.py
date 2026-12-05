import os
import uuid
import logging
from typing import List, Dict, Any, Optional
import numpy as np

logger = logging.getLogger("netsentinel.rag")

class RAGEngine:
    _instance = None

    def __init__(self):
        self.chroma_client = None
        self.collection = None
        self.embedding_model = None
        self.fallback_docs = []
        self._init_backend()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = RAGEngine()
        return cls._instance

    def _init_backend(self):
        try:
            import chromadb
            from app.core.config import settings

            persist_dir = settings.CHROMA_PERSIST_DIRECTORY
            os.makedirs(persist_dir, exist_ok=True)
            self.chroma_client = chromadb.PersistentClient(path=persist_dir)
            self.collection = self.chroma_client.get_or_create_collection(
                name="cybersecurity_knowledge",
                metadata={"description": "NetSentinel security guidance and MITRE ATT&CK"}
            )
            from sentence_transformers import SentenceTransformer
            self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
            self.is_chroma_active = True
            logger.info("ChromaDB + SentenceTransformers RAG backend initialized.")
        except Exception as e:
            logger.warning(f"ChromaDB/SentenceTransformers unavailable, using in-memory keyword fallback: {e}")
            self.is_chroma_active = False

    def add_document(self, doc_id: str, title: str, content: str, metadata: Optional[Dict[str, Any]] = None) -> int:
        chunks = self._chunk_text(content, chunk_size=500, overlap=50)
        if not chunks:
            return 0

        metadata = metadata or {}
        ids = [f"{doc_id}-chunk-{i}" for i in range(len(chunks))]
        metadatas = [{
            "doc_id": doc_id,
            "title": title,
            "chunk_index": i,
            **metadata
        } for i in range(len(chunks))]

        if self.is_chroma_active and self.collection and self.embedding_model:
            try:
                embeddings = self.embedding_model.encode(chunks).tolist()
                self.collection.add(
                    ids=ids,
                    embeddings=embeddings,
                    documents=chunks,
                    metadatas=metadatas
                )
                return len(chunks)
            except Exception as e:
                logger.warning(f"ChromaDB add_document failed, storing in memory fallback: {e}")

        # Fallback storage
        for idx, (cid, chunk, meta) in enumerate(zip(ids, chunks, metadatas)):
            self.fallback_docs.append({
                "id": cid,
                "doc_id": doc_id,
                "title": title,
                "text": chunk,
                "meta": meta
            })
        return len(chunks)

    def search(self, query: str, top_k: int = 4) -> List[Dict[str, Any]]:
        results = []
        if self.is_chroma_active and self.collection and self.embedding_model:
            try:
                query_vec = self.embedding_model.encode([query]).tolist()
                res = self.collection.query(
                    query_embeddings=query_vec,
                    n_results=min(top_k, max(1, self.collection.count()))
                )
                if res and res.get("documents") and len(res["documents"]) > 0:
                    docs = res["documents"][0]
                    metas = res["metadatas"][0] if res.get("metadatas") else [{}] * len(docs)
                    ids = res["ids"][0] if res.get("ids") else [""] * len(docs)
                    dists = res["distances"][0] if res.get("distances") else [0.5] * len(docs)

                    for cid, text, meta, dist in zip(ids, docs, metas, dists):
                        score = round(max(0.0, 1.0 - (dist / 2.0)), 4)
                        results.append({
                            "chunk_id": cid,
                            "doc_id": meta.get("doc_id", "unknown"),
                            "title": meta.get("title", "Security Guide"),
                            "content": text,
                            "score": score,
                            "metadata": meta
                        })
                    return results
            except Exception as e:
                logger.warning(f"ChromaDB search failed, falling back to keyword search: {e}")

        # In-memory keyword/TF-IDF relevance search fallback
        q_terms = set(query.lower().split())
        scored = []
        for d in self.fallback_docs:
            text = d["text"].lower()
            overlap = sum(1 for term in q_terms if term in text)
            if overlap > 0:
                score = round(overlap / len(q_terms), 4)
                scored.append((score, d))
        
        scored.sort(key=lambda x: x[0], reverse=True)
        for score, d in scored[:top_k]:
            results.append({
                "chunk_id": d["id"],
                "doc_id": d["doc_id"],
                "title": d["title"],
                "content": d["text"],
                "score": score,
                "metadata": d["meta"]
            })
        return results

    def delete_document(self, doc_id: str) -> bool:
        if self.is_chroma_active and self.collection:
            try:
                self.collection.delete(where={"doc_id": doc_id})
            except Exception:
                pass
        self.fallback_docs = [d for d in self.fallback_docs if d.get("doc_id") != doc_id]
        return True

    @staticmethod
    def _chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        words = text.split()
        if not words:
            return []
        chunks = []
        step = max(1, chunk_size - overlap)
        for i in range(0, len(words), step):
            chunk = " ".join(words[i:i + chunk_size])
            if chunk.strip():
                chunks.append(chunk.strip())
        return chunks

