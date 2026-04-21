from __future__ import annotations
import os
import shutil
from datetime import date
from pathlib import Path
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from src.chat_history import ChatHistory
from src.document_indexer import DocumentIndexer
from src.rag_service import RAGService
from src.workspace_manager import WorkspaceManager

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

router = APIRouter(prefix="/workspaces", tags=["workspaces"])


def get_workspace_manager(request: Request) -> WorkspaceManager:
    workspace_manager = getattr(request.app.state, "workspace_manager", None)
    if workspace_manager is None:
        raise HTTPException(status_code=500, detail="Workspace manager not initialized.")
    return workspace_manager


def get_indexer(request: Request) -> DocumentIndexer:
    if getattr(request.app.state, "indexer", None) is None:
        request.app.state.indexer = DocumentIndexer(get_workspace_manager(request))
    return request.app.state.indexer


def get_rag_service(request: Request) -> RAGService:
    if getattr(request.app.state, "rag_service", None) is None:
        request.app.state.rag_service = RAGService(get_workspace_manager(request))
    return request.app.state.rag_service


class WorkspaceCreateRequest(BaseModel):
    name: str
    description: Optional[str] = ""


class QueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = 3
    doc_type: Optional[str] = None
    uploaded_after: Optional[str] = None


@router.get("/")
def list_workspaces(workspace_manager: WorkspaceManager = Depends(get_workspace_manager)) -> Dict[str, Any]:
    return {
        "workspaces": workspace_manager.list_workspaces(),
        "active_workspace_id": workspace_manager.get_active_workspace_id(),
    }


@router.post("/")
def create_workspace(
    payload: WorkspaceCreateRequest,
    workspace_manager: WorkspaceManager = Depends(get_workspace_manager),
) -> Dict[str, Any]:
    workspace = workspace_manager.create_workspace(payload.name, payload.description)
    return {"workspace": workspace}

@router.patch("/{workspace_id}")
def rename_workspace(
    workspace_id: str,
    new_name: str = Form(...),
    workspace_manager: WorkspaceManager = Depends(get_workspace_manager),
):
    if not workspace_manager.workspace_exists(workspace_id):
        raise HTTPException(status_code=404, detail="Workspace not found")

    workspace = workspace_manager.get_workspace(workspace_id)
    workspace["name"] = new_name

    workspace_manager._write_data(workspace_manager._data)

    return {"status": "success", "workspace": workspace}

@router.post("/{workspace_id}/activate")
def activate_workspace(
    workspace_id: str,
    workspace_manager: WorkspaceManager = Depends(get_workspace_manager),
) -> Dict[str, Any]:
    try:
        workspace = workspace_manager.switch_workspace(workspace_id)
        return {"workspace": workspace}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/active")
def get_active_workspace(
    workspace_manager: WorkspaceManager = Depends(get_workspace_manager),
) -> Dict[str, Any]:
    active = workspace_manager.get_active_workspace()
    if not active:
        raise HTTPException(status_code=404, detail="No active workspace found")
    return {"workspace": active}


@router.post("/{workspace_id}/documents")
async def upload_document(
    workspace_id: str,
    file: UploadFile = File(...),
    doc_type: str = Form("notes"),
    upload_date: str = Form(""),
    workspace_manager: WorkspaceManager = Depends(get_workspace_manager),
    indexer: DocumentIndexer = Depends(get_indexer),
) -> Dict[str, Any]:
    if not workspace_manager.workspace_exists(workspace_id):
        raise HTTPException(status_code=404, detail="Workspace not found")
    
    # Validate file type
    ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md", ".csv"}
    ext = os.path.splitext(file.filename)[1].lower()

    if file.content_type not in {"application/pdf", "text/plain", "text/markdown", "text/csv"} and ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    temp_path = None
    try:
        temp_path = indexer.save_source_file(workspace_id, file)
        upload_date = upload_date or date.today().isoformat()
        result = indexer.index_file(workspace_id, temp_path, doc_type=doc_type, upload_date=upload_date)
        
        # Clean up temp file if skipped or completed
        if temp_path and temp_path.exists():
            try:
                temp_path.unlink()
            except Exception:
                pass
        
        # Ensure consistent response format
        return {
            "status": result.get("status", "indexed"),
            "file_name": result.get("file_name", file.filename),
            "message": result.get("reason") or result.get("message", ""),
            "data": result
        }
    except Exception as exc:
        # Delete uploaded file if indexing fails
        if temp_path and temp_path.exists():
            try:
                temp_path.unlink()
            except Exception:
                pass
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/{workspace_id}/documents")
def list_documents(
    workspace_id: str,
    workspace_manager: WorkspaceManager = Depends(get_workspace_manager),
) -> Dict[str, Any]:
    if not workspace_manager.workspace_exists(workspace_id):
        raise HTTPException(status_code=404, detail="Workspace not found")

    manifest = workspace_manager.load_workspace_manifest(workspace_id)
    return {"documents": manifest}


@router.get("/{workspace_id}/history")
def history(
    workspace_id: str,
    workspace_manager: WorkspaceManager = Depends(get_workspace_manager),
) -> Dict[str, Any]:
    if not workspace_manager.workspace_exists(workspace_id):
        raise HTTPException(status_code=404, detail="Workspace not found")
    history = ChatHistory(workspace_manager.chat_history_path(workspace_id)).load()
    return {"history": history}


