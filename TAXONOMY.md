# How explainers are organized

Every explainer is found four ways. Each answers a different question, so each has its own rule.

| Axis | Answers | How many per explainer | Where it's set |
| --- | --- | --- | --- |
| **Topic** (home) | "What is this about?" | exactly 1 | `category` in `explainer.json` |
| **Cross-listing** | "Where else would someone look for it?" | 0–3 | `also_in` in `explainer.json` |
| **Tags** | "What does it touch along the way?" | 3–8 | `tags` in `explainer.json` |
| **Series** | "What should I read next, in order?" | 0 or more | `series` in `src/taxonomy.json` |

Explicit `related` links in `explainer.json` add hand-picked "read this too" pairs; the footer fills any gap with explainers that share the most tags.

```mermaid
flowchart LR
  X["An explainer"] -- "category (one)" --> T["Topic page
breadcrumbs, URL of the topic"]
  X -- "also_in (optional)" --> C["Other topic pages
shown as cross-listed"]
  X -- "tags (several)" --> G["Tag pages
and browse filters"]
  S["A series in taxonomy.json"] -- "items, in order" --> X
  X -- "related (optional)" --> R["Footer links"]
```

## Topics: three levels, one home

Topics live in `src/taxonomy.json` under `categories`, as **Domain → Area → Subject**:

```
Cloud → AWS → ECS
Cloud → Google Cloud → Cloud Storage
Infrastructure → Containers → Podman
AI → Generative AI → Agents
```

Rules:

1. **Pick the most specific subject that fits.** Put an ECS explainer in `cloud/aws/ecs`, not `cloud/aws`.
2. **Vendor products go under Cloud, by vendor.** ECS, EKS, S3, Cloud Run, Bedrock: `cloud/<vendor>/<service>`.
3. **Vendor-neutral technology goes under its domain.** Podman, Kubernetes, Docker, DNS: `infrastructure/...`; agent frameworks: `ai/...`.
4. **When it's both, the thing you'd type into search wins.** "Deploying to ECS" is an ECS explainer even though it's about containers. Cross-list it.
5. **Stop at three levels.** If a subject wants a fourth, the subject is too broad: split it into two subjects instead.
6. **Add topics before you need them; empty ones stay hidden.** The build only publishes topics that have at least one explainer (home or cross-listed), so it's safe to sketch out `cloud/azure/...` early.
7. **Slugs are permanent-ish.** Explainer URLs don't include the topic (`/explainers/<slug>/`), so you can recategorize without breaking links. Topic URLs do include the path, so rename topic keys rarely.

## Overlaps: cross-list instead of duplicating

The common case: an explainer belongs to one place, but people will look for it in another.

| Explainer | Home `category` | `also_in` | Why |
| --- | --- | --- | --- |
| Deploying containers to ECS | `cloud/aws/ecs` | `infrastructure/containers` | It's an ECS how-to, and container people will look under Containers |
| EKS vs self-managed Kubernetes | `cloud/aws/eks` | `infrastructure/containers/kubernetes` | AWS product, Kubernetes concepts |
| Docker to Podman | `infrastructure/containers/podman` | `infrastructure/containers/docker` | Docker users will look under Docker |
| Bedrock for agent builders | `cloud/aws/bedrock` | `ai/generative-ai/agents` | AWS service, agent use case |

Cross-listed explainers appear on the other topic page under **"Also relevant here"** with a *cross-listed* badge, and in that topic's browse filter. Keep `also_in` to the places a reader would genuinely look first. If you'd list more than three, the explainer is probably two explainers.

To connect a local-dev explainer to a deploy-target explainer ("build with Podman, ship to ECS"), use `related` on both. That's a reading suggestion, not a category.

## Tags: a controlled vocabulary

Tags cut across topics: `macos`, `windows`, `migration`, `networking`, `storage`, `security`, `beginner`…

- Use only tags listed under `tags` in `src/taxonomy.json`. The build warns about any other tag (and fails with `--strict`), which keeps you from ending up with `k8s`, `kubernetes` and `kube` side by side.
- To add a tag, add it to `taxonomy.json` with a one-line meaning. The meaning appears on the tags page.
- Tags describe **what the explainer touches**, not its topic. Don't tag a Podman explainer `podman`; it's already under Podman.
- Use concept tags that work across vendors: `storage` on both the S3 and Cloud Storage explainers lets a reader compare them.
- Aim for 3–8 tags. Fewer and the browse filters can't find it; more and the tags stop meaning anything.

## Series: reading order

A series is an ordered path through explainers that are meant to be read together. They're defined in `src/taxonomy.json`:

```json
"docker-to-podman": {
  "title": "Docker to Podman",
  "blurb": "Moving a team off Docker: first the engine and CLI, then the Docker Desktop app.",
  "items": ["docker-to-podman", "docker-desktop-to-podman-desktop"]
}
```

- Make a series when part N genuinely builds on part N−1. Otherwise a topic page or a tag is enough.
- An explainer can be in more than one series. Its footer shows each one with previous/next buttons.
- Series can span topics: an "Containers from laptop to cloud" series could run Podman on Mac → Docker to Podman → Deploying to ECS.

## Navigation at scale

The site is built to stay usable at hundreds of explainers:

- **Search** (press `/` on any page) matches titles, summaries, tags, topic names and the explainer's section headings.
- **Browse all** filters by topic (including cross-listings), any combination of tags, and free text. The filters are kept in the URL, so you can share a filtered view such as `browse/?topic=cloud/aws&tag=containers`.
- **Topic pages** show subtopics, series, the explainers that live there, then cross-listed ones.
- **Explainer footers** show series position, related explainers, topic and tags, so every page leads somewhere.
