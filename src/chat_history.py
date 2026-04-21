from __future__ import annotations
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List


def _ensure_file(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text("[]", encoding="utf-8")


class ChatHistory:
    def __init__(self, history_path: Path) -> None:
        self.history_path = history_path
        _ensure_file(self.history_path)

    def load(self) -> List[Dict[str, str]]:
        return json.loads(self.history_path.read_text(encoding="utf-8"))

    def append(self, role: str, content: str) -> None:
        history = self.load()
        history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        })
        self.history_path.write_text(json.dumps(history, indent=2), encoding="utf-8")

    def recent(self, limit: int = 6) -> List[Dict[str, str]]:
        history = self.load()
        return history[-limit:]

    def clear(self) -> None:
        self.history_path.write_text("[]", encoding="utf-8")
