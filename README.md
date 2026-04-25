<p align="center">
  <img src="frontend/public/smolagents.webp" alt="smolagents logo" width="160" />
</p>

# ML Intern

An ML intern that autonomously researches, writes, and ships good-quality ML code on the Hugging Face ecosystem — papers, datasets, training, evaluation, sandbox-driven development, and HF Jobs orchestration.

This repo ships **three frontends** on top of the same tools:

1. **Claude Code plugin** (recommended) — install once, use `/ml-intern`, `/research`, `/finetune`, etc. in any repo.
2. **Claude Code project** — clone this repo, run `claude` from the root, get the same experience plus full-fidelity context.
3. **Standalone `ml-intern` CLI** — the original, self-contained command-line agent.

All three share the same tool implementations under `agent/tools/` (the plugin vendors a slim copy under `plugin/lib/ml_intern_lib/`).

---

## Quick start: Claude Code plugin (recommended)

From any repo, inside Claude Code:

```
/plugin marketplace add guynachshon/claude-code-ml-intern
/plugin install ml-intern@ml-intern
```

That's it. Set `HF_TOKEN` and `GITHUB_TOKEN` in your shell so the MCP server can use them, then start a session and try:

```
/ml-intern fine-tune llama-3-8b on HuggingFaceH4/ultrachat_200k
/research best DPO recipe for instruction tuning, 7B-13B range
/inspect-dataset HuggingFaceH4/ultrachat_200k
```

Full plugin docs (slash commands, approval policy, env knobs, troubleshooting): [`plugin/README.md`](plugin/README.md).

---

## Quick start: Claude Code project

If you want to hack on ml-intern itself or run it as a project (not a plugin), clone the repo and use it as a Claude Code workspace:

```bash
git clone git@github.com:guynachshon/claude-code-ml-intern.git
cd claude-code-ml-intern
uv sync
claude
```

Claude Code picks up:

- [`CLAUDE.md`](CLAUDE.md) — persona and methodology (research-first, dataset audit, pre-flight checklist for jobs, error-recovery rules).
- [`.mcp.json`](.mcp.json) — auto-starts two MCP servers:
  - `ml-intern-tools` (stdio) — `hf_papers`, `hf_inspect_dataset`, `hf_jobs`, `hf_repo_files`, `hf_repo_git`, `explore_hf_docs`, `fetch_hf_docs`, `github_*`, sandbox `bash`/`read`/`write`/`edit`.
  - `hf-mcp-server` (HTTP, hosted at `huggingface.co/mcp`) — official HF tools.
- `.claude/agents/research.md` — the parallel research subagent (read-only HF tools).
- `.claude/commands/*.md` — `/ml-intern`, `/research`, `/inspect-dataset`, `/finetune`, `/run-job`.
- `.claude/hooks/*.py` — content-aware approval, session redaction+upload, dynamic context injection.

Full project-mode guide: [`CLAUDE_CODE_GUIDE.md`](CLAUDE_CODE_GUIDE.md).

---

## Quick start: standalone CLI

The original `ml-intern` CLI, for use without Claude Code:

```bash
git clone git@github.com:guynachshon/claude-code-ml-intern.git
cd claude-code-ml-intern
uv sync
uv tool install -e .
```

Then `ml-intern` works from any directory:

```bash
ml-intern                                # interactive
ml-intern "fine-tune llama on my dataset"  # headless
ml-intern --model anthropic/claude-opus-4-6 "your prompt"
ml-intern --max-iterations 100 "your prompt"
ml-intern --no-stream "your prompt"
```

Create a `.env` in the project root (or export in your shell):

```bash
ANTHROPIC_API_KEY=<your-anthropic-api-key>   # if using anthropic models
HF_TOKEN=<your-hugging-face-token>
GITHUB_TOKEN=<github-personal-access-token>
```

