"""Memory Manager - dual-layer: short-term (session) + long-term (facts)."""
import json
import os
import time
from typing import List, Dict, Any, Optional


class Memory:
    """
    Dual-layer memory:
    - Short-term: current session message history (sliding window)
    - Long-term: persistent key-value facts/preferences
    """

    def __init__(self, data_dir: str = "~/.minimal-hermes/data"):
        self.data_dir = os.path.expanduser(data_dir)
        os.makedirs(self.data_dir, exist_ok=True)
        self.long_term_path = os.path.join(self.data_dir, "memory.json")
        self.short_term: List[Dict[str, Any]] = []  # session messages
        self.long_term: Dict[str, str] = {}  # persistent facts
        self._load_long_term()

    def _load_long_term(self):
        if os.path.exists(self.long_term_path):
            try:
                with open(self.long_term_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.long_term = data.get("long_term", {})
            except Exception:
                self.long_term = {}

    def _save_long_term(self):
        with open(self.long_term_path, "w", encoding="utf-8") as f:
            json.dump({"long_term": self.long_term, "updated": time.time()},
                      f, ensure_ascii=False, indent=2)

    def add_message(self, role: str, content: Optional[str] = None,
                    tool_calls: Optional[List[Dict]] = None,
                    tool_call_id: Optional[str] = None,
                    name: Optional[str] = None):
        """Add a message to short-term memory."""
        msg: Dict[str, Any] = {
            "role": role,
            "timestamp": time.time(),
        }
        if content is not None:
            msg["content"] = content
        if tool_calls is not None:
            msg["tool_calls"] = tool_calls
        if tool_call_id is not None:
            msg["tool_call_id"] = tool_call_id
        if name is not None:
            msg["name"] = name

        self.short_term.append(msg)
        # Sliding window: keep last 40 messages (20 turns)
        if len(self.short_term) > 40:
            self.short_term = self.short_term[-40:]

    def get_messages(self) -> List[Dict[str, Any]]:
        """Return short-term messages formatted for LLM API."""
        result = []
        for m in self.short_term:
            clean = {"role": m["role"]}
            if "content" in m:
                clean["content"] = m["content"]
            if "tool_calls" in m:
                clean["tool_calls"] = m["tool_calls"]
            if "tool_call_id" in m:
                clean["tool_call_id"] = m["tool_call_id"]
            if "name" in m:
                clean["name"] = m["name"]
            result.append(clean)
        return result

    def save_fact(self, key: str, value: str):
        """Save a long-term fact."""
        self.long_term[key] = value
        self._save_long_term()

    def get_fact(self, key: str) -> Optional[str]:
        return self.long_term.get(key)

    def delete_fact(self, key: str):
        if key in self.long_term:
            del self.long_term[key]
            self._save_long_term()

    def build_system_prompt(self, base_prompt: str = "") -> str:
        """Build system prompt augmented with long-term memory."""
        lines = [base_prompt] if base_prompt else []
        if self.long_term:
            lines.append("\n[Long-term Memory]")
            for k, v in self.long_term.items():
                lines.append(f"- {k}: {v}")
        return "\n".join(lines)

    def clear_short_term(self):
        """Clear session history."""
        self.short_term = []

    def get_stats(self) -> Dict[str, Any]:
        return {
            "short_term_messages": len(self.short_term),
            "long_term_facts": len(self.long_term),
        }
