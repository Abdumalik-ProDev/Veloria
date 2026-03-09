from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import chromadb

from app.config.settings import get_settings


@dataclass
class _Record:
    id: str
    document: str
    embedding: list[float]
    metadata: dict[str, Any]


class _InMemoryVectorStore:
    def __init__(self) -> None:
        self._collections: dict[str, list[_Record]] = {}

    def upsert(
        self,
        *,
        collection: str,
        ids: list[str],
        documents: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict[str, Any]],
    ) -> None:
        rows = self._collections.setdefault(collection, [])
        index_by_id = {row.id: idx for idx, row in enumerate(rows)}
        for i, record_id in enumerate(ids):
            entry = _Record(
                id=record_id,
                document=documents[i],
                embedding=embeddings[i],
                metadata=metadatas[i],
            )
            if record_id in index_by_id:
                rows[index_by_id[record_id]] = entry
            else:
                rows.append(entry)

    def query(
        self,
        *,
        collection: str,
        query_embeddings: list[list[float]],
        n_results: int = 5,
    ) -> dict[str, Any]:
        rows = self._collections.get(collection, [])
        if not rows or not query_embeddings:
            return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}

        query_vector = query_embeddings[0]
        scored = []
        for row in rows:
            score = self._cosine_similarity(query_vector, row.embedding)
            scored.append((score, row))
        scored.sort(key=lambda item: item[0], reverse=True)
        top = scored[:n_results]

        return {
            "ids": [[row.id for _, row in top]],
            "documents": [[row.document for _, row in top]],
            "metadatas": [[row.metadata for _, row in top]],
            "distances": [[1 - score for score, _ in top]],
        }

    def get_all(self, *, collection: str, limit: int = 100) -> dict[str, Any]:
        rows = self._collections.get(collection, [])[:limit]
        return {
            "ids": [row.id for row in rows],
            "documents": [row.document for row in rows],
            "metadatas": [row.metadata for row in rows],
        }

    @staticmethod
    def _cosine_similarity(a: list[float], b: list[float]) -> float:
        if not a or not b:
            return 0.0
        length = min(len(a), len(b))
        a = a[:length]
        b = b[:length]
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(y * y for y in b))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)


class ChromaVectorStore:
    """Vector store with Chroma primary backend and in-memory fallback."""

    def __init__(self) -> None:
        settings = get_settings()
        self._host = settings.vector_db_host
        self._port = settings.vector_db_port
        self._client = None
        self._fallback = _InMemoryVectorStore()

    def _get_client(self):
        if self._client is not None:
            return self._client
        try:
            self._client = chromadb.HttpClient(host=self._host, port=self._port)
        except Exception:  # noqa: BLE001
            self._client = None
        return self._client

    def upsert(
        self,
        *,
        collection: str,
        ids: list[str],
        documents: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict[str, Any]],
    ) -> None:
        client = self._get_client()
        if client is None:
            self._fallback.upsert(
                collection=collection,
                ids=ids,
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
            )
            return

        try:
            col = client.get_or_create_collection(collection)
            col.upsert(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)
        except Exception:  # noqa: BLE001
            self._fallback.upsert(
                collection=collection,
                ids=ids,
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
            )

    def query(
        self,
        *,
        collection: str,
        query_embeddings: list[list[float]],
        n_results: int = 5,
    ) -> dict[str, Any]:
        client = self._get_client()
        if client is None:
            return self._fallback.query(
                collection=collection,
                query_embeddings=query_embeddings,
                n_results=n_results,
            )

        try:
            col = client.get_or_create_collection(collection)
            return col.query(query_embeddings=query_embeddings, n_results=n_results)
        except Exception:  # noqa: BLE001
            return self._fallback.query(
                collection=collection,
                query_embeddings=query_embeddings,
                n_results=n_results,
            )

    def get_all(self, *, collection: str, limit: int = 100) -> dict[str, Any]:
        client = self._get_client()
        if client is None:
            return self._fallback.get_all(collection=collection, limit=limit)

        try:
            col = client.get_or_create_collection(collection)
            return col.get(limit=limit)
        except Exception:  # noqa: BLE001
            return self._fallback.get_all(collection=collection, limit=limit)
