# Minimal Hermes - Project Status

> Last updated: 2026-04-23
> Current version: 0.1.0

---

## Overview

Minimal Hermes is a lightweight, modular AI agent framework implementing the ReAct loop. It is designed as a minimal but extensible alternative to the full Hermes agent, focusing on clarity, hackability, and zero bloat.

---

## Development Roadmap

| Phase | Status | Target | Description |
|-------|--------|--------|-------------|
| v0.1.0 Core | COMPLETED | 2026-04-23 | ReAct loop, tool registry, dual memory, sessions, REPL |
| v0.2.0 Robustness | IN PROGRESS | 2026-04-30 | Error recovery, retry logic, streaming responses, timeout handling |
| v0.3.0 Tools | PLANNED | 2026-05-07 | Web search, browser automation, code execution sandbox |
| v0.4.0 Multi-Modal | PLANNED | 2026-05-14 | Vision support, image input handling |
| v0.5.0 Gateway | PLANNED | 2026-05-21 | Messaging platform adapters (Telegram, Discord) |
| v1.0.0 Stable | PLANNED | 2026-06-01 | Full test coverage, documentation, stable API |

---

## Current Capabilities

### Core
- [x] ReAct reasoning loop with tool use
- [x] OpenAI-compatible LLM client (tested with Ollama)
- [x] Configurable model, base URL, API key via env vars or CLI args
- [x] Temperature control per request

### Tools
- [x] `run_command` - Shell command execution
- [x] `which` - PATH lookup
- [x] `read_file` - File reading with pagination
- [x] `write_file` - File writing with auto-mkdir
- [x] `list_dir` - Directory listing with sizes
- [x] `append_file` - File appending

### Memory & State
- [x] Short-term memory (conversation message buffer)
- [x] Long-term memory (persistent key-value fact store)
- [x] Session persistence (save/load conversation history)
- [x] Session listing and replay

### Interface
- [x] Interactive REPL with slash commands
- [x] CLI tool `mh` for one-shot and interactive use
- [x] Tool listing (`--list-tools`)
- [x] Tool disable flag (`--no-tools`)

---

## Known Issues & Blockers

| Issue | Severity | Status | Notes |
|-------|----------|--------|-------|
| Ollama not running | BLOCKER | External | Requires `ollama serve` or MUSA equivalent |
| No streaming support | Medium | Planned for v0.2.0 | Currently waits for full response |
| No retry logic | Medium | Planned for v0.2.0 | Network failures crash the agent |
| Limited error context | Low | Planned for v0.2.0 | Tool errors should feed back to LLM better |
| No tool approval system | Medium | Planned for v0.3.0 | Dangerous commands execute immediately |

---

## Architecture Decisions

1. **Pure Python stdlib + requests only** - Minimize dependencies
2. **Decorator-based tool registry** - Auto-generate JSON schemas from type hints
3. **File-based persistence** - No database dependency for sessions/memory
4. **Sync-only API calls** - Simpler reasoning loop, streaming added later
5. **Separate `mh` CLI entry** - Clean separation between agent core and interface

---

## Git Workflow

```
main        - Stable releases (tagged)
develop     - Integration branch for features
feature/*   - Individual feature branches
hotfix/*    - Emergency fixes
```

Commit message format: `[type] description`
- types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`

---

## Next Immediate Tasks

1. [ ] Start Ollama service and verify end-to-end tool execution
2. [ ] Add streaming response support to LLM client
3. [ ] Add exponential backoff retry for API calls
4. [ ] Add dangerous command detection / approval prompt
5. [ ] Write pytest suite for tool registry and agent loop
