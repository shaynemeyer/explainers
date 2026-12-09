# Observability explainer ideas

Backlog for open source, self-hostable observability tools. Ideas marked **Done** are published; the rest are not written yet. Licenses were read from each repo with `gh api repos/<repo>` on 2026-12-06.

## Projects and licenses

| Project | Repo | License | Notes |
| --- | --- | --- | --- |
| OpenTelemetry Collector | open-telemetry/opentelemetry-collector | Apache-2.0 | |
| Prometheus | prometheus/prometheus | Apache-2.0 | |
| Grafana | grafana/grafana | AGPL-3.0 | |
| Loki | grafana/loki | AGPL-3.0 | |
| Tempo | grafana/tempo | AGPL-3.0 | Added after the first list |
| Alertmanager | prometheus/alertmanager | Apache-2.0 | Added after the first list |
| OpenSearch | opensearch-project/OpenSearch | Apache-2.0 | |
| OpenObserve | openobserve/openobserve | AGPL-3.0 | Repo also has an enterprise build config (`Cross.ent.toml`); OSS vs enterprise split not yet checked |
| Uptime Kuma | louislam/uptime-kuma | MIT | |
| Langfuse | langfuse/langfuse | MIT, except `ee/` dirs | Open core: code under `ee/` uses `ee/LICENSE`. Copyright line reads "ClickHouse, Inc." |
| Opik | comet-ml/opik | Apache-2.0 | |

### Candidates not on the original list

Same check, same date. Tempo and Alertmanager moved to the table above; Pyroscope, Mimir, Thanos, VictoriaMetrics, Alloy, Fluent Bit and Vector now have ideas 19 to 21 below. The rest are not yet chosen.

| Gap it fills | Project | Repo | License |
| --- | --- | --- | --- |
| Trace storage (alternative to Tempo) | Jaeger | jaegertracing/jaeger | Apache-2.0 |
| Long-term metrics | Grafana Mimir | grafana/mimir | AGPL-3.0 |
| Long-term metrics | Thanos | thanos-io/thanos | Apache-2.0 |
| Long-term metrics | VictoriaMetrics | VictoriaMetrics/VictoriaMetrics | Apache-2.0 |
| Collection agent | Grafana Alloy | grafana/alloy | Apache-2.0 |
| Log shipping | Fluent Bit | fluent/fluent-bit | Apache-2.0 |
| Log shipping | Vector | vectordotdev/vector | MPL-2.0 |
| Profiling | Grafana Pyroscope | grafana/pyroscope | AGPL-3.0 |
| All-in-one, OTel-native | SigNoz | SigNoz/signoz | MIT, except `ee/` and `cmd/enterprise/` |
| All-in-one, OTel-native | HyperDX | hyperdxio/hyperdx | MIT |
| Uptime checks as config | Gatus | TwiN/gatus | Apache-2.0 |
| Host monitoring | Netdata | netdata/netdata | GPL-3.0 |
| LLM observability | OpenLIT | openlit/openlit | Apache-2.0 |
| LLM observability | Helicone | Helicone/helicone | Apache-2.0 |

Excluded: Arize Phoenix (Arize-ai/phoenix) is Elastic License 2.0, which is source-available, not open source.

## Topics

Both topics and all five tags below are in `src/taxonomy.json`; `infrastructure/observability` went live with idea 1 (`metrics-logs-and-traces`).

```text
Infrastructure
└─ Observability            infrastructure/observability   (live)
AI
└─ Generative AI
   └─ LLM observability     ai/generative-ai/llm-observability   (in taxonomy, empty)
```

Tags in `src/taxonomy.json`: `observability`, `metrics`, `logging`, `tracing`, `self-hosted` (all live), alongside `compose`, `systemd`, `licensing`, `beginner`, `deep-dive`.

## Ideas

