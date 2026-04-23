"""Session Manager - persists full conversation history to JSONL."""
import json
import os
import time
from typing import Dict, Any, List, Optional


class SessionManager:
    """Manages sessions: each session is a JSONL file of all messages."""

    def __init__(self, data_dir: str = "~/.minimal-hermes/data/sessions"):
        self.data_dir = os.path.expanduser(data_dir)
        os.makedirs(self.data_dir, exist_ok=True)
        self.current_session_id: Optional[str] = None
        self._buffer: List[Dict[str, Any]] = []

    def start(self, session_id: Optional[str] = None) -> str:
        """Start a new or existing session."""
        self.current_session_id = session_id or self._generate_id()
        self._buffer = []
        # Load existing if present
        path = self._session_path()
        if os.path.exists(path):
            self._buffer = self._load_jsonl(path)
        return self.current_session_id

    def _generate_id(self) -> str:
        return time.strftime("%Y%m%d_%H%M%S")

    def _session_path(self) -> str:
        return os.path.join(self.data_dir, f"{self.current_session_id}.jsonl")

    def append(self, message: Dict[str, Any]):
        """Append a message to current session."""
        message["_saved"] = time.time()
        self._buffer.append(message)
        self._flush_line(message)

    def _flush_line(self, message: Dict[str, Any]):
        with open(self._session_path(), "a", encoding="utf-8") as f:
            f.write(json.dumps(message, ensure_ascii=False) + "\n")

    def _load_jsonl(self, path: str) -> List[Dict[str, Any]]:
        records = []
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    records.append(json.loads(line))
        return records

    def get_history(self) -> List[Dict[str, Any]]:
        return list(self._buffer)

    def list_sessions(self) -> List[str]:
        files = os.listdir(self.data_dir)
        return [f.replace(".jsonl", "") for f in files if f.endswith(".jsonl")]

    def load_session(self, session_id: str) -> List[Dict[str, Any]]:
        self.current_session_id = session_id
        path = self._session_path()
        if os.path.exists(path):
            self._buffer = self._load_jsonl(path)
        else:
            self._buffer = []
        return self._buffer
