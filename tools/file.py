"""File system tools."""
import os
from core.tool_registry import tool


@tool
def read_file(path: str, offset: int = 1, limit: int = 200) -> str:
    """Read a text file with line numbers and pagination."""
    try:
        full = os.path.expanduser(path)
        with open(full, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
        total = len(lines)
        start = max(0, offset - 1)
        end = min(total, start + limit)
        selected = lines[start:end]
        result = []
        for i, line in enumerate(selected, start=start + 1):
            result.append(f"{i:4d}| {line.rstrip()}")
        header = f"--- {path} (lines {start+1}-{end}/{total}) ---\n"
        footer = "\n...[truncated]" if end < total else ""
        return header + "\n".join(result) + footer
    except FileNotFoundError:
        return f"[Error] File not found: {path}"
    except Exception as e:
        return f"[Error] {type(e).__name__}: {e}"


@tool
def write_file(path: str, content: str) -> str:
    """Write content to a file (overwrites). Creates parent dirs."""
    try:
        full = os.path.expanduser(path)
        os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Written: {path} ({len(content)} chars)"
    except Exception as e:
        return f"[Error] {type(e).__name__}: {e}"


@tool
def list_dir(path: str = ".") -> str:
    """List directory contents with file sizes."""
    try:
        full = os.path.expanduser(path)
        entries = os.listdir(full)
        lines = [f"--- {path} ---"]
        for name in sorted(entries):
            fp = os.path.join(full, name)
            size = os.path.getsize(fp) if os.path.isfile(fp) else "<dir>"
            lines.append(f"{'F' if os.path.isfile(fp) else 'D'}  {str(size):>12s}  {name}")
        return "\n".join(lines)
    except Exception as e:
        return f"[Error] {type(e).__name__}: {e}"


@tool
def append_file(path: str, content: str) -> str:
    """Append content to a file."""
    try:
        full = os.path.expanduser(path)
        os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
        with open(full, "a", encoding="utf-8") as f:
            f.write(content)
        return f"Appended to: {path} ({len(content)} chars)"
    except Exception as e:
        return f"[Error] {type(e).__name__}: {e}"