@router.post("/{workspace_id}/query")
def query_workspace(
    workspace_id: str,
    payload: QueryRequest,
    workspace_manager: WorkspaceManager = Depends(get_workspace_manager),
    rag_service: RAGService = Depends(get_rag_service),
) -> Dict[str, Any]:
    if not workspace_manager.workspace_exists(workspace_id):
        raise HTTPException(status_code=404, detail="Workspace not found")

    if not GROQ_API_KEY:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY is not configured.")

    try:
        response = rag_service.query_workspace(
            workspace_id=workspace_id,
            query=payload.query,
            api_key=GROQ_API_KEY,
            top_k=payload.top_k or 3,
            doc_type=payload.doc_type,
            uploaded_after=payload.uploaded_after,
        )
        # Ensure consistent response format for frontend
        return {
            "status": "success",
            "answer": response.get("answer", ""),
            "sources": response.get("sources", []),
            "workspace_id": workspace_id,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/{workspace_id}/query/stream")
def query_workspace_stream(
    workspace_id: str,
    query: str,
    top_k: int = 3,
    doc_type: Optional[str] = None,
    uploaded_after: Optional[str] = None,
    workspace_manager: WorkspaceManager = Depends(get_workspace_manager),
    rag_service: RAGService = Depends(get_rag_service),
):
    if not workspace_manager.workspace_exists(workspace_id):
        raise HTTPException(status_code=404, detail="Workspace not found")

    if not GROQ_API_KEY:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY is not configured.")

    def generate():
        try:
            for chunk in rag_service.query_workspace_stream(
                workspace_id=workspace_id,
                query=query,
                api_key=GROQ_API_KEY,
                top_k=top_k,
                doc_type=doc_type,
                uploaded_after=uploaded_after,
            ):
                yield chunk
        except Exception as exc:
            yield f"data: {{\"error\": \"{str(exc)}\"}}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
    )


@router.delete("/{workspace_id}")
def delete_workspace(
    workspace_id: str,
    workspace_manager: WorkspaceManager = Depends(get_workspace_manager),
) -> Dict[str, Any]:
    """Delete a workspace and all its associated data"""
    if not workspace_manager.workspace_exists(workspace_id):
        raise HTTPException(status_code=404, detail="Workspace not found")
    
    try:
        # Delete the workspace directory
        workspace_path = Path(f"workspace_data/{workspace_id}")
        if workspace_path.exists():
            shutil.rmtree(workspace_path)
        
        # Remove from manifest
        workspace_manager._data["workspaces"].pop(workspace_id, None)
        
        # Reset active workspace if this was the active one
        if workspace_manager._data.get("active_workspace_id") == workspace_id:
            remaining_workspaces = list(workspace_manager._data["workspaces"].keys())
            workspace_manager._data["active_workspace_id"] = remaining_workspaces[0] if remaining_workspaces else None
        
        workspace_manager._write_data(workspace_manager._data)
        
        return {"status": "success", "message": f"Workspace {workspace_id} deleted"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.delete("/{workspace_id}/documents/{file_name}")
def delete_document(
    workspace_id: str,
    file_name: str,
    workspace_manager: WorkspaceManager = Depends(get_workspace_manager),
):
    if not workspace_manager.workspace_exists(workspace_id):
        raise HTTPException(status_code=404, detail="Workspace not found")

    try:
        manifest = workspace_manager.load_workspace_manifest(workspace_id)
        
        # Find document in manifest (handle URL encoding)
        doc_to_delete = None
        for doc in manifest:
            if doc["file_name"] == file_name:
                doc_to_delete = doc
                break
        
        if not doc_to_delete:
            raise HTTPException(status_code=404, detail="Document not found")

        # Delete file from disk
        workspace_path = workspace_manager.workspace_path(workspace_id)
        file_path = workspace_path / "documents" / doc_to_delete["file_name"]

        if file_path.exists():
            file_path.unlink()

        # Update manifest
        updated_manifest = [doc for doc in manifest if doc["file_name"] != file_name]
        workspace_manager.save_workspace_manifest(workspace_id, updated_manifest)

        return {
            "status": "success",
            "message": f"Document {file_name} deleted",
            "file_name": file_name
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.patch("/{workspace_id}/documents/{file_name}")
def rename_document(
    workspace_id: str,
    file_name: str,
    new_name: str = Form(...),
    workspace_manager: WorkspaceManager = Depends(get_workspace_manager),
):
    if not workspace_manager.workspace_exists(workspace_id):
        raise HTTPException(status_code=404, detail="Workspace not found")

    try:
        workspace_path = workspace_manager.workspace_path(workspace_id)
        
        old_path = workspace_path / "documents" / file_name
        new_path = workspace_path / "documents" / new_name

        if not old_path.exists():
            raise HTTPException(status_code=404, detail="Document not found")

        if new_path.exists():
            raise HTTPException(status_code=400, detail="A document with that name already exists")

        # Rename file on disk
        old_path.rename(new_path)

        # Update manifest
        manifest = workspace_manager.load_workspace_manifest(workspace_id)
        for doc in manifest:
            if doc["file_name"] == file_name:
                doc["file_name"] = new_name
                break
        
        workspace_manager.save_workspace_manifest(workspace_id, manifest)

        return {
            "status": "success",
            "message": f"Document renamed to {new_name}",
            "file_name": new_name,
            "old_name": file_name
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
