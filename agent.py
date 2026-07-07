"""
A tiny "deep agent" whose sub-agents and capabilities are MARKDOWN files.

It mirrors, in miniature, how Atlan's AI-SDLC catalog generator is built:
  - each sub-agent is a markdown ROLE PROMPT   -> agents/researcher.md, agents/writer.md
  - a shared CONTRACT is prepended to every agent -> agents/_contract.md
  - reusable CAPABILITIES are markdown FRAGMENTS   -> agents/_formats/*.md
  - the prompts are COMPOSED at runtime — there is no orchestration code.

Run:
    pip install -r requirements.txt
    export ANTHROPIC_API_KEY=sk-ant-...       # required
    export TAVILY_API_KEY=tvly-...            # optional — real web search
    python agent.py "the rise of small language models" --format bullets
"""
from __future__ import annotations

import argparse
import os
import pathlib

from deepagents import create_deep_agent

AGENTS = pathlib.Path(__file__).parent / "agents"


def md(*parts: str) -> str:
    """Read a markdown file under agents/ and return its text."""
    return AGENTS.joinpath(*parts).read_text()


def compose(role: str, output_format: str | None = None) -> str:
    """Compose a system prompt from markdown — the same idea the real generator's
    `compose_narrowed_prompt(...)` uses: shared contract + role + one capability."""
    parts = [md("_contract.md"), md(f"{role}.md")]
    if output_format:
        parts.append(md("_formats", f"{output_format}.md"))
    return "\n\n---\n\n".join(parts)


def web_search(query: str) -> str:
    """Search the web. Uses Tavily if TAVILY_API_KEY is set; otherwise a stub so
    the example still runs end-to-end without extra credentials."""
    try:
        from tavily import TavilyClient

        return str(TavilyClient(os.environ["TAVILY_API_KEY"]).search(query))
    except Exception:
        return (
            f"[stub search results for {query!r} — set TAVILY_API_KEY and "
            "`pip install tavily-python` for real results]"
        )


def build(output_format: str):
    # A sub-agent is just a name + description + a MARKDOWN prompt + its tools.
    researcher = {
        "name": "researcher",
        "description": "Gathers facts on one topic and writes them to notes.md.",
        "prompt": compose("researcher"),          # contract + role prompt
        "tools": ["web_search"],
    }
    writer = {
        "name": "writer",
        "description": "Turns notes.md into the final piece in the requested format.",
        "prompt": compose("writer", output_format),  # contract + role + capability
    }
    return create_deep_agent(
        model="anthropic:claude-sonnet-4-6",
        tools=[web_search],
        system_prompt=compose("orchestrator", output_format),
        subagents=[researcher, writer],
    )
    # write_todos + ls/read/write/edit are added by create_deep_agent automatically.


def main() -> None:
    ap = argparse.ArgumentParser(description="A deep agent you build in markdown.")
    ap.add_argument("topic", help="what to write about")
    ap.add_argument(
        "--format",
        default="brief",
        help="an output capability — any file in agents/_formats/ (brief, bullets, tweet)",
    )
    args = ap.parse_args()

    agent = build(args.format)
    result = agent.invoke(
        {"messages": [{"role": "user", "content": f"Write about: {args.topic}"}]}
    )
    last = result["messages"][-1]
    print(getattr(last, "content", last))


if __name__ == "__main__":
    main()