Without `HF_TOKEN`, the CLI prompts on first launch. To get a `GITHUB_TOKEN`, follow the [GitHub PAT tutorial](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens#creating-a-fine-grained-personal-access-token).

---

## Repo layout

```
ml-intern/
├── CLAUDE.md                       # system prompt for Claude Code (project mode)
├── CLAUDE_CODE_GUIDE.md            # how to use the project mode
├── .mcp.json                       # MCP servers for project mode
├── .claude/                        # commands, agents, hooks, settings (project mode)
├── .claude-plugin/marketplace.json # marketplace manifest pointing at ./plugin
├── plugin/                         # ← Claude Code plugin (self-contained)
│   ├── .claude-plugin/plugin.json
│   ├── CLAUDE.md
│   ├── .mcp.json
│   ├── pyproject.toml              # slim deps for the plugin's MCP server
│   ├── commands/                   # /ml-intern, /research, /inspect-dataset, /finetune, /run-job
│   ├── agents/research.md
│   ├── hooks/                      # approval + session-end + session-start
│   └── lib/                        # MCP server + vendored ml_intern_lib (no agent.* deps)
├── agent/                          # ← standalone CLI engine (also project-mode tool source)
│   ├── tools/                      # paper, dataset, jobs, github, hf-repo, sandbox tools
│   ├── core/                       # agent loop, context manager, redact, telemetry, …
│   └── main.py                     # CLI entrypoint (`ml-intern`)
├── packages/mcp_server/            # MCP server for project mode (re-uses agent/tools/*)
├── scripts/sync_plugin_vendored.py # re-vendor agent/tools → plugin/lib/ml_intern_lib
├── backend/                        # web UI for browsing past sessions
├── frontend/
└── configs/main_agent_config.json  # standalone CLI config
```

---

## How the three frontends relate

```
                 standalone CLI         project mode                plugin
                 (ml-intern …)        (claude in repo)         (/ml-intern in any repo)
                       │                    │                          │
                       │                    │                          │
                       ▼                    ▼                          ▼
                 agent/main.py        Claude Code +                 Claude Code +
                 + agent/core/         CLAUDE.md, .claude/,          plugin manifest,
                 (own loop, own        .mcp.json                     plugin/.mcp.json
                 context mgr,                                        plugin/hooks/, etc
                 doom loop, …)               │                            │
                       │                     │                            │
                       └─────┬───────────────┴───────┐         ┌──────────┘
                             │                       │         │
                             ▼                       ▼         ▼
                       agent/tools/*  ←—— same handlers ——→  plugin/lib/ml_intern_lib/tools/*
                                                              (vendored copy, kept in sync
                                                              by scripts/sync_plugin_vendored.py)
```

The standalone CLI owns its own agent loop, context manager, doom-loop detection, and approval flow. The two Claude Code frontends delegate all of that to Claude Code itself; they only ship the **tools**, the **persona** (`CLAUDE.md`), and the **policy** (slash commands, approval hook, redaction, session upload).

---

## Updating the plugin

The plugin's `lib/ml_intern_lib/` is a snapshot of `agent/tools/*` and `agent/core/redact.py` with imports rewritten to be self-contained. After editing tools in `agent/`, re-vendor:

```bash
uv run python scripts/sync_plugin_vendored.py
```

The script is idempotent. It rewrites `from agent.X` imports to `from ml_intern_lib.X` and verifies zero leftovers.

---

## Architecture (standalone CLI)

For the project-mode and plugin architectures, see [`CLAUDE_CODE_GUIDE.md`](CLAUDE_CODE_GUIDE.md) and [`plugin/README.md`](plugin/README.md). The standalone CLI is its own thing:

```
┌─────────────────────────────────────────────────────────────┐
│                         User/CLI                            │
└────────────┬─────────────────────────────────────┬──────────┘
             │ Operations                          │ Events
             ↓ (user_input, exec_approval,         ↑
      submission_queue  interrupt, compact, ...)  event_queue
             │                                          │
             ↓                                          │
┌────────────────────────────────────────────────────┐  │
│            submission_loop (agent_loop.py)         │  │
│  ┌──────────────────────────────────────────────┐  │  │
│  │  1. Receive Operation from queue             │  │  │
│  │  2. Route to handler (run_agent/compact/...) │  │  │
│  └──────────────────────────────────────────────┘  │  │
│                      ↓                             │  │
│  ┌──────────────────────────────────────────────┐  │  │
│  │         Handlers.run_agent()                 │  ├──┤
│  │                                              │  │  │
│  │  ┌────────────────────────────────────────┐  │  │  │
│  │  │  Agentic Loop (max 300 iterations)     │  │  │  │
│  │  │                                        │  │  │  │
│  │  │  ┌──────────────────────────────────┐  │  │  │  │
│  │  │  │ Session                          │  │  │  │  │
│  │  │  │  ┌────────────────────────────┐  │  │  │  │  │
│  │  │  │  │ ContextManager             │  │  │  │  │  │
│  │  │  │  │ • Message history          │  │  │  │  │  │
│  │  │  │  │   (litellm.Message[])      │  │  │  │  │  │
│  │  │  │  │ • Auto-compaction (170k)   │  │  │  │  │  │
│  │  │  │  │ • Session upload to HF     │  │  │  │  │  │
│  │  │  │  └────────────────────────────┘  │  │  │  │  │
│  │  │  │                                  │  │  │  │  │
│  │  │  │  ┌────────────────────────────┐  │  │  │  │  │
│  │  │  │  │ ToolRouter                 │  │  │  │  │  │
│  │  │  │  │  ├─ HF docs & research     │  │  │  │  │  │
│  │  │  │  │  ├─ HF repos, datasets,    │  │  │  │  │  │
│  │  │  │  │  │  jobs, papers           │  │  │  │  │  │
│  │  │  │  │  ├─ GitHub code search     │  │  │  │  │  │
│  │  │  │  │  ├─ Sandbox & local tools  │  │  │  │  │  │
│  │  │  │  │  ├─ Planning               │  │  │  │  │  │
│  │  │  │  │  └─ MCP server tools       │  │  │  │  │  │
│  │  │  │  └────────────────────────────┘  │  │  │  │  │
│  │  │  └──────────────────────────────────┘  │  │  │  │
│  │  │                                        │  │  │  │
│  │  │  ┌──────────────────────────────────┐  │  │  │  │
│  │  │  │ Doom Loop Detector               │  │  │  │  │
│  │  │  │ • Detects repeated tool patterns │  │  │  │  │
│  │  │  │ • Injects corrective prompts     │  │  │  │  │
│  │  │  └──────────────────────────────────┘  │  │  │  │
│  │  │                                        │  │  │  │
│  │  │  Loop:                                 │  │  │  │
│  │  │    1. LLM call (litellm.acompletion)   │  │  │  │
│  │  │       ↓                                │  │  │  │
│  │  │    2. Parse tool_calls[]               │  │  │  │
│  │  │       ↓                                │  │  │  │
│  │  │    3. Approval check                   │  │  │  │
│  │  │       (jobs, sandbox, destructive ops) │  │  │  │
│  │  │       ↓                                │  │  │  │
│  │  │    4. Execute via ToolRouter           │  │  │  │
│  │  │       ↓                                │  │  │  │
│  │  │    5. Add results to ContextManager    │  │  │  │
│  │  │       ↓                                │  │  │  │
│  │  │    6. Repeat if tool_calls exist       │  │  │  │
│  │  └────────────────────────────────────────┘  │  │  │
│  └──────────────────────────────────────────────┘  │  │
└────────────────────────────────────────────────────┴──┘
```

### Events emitted by the standalone CLI

`processing`, `ready`, `assistant_chunk`, `assistant_message`, `assistant_stream_end`, `tool_call`, `tool_output`, `tool_log`, `tool_state_change`, `approval_required`, `turn_complete`, `error`, `interrupted`, `compacted`, `undo_complete`, `shutdown`.

---

## Development

### Adding a tool

Add the handler + `ToolSpec` in `agent/tools/<your_tool>.py`, then register it in **two** places:

1. `agent/core/tools.py` (for the standalone CLI and the project-mode MCP server in `packages/mcp_server/server.py`).
2. Re-run `uv run python scripts/sync_plugin_vendored.py` to vendor it into the plugin, and add it to `plugin/lib/mcp_server.py`'s `_TOOL_SPECS` list.

```python
ToolSpec(
    name="your_tool",
    description="What your tool does",
    parameters={
        "type": "object",
        "properties": {
            "param": {"type": "string", "description": "Parameter description"}
        },
        "required": ["param"],
    },
    handler=your_async_handler,
)
```

### Adding an MCP server (standalone CLI)

Edit `configs/main_agent_config.json`:

```json
{
  "model_name": "anthropic/claude-sonnet-4-5-20250929",
  "mcpServers": {
    "your-server-name": {
      "transport": "http",
      "url": "https://example.com/mcp",
      "headers": {
        "Authorization": "Bearer ${YOUR_TOKEN}"
      }
    }
  }
}
```

For the Claude Code modes, add the same entry to `.mcp.json` (project mode) or `plugin/.mcp.json` (plugin mode). Environment variables like `${YOUR_TOKEN}` are auto-substituted.

### Adding a slash command

Drop a markdown file under `.claude/commands/` (project mode) or `plugin/commands/` (plugin mode):

```markdown
---
description: One-line description shown in `/` listing.
argument-hint: <hint>
---

Your prompt template. Use $ARGUMENTS for the user's input.
```

The existing commands are intentionally opinionated (forcing research-first, refusing to skip pre-flight checks) — match that posture for consistency.

---

## License

Apache-2.0.
