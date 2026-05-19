<p align="center">
  <img src="frontend/public/smolagents.webp" alt="smolagents logo" width="160" />
</p>

<p align="center">
    <a href="https://github.com/huggingface/ml-intern/blob/main/LICENSE"><img alt="License" src="https://img.shields.io/badge/License-Apache_2.0-blue.svg"></a>
    <a href="https://smolagents-ml-intern.hf.space/"><img alt="Website" src="https://img.shields.io/website/https/smolagents-ml-intern.hf.space.svg?down_color=red&down_message=offline&up_message=online"></a>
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

#### That's it. Now `ml-intern` works from any directory:

```bash
ml-intern
```

Create a `.env` file in the project root (or export these in your shell):

```bash
ANTHROPIC_API_KEY=<your-anthropic-api-key> # if using anthropic models
OPENAI_API_KEY=<your-openai-api-key> # if using openai models
LOCAL_LLM_BASE_URL=http://localhost:8000 # shared fallback for local model prefixes
LOCAL_LLM_API_KEY=<optional-local-api-key> # optional shared local API key
HF_TOKEN=<your-hugging-face-token>
GITHUB_TOKEN=<github-personal-access-token>
```
If no `HF_TOKEN` is set, the CLI will prompt you to paste one on first launch
unless you start on a local model. To get a GITHUB_TOKEN follow the tutorial
[here](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens#creating-a-fine-grained-personal-access-token).

### Usage

**Interactive mode** (start a chat session):

```bash
ml-intern
```

**Headless mode** (single prompt, auto-approve):

```bash
ml-intern "fine-tune llama on my dataset"
```

**Options:**

```bash
ml-intern --model anthropic/claude-opus-4-7 "your prompt"   # requires ANTHROPIC_API_KEY
ml-intern --model openai/gpt-5.5 "your prompt"              # requires OPENAI_API_KEY
ml-intern --model ollama/llama3.1:8b "your prompt"
ml-intern --model vllm/meta-llama/Llama-3.1-8B-Instruct "your prompt"
ml-intern --sandbox-tools "your prompt"                         # use HF Space sandbox tools
ml-intern --max-iterations 100 "your prompt"
ml-intern --no-stream "your prompt"
```

Run `ml-intern` then `/model` to see the full list of suggested model ids
(Claude, GPT, HF-router models like MiniMax, Kimi, GLM, DeepSeek, and local
model prefixes).

**Local models:**

Local model support uses OpenAI-compatible HTTP endpoints through LiteLLM. The
agent does not load model weights directly from disk; start your inference
server first, then select it with a provider-specific model prefix:

```bash
ml-intern --model ollama/llama3.1:8b "your prompt"
ml-intern --model vllm/meta-llama/Llama-3.1-8B-Instruct "your prompt"
```

Inside interactive mode, switch with `/model`:

```text
/model ollama/llama3.1:8b
/model lm_studio/google/gemma-3-4b
/model llamacpp/llama-3.1-8b-instruct
```

Supported local prefixes are `ollama/`, `vllm/`, `lm_studio/`, and
`llamacpp/`. Set `LOCAL_LLM_BASE_URL` and optional `LOCAL_LLM_API_KEY` to use
one shared local endpoint, or override a specific provider with its matching
`*_BASE_URL` / `*_API_KEY` variable, such as `OLLAMA_BASE_URL` or
`VLLM_API_KEY`. Provider-specific variables take precedence over the shared
local variables. Base URLs may include or omit `/v1`.

**CLI tool runtime:**

By default, the CLI runs `bash`, `read`, `write`, and `edit` on your local
filesystem. To use HF Space sandbox tools instead, including `sandbox_create`,
opt in with `--sandbox-tools`:

```bash
ml-intern --sandbox-tools "test this training script in a GPU sandbox"
ml-intern --model llamacpp/ggml-org/gemma-3-1b-it-GGUF --sandbox-tools
```

Sandbox tool runtime requires `HF_TOKEN`, even when the selected model is local,
because it creates private HF Spaces. You can also make sandbox tools your CLI
default in `~/.config/ml-intern/cli_agent_config.json`:

```json
{ "tool_runtime": "sandbox" }
```

Use the default local runtime when you want tools to inspect or edit files in
your checkout. Use sandbox runtime when you want the agent to create or replace
an HF Space sandbox, test code remotely, or request GPU sandbox hardware before
launching larger HF Jobs.

## Sharing Traces

Every session is auto-uploaded to your **own private Hugging Face dataset**
in [Claude Code JSONL format](https://huggingface.co/changelog/agent-trace-viewer),
which the HF Agent Trace Viewer auto-detects so you can browse turns, tool
calls, and model responses directly on the Hub.

By default the dataset is named `{your-hf-username}/ml-intern-sessions` and is
**created private**. You can flip it to public from inside the CLI:

```bash
/share-traces            # show current visibility + dataset URL
/share-traces public     # publish (anyone can view)
/share-traces private    # lock it back down
```

You can also flip visibility from the dataset page on huggingface.co — the
agent honours whatever you set there for subsequent uploads.

To opt out entirely, set in your CLI config (e.g. `configs/cli_agent_config.json`
or `~/.config/ml-intern/cli_agent_config.json`):

```json
{ "share_traces": false }
```

To override the destination repo, set:

```json
{ "personal_trace_repo_template": "{hf_user}/my-custom-traces" }
```

The shared `smolagents/ml-intern-sessions` dataset is unrelated and only
receives anonymized telemetry rows used by the backend KPI scheduler.

## Supported Gateways

ML Intern currently supports one-way notification gateways from CLI sessions.
These gateways send out-of-band status updates; they do not accept inbound chat
messages.

### Slack

Slack notifications use the Slack Web API to post messages when the agent needs
approval, hits an error, or completes a turn. Create a Slack app with a bot token
that has `chat:write`, invite the bot to the target channel, then set:

```bash
SLACK_BOT_TOKEN=xoxb-...
SLACK_CHANNEL_ID=C...
```

The CLI automatically creates a `slack.default` destination when both variables
are present. Optional environment variables for the env-only default:

```bash
ML_INTERN_SLACK_NOTIFICATIONS=false
ML_INTERN_SLACK_DESTINATION=slack.ops
ML_INTERN_SLACK_AUTO_EVENTS=approval_required,error,turn_complete
ML_INTERN_SLACK_ALLOW_AGENT_TOOL=true
ML_INTERN_SLACK_ALLOW_AUTO_EVENTS=true
```

For a persistent user-level config, put overrides in
`~/.config/ml-intern/cli_agent_config.json` or point `ML_INTERN_CLI_CONFIG` at a
JSON file:

```json
{
  "messaging": {
    "enabled": true,
    "auto_event_types": ["approval_required", "error", "turn_complete"],
    "destinations": {
      "slack.ops": {
        "provider": "slack",
        "token": "${SLACK_BOT_TOKEN}",
        "channel": "${SLACK_CHANNEL_ID}",
        "allow_agent_tool": true,
        "allow_auto_events": true
      }
    }
  }
}
```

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

### Pre-commit checks

Run Ruff before every commit:

```bash
uv run ruff check .
uv run ruff format --check .
```

If the format check fails, run `uv run ruff format .` and re-run the checks
before committing.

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

Edit `configs/cli_agent_config.json` for CLI defaults, or
`configs/frontend_agent_config.json` for web-session defaults:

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

## Cite ml-intern

If you use `ml-intern` in your work, please cite it:

```bibtex
@Misc{ml-intern,
  title =        {ml-intern: an agent that autonomously researches, writes, and ships good quality ML related code using the Hugging Face ecosystem},
  author =       {Aksel Joonas Reedi, Henri Bonamy, Yoan Di Cosmo, Leandro von Werra, Lewis Tunstall},
  howpublished = {\url{https://github.com/huggingface/ml-intern}},
  year =         {2026}
}
```

---

## License

Apache-2.0.
