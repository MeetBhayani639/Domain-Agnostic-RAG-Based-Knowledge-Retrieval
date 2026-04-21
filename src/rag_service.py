from __future__ import annotations
from typing import Any, Dict, List, Optional
import json

from groq import Groq

from src.chat_history import ChatHistory
from src.document_indexer import DocumentIndexer
from src.workspace_manager import WorkspaceManager


class RAGService:
    def __init__(self, workspace_manager: WorkspaceManager) -> None:
        self.workspace_manager = workspace_manager
        self.indexer = DocumentIndexer(workspace_manager)

    def _build_prompt(self, query: str, hits: List[Dict[str, Any]], history: List[Dict[str, str]]) -> str:
        context_fragments = []
        for hit in hits:
            source = hit["metadata"].get("source", "unknown")
            page = hit["metadata"].get("page")
            doc_type = hit["metadata"].get("doc_type", "unknown")
            citation = f"[{source}{' page ' + str(page) if page else ''} | {doc_type}]"
            context_fragments.append(f"{citation}\n{hit['text']}\n")

        conversation = "\n".join(
            f"{item['role'].capitalize()}: {item['content']}"
            for item in history
        )

        # ✅ FIX: move join outside f-string
        context_text = "\n".join(context_fragments)

        prompt = (
            "You are a workspace-aware retrieval assistant. "
            "Answer the user using ONLY the provided workspace content and cite sources with names and page/section information. "
            "If the answer is not contained in the documents, say: 'I don't have enough information to answer that.'\n\n"
            f"Conversation history:\n{conversation}\n\n"
            f"Retrieved context:\n{context_text}\n\n"
            f"User question: {query}\n\n"
            "Answer clearly and concisely. Do NOT include any sources, citations, or references in the answer."
        )
        return prompt

    def _render_sources(self, hits: List[Dict[str, Any]]) -> str:
        entries: List[str] = []
        for hit in hits:
            metadata = hit["metadata"]
            source = metadata.get("source", "unknown")
            page = metadata.get("page")
            doc_type = metadata.get("doc_type", "unknown")
            entries.append(f"- {source} | type={doc_type}{' | page=' + str(page) if page else ''}")
        return "\n".join(entries)

    def _history(self, workspace_id: str) -> ChatHistory:
        return ChatHistory(self.workspace_manager.chat_history_path(workspace_id))

    def _call_llm(self, api_key: str, prompt: str) -> str:
        if not api_key:
            raise ValueError("Missing GROQ_API_KEY for LLM generation.")

        client = Groq(api_key=api_key)
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=1024,
            top_p=0.9,
            stream=True,
        )
        return "".join(
            chunk.choices[0].delta.content
            for chunk in completion
            if chunk.choices and chunk.choices[0].delta.content
        )

    def _call_llm_stream(self, api_key: str, prompt: str):
        if not api_key:
            raise ValueError("Missing GROQ_API_KEY for LLM generation.")

        client = Groq(api_key=api_key)
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=1024,
            top_p=0.9,
            stream=True,
        )
        for chunk in completion:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    def query_workspace(
        self,
        workspace_id: str,
        query: str,
        api_key: str,
        top_k: int = 3,
        doc_type: Optional[str] = None,
        uploaded_after: Optional[str] = None,
    ) -> Dict[str, Any]:
        if not self.workspace_manager.workspace_exists(workspace_id):
            raise ValueError(f"Workspace {workspace_id} does not exist")

        hits = self.indexer.retrieve(
            workspace_id=workspace_id,
            query=query,
            top_k=top_k,
            doc_type=doc_type,
            uploaded_after=uploaded_after,
        )

        if not hits:
            return {"answer": "I couldn't find relevant sources for this query.", "sources": []}

        history_obj = self._history(workspace_id)
        history = history_obj.recent(6)
        prompt = self._build_prompt(query, hits, history)
        raw_answer = self._call_llm(api_key=api_key, prompt=prompt)
        # source_text = self._render_sources(hits)
        answer = raw_answer

        history_obj.append("user", query)
        history_obj.append("assistant", answer)

        return {
            "answer": answer,
            "sources": [hit["metadata"] for hit in hits],
            "workspace_id": workspace_id,
        }

    def query_workspace_stream(
        self,
        workspace_id: str,
        query: str,
        api_key: str,
        top_k: int = 3,
        doc_type: Optional[str] = None,
        uploaded_after: Optional[str] = None,
    ):
        if not self.workspace_manager.workspace_exists(workspace_id):
            raise ValueError(f"Workspace {workspace_id} does not exist")

        hits = self.indexer.retrieve(
            workspace_id=workspace_id,
            query=query,
            top_k=top_k,
            doc_type=doc_type,
            uploaded_after=uploaded_after,
        )

        if not hits:
            data = json.dumps({"complete": True, "answer": "I couldn't find relevant sources for this query.", "sources": []})
            yield f"data: {data}\n\n"
            return

        history_obj = self._history(workspace_id)
        history = history_obj.recent(6)
        prompt = self._build_prompt(query, hits, history)

        # First, yield the sources
        sources = [hit["metadata"] for hit in hits]
        data = json.dumps({"sources": sources})
        yield f"data: {data}\n\n"

        # Then stream the answer
        answer_chunks = []
        for chunk in self._call_llm_stream(api_key, prompt):
            answer_chunks.append(chunk)
            data = json.dumps({"chunk": chunk})
            yield f"data: {data}\n\n"

        # Finally, yield the complete answer and save history
        full_answer = "".join(answer_chunks)
        # source_text = self._render_sources(hits)
        complete_answer = full_answer

        history_obj.append("user", query)
        history_obj.append("assistant", complete_answer)

        data = json.dumps({"complete": True, "answer": complete_answer})
        yield f"data: {data}\n\n"