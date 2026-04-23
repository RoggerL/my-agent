"""Agent core - ReAct loop: Observation -> Thought -> Action -> Observation."""
import json
from typing import List, Dict, Any, Optional

from core.llm import LLMClient
from core.memory import Memory
from core.session import SessionManager
from core.tool_registry import registry


class Agent:
    """
    Minimal Hermes Agent.
    ReAct loop:
      1. Receive user observation
      2. Recall memory (short + long term)
      3. LLM decides: direct reply or tool call
      4. If tools: execute, observe results, feed back to LLM
      5. Return final response
    """

    BASE_SYSTEM = (
        "You are a helpful AI agent. You can use tools to interact with "
        "the computer (read files, run commands). "
        "Think step by step. When you need data, use a tool rather than guessing."
    )

    def __init__(self):
        self.llm = LLMClient()
        self.memory = Memory()
        self.session = SessionManager()
        self.registry = registry
        self.session.start()

    def run(self, user_input: str) -> str:
        """Process one turn of user input."""
        # 1. Record user input
        self.memory.add_message("user", user_input)
        self._session_append("user", user_input)

        # 2. Build context
        messages = self._build_messages()
        tools = self.registry.get_schemas()

        # 3. First LLM call (decision)
        response = self.llm.chat(messages, tools=tools, tool_choice="auto")

        # 4. Handle tool calls (ReAct loop)
        if response.get("tool_calls"):
            return self._handle_tool_calls(response)
        else:
            content = response.get("content") or ""
            self.memory.add_message("assistant", content)
            self._session_append("assistant", content)
            return content

    def _handle_tool_calls(self, response: Dict[str, Any]) -> str:
        """Execute tool calls and feed results back to LLM."""
        tool_calls = response["tool_calls"]

        # Record assistant's tool request in memory
        self.memory.add_message("assistant", None, tool_calls=tool_calls)
        self._session_append("assistant", None, tool_calls=tool_calls)

        # Execute each tool
        for call in tool_calls:
            fn = call["function"]
            name = fn["name"]
            args = fn["arguments"]
            call_id = call.get("id", "call_0")

            print(f"  🔧 {name}({args[:100]}{'...' if len(args) > 100 else ''})")

            result = self.registry.execute(name, args)

            # Record tool result
            self.memory.add_message(
                "tool", str(result),
                tool_call_id=call_id,
                name=name,
            )
            self._session_append(
                "tool", str(result),
                tool_call_id=call_id,
                name=name,
            )

        # 5. Second LLM call with tool results
        messages = self._build_messages()
        final = self.llm.chat(messages, tools=[], tool_choice="none")
        content = final.get("content") or ""
        self.memory.add_message("assistant", content)
        self._session_append("assistant", content)
        return content

    def _build_messages(self) -> List[Dict[str, Any]]:
        """Construct full message list for LLM API."""
        system_content = self.memory.build_system_prompt(self.BASE_SYSTEM)
        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": system_content}
        ]
        messages.extend(self.memory.get_messages())
        return messages

    def _session_append(self, role: str, content: Optional[str] = None, **kwargs):
        """Helper to append to session log."""
        msg: Dict[str, Any] = {"role": role}
        if content is not None:
            msg["content"] = content
        msg.update(kwargs)
        self.session.append(msg)

    def repl(self):
        """Interactive REPL."""
        print("🤖 Minimal Hermes")
        print(f"   Session: {self.session.current_session_id}")
        print(f"   Model:   {self.llm.model}")
        print(f"   Tools:   {', '.join(self.registry.list_tools())}")
        print("Commands: /quit, /clear, /mem, /save <key> <value>, /sessions")
        print("-" * 40)

        while True:
            try:
                user = input("\n>>> ").strip()
                if not user:
                    continue
                if user == "/quit":
                    break
                if user == "/clear":
                    self.memory.clear_short_term()
                    print("Short-term memory cleared.")
                    continue
                if user == "/mem":
                    stats = self.memory.get_stats()
                    print(f"Short-term: {stats['short_term_messages']} messages")
                    print(f"Long-term:  {stats['long_term_facts']} facts")
                    for k, v in self.memory.long_term.items():
                        print(f"  {k}: {v}")
                    continue
                if user == "/sessions":
                    print("Sessions:", self.session.list_sessions())
                    continue
                if user.startswith("/save "):
                    parts = user.split(" ", 2)
                    if len(parts) == 3:
                        self.memory.save_fact(parts[1], parts[2])
                        print(f"✓ Saved: {parts[1]} = {parts[2]}")
                    else:
                        print("Usage: /save <key> <value>")
                    continue
                if user.startswith("/load "):
                    sid = user.split(" ", 1)[1]
                    self.session.load_session(sid)
                    self.memory.clear_short_term()
                    # Replay into memory
                    for m in self.session.get_history():
                        if m["role"] in ("user", "assistant", "tool"):
                            self.memory.add_message(
                                m["role"],
                                m.get("content"),
                                tool_calls=m.get("tool_calls"),
                                tool_call_id=m.get("tool_call_id"),
                                name=m.get("name"),
                            )
                    print(f"✓ Loaded session: {sid}")
                    continue

                reply = self.run(user)
                print(f"\n{reply}")

            except KeyboardInterrupt:
                print("\nUse /quit to exit.")
            except Exception as e:
                print(f"[Agent Error] {type(e).__name__}: {e}")

        print("Goodbye.")
