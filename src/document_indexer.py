from __future__ import annotations
import hashlib
import shutil
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import chromadb
import numpy as np
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer

from src.workspace_manager import WorkspaceManager
import uuid

ALLOWED_TEXT_EXTENSIONS = {".txt", ".md", ".csv"}
ALLOWED_CONTENT_TYPES = {"application/pdf", "text/plain", "text/markdown", "text/csv"}


class DocumentIndexer:
    def __init__(self, workspace_manager: WorkspaceManager) -> None:
        self.workspace_manager = workspace_manager
        self._embedding_model: Optional[SentenceTransformer] = None
        self.splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)

    @property
    def embedding_model(self) -> SentenceTransformer:
        if self._embedding_model is None:
            self._embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        return self._embedding_model

    def _hash_file(self, path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(8192), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def _sanitize_filename(self, filename: str) -> str:
        safe_name = Path(filename).name
        if not safe_name:
            raise ValueError("Uploaded file must include a valid filename.")
        return safe_name

    def save_source_file(self, workspace_id: str, upload_file: Any) -> Path:
        workspace_path = self.workspace_manager.workspace_path(workspace_id)
        documents_path = workspace_path / "documents"
        documents_path.mkdir(parents=True, exist_ok=True)

        destination = documents_path / self._sanitize_filename(upload_file.filename)
        counter = 1
        while destination.exists():
            destination = documents_path / f"{destination.stem}_{counter}{destination.suffix}"
            counter += 1

        upload_file.file.seek(0)
        with destination.open("wb") as destination_stream:
            shutil.copyfileobj(upload_file.file, destination_stream)

        return destination

    def _load_document(self, file_path: Path) -> List[Dict[str, Any]]:
        suffix = file_path.suffix.lower()
        if suffix == ".pdf":
            loader = PyPDFLoader(str(file_path))
            raw_docs = loader.load()
            return [
                {
                    "text": doc.page_content,
                    "metadata": {**doc.metadata, "source": file_path.name},
                }
                for doc in raw_docs
            ]

        if suffix in ALLOWED_TEXT_EXTENSIONS:
            text = file_path.read_text(encoding="utf-8", errors="ignore")
            return [{"text": text, "metadata": {"source": file_path.name}}]

        raise ValueError(f"Unsupported file type: {file_path.suffix}")

    def _chunk_document(self, raw_doc: Dict[str, Any], base_metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        text = raw_doc["text"].strip()
        if not text:
            return []

        chunks: List[Dict[str, Any]] = []
        pieces = self.splitter.split_text(text)
        for index, piece in enumerate(pieces, start=1):
            metadata = {
                "source": base_metadata.get("source"),
                "doc_type": base_metadata.get("doc_type"),
                "upload_date": base_metadata.get("upload_date"),
                "page": base_metadata.get("page"),
                "workspace_id": base_metadata.get("workspace_id"),
                "chunk_index": index,
            }
            metadata = {k: v for k, v in metadata.items() if v is not None}
            chunks.append({"text": piece, "metadata": metadata})
        return chunks

    def _collection(self, workspace_id: str):
        workspace_path = self.workspace_manager.workspace_path(workspace_id)
        client = chromadb.PersistentClient(path=str(workspace_path / "chroma"))
        collection_name = "workspace"
        try:
            return client.get_collection(name=collection_name)
        except Exception:
            return client.create_collection(name=collection_name)

    def _normalize_embeddings(self, embeddings: Any) -> List[List[float]]:
        if hasattr(embeddings, "tolist"):
            embeddings = embeddings.tolist()

        if isinstance(embeddings, np.ndarray):
            embeddings = embeddings.tolist()

        if isinstance(embeddings, list):
            normalized: List[List[float]] = []
            for item in embeddings:
                if hasattr(item, "tolist"):
                    normalized.append(item.tolist())
                else:
                    normalized.append(list(item) if isinstance(item, (list, tuple, np.ndarray)) else item)
            return normalized

        raise TypeError("Unsupported embedding format")

    def index_file(
        self,
        workspace_id: str,
        file_path: Path,
        doc_type: str,
        upload_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        upload_date = upload_date or datetime.now(timezone.utc).date().isoformat()
        manifest = self.workspace_manager.load_workspace_manifest(workspace_id)
        file_hash = self._hash_file(file_path)
        if any(item.get("file_hash") == file_hash for item in manifest):
            return {"status": "skipped", "reason": "This document is already indexed.", "file_name": file_path.name}

        try:
            raw_docs = self._load_document(file_path)
            all_chunks: List[Dict[str, Any]] = []
            for raw_document in raw_docs:
                base_metadata = {
                    "source": file_path.name,
                    "doc_type": doc_type,
                    "upload_date": upload_date,
                    "page": raw_document["metadata"].get("page"),
                    "workspace_id": workspace_id,
                }
                all_chunks.extend(self._chunk_document(raw_document, base_metadata))

            if not all_chunks:
                return {"status": "skipped", "reason": "No text found in document.", "file_name": file_path.name}

            embeddings = self.embedding_model.encode([chunk["text"] for chunk in all_chunks], show_progress_bar=False)
            # Generate unique IDs using UUID to prevent collisions
            ids = [
                f"{uuid.uuid4().hex}"
                for _ in all_chunks
            ]

            metadatas = [chunk["metadata"] for chunk in all_chunks]
            documents = [chunk["text"] for chunk in all_chunks]

            collection = self._collection(workspace_id)
            collection.add(
                ids=ids,
                metadatas=metadatas,
                documents=documents,
                embeddings=self._normalize_embeddings(embeddings),
            )

            manifest.append({
                "file_name": file_path.name,
                "file_hash": file_hash,
                "uploaded_at": datetime.now(timezone.utc).isoformat(),
                "upload_date": upload_date,
                "doc_type": doc_type,
                "path": str(file_path),
            })
            self.workspace_manager.save_workspace_manifest(workspace_id, manifest)

            return {"status": "indexed", "chunks": len(all_chunks), "file_name": file_path.name}
        except Exception as exc:
            # Re-raise exception to be handled by caller
            raise ValueError(f"Failed to index file {file_path.name}: {str(exc)}")

    def retrieve(
        self,
        workspace_id: str,
        query: str,
        top_k: int = 3,
        doc_type: Optional[str] = None,
        uploaded_after: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        collection = self._collection(workspace_id)
        query_embedding = self.embedding_model.encode([query], show_progress_bar=False)
        query_vector = self._normalize_embeddings(query_embedding)[0]
        where: Dict[str, str] = {}
        if doc_type:
            where["doc_type"] = doc_type

        results = collection.query(
            query_embeddings=[query_vector],
            n_results=top_k * 5,
            where=where or None,
            include=["documents", "metadatas", "distances"],
        )

        hits: List[Dict[str, Any]] = []
        documents = results.get("documents") or [[]]
        metadatas = results.get("metadatas") or [[]]
        distances = results.get("distances") or [[]]

        for text, metadata, score in zip(documents[0], metadatas[0], distances[0]):
            if uploaded_after and metadata.get("upload_date"):
                try:
                    if date.fromisoformat(metadata["upload_date"]) < date.fromisoformat(uploaded_after):
                        continue
                except ValueError:
                    pass
            hits.append({"text": text, "metadata": metadata, "score": score})
            if len(hits) >= top_k:
                break

        return hits
