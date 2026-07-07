# A deep agent you build in markdown

A tiny, runnable deep agent that shows the idea behind Atlan's AI-SDLC catalog
generator in ~40 lines of code: **the sub-agents and their capabilities are
markdown files, composed into prompts at runtime — not code.**

It researches a topic and writes a short piece in a format you choose.

## The shape

```
example/
├─ agent.py                 # ~40 lines: composes markdown → create_deep_agent
├─ agents/
│  ├─ orchestrator.md       # the top-level agent's role prompt
│  ├─ researcher.md         # SUB-AGENT — just a role prompt
│  ├─ writer.md             # SUB-AGENT — just a role prompt
│  ├─ _contract.md          # shared rules, prepended to every agent
│  └─ _formats/             # CAPABILITIES — one markdown fragment each
│     ├─ brief.md
│     ├─ bullets.md
│     └─ tweet.md
├─ requirements.txt
└─ README.md
```

Two things to notice, because they're the whole point:

1. **A sub-agent is a markdown file.** `researcher.md` and `writer.md` *are* the
   agents' instructions. In `agent.py` the only *code* per sub-agent is a small
   dict — a name, a description, its markdown `prompt`, and its tool list.

2. **A capability is a markdown fragment.** The output styles live in `_formats/`.
   `agent.py` composes the right one into the writer's prompt at runtime:
   `_contract.md` + `writer.md` + `_formats/<format>.md`. That is the same
   `compose_narrowed_prompt(...)` idea the real generator uses to stitch together
   a contract + a role + one auth method + one deployment type.

## Run it

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...      # required
export TAVILY_API_KEY=tvly-...           # optional — real web search (else a stub)
python agent.py "the rise of small language models" --format bullets
```

Try `--format brief` or `--format tweet`.

## Extend it — this is the "easy to build" part

Want a new output style? **Add one markdown file** — no code change:

```bash
cat > agents/_formats/haiku.md <<'MD'
# Output format: haiku
Three lines, 5–7–5 syllables. One vivid image. No title, no explanation.
MD

python agent.py "garbage collection" --format haiku
```

That's the deep-agent build model: you *describe* a capability in markdown and it
composes into exactly the agent that needs it. The real generator does the same
thing at scale — 12 auth methods, 3 deployment types, and a stack of lane recipes,
all markdown fragments under `.claude/agents/`. Adding support for a new auth
scheme in the generated Terraform is, likewise, mostly writing one `.md` file.