| # | Explainer | Home | Main sources |
| --- | --- | --- | --- |
| 1 | **Done** (`metrics-logs-and-traces`, unlocks `infrastructure/observability`). Metrics, logs and traces: what each signal is and which tool stores which (9 visuals: 5 SVGs + 4 Mermaid). Docs and GitHub API license check only | `infrastructure/observability` | [OTel: Signals](https://opentelemetry.io/docs/concepts/signals/), [W3C Trace Context](https://www.w3.org/TR/trace-context/), [Prometheus](https://prometheus.io/docs/concepts/data_model/), [Loki](https://grafana.com/docs/loki/latest/get-started/overview/), [Tempo](https://grafana.com/docs/tempo/latest/), [OpenSearch](https://docs.opensearch.org/latest/about/), [OpenObserve](https://openobserve.ai/docs/architecture/), [Uptime Kuma](https://github.com/louislam/uptime-kuma) (all read 2026-12-07) |
| 2 | **Done** (`opentelemetry-sdks-otlp-collector`). OpenTelemetry explained: SDKs, OTLP and the Collector (8 visuals: 3 SVGs + 5 Mermaid). Local run: Collector contrib v0.166.0 in Podman 6.2.0 on macOS arm64, spans via curl (OTLP/HTTP JSON) and telemetrygen (gRPC) | `infrastructure/observability` | [OTel components](https://opentelemetry.io/docs/concepts/components/), [OTel spec](https://opentelemetry.io/docs/specs/otel/), [OTLP 1.12.0](https://opentelemetry.io/docs/specs/otlp/), [SDK config](https://opentelemetry.io/docs/languages/sdk-configuration/), [Collector](https://opentelemetry.io/docs/collector/), [batching migration](https://opentelemetry.io/blog/2026/collector-batching-migration/) (all read 2026-12-07) |
| 3 | **Done** (`prometheus-explained`, series part 3). Prometheus: the pull model, scraping, PromQL and alerting rules (11 visuals: 7 SVGs + 4 Mermaid). Local run: Prometheus & `promtool` 3.16.0 in Podman 6.2.0 on macOS arm64 (`promtool check`/`test rules`, live `/metrics`, `/api/v1/query`, and OTLP receiver) | `infrastructure/observability` | [Overview](https://prometheus.io/docs/introduction/overview/), [Configuration](https://prometheus.io/docs/prometheus/latest/configuration/configuration/), [Storage](https://prometheus.io/docs/prometheus/latest/storage/), [PromQL](https://prometheus.io/docs/prometheus/latest/querying/basics/), [Alerting rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/), [OTel guide](https://prometheus.io/docs/guides/opentelemetry/), [3.0 migration](https://prometheus.io/docs/prometheus/latest/migration/) (all read 2026-12-07) |
| 4 | **Done** (`loki-explained`, series part 5). Loki: logs indexed by labels, not by content (10 visuals: 6 SVGs + 4 Mermaid). Local run: Grafana Loki `3.7.11` in Podman 6.2.0 on macOS arm64 (`-verify-config` v12 vs. v13, `-list-targets`, native `/loki/api/v1/push` with structured metadata + `/otlp/v1/logs`, `/labels`, `/query_range` structured metadata + `json` + `pattern`, `/query` metric + `unwrap`, and `/flush` TSDB/chunks inspection) | `infrastructure/observability` | [Overview](https://grafana.com/docs/loki/latest/get-started/overview/), [Architecture](https://grafana.com/docs/loki/latest/get-started/architecture/), [Components](https://grafana.com/docs/loki/latest/get-started/components/), [Labels](https://grafana.com/docs/loki/latest/get-started/labels/), [Cardinality](https://grafana.com/docs/loki/latest/get-started/labels/cardinality/), [Structured metadata](https://grafana.com/docs/loki/latest/get-started/labels/structured-metadata/), [OTel](https://grafana.com/docs/loki/latest/send-data/otel/), [Promtail EOL](https://grafana.com/docs/loki/latest/send-data/promtail/), [Alloy](https://grafana.com/docs/loki/latest/send-data/alloy/), [TSDB](https://grafana.com/docs/loki/latest/operations/storage/tsdb/), [WAL](https://grafana.com/docs/loki/latest/operations/storage/wal/), [Retention](https://grafana.com/docs/loki/latest/operations/storage/retention/), [Bloom filters](https://grafana.com/docs/loki/latest/operations/bloom-filters/), [LogQL](https://grafana.com/docs/loki/latest/query/log_queries/), [Metric queries](https://grafana.com/docs/loki/latest/query/metric_queries/), [Alerting](https://grafana.com/docs/loki/latest/alert/), [Deployment modes](https://grafana.com/docs/loki/latest/get-started/deployment-modes/), [HTTP API](https://grafana.com/docs/loki/latest/reference/loki-http-api/) (all read 2026-12-09) |
| 5 | **Done** (`grafana-explained`, series part 7). Grafana: one UI over many data sources (11 visuals: 7 SVGs + 4 Mermaid). Local run: Grafana OSS `v13.4.0` (`docker.io/grafana/grafana:latest`) in Podman 6.2.0 on macOS arm64 (`/api/health` & `/api/frontend/settings`, mounted YAML/JSON provisioning, `POST /api/ds/query` columnar Data Frame inspection, HTTP 400 `Cannot save provisioned dashboard` overwrite lock, live file-provisioned Grafana-managed alert rule evaluation to `Alerting`, `Viewer` service account `glsa_` token HTTP 200 query vs. HTTP 403 `datasources:create`, and SQLite `grafana.db` inspection confirming Grafana 13 Unified Storage `resource` table + `data_keys` envelope encryption DEK) | `infrastructure/observability` | [Grafana overview](https://grafana.com/docs/grafana/latest/), [Data sources](https://grafana.com/docs/grafana/latest/datasources/), [Data frames](https://grafana.com/developers/plugin-tools/key-concepts/data-frames), [Backend plugins](https://grafana.com/developers/plugin-tools/key-concepts/backend-plugins), [Dashboards](https://grafana.com/docs/grafana/latest/visualizations/dashboards/), [Query & transform](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/query-transform-data/), [Variables](https://grafana.com/docs/grafana/latest/visualizations/dashboards/variables/), [Explore](https://grafana.com/docs/grafana/latest/visualizations/explore/), [Drilldown](https://grafana.com/docs/grafana/latest/visualizations/simplified-exploration/metrics/), [Correlations](https://grafana.com/docs/grafana/latest/administration/correlations/), [Alerting](https://grafana.com/docs/grafana/latest/alerting/), [Queries & conditions](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rules/queries-conditions/), [Rule evaluation](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rule-evaluation/), [Data source-managed rules](https://grafana.com/docs/grafana/latest/alerting/alerting-rules/create-data-source-managed-rule/), [Alertmanagers](https://grafana.com/docs/grafana/latest/alerting/set-up/configure-alertmanager/), [Provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/), [As code](https://grafana.com/docs/grafana/latest/as-code/), [Git Sync](https://grafana.com/docs/grafana/latest/as-code/git-sync/), [Roles & permissions](https://grafana.com/docs/grafana/latest/administration/roles-and-permissions/), [Service accounts](https://grafana.com/docs/grafana/latest/administration/service-accounts/), [Grafana Enterprise](https://grafana.com/docs/grafana/latest/introduction/grafana-enterprise/), [Docker](https://grafana.com/docs/grafana/latest/setup-grafana/installation/docker/), [Configure](https://grafana.com/docs/grafana/latest/setup-grafana/configure-grafana/), [DB encryption](https://grafana.com/docs/grafana/latest/setup-grafana/configure-security/configure-database-encryption/), [HA](https://grafana.com/docs/grafana/latest/setup-grafana/set-up-for-high-availability/), [Alerting HA](https://grafana.com/docs/grafana/latest/alerting/set-up/configure-high-availability/), [v13.0 What's new](https://grafana.com/docs/grafana/latest/whatsnew/whats-new-in-v13/whats-new-in-v13-0/) (all read 2026-12-09) |
| 6 | Build it: Collector, Prometheus, Alertmanager, Loki, Tempo and Grafana with Podman Compose | `infrastructure/observability`, also_in `.../podman` | Docs for 2 to 5, 16 and 17, plus a local run |
| 7 | OpenSearch: search engine, log store, and why it forked from Elasticsearch | `infrastructure/observability` | [OpenSearch docs](https://docs.opensearch.org/latest/about/) (overview read 2026-12-07), project announcement (not yet checked) |
| 8 | OpenObserve: logs, metrics and traces in one binary | `infrastructure/observability` | [OpenObserve docs](https://openobserve.ai/docs/) and [Architecture](https://openobserve.ai/docs/architecture/) (read 2026-12-07; OSS vs. enterprise split not yet checked) |
| 9 | Choosing a log backend: Loki, OpenSearch or OpenObserve | `infrastructure/observability` | 4, 7, 8 |
| 10 | Uptime Kuma: checking your services from the outside, with status pages | `infrastructure/observability`, also_in `.../podman` | [Uptime Kuma wiki](https://github.com/louislam/uptime-kuma/wiki) |
| 11 | What's different about observing LLM apps: prompts, tokens, cost, evals | `ai/generative-ai/llm-observability` | [OTel GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/) |
| 12 | Self-hosting Langfuse: architecture, tracing, and the open-core line | `.../llm-observability` | [Langfuse self-hosting](https://langfuse.com/self-hosting) |
| 13 | Self-hosting Opik: tracing and evaluations | `.../llm-observability` | [Opik self-host](https://www.comet.com/docs/opik/self-host/overview) |
| 14 | Langfuse and Opik side by side | `.../llm-observability` | 12, 13 |
| 15 | Watching Claude Code with OpenTelemetry | `.../claude-code`, also_in `infrastructure/observability` | [monitoring-usage.md](https://code.claude.com/docs/en/monitoring-usage.md), [Agent SDK observability](https://code.claude.com/docs/en/agent-sdk/observability.md) |
| 22 | Watching Kiro with OpenTelemetry: the admin-side export, `kiro.chat.message` and `kiro.tool.call` events and daily `kiro.daily.*` metrics into the self-hosted stack, side by side with 15. Placed after 15 as its Kiro companion. Kiro's service sends the data (not the client); an admin turns it on in the Kiro console with a KMS key and Secrets Manager secret; events are OTLP logs over HTTP only, carry credits not tokens, and no prompts or code; real-time events only for profiles in us-east-1 and eu-central-1 (docs read 2026-12-09). Running it needs admin access to an organization Kiro profile and a collector Kiro can reach; without that, only the Collector side can be tested with hand-made records shaped like the documented events | `.../kiro`, also_in `infrastructure/observability` | [User activity](https://kiro.dev/docs/enterprise/monitor-and-track/user-activity.md), [Real-time events](https://kiro.dev/docs/enterprise/monitor-and-track/user-activity/real-time-events.md), [OTel metrics](https://kiro.dev/docs/enterprise/monitor-and-track/user-activity/opentelemetry.md) |
| 16 | **Done** (`alertmanager-explained`, series part 4). Alertmanager: grouping, routing, silences and inhibition (10 visuals: 6 SVGs + 4 Mermaid). Local run: Alertmanager & `amtool` 0.35.1 in Podman 6.2.0 on macOS arm64 (`amtool check-config` + `utf8-strict-mode`, `config routes show`/`test`, live `/api/v2/alerts` grouping, inhibition, webhook delivery, and `amtool silence add`/`query`/`expire`) | `infrastructure/observability` | [Alerting overview](https://prometheus.io/docs/alerting/latest/overview/), [Alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/), [Configuration](https://prometheus.io/docs/alerting/latest/configuration/), [Alerts API](https://prometheus.io/docs/alerting/latest/alerts_api/), [High Availability](https://prometheus.io/docs/alerting/latest/high_availability/), [Integrations](https://prometheus.io/docs/alerting/latest/integrations/), [Notifications](https://prometheus.io/docs/alerting/latest/notifications/), [Notification examples](https://prometheus.io/docs/alerting/latest/notification_examples/), [Management API](https://prometheus.io/docs/alerting/latest/management_api/), [alertmanager README](https://github.com/prometheus/alertmanager/blob/main/README.md) (all read 2026-12-09) |
| 17 | **Done** (`tempo-explained`, series part 6). Tempo: storing traces and jumping from a log line or metric to the trace (10 visuals: 6 SVGs + 4 Mermaid). Local run: Grafana Tempo `v3.1.1` in Podman 6.2.0 on macOS arm64 (`vParquet3` write rejection, monolithic `-target=all`, OTLP/HTTP JSON ingest of 2 multi-span traces, `/api/v2/traces/<id>` full/filtered/`keep_hierarchy`/structural-400 check, TraceQL structural `>>` + `span:childCount=0`, `/api/metrics/query` + `/api/metrics/query_range` Tempo 3.1 arithmetic & exemplars, and flushed `vParquet5` block/`meta.json` inspection) | `infrastructure/observability` | [Tempo overview](https://grafana.com/docs/tempo/latest/), [Architecture](https://grafana.com/docs/tempo/latest/reference-tempo-architecture/about-tempo-architecture/), [Distributor](https://grafana.com/docs/tempo/latest/reference-tempo-architecture/components/distributor/), [Live-store](https://grafana.com/docs/tempo/latest/reference-tempo-architecture/components/live-store/), [Block-builder](https://grafana.com/docs/tempo/latest/reference-tempo-architecture/components/block-builder/), [Compaction](https://grafana.com/docs/tempo/latest/reference-tempo-architecture/components/compaction/), [Query frontend](https://grafana.com/docs/tempo/latest/reference-tempo-architecture/components/query-frontend/), [Querier](https://grafana.com/docs/tempo/latest/reference-tempo-architecture/components/querier/), [Block format](https://grafana.com/docs/tempo/latest/reference-tempo-architecture/block-format/), [Dedicated columns](https://grafana.com/docs/tempo/latest/operations/dedicated_columns/), [Object storage](https://grafana.com/docs/tempo/latest/reference-tempo-architecture/object-storage/), [Deployment modes](https://grafana.com/docs/tempo/latest/reference-tempo-architecture/deployment-modes/), [Sampling](https://grafana.com/docs/tempo/latest/set-up-for-tracing/instrument-send/set-up-collector/tail-sampling/), [TraceQL](https://grafana.com/docs/tempo/latest/traceql/construct-traceql-queries/), [TraceQL metrics](https://grafana.com/docs/tempo/latest/metrics-from-traces/metrics-queries/), [Metrics-generator](https://grafana.com/docs/tempo/latest/metrics-from-traces/metrics-generator/), [Trace to logs](https://grafana.com/docs/grafana/latest/datasources/tempo/configure-tempo-data-source/configure-trace-to-logs/), [Exemplars](https://grafana.com/docs/grafana/latest/fundamentals/exemplars/), [HTTP API](https://grafana.com/docs/tempo/latest/api_docs/), [v3.0](https://grafana.com/docs/tempo/latest/release-notes/v3-0/) & [v3.1](https://grafana.com/docs/tempo/latest/release-notes/v3-1/) release notes (all read 2026-12-09) |
| 18 | Measuring how your team uses Claude Code and Kiro, to lower token spend | `ai/agent-harnesses`, also_in `.../llm-observability`, `infrastructure/observability` | See below |
| 19 | Continuous profiling: finding which function burned CPU or memory with OTel Profiles and Grafana Pyroscope | `infrastructure/observability` | [OTel Profiles](https://opentelemetry.io/docs/concepts/signals/profiles/) (read 2026-12-07), [Pyroscope docs](https://grafana.com/docs/pyroscope/latest/) (not yet checked) |
| 20 | Long-term Prometheus metrics: Grafana Mimir, Thanos or VictoriaMetrics | `infrastructure/observability` | [Mimir](https://grafana.com/docs/mimir/latest/), [Thanos](https://thanos.io/tip/thanos/getting-started.md/), [VictoriaMetrics](https://docs.victoriametrics.com/) (not yet checked) |
| 21 | Telemetry collection and log shipping: OTel Collector, Grafana Alloy, Fluent Bit and Vector | `infrastructure/observability` | [OTel Collector](https://opentelemetry.io/docs/collector/) (read 2026-12-07), [Alloy](https://grafana.com/docs/alloy/latest/), [Fluent Bit](https://docs.fluentbit.io/), [Vector](https://vector.dev/docs/) (not yet checked) |

## Suggested series

- **Self-hosted observability:** 1 (**Done**: `metrics-logs-and-traces`) -> 2 (**Done**: `opentelemetry-sdks-otlp-collector`) -> 3 (**Done**: `prometheus-explained`) -> 16 (**Done**: `alertmanager-explained`) -> 4 (**Done**: `loki-explained`) -> 17 (**Done**: `tempo-explained`) -> 5 (**Done**: `grafana-explained`) -> 6, then 10. Each signal gets its store (Prometheus, Loki, Tempo) before Grafana ties them together. Live as series `self-hosted-observability` in `src/taxonomy.json`; append each idea to its `items` when it's published. Ideas 7, 8 and 9 sit beside it as "other log backends," and 19, 20 and 21 extend it (profiling, long-term metrics, collection agents).
- **Observing LLM apps:** 11 -> 12 -> 13 -> 14 -> 15 -> 22 -> 18. 18 is where the series pays off: it uses the telemetry from 15 (Claude Code) and 22 (Kiro), the stack from 6, and Opik from 13.

Ideas 6 and 10 can reuse the Podman series (Compose, Quadlet) so readers deploy with tools the site already covers.

## Idea 18: measuring agent use to lower token spend

Angle: hooks look like the obvious tool, but both harnesses already export usage over OpenTelemetry. Collect that, give each number a decision it informs, and measure cost per unit of work, not raw tokens. Docs read on 2026-12-06; nothing here has been run yet.

### Findings to verify on the page

- Claude Code exports `claude_code.token.usage` (`input`, `output`, `cacheRead`, `cacheCreation`), `claude_code.cost.usage`, an `api_request` event per model call (with `query_source`), and a `compaction` event (`pre_tokens`, `post_tokens`). Traces are beta. Prompt text is off unless `OTEL_LOG_USER_PROMPTS=1`; `user.email` is attached with OAuth. [monitoring-usage.md](https://code.claude.com/docs/en/monitoring-usage.md)
- Claude Code hook input carries `transcript_path`, not token counts; the only `usage` field found is in the Agent tool's result, for the subagent's final request. [hooks.md](https://code.claude.com/docs/en/hooks.md)
- Kiro's export is an enterprise admin feature: `kiro.chat.message` and `kiro.tool.call` events with credits (not tokens), tool call counts and `kiro.answer.cut_off`. No prompt or response text. [Real-time events](https://kiro.dev/docs/enterprise/monitor-and-track/user-activity/real-time-events.md). Whether Kiro hook STDIN carries usage was not checked.
- Opik ingests OTLP spans only and reads tokens from `gen_ai.usage.*`. Claude Code doesn't set `gen_ai.usage.*`, so a Collector step would need to rename `input_tokens` and the cache attributes (inference, untested). Kiro sends events, not spans, so it can't feed Opik. [Opik OTel](https://www.comet.com/docs/opik/integrations/opentelemetry)
- The documented causes of cache misses (a model switch mid-session; MCP tool definitions changing when tool search is off) and the advice to pick the model and effort level at the start of a session and save `/compact` for breaks between tasks. [prompt-caching.md](https://code.claude.com/docs/en/prompt-caching.md)

### Outline

1. Why not hooks: what each harness already exports, with the field tables above.
2. The pipeline: both harnesses -> OTel Collector -> metrics to Prometheus, events to Loki, traces to Opik -> Grafana.
3. Start from decisions: default model and effort, CLAUDE.md or steering size, MCP servers, habits to teach.
4. Normalize: cost per PR per repository (`OTEL_METRICS_INCLUDE_REPOSITORY`, commit and PR counters), segmented by team (`OTEL_RESOURCE_ATTRIBUTES`), model and effort.
5. Find waste: cache hit rate, `cacheCreation` spikes mid-session, compactions per session, spend by `query_source`, MCP server and skill. Kiro: credits by model, cut-off rate.
6. Read the tail: the 10 most expensive sessions as traces in Opik.
7. Add quality: `feedback_survey` events (`CLAUDE_CODE_ENABLE_FEEDBACK_SURVEY_FOR_OTEL`), Opik online evaluation with a prompt rubric, annotation queues to check the judge.
8. Experiment: one change, one team, two weeks before and after, against a control team.
9. Trust: report by team, not by person; tell developers what is collected.

Starter dashboard: cost per merged PR by repository; cache hit rate by team; compactions per session; spend by `query_source`, MCP server and skill; developer rating next to cost.

Marked as opinion until shown with data: "a few long sessions drive most spend," the `cacheCreation` spike heuristic, the experiment design, and team-level reporting.

First step to validate: run Claude Code with `CLAUDE_CODE_ENABLE_TELEMETRY=1 OTEL_METRICS_EXPORTER=console OTEL_LOGS_EXPORTER=console` and confirm which fields appear.
