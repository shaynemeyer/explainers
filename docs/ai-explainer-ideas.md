# AI explainer ideas

Backlog for the AI topics added in `78afcce`. Nothing here is written yet. Sources are the products' own doc indexes ([Claude Code](https://code.claude.com/docs/llms.txt), [Kiro](https://kiro.dev/docs/)), read on 2026-12-05; only page titles were read unless noted.

## Topics

```text
AI
├─ Generative AI       ai/generative-ai
│  ├─ Agents           ai/generative-ai/agents
│  └─ Models           ai/generative-ai/models
└─ Agent harnesses     ai/agent-harnesses
   ├─ Claude Code      ai/agent-harnesses/claude-code
   └─ Kiro             ai/agent-harnesses/kiro
```

AWS AI services live under `cloud/aws/bedrock` (TAXONOMY.md rule 2) and cross-list into `ai/...` with `also_in`.

## Ideas

| # | Explainer | Home | Main sources |
| --- | --- | --- | --- |
| 1 | What an agent harness does: loop, tools, permissions, sandbox, context | `ai/agent-harnesses` | [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works.md), [How Kiro works](https://kiro.dev/docs/how-kiro-works.md) |
| 2 | Claude Code and Kiro side by side | `ai/agent-harnesses` | Both doc sets. Equivalences (CLAUDE.md vs steering, subagents vs custom agents, plugins vs powers) are unverified |
| 3 | How Claude Code remembers your project (this repo's `CLAUDE.md` -> `@AGENTS.md` as the example) | `.../claude-code` | [memory.md](https://code.claude.com/docs/en/memory.md) |
| 4 | Skills, hooks, subagents, MCP or plugins: which to use when | `.../claude-code` | [features-overview.md](https://code.claude.com/docs/en/features-overview.md) |
| 5 | Spec-driven development in Kiro | `.../kiro` | [Specs](https://kiro.dev/docs/specs.md) |
| 6 | Steering and hooks in Kiro | `.../kiro` | [Steering](https://kiro.dev/docs/steering.md), [Hooks](https://kiro.dev/docs/hooks.md) |
| 7 | Claude Code on Amazon Bedrock | `cloud/aws/bedrock`, also_in `.../claude-code` | [amazon-bedrock.md](https://code.claude.com/docs/en/amazon-bedrock.md) |
| 8 | MCP explained | `ai/generative-ai/agents` | Spec at modelcontextprotocol.io (not yet checked) |
| 9 | Context windows and prompt caching | `ai/generative-ai/models` | [context-window.md](https://code.claude.com/docs/en/context-window.md), [prompt-caching.md](https://code.claude.com/docs/en/prompt-caching.md) |
| 10 | Securing Claude Code: guardrails with hooks | `.../claude-code` | See below |
| 11 | Securing Kiro: guardrails with hooks | `.../kiro` | See below |

Suggested series "Agent harnesses": 1 -> 8 -> 3 -> 5, with 7 as the AWS link. The old idea "permissions, modes and the sandbox" is folded into 10.

## Securing with hooks (ideas 10 and 11)

Angle: use hooks to enforce permissions and set guardrails. Both pages share one outline and link to each other with `related`. Tag `security` already exists.

What the hook docs say ([Claude Code hooks](https://code.claude.com/docs/en/hooks.md), [Kiro hook types](https://kiro.dev/docs/hooks/types.md)), read 2026-12-05:

| | Claude Code | Kiro |
| --- | --- | --- |
| Hook before each tool call | `PreToolUse`: "Can block it" | Pre Tool Use: "Can validate and block tool usage" |
| How to block | Exit 2, or JSON `permissionDecision: "deny"` | Exit 2, or JSON `permissionDecision: "deny"` (CLI 3.4.0+) |
| Choosing tools | `matcher` | `matcher`: categories (`shell`, `write`), `@mcp`, `@<server>/<tool>`, or regex |
| If the hook fails | Action proceeds ("non-blocking error"); `onFailure: "block"` makes it fail closed (v2.1.295+) | Action proceeds: any exit other than 2 warns and allows. No fail-closed option found |
| Hooks vs permission rules | Unverified | `allow` "cannot override a policy `deny`" |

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

- Is Kiro installed for hands-on testing? If not, the Kiro page must say its hooks were not run. Claude Code is installed.
- Tag vocabulary has no AI tags yet. Add a few (for example `mcp`, `llm`) to `src/taxonomy.json` before the first explainer.
- Deferred: claim-by-claim source audit of Quadlet, Deploying with Podman, Secrets in Podman and Compose on Podman. Links, contrast and citations already pass (checked 2026-12-05).
