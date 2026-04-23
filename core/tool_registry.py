"""Tool Registry - decorator-based registration with auto JSON-Schema."""
import inspect
import json
from typing import Dict, Callable, Any, List, Optional


class ToolRegistry:
    """Central registry for tools. Functions are registered via @tool decorator."""

    def __init__(self):
        self._tools: Dict[str, Callable] = {}
        self._schemas: Dict[str, Dict] = {}

    def register(self, fn: Callable) -> Callable:
        """Register a function as a tool and auto-generate JSON Schema."""
        sig = inspect.signature(fn)
        properties: Dict[str, Any] = {}
        required: List[str] = []

        for name, param in sig.parameters.items():
            ann = param.annotation
            ptype = "string"
            if ann is int:
                ptype = "integer"
            elif ann is float:
                ptype = "number"
            elif ann is bool:
                ptype = "boolean"
            elif ann is list or getattr(ann, "__origin__", None) is list:
                ptype = "array"
            elif ann is dict or getattr(ann, "__origin__", None) is dict:
                ptype = "object"

            prop = {"type": ptype, "description": name}
            if param.default is not inspect.Parameter.empty:
                prop["default"] = param.default
            else:
                required.append(name)
            properties[name] = prop

        self._tools[fn.__name__] = fn
        self._schemas[fn.__name__] = {
            "type": "function",
            "function": {
                "name": fn.__name__,
                "description": (fn.__doc__ or "").strip(),
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                },
            },
        }
        return fn

    def get_schemas(self) -> List[Dict]:
        """Return list of OpenAI-format tool schemas."""
        return list(self._schemas.values())

    def execute(self, name: str, arguments: Any) -> Any:
        """Execute a registered tool by name."""
        if name not in self._tools:
            return f"[Error] Tool '{name}' not found."
        try:
            args = json.loads(arguments) if isinstance(arguments, str) else arguments
            if not isinstance(args, dict):
                return f"[Error] Invalid arguments for '{name}': expected dict, got {type(args).__name__}"
            return self._tools[name](**args)
        except Exception as e:
            return f"[Error] {type(e).__name__}: {e}"

    def list_tools(self) -> List[str]:
        """Return list of registered tool names."""
        return list(self._tools.keys())


# Global registry instance
registry = ToolRegistry()
tool = registry.register
