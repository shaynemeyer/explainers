# AI explainer ideas

Backlog for the AI topics added in `78afcce` (plus `antigravity` and `perplexity` added 2026-12-06). Ideas marked **Done** are published; the rest are not written yet. Sources are the products' own doc indexes ([Claude Code](https://code.claude.com/docs/llms.txt), [Kiro](https://kiro.dev/docs/), read on 2026-12-05; [Google Antigravity](https://antigravity.google/llms.txt) and [Perplexity](https://docs.perplexity.ai/llms.txt), noted on 2026-12-06); only page titles were read unless noted.

## Topics

```text
AI
├─ Generative AI       ai/generative-ai
│  ├─ Agents           ai/generative-ai/agents
│  └─ Models           ai/generative-ai/models
└─ Agent harnesses     ai/agent-harnesses
   ├─ Claude Code      ai/agent-harnesses/claude-code
   ├─ Kiro             ai/agent-harnesses/kiro
   ├─ Google Antigravity ai/agent-harnesses/antigravity
   └─ Perplexity       ai/agent-harnesses/perplexity
```

AWS AI services live under `cloud/aws/bedrock` (TAXONOMY.md rule 2) and cross-list into `ai/...` with `also_in`.

## Ideas

| # | Explainer | Home | Main sources |
| --- | --- | --- | --- |
| 1 | **Done** (`what-an-agent-harness-does`, series part 1). What an agent harness does: loop, tools, permissions, sandbox, context | `ai/agent-harnesses` | [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works.md), [How Kiro works](https://kiro.dev/docs/how-kiro-works.md) |
| 2 | **Done** (`claude-code-and-kiro-side-by-side`, part 1 of Engineering the harness). Claude Code and Kiro side by side | `ai/agent-harnesses` | Both doc sets and Böckeler's article (read 2026-12-06). Pairings are ours; skill and plugin compatibility still unverified. Docs only: neither tool run |
| 3 | **Done** (`how-claude-code-remembers`, series part 3). How Claude Code remembers your project (this repo's `CLAUDE.md` -> `@AGENTS.md` as the example) | `.../claude-code` | [memory.md](https://code.claude.com/docs/en/memory.md) (read 2026-12-06), checked with an `InstructionsLoaded` hook on Claude Code 2.1.337 |
| 4 | **Merged into 12** (2026-12-06). Skills, hooks, subagents, MCP or plugins: which to use when | `.../claude-code` | [features-overview.md](https://code.claude.com/docs/en/features-overview.md) |
| 5 | **Done** (`spec-driven-development-in-kiro`, series part 4). Spec-driven development in Kiro | `.../kiro` | [Specs](https://kiro.dev/docs/specs.md) and its subpages, plus the [EARS guide](https://alistairmavin.com/ears/) (read 2026-12-06). Docs only: Kiro not run |
| 6 | Steering and hooks in Kiro | `.../kiro` | [Steering](https://kiro.dev/docs/steering.md), [Hooks](https://kiro.dev/docs/hooks.md) |
| 7 | Claude Code on Amazon Bedrock | `cloud/aws/bedrock`, also_in `.../claude-code` | [amazon-bedrock.md](https://code.claude.com/docs/en/amazon-bedrock.md) |
| 8 | **Done** (`mcp-explained`, series part 2). MCP explained | `ai/generative-ai/agents` | [MCP spec 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28) (read 2026-12-06) |
| 9 | **Done** (`context-windows-and-prompt-caching`, unlocks `ai/generative-ai/models`). Context windows and prompt caching (8 visuals: prefix bars, request anatomy, Lost in the Middle U-curve & `n²` context rot, 20-block lookback, invalidation cascade, live measurements, pricing multipliers & TTL rules, compaction decision tree, plus "What you should do"). Measured live in Claude Code 2.1.337: 99.4% cache hit on `--resume` ($0.00163, 21× less than Turn 1), 42× costlier on model switch to Opus ($0.06915), and +54% cold-write premium for 1h vs. `FORCE_PROMPT_CACHING_5M=1` ($0.00708 vs. $0.00459) | `ai/generative-ai/models`, also_in `ai/agent-harnesses`, `.../claude-code` | [Claude API context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows), [Claude API prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), [context-window.md](https://code.claude.com/docs/en/context-window.md), [prompt-caching.md](https://code.claude.com/docs/en/prompt-caching.md), [model-config.md](https://code.claude.com/docs/en/model-config.md), [Lost in the Middle (Liu et al.)](https://arxiv.org/abs/2307.03172), [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) (all read 2026-12-06) |
| 10 | **Done** (`securing-claude-code-with-hooks`, part 6 of Engineering the harness). Securing Claude Code: guardrails with hooks. Tested live in Claude Code 2.1.337 (`claude-sonnet-5-5`): missing hook fails open by default and fails closed with `onFailure: "block"`, `permissions.deny` beats hook `"allow"`, hook exit 2 beats `--allowedTools`, `Edit\|Write` receives absolute `file_path`, `if: "Bash(rm *)"` skips non-matching commands, and `--settings '{"disableAllHooks": true}'` bypasses project hooks. Still to check: managed settings delivery (`allowManagedHooksOnly`), HTTP/MCP/prompt/agent hooks, `ConfigChange`, Windows/PowerShell, Linux/bubblewrap | `.../claude-code`, also_in `ai/agent-harnesses` | [hooks.md](https://code.claude.com/docs/en/hooks.md), [hooks-guide.md](https://code.claude.com/docs/en/hooks-guide.md), [permissions.md](https://code.claude.com/docs/en/permissions.md), [permission-modes.md](https://code.claude.com/docs/en/permission-modes.md), [sandboxing.md](https://code.claude.com/docs/en/sandboxing.md), [managed-settings.md](https://code.claude.com/docs/en/managed-settings.md), [security.md](https://code.claude.com/docs/en/security.md), [plugins/security.md](https://code.claude.com/docs/en/plugins/security.md) (all read 2026-12-06) |
| 11 | Securing Kiro: guardrails with hooks | `.../kiro` | See below |
| 12 | **Done** (`the-layers-of-an-agent-harness`, part 2 of Engineering the harness). Context cost measured in Claude Code 2.1.337 (Haiku); Kiro from docs only. The layers of an agent harness: always-on, on-demand, isolated, event-driven, external, packaged. Context cost per layer, both tools. Absorbs idea 4 | `ai/agent-harnesses` | [features-overview.md](https://code.claude.com/docs/en/features-overview.md) (read 2026-12-06), [Kiro steering](https://kiro.dev/docs/steering.md) |
| 13 | **Done** (`one-set-of-instructions-for-both-tools`, part 3 of Engineering the harness). CLAUDE.md, AGENTS.md and Kiro steering: one set of instructions for both tools, with this repo as the example. Claude Code side tested on 2.1.337 (Haiku); Kiro from docs only. Still to check in Kiro: AGENTS.md pickup, an extra `paths:` key in steering frontmatter, `@` imports | `ai/agent-harnesses` | [memory.md](https://code.claude.com/docs/en/memory.md), [Kiro steering](https://kiro.dev/docs/steering.md), [agents.md](https://agents.md/) (all read 2026-12-06) |
| 14 | **Done** (`skills-in-claude-code-and-kiro`, part 4 of Engineering the harness). Skills in Claude Code and Kiro: both follow the Agent Skills spec (`SKILL.md`). Claude Code side tested on 2.1.337 (Haiku): `.agents/skills/` ignored, per-skill and whole-directory symlinks work, `disable-model-invocation: true` hides startup cost. Kiro from docs only. Still to check in Kiro: extra Claude-only frontmatter keys, `.agents/skills/` in Kiro IDE, symlink following, `$` positional argument indexing in CLI | `ai/agent-harnesses` | [skills.md](https://code.claude.com/docs/en/skills.md), [Kiro skills](https://kiro.dev/docs/skills.md), [Agent Skills spec](https://agentskills.io/specification) (all read 2026-12-06) |
| 15 | **Done** (`subagents-in-claude-code-and-kiro`, part 5 of Engineering the harness). Subagents and custom agents in both: context isolation and what it costs. Claude Code side tested on 2.1.337 (Haiku): `.kiro/agents/` ignored, +56 tokens idle listing (description only), delegating a 36.8 KB log kept main context 72.5% smaller (7,468 vs. 27,198) while raising total input tokens 38% (46,057 vs. 33,386) and using 5m vs. 1h cache writes, Kiro frontmatter keys warned under `--debug-file`. Kiro from docs only. Still to check: `omitClaudeMd: true` in Claude Code (hit 5-hour Haiku rate limit), `/subtask` forks, and Kiro's doc conflict on custom-agent steering/skills inheritance (`chat.disableInheritingDefaultResources`) | `ai/agent-harnesses` | [sub-agents.md](https://code.claude.com/docs/en/sub-agents.md), [prompt-caching.md](https://code.claude.com/docs/en/prompt-caching.md), [Kiro custom agents](https://kiro.dev/docs/custom-agents.md), [Kiro sub-agents](https://kiro.dev/docs/custom-agents/subagents.md), [Kiro config reference](https://kiro.dev/docs/custom-agents/configuration-reference.md) (all read 2026-12-06) |
| 16 | Packaging and sharing a setup: Claude Code plugins and Kiro powers | `ai/agent-harnesses` | [plugins overview](https://code.claude.com/docs/en/plugins/overview.md), [Kiro powers](https://kiro.dev/docs/powers.md) |
| 17 | Kiro specs, and the nearest Claude Code workflow (counterpart not yet identified) | `.../kiro`, also_in `.../claude-code` | [Kiro specs](https://kiro.dev/docs/specs.md) |
| 18 | Extensions that lower token spend: moving always-on context to on-demand | `ai/agent-harnesses` | features-overview.md "Context cost by feature"; measured with observability idea 18 (`docs/observability-explainer-ideas.md`) |
| 19 | Capstone: this repo's "new explainer" workflow as a skill plus a hook, built in both tools | `ai/agent-harnesses` | Hands-on, both tools |
| 20 | MCP in Claude Desktop: local servers, connectors and approvals. Outside the harness series; `related` to `mcp-explained`. Desktop extensions and connectors not yet read | `ai/generative-ai/agents` | [Connect to local MCP servers](https://modelcontextprotocol.io/docs/2026-07-28/develop/connect-local-servers.md), [Connect to remote MCP servers](https://modelcontextprotocol.io/docs/2026-07-28/develop/connect-remote-servers.md). Checked 2026-12-06: Desktop 18.35363.2 connected to a stdio server with the legacy `initialize` handshake (2025-11-25), not `server/discover` |
| 21 | **Done** (`how-google-antigravity-works`, unlocks `ai/agent-harnesses/antigravity`). How Google Antigravity works: surfaces (App, CLI, IDE extensions + standalone IDE, Python SDK), unified `action(target)` permissions (`Deny > Ask > Allow`, shell prefix vs. exact-match fallback, URL wall), App presets vs. CLI modes, and OS-native terminal sandbox (10 visuals: 7 SVGs + 3 Mermaid). Verified live in Antigravity CLI `1.5.25` on Apple Silicon macOS 27.2.1: `--sandbox` allowed `/tmp` write while blocking `~/.ssh` (`Operation not permitted`) and outbound `curl`, `permissions.deny` beat `permissions.allow`, and `echo hello && echo world` prefix-matched while `echo $(whoami)` dropped to Ask and auto-denied in headless mode. App UI, IDE extensions, Python SDK, Linux namespaces, Windows AppContainer, Remote Agents, and enterprise `unsandboxed` rules cited from docs only | `.../antigravity`, also_in `ai/agent-harnesses` | [Choose your Antigravity](https://antigravity.google/docs/overview), [Get started](https://antigravity.google/docs/getting-started), [Features](https://antigravity.google/docs/features), [Permissions](https://antigravity.google/docs/permissions), [Terminal sandbox](https://antigravity.google/docs/sandbox), [Agent settings](https://antigravity.google/docs/agent-settings), [CLI modes](https://antigravity.google/docs/cli/modes), [IDE extensions](https://antigravity.google/docs/ide/extensions), [SDK overview](https://antigravity.google/docs/sdk/overview), [Customization discovery](https://antigravity.google/docs/customization-discovery), [CLI reference](https://antigravity.google/docs/cli/reference) (all read 2026-12-06) |
| 22 | **Done** (`customizing-antigravity`). Customizing Antigravity: rules (`GEMINI.md`, `AGENTS.md`, `.agents/rules`), skills, hooks, MCP, custom agents, and plugins—plus upward-only traversal, 1-level scan depth, discovery manifests, and dual 20,000-token budgets (10 visuals: 7 SVGs + 3 Mermaid). Verified live in Antigravity CLI `1.5.25` on Apple Silicon macOS 27.2.1: upward walk vs. subfolder skip, `@[label](path)` frontmatter-stripped inlining, silent discard of camelCase `trigger: alwaysOn`, `rules.json`/`skills.json` `include_only` unlocking 2-level-deep items, `PreToolUse` `deny`/`overwrite`/fail-open crash, and `agy plugin validate` `.mcp.json` warning (`exit 0` vs. `--strict` `exit 1`). App UI, IDE extensions, Marketplace OAuth, Remote Agents, `manual` `@`-mentions, and 20,000-token eviction cited from docs only | `.../antigravity`, also_in `ai/agent-harnesses` | [Customization discovery](https://antigravity.google/docs/customization-discovery), [Rules](https://antigravity.google/docs/rules), [Agent skills](https://antigravity.google/docs/skills), [Hooks](https://antigravity.google/docs/hooks), [Plugins](https://antigravity.google/docs/plugins), [Build plugins](https://antigravity.google/docs/build-plugins), [MCP](https://antigravity.google/docs/mcp), [Marketplace](https://antigravity.google/docs/marketplace), [Custom subagents](https://antigravity.google/docs/subagents) (all read 2026-12-06) |
| 23 | Securing Antigravity: permissions, terminal sandbox and guardrail hooks (`related` to ideas 10 and 11) | `.../antigravity` | [Permissions](https://antigravity.google/docs/permissions.md), [Terminal Sandbox](https://antigravity.google/docs/sandbox.md), [Hooks](https://antigravity.google/docs/hooks.md) (not yet fetched) |
| 24 | Sharing instructions, skills and MCP across Claude Code, Kiro and Antigravity | `ai/agent-harnesses`, also_in `.../antigravity`, `.../claude-code`, `.../kiro` | Builds on 13, 14 and 22; `AGENTS.md` and `.agents/skills` compatibility across Claude Code and Antigravity can be tested locally |
| 25 | How Perplexity Computer works: cloud-hosted sandboxes, multi-model orchestration and connectors | `.../perplexity` | [Perplexity docs index](https://docs.perplexity.ai/llms.txt) (not yet fetched) |
| 26 | Connecting Claude Code to Perplexity Computer over MCP | `.../perplexity`, also_in `.../claude-code`, `ai/generative-ai/agents` | [Perplexity docs index](https://docs.perplexity.ai/llms.txt) (not yet fetched); `related` to `mcp-explained` |
| 27 | Securing MCP: adding authentication to MCP servers (OAuth 2.1, Protected Resource Metadata, authorization server discovery, client registration, token validation, and common pitfalls like confused deputy / token passthrough; `related` to `mcp-explained` and idea 10) | `ai/generative-ai/agents` | [MCP Authorization 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/index.md), [Authorization Server Discovery](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/authorization-server-discovery.md), [Client Registration](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/client-registration.md), [Authorization Security Considerations](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations.md), [Understanding Authorization in MCP](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/authorization.md), [Security Best Practices](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices.md) (not yet fetched) |

Suggested series:

- **Agent harnesses:** 1 -> 8 -> 3 -> 5, with 7 as the AWS link.
- **Engineering the harness for your team (Claude Code and Kiro):** idea 2 becomes the series hub, built on the builder vs user harness split. 12 (guides and sensors, context cost) -> 13 -> 14 -> 15 -> 10 and 11 -> 16 -> 17 -> 18 -> 19, ending with observability idea 18 to measure the result.

Thesis for the side-by-side series: engineering the harness to suit your team gets more value from each token and from each developer hour. Frame it with [Harness engineering for coding agent users](https://martinfowler.com/articles/harness-engineering.html) (Birgitta Böckeler, 2026-04-02, read 2026-12-06):

- A harness is "everything in an AI agent except the model itself." The vendor ships the builder harness; the team builds the user (outer) harness. This series is about the user harness.
- Organize features by role, not by product name: guides steer before the agent acts (CLAUDE.md, AGENTS.md, steering, skills); sensors check afterward (hooks running tests and linters, review subagents). Both tools fit this frame, so the comparison stays fair.
- The article says a good outer harness brings "fewer wasted tokens" but gives no measurements. Claude Code's context cost table gives the mechanism, not the size of the effect. So the series must measure it: observability idea 18 (`docs/observability-explainer-ideas.md`) is the proof page, not a side link. Until measured, savings claims are marked as expected, not shown.
- Not "skills, agents and hooks are always best": each layer has a different job, and Claude Code's suggested order starts with CLAUDE.md. Two caveats every page keeps: hooks fail open, so permissions and the sandbox come first; and the tools don't map one to one, so show the gaps.
- Not used: a blog claim that a custom harness beats Claude Code's on a benchmark (secondhand, unverified).

## Securing with hooks (ideas 10 and 11)

Angle: use hooks to enforce permissions and set guardrails. Both pages share one outline and link to each other with `related`. Tag `security` already exists.

What the hook docs say ([Claude Code hooks](https://code.claude.com/docs/en/hooks.md), [Kiro hook types](https://kiro.dev/docs/hooks/types.md)), read 2026-12-05:

| | Claude Code | Kiro |
| --- | --- | --- |
| Hook before each tool call | `PreToolUse`: "Can block it" | Pre Tool Use: "Can validate and block tool usage" |
| How to block | Exit 2, or JSON `permissionDecision: "deny"` | Exit 2, or JSON `permissionDecision: "deny"` (CLI 3.4.0+) |
| Choosing tools | `matcher` | `matcher`: categories (`shell`, `write`), `@mcp`, `@<server>/<tool>`, or regex |
| If the hook fails | Action proceeds ("non-blocking error"); `onFailure: "block"` makes it fail closed (v2.1.295+) | Action proceeds: any exit other than 2 warns and allows. No fail-closed option found |
| Hooks vs permission rules | Verified (docs + live 2.1.337): `deny`/`ask` rules beat hook `"allow"`; hook exit 2 / `"deny"` beats `allow` rules | `allow` "cannot override a policy `deny`" |

Key point for both: guardrail hooks fail open by default.

Other security pages to read:

- Claude Code: [security](https://code.claude.com/docs/en/security.md), [permissions](https://code.claude.com/docs/en/permissions.md), [permission modes](https://code.claude.com/docs/en/permission-modes.md), [sandboxing](https://code.claude.com/docs/en/sandboxing.md), [managed settings](https://code.claude.com/docs/en/managed-settings.md), [plugin security](https://code.claude.com/docs/en/plugins/security.md)
- Kiro: [permissions](https://kiro.dev/docs/permissions.md), [sandbox](https://kiro.dev/docs/sandbox.md), [MCP security](https://kiro.dev/docs/mcp/security.md), [kiroignore](https://kiro.dev/docs/kiroignore.md), [cloud sessions in a VPC](https://kiro.dev/docs/cloud-sessions/vpc.md)

Outline:

1. Where hooks run in the agent loop (diagram)
2. Permissions first: what built-in rules already cover
3. A hook that blocks dangerous shell commands
4. Guarding MCP tools and file writes with matchers
5. Failing closed, or why you can't (Kiro)
6. Rolling out to a team: project hooks vs managed or organization settings
7. Testing that the guardrail fires

## Open questions

- Testing: Claude Code 2.1.337 and Antigravity CLI (`agy`) 1.5.25 are installed on the writing machine; Kiro is not. Kiro is installed on the editor's work machine, so Kiro claims are validated there and the reference says which machine, Kiro version and OS. Until then, Kiro behavior is cited from docs only.
- Kiro checks to run on the work machine: hook STDIN fields (does any trigger carry usage?), skill file format compared with Claude Code's, steering inclusion modes, AGENTS.md pickup, and whether a `PreToolUse` hook that crashes lets the tool run.
- Tag vocabulary has no AI tags yet. Add a few (for example `mcp`, `llm`) to `src/taxonomy.json` before the first explainer.
- Deferred: claim-by-claim source audit of Quadlet, Deploying with Podman, Secrets in Podman and Compose on Podman. Links, contrast and citations already pass (checked 2026-12-05).
