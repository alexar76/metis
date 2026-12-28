# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.3.0] - 2026-12-27

### Security

- Honor production mode from the API and coordinator runtime config on Bearer-protected routes, and honor production environment flags on the coordinator and worker. Production mode blocks keyless relay opt-ins on all three servers.
- The warning about an empty `api_key_env` no longer names the environment variable.

### Added

- `web_search_provider: "tavily"` with `tavily_api_key`; without a key the DuckDuckGo search is the fallback. DuckDuckGo stays the default. Search results now carry their source links.
- `metis.search_api`: a small keyless `/search` service for agents on the same private network (needs the `distributed` extra). Never publish its port.
- A journal of model calls (`metis.models.usage`) with the MCP servers and tools whose content each call carried.

## [0.2.6] - 2026-10-28

### Fixed

- Include the benchmark CLI package and its four built-in datasets in wheel and source distributions. Clean installations can now run `metis-benchmark` without a source checkout.
- Package the deterministic offline provider used by `metis-benchmark --mock`; it no longer imports the unpublished `tests` tree. Runtime mock use still requires explicit `allow_test_provider` opt-in.
- Correct the HTTP server's optional-dependency installation hint to `aimarket-metis[distributed]`.
- Include benchmark sources in the Docker builder so container-installed CLI tools have the same files as the published wheel. Correct the image's source label to the canonical alexar76 repository.

## [0.2.5] - 2026-10-28

### Security

- Keyless HTTP is now refused by default even for loopback sockets owned by the server's user: arbitrary same-user proxies and tunnels are indistinguishable from direct clients. Set a bearer key for normal HTTP use. `METIS_LOCAL_RELAY=1` explicitly trusts local TCP callers, including such relays; the caller must still pass loopback Host/peer, Origin, forwarding-header and socket-owner checks. Where Linux socket tables are absent, `METIS_LOCAL_UNVERIFIED=1` is additionally required. Removed process-name/listener heuristics that missed multiprocess proxies. Closes Vulnetix GCVE-110-VULN-PYPI-2026-000641.

## [0.2.3] - 2026-10-26

### Security

- Without a key, the "callers on this machine only" rule of 0.2.2 also let in everyone behind a reverse proxy on the same host that adds no forwarding header and sends a loopback `Host`, which is what nginx's default `proxy_pass` does. On Linux the caller's socket must now also belong to the user the server runs as (read from `/proc/net/tcp`), so a proxy's workers, which run as their own user, are refused. A proxy running as the same user, or any proxy on macOS or Windows, still needs a key. Reported by Vulnetix for aimarket-mcp (GCVE-110-PYPI-2026-018883).

## [0.2.2] - 2026-10-25

### Security

- Without `METIS_API_KEY` and outside production mode, `metis-serve`, `metis-coordinator` and `metis-node` answered every caller that could reach the port, and all three bind `0.0.0.0` by default: anyone on the network could spend the operator's model budget through `/v1/verify`, `/v1/chat/completions`, `/v1/query` or `/metis/invoke`. They now serve only callers on the machine itself (a loopback peer with a loopback `Host`, no forwarding headers, no cross-site `Origin`) until a key is set. Same class as Vulnetix GCVE-110-PYPI-2026-018883 (CWE-306) in aimarket-mcp.

### Added

