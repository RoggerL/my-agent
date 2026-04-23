"""Terminal tools for shell command execution."""
import subprocess
from core.tool_registry import tool


@tool
def run_command(command: str, timeout: int = 30) -> str:
    """Execute a shell command and return stdout+stderr. Use with caution."""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        output = result.stdout
        if result.stderr:
            output += "\n[stderr]\n" + result.stderr
        if result.returncode != 0:
            output += f"\n[exit code: {result.returncode}]"
        # Truncate very long output
        if len(output) > 8000:
            output = output[:8000] + f"\n... ({len(output) - 8000} chars truncated)"
        return output or "(no output)"
    except subprocess.TimeoutExpired:
        return f"[Error] Command timed out after {timeout}s"
    except Exception as e:
        return f"[Error] {type(e).__name__}: {e}"


@tool
def which(program: str) -> str:
    """Check if a program exists in PATH and return its path."""
    try:
        result = subprocess.run(
            ["which", program],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            return result.stdout.strip()
        return f"'{program}' not found in PATH"
    except Exception as e:
        return f"[Error] {e}"
