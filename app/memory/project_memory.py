from __future__ import annotations

import uuid
from typing import Any

from app.contracts import MemoryItem
from app.memory.embeddings import LocalEmbeddings
from app.memory.vector_store import ChromaVectorStore


class ProjectMemory:
    def __init__(self) -> None:
        self.store = ChromaVectorStore()
        self.embeddings = LocalEmbeddings()

    def index(self, project_id: str, items: list[dict[str, Any]]) -> list[str]:
        ids: list[str] = []
        docs: list[str] = []
        vectors: list[list[float]] = []
        metadatas: list[dict[str, Any]] = []

        for item in items:
            record_id = item.get("id") or str(uuid.uuid4())
            content = str(item.get("content", ""))
            kind = item.get("kind", "generic")
            metadata = item.get("metadata", {})

            ids.append(record_id)
            docs.append(content)
            vectors.append(self.embeddings.embed(content))
            metadatas.append({"project_id": project_id, "kind": kind, **metadata})

        if ids:
            self.store.upsert(
                collection=project_id,
                ids=ids,
                documents=docs,
                embeddings=vectors,
                metadatas=metadatas,
            )
        return ids

    def query(self, project_id: str, query_text: str, top_k: int = 5) -> list[MemoryItem]:
        query_vector = self.embeddings.embed(query_text)
        result = self.store.query(collection=project_id, query_embeddings=[query_vector], n_results=top_k)

        ids = (result.get("ids") or [[]])[0]
        docs = (result.get("documents") or [[]])[0]
        metadatas = (result.get("metadatas") or [[]])[0]

        items: list[MemoryItem] = []
        for idx, doc in enumerate(docs):
            metadata = metadatas[idx] if idx < len(metadatas) else {}
            items.append(
                MemoryItem(
                    id=ids[idx] if idx < len(ids) else str(idx),
                    project_id=project_id,
                    kind=metadata.get("kind", "generic"),
                    content=doc,
                    metadata=metadata,
                )
            )
        return items

    def list_project_memory(self, project_id: str, limit: int = 100) -> list[MemoryItem]:
        result = self.store.get_all(collection=project_id, limit=limit)
        ids = result.get("ids", [])
        docs = result.get("documents", [])
        metadatas = result.get("metadatas", [])

        records: list[MemoryItem] = []
        for idx, doc in enumerate(docs):
            metadata = metadatas[idx] if idx < len(metadatas) else {}
            records.append(
                MemoryItem(
                    id=ids[idx] if idx < len(ids) else str(idx),
                    project_id=project_id,
                    kind=metadata.get("kind", "generic"),
                    content=doc,
                    metadata=metadata,
                )
            )
        return records
