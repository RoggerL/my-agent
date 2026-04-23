# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-04-23

### Added
- Core ReAct agent loop (Observation -> Thought -> Action -> Observation)
- LLM client with OpenAI-compatible API support (default: Ollama localhost:11434)
- Tool registry with decorator-based auto JSON-Schema generation
- Built-in tools: `run_command`, `which`, `read_file`, `write_file`, `list_dir`, `append_file`
- Session persistence (JSON-based session store)
- Dual memory system: short-term (conversation buffer) + long-term (key-value facts)
- Interactive REPL with slash commands (`/quit`, `/clear`, `/mem`, `/save`, `/sessions`, `/load`)
- CLI tool `mh` with argparse support (`--model`, `--base-url`, `--repl`, `--list-tools`, `--no-tools`)
- Python venv isolation
