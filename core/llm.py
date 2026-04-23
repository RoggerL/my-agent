"""LLM Client - compatible with OpenAI API and Ollama."""
import os
from typing import List, Dict, Any, Optional
import requests


class LLMClient:
    """Unified LLM client supporting OpenAI-format APIs including Ollama."""

    def __init__(self, base_url: Optional[str] = None,
                 api_key: Optional[str] = None,
                 model: Optional[str] = None):
        self.base_url = (base_url or os.getenv("LLM_BASE_URL",
                         "http://localhost:11434/v1")).rstrip("/")
        self.api_key = api_key or os.getenv("LLM_API_KEY", "ollama")
        self.model = model or os.getenv("LLM_MODEL", "qwen2.5:14b")
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def chat(self,
             messages: List[Dict[str, Any]],
             tools: Optional[List[Dict]] = None,
             tool_choice: str = "auto",
             temperature: float = 0.7) -> Dict[str, Any]:
        """Send chat request and return assistant message."""
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "stream": False,
        }
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = tool_choice

        resp = requests.post(
            f"{self.base_url}/chat/completions",
            headers=self.headers,
            json=payload,
            timeout=120,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]
