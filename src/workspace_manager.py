from __future__ import annotations
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import uuid

WORKSPACE_ROOT = Path("workspace_data")
WORKSPACES_FILE = WORKSPACE_ROOT / "workspaces.json"


class WorkspaceManager:
    def __init__(self) -> None:
        WORKSPACE_ROOT.mkdir(parents=True, exist_ok=True)
        if not WORKSPACES_FILE.exists():
            self._write_data({"active_workspace_id": None, "workspaces": {}})
        self._data = self._read_data()

    def _read_data(self) -> Dict[str, Any]:
        try:
            return json.loads(WORKSPACES_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {"active_workspace_id": None, "workspaces": {}}

    def _write_data(self, data: Dict[str, Any]) -> None:
        # Reload from disk before writing to prevent race conditions
        try:
            self._data = self._read_data()
        except Exception:
            pass
        # Merge incoming data with current state
        self._data.update(data)
        WORKSPACES_FILE.write_text(json.dumps(self._data, indent=2), encoding="utf-8")

    def list_workspaces(self) -> List[Dict[str, Any]]:
        return list(self._data["workspaces"].values())

    def get_workspace(self, workspace_id: str) -> Optional[Dict[str, Any]]:
        return self._data["workspaces"].get(workspace_id)

    def workspace_exists(self, workspace_id: str) -> bool:
        return workspace_id in self._data["workspaces"]

    def get_active_workspace_id(self) -> Optional[str]:
        return self._data.get("active_workspace_id")

    def get_active_workspace(self) -> Optional[Dict[str, Any]]:
        active_id = self.get_active_workspace_id()
        return self.get_workspace(active_id) if active_id else None

    def create_workspace(self, name: str, description: str = "") -> Dict[str, Any]:
        workspace_id = str(uuid.uuid4())
        created_at = datetime.utcnow().isoformat() + "Z"
        workspace_path = self._workspace_path(workspace_id)
        workspace_path.mkdir(parents=True, exist_ok=True)
        (workspace_path / "documents").mkdir(exist_ok=True)
        (workspace_path / "chroma").mkdir(exist_ok=True)
        (workspace_path / "history").mkdir(exist_ok=True)
        (workspace_path / "metadata").mkdir(exist_ok=True)

        workspace_info = {
            "id": workspace_id,
            "name": name,
            "description": description,
            "created_at": created_at,
            "last_active_at": created_at,
            "active": True,
            "path": str(workspace_path.as_posix()),
        }
        self._data["workspaces"][workspace_id] = workspace_info
        self._data["active_workspace_id"] = workspace_id
        self._write_data(self._data)
        self._write_workspace_manifest(workspace_id, [])
        self._write_chat_history(workspace_id, [])
        return workspace_info

    def switch_workspace(self, workspace_id: str) -> Dict[str, Any]:
        if not self.workspace_exists(workspace_id):
            raise ValueError(f"Workspace {workspace_id} does not exist")
        workspace = self._data["workspaces"][workspace_id]
        workspace["last_active_at"] = datetime.utcnow().isoformat() + "Z"
        self._data["active_workspace_id"] = workspace_id
        self._write_data(self._data)
        return workspace

    def _workspace_path(self, workspace_id: str) -> Path:
        return WORKSPACE_ROOT / workspace_id

    def workspace_path(self, workspace_id: str) -> Path:
        if not self.workspace_exists(workspace_id):
            raise ValueError(f"Workspace {workspace_id} does not exist")
        return self._workspace_path(workspace_id)

    def workspace_manifest_path(self, workspace_id: str) -> Path:
        return self.workspace_path(workspace_id) / "metadata" / "manifest.json"

    def chat_history_path(self, workspace_id: str) -> Path:
        return self.workspace_path(workspace_id) / "history" / "chat_history.json"

    def _write_workspace_manifest(self, workspace_id: str, manifest: List[Dict[str, Any]]) -> None:
        path = self.workspace_manifest_path(workspace_id)
        path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    def _write_chat_history(self, workspace_id: str, history: List[Dict[str, Any]]) -> None:
        path = self.chat_history_path(workspace_id)
        path.write_text(json.dumps(history, indent=2), encoding="utf-8")

    def load_workspace_manifest(self, workspace_id: str) -> List[Dict[str, Any]]:
        path = self.workspace_manifest_path(workspace_id)
        if not path.exists():
            return []
        return json.loads(path.read_text(encoding="utf-8"))

    def save_workspace_manifest(self, workspace_id: str, manifest: List[Dict[str, Any]]) -> None:
        self._write_workspace_manifest(workspace_id, manifest)

    def load_chat_history(self, workspace_id: str) -> List[Dict[str, Any]]:
        path = self.chat_history_path(workspace_id)
        if not path.exists():
            return []
        return json.loads(path.read_text(encoding="utf-8"))

    def save_chat_history(self, workspace_id: str, history: List[Dict[str, Any]]) -> None:
        self._write_chat_history(workspace_id, history)
