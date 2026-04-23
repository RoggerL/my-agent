#!/usr/bin/env python3
"""Minimal Hermes - entry point."""
import sys
import os

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import tools to trigger registration
import tools.terminal  # noqa: F401
import tools.file      # noqa: F401

from core.agent import Agent


if __name__ == "__main__":
    agent = Agent()
    if len(sys.argv) > 1:
        # Non-interactive mode: python main.py "your message here"
        msg = sys.argv[1]
        print(">>>", msg)
        print(agent.run(msg))
    else:
        agent.repl()