- **Jury verification** — `jury_models` roster (one seat per vendor, `jury_min_vendors`), `route: "jury"` on `/v1/verify`, and `jury_default_for_verify` to decide every verify request by a cross-vendor vote. Envelope gains `jury`, `jury_outcome`, `jury_agreement`, `input_flags`; `VerifyRequest.audit_id` makes a vote count only when it echoes the caller's per-attempt id. See README "Jury verification" and `deploy/prod.jury.example.yaml`.
- `omit_temperature` on model slots, for reasoning models that refuse the parameter.
- `min_unique_council_vendors` — the diversity check counts vendors, and covers the MoA seats as well as the council.
- **Per-task capability** — `metis calibrate` measures reasoning, coding (what does this program print) and factual sets separately and writes `{model: {overall, reasoning, coding, factual}}`; `--tasks` picks the sets. The capability gate ranks by the score for the kind of query being answered (the router's `task_type`, or a keyword guess), when that kind was measured for the model; otherwise by the overall score. Flat calibration files from earlier runs still load. Each result carries `metadata.task_kind`.
- **verify_score calibration** — `metis/verify/calibration.py` (Brier score, expected calibration error, reliability table, paid/wrong at the bar) and `bench/jury_3v5.py calibration`. The 2026-10-03 jury runs: Brier 0.047, ECE 0.085, 57 paid at 0.7 with 1 wrong; see `docs/benchmarks/VERIFY-CALIBRATION-2026-10-23.md` for what that does and does not show.

### Changed

- The capability gate honours an explicit high-leverage seat that clears `min_aggregator_capability`, and (with `judge_distinct_vendor`, default on) seats the judge on a vendor other than the base model's and the MoA aggregator's, so one model no longer writes and audits the same verdict. `metis validate` warns when that could not be achieved.

## [0.2.0] - 2026-07-09

### Added

- **Observability** — structured JSON logging, `trace_id` per request, per-module spans, redacted prompts by default (`METIS_LOG_CONTENT=redacted`), tamper-evident audit log
- **CLI observability** — `metis logs trace|tail|stats`
- **Reliability** — failure classification, exponential backoff retries, per-endpoint circuit breakers (YAML config)
- **Knowledge layer** — `KnowledgeStore` (SQLite + TF-IDF, pgvector-ready), `ExperienceReplay`, `FailurePatterns`
- **Council knowledge context** — reads similar verified past TaskSpecs before synthesizing
- **Feedback API** — `POST /v1/feedback {trace_id, rating, comment}` (auth required in production)
- **Trace API** — `GET /v1/traces/{trace_id}` (redacted, auth required in production)
- **Detailed health** — `GET /health` includes nodes, circuit breaker status, knowledge entry count
- **CLI knowledge** — `metis knowledge export` → JSONL for offline SFT
- **Production config** — `config.example.yaml` updated with observability, knowledge, hybrid pro+flash+LM Studio modules
- **Documentation** — `OBSERVABILITY.md`, `KNOWLEDGE.md` (EN/RU/ES), wiki pages, architecture knowledge-flow diagram
- **Integration tests** — observability, knowledge, API feedback/traces, CLI logs

### Changed

- API version bumped to 0.2.0
- `create_provider` wraps LLM calls with resilient retry + circuit breaker when configured
- `Metis.run()` persists traces and auto-saves verified experiences

## [0.1.0] - 2026-07-09

### Added

- **Metis exoskeleton** — multi-agent reasoning orchestrator over any LLM (`Metis` / `CognitiveExoskeleton`)
- **Understanding Council** — 6 parallel isolated agents → structured `TaskSpec`
- **Confidence gate** — fail-closed routing before expensive solve paths
- **Layered Mixture-of-Agents (MoA)** — diverse proposers → refiner → aggregator with diversity enforcement
- **DGPD (Disagreement-Gated Pipeline Depth)** — L0–L3 adaptive depth with agreement scoring and security overrides
- **Agent loop** — plan-act-observe-reflect with built-in tools and MCP integration
- **Verifier** — LLM judge with retry loop against TaskSpec contract
- **Memory** — working, episodic, and TF-IDF vector long-term store
- **Agentic RAG** — query decomposition and iterative retrieval
- **Smart router** — heuristic + LLM classification (fast/thinking/council/agent)
- **Extended thinking** — chain-of-thought with optional self-consistency voting
- **Built-in tools** — sandboxed code interpreter, SSRF-protected web search
- **MCP client** — stdio and SSE transports with alexar76 ecosystem presets
- **Economy layer** — usage metering, cost estimation, session budget gates, webhook export
- **Distributed cluster** — coordinator + worker nodes with HMAC signing and failover
- **OpenAI-compatible API** — `/v1/chat/completions`, `/v1/models`, streaming SSE
- **Security** — prompt injection detection, canary tokens, SSRF protection, rate limiting, audit logging
- **Module registry** — per-role model assignment with base-model fallback
- **Docker** — multi-service compose (coordinator, nodes, production profile)
- **CLI** — `metis`, `metis-serve`, `metis-node`, `metis-coordinator`, `metis-cluster`
- **Documentation** — EN/RU/ES architecture, API, deployment, security guides
- **Landing page** — `docs/landing/index.html` with GitHub Pages instructions
- **Wiki** — GitHub wiki-compatible pages (EN + RU/ES key pages)
- **CI/CD** — GitHub Actions for pytest on push and wheel release on tag
- **Backward compatibility** — `SUPERBRAIN_*` / `COGNITIVE_*` env vars and `superbrain-*` model aliases

### Changed

- Renamed package from `superbrain` to `metis`

[0.2.0]: https://github.com/alexar76/metis/releases/tag/v0.2.0
[0.1.0]: https://github.com/alexar76/metis/releases/tag/v0.1.0
