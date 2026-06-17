# MinTok Implementation Sequence

This is the living implementation guide for MinTok. Keep `guide.md` as the product concept and use this file as the practical build sequence. Every future feature should be added here with phase, risk, implementation notes, acceptance criteria, and rollout status.

Related architecture document: `project-architecture.md`.

## Product Positioning

MinTok should be built as an AI gateway and governance layer, not only as a prompt optimizer.

Primary value:

- Reduce AI spend without blindly reducing quality.
- Route requests to the right model based on complexity, cost, latency, and policy.
- Provide observability for token usage, cost, latency, errors, cache hits, and model quality.
- Add safety controls such as budgets, rate limits, fallback chains, audit logs, and data boundaries.
- Support prompt compression and semantic caching only after measurement and evaluation are reliable.

## High-Level Design

The HLD below shows the target architecture. Early phases should implement only the simple proxy path first, then gradually enable the intelligence and governance components through feature flags.

```mermaid
flowchart LR
    ClientApps["Client Apps / SDKs / CLI"] --> Gateway["MinTok API Gateway"]

    Gateway --> Auth["API Key Auth<br/>Tenant / User Context"]
    Auth --> Policy["Policy Engine<br/>Budgets / Rate Limits / Data Rules"]
    Policy --> Observability["Observability Layer<br/>Logs / Cost / Tokens / Latency"]

    Policy --> PreProcessor["Pre-Processor<br/>Prompt Cleanup / Redaction"]
    PreProcessor --> Router{"Routing Mode"}

    Router -->|Phase 1-7<br/>Fixed or Logging Only| ProviderAdapter["Provider Adapter"]
    Router -->|Phase 8+<br/>Active Routing| RoutingEngine["Semantic Routing Engine<br/>Complexity / Policy / Cost / Quality"]

    RoutingEngine --> CacheCheck{"Cache Eligible?"}
    CacheCheck -->|No| CompressionCheck{"Compression Eligible?"}
    CacheCheck -->|Yes| SemanticCache["Semantic / Exact Cache<br/>Scoped by Tenant / User / Policy"]
    SemanticCache -->|Cache Hit| ResponseLayer["Response Layer"]
    SemanticCache -->|Cache Miss| CompressionCheck

    CompressionCheck -->|No| ProviderAdapter
    CompressionCheck -->|Yes| Compressor["Compression Engine<br/>Feature-Flagged / Evaluated"]
    Compressor --> ProviderAdapter

    ProviderAdapter --> OpenAI["OpenAI / Azure OpenAI"]
    ProviderAdapter --> Anthropic["Anthropic"]
    ProviderAdapter --> Gemini["Google Gemini"]
    ProviderAdapter --> Bedrock["AWS Bedrock"]
    ProviderAdapter --> LocalModels["Local / Open-Source Models"]

    OpenAI --> Fallback["Fallback Controller"]
    Anthropic --> Fallback
    Gemini --> Fallback
    Bedrock --> Fallback
    LocalModels --> Fallback

    Fallback --> ResponseLayer
    ResponseLayer --> Observability
    ResponseLayer --> ClientApps

    Observability --> Postgres["PostgreSQL<br/>Requests / Usage / Audit / Config"]
    Observability --> Metrics["Metrics / Dashboard"]
    SemanticCache --> VectorStore["Pgvector / Qdrant / Milvus"]
    Policy --> Redis["Redis<br/>Rate Limits / Short-Lived State"]
    RoutingEngine --> EvalHarness["Evaluation Harness<br/>Quality / Regression / Cost Tests"]
    Compressor --> EvalHarness
```

### HLD Component Responsibilities

| Component | Responsibility | First Phase Needed |
| --- | --- | --- |
| Client Apps / SDKs / CLI | Applications that call MinTok instead of calling model providers directly. | Phase 1 |
| MinTok API Gateway | Public API surface, request validation, correlation IDs, and response handling. | Phase 1 |
| API Key Auth | Authenticates callers and attaches tenant, user, workspace, or project context. | Phase 3 |
| Policy Engine | Enforces budgets, rate limits, cache eligibility, data rules, and routing restrictions. | Phase 4 |
| Observability Layer | Tracks request metadata, token usage, cost, latency, errors, and feature decisions. | Phase 2 |
| Pre-Processor | Performs safe cleanup, optional redaction, and request normalization. | Phase 3 |
| Semantic Routing Engine | Recommends or selects the best model based on complexity, cost, policy, and quality history. | Phase 7 |
| Semantic / Exact Cache | Reuses safe responses using exact or vector similarity matching with strict scoping. | Phase 9 |
| Compression Engine | Reduces prompt size only for allowed categories after evaluation proves quality is acceptable. | Phase 10 |
| Provider Adapter | Normalizes calls across OpenAI, Azure OpenAI, Anthropic, Gemini, Bedrock, and local models. | Phase 1 |
| Fallback Controller | Retries or fails over to configured equivalent models when providers fail. | Phase 5 |
| Evaluation Harness | Measures quality, cost, latency, and regressions before risky features go live. | Phase 6 |
| PostgreSQL | Stores configuration, request metadata, cost records, audit logs, users, and workspaces. | Phase 2 |
| Vector Store | Stores embeddings for semantic cache and future similarity workflows. | Phase 9 |
| Redis | Handles rate limits, short-lived state, and optional queue/cache support. | Phase 4 |

## Guiding Principles

1. Build transparent behavior before intelligent behavior.
2. Never optimize cost without measuring quality impact.
3. Prefer feature flags and gradual rollout over hard switches.
4. Keep raw prompts, transformed prompts, routing decisions, and model responses traceable.
5. Treat cache and compression as risky features until proven safe.
6. Enterprise features should be designed early, even if implemented later.
7. Every phase must have acceptance criteria before moving forward.
8. Build an enterprise-grade user experience that is simple, clear, and friendly.
9. Keep visual design polished and eye-catching without using heavy graphics or distracting decoration.
10. Prioritize the ultimate solution quality and user workflow over visual showmanship.
11. Keep implementation modular. Do not create single files with thousands of lines of code.
12. Split code by responsibility so enterprise maintenance, testing, review, and future scaling remain practical.

## Engineering Implementation Direction

MinTok should be implemented in a modular enterprise style from the beginning.

Rules:

- Avoid large all-in-one files.
- Keep route handlers thin.
- Put provider-specific code only inside provider adapters.
- Put orchestration inside gateway services.
- Put reusable business rules inside domain or policy services.
- Keep request/response schemas separate from business logic.
- Keep tests close to the behavior they verify.
- Prefer small focused modules with clear names over broad utility files.
- Refactor early when a file starts mixing unrelated responsibilities.

File size guidance:

- Aim for most source files to stay below 300 lines.
- Review carefully when a file grows beyond 500 lines.
- Split the file before it becomes difficult to scan, test, or safely modify.

## UX And Product Design Direction

MinTok should feel like a serious enterprise tool that is still easy for an individual developer, admin, or team lead to use.

Design direction:

- Clean, fast, and professional interface.
- Clear navigation and predictable workflows.
- Lightweight visuals, minimal decorative graphics, and no heavy media unless it adds real product value.
- Dense but readable operational screens for usage, cost, latency, routing decisions, budgets, and logs.
- Friendly language that explains actions and errors without overwhelming the user.
- Accessible color contrast and responsive layouts.
- Useful defaults so users can get started quickly.
- Progressive disclosure for advanced controls such as routing, cache, compression, fallback, and budgets.

Avoid:

- Heavy hero graphics.
- Decorative dashboards that look impressive but hide useful data.
- Overloaded screens with too many controls at once.
- Animations or visual effects that slow down the application.
- Enterprise complexity exposed before the user needs it.

## LLD Strategy

Do not create a full end-to-end Low-Level Design for all phases at the beginning. The later phases include routing, cache, compression, collaboration, and enterprise controls that will change once the early proxy, usage, and policy foundations are implemented.

Use phase-specific LLDs instead.

Before starting each phase, create or update a small LLD section or separate file for that phase only. The LLD should include:

- API endpoints.
- Request and response contracts.
- Data model changes.
- Configuration keys.
- Error handling.
- Security considerations.
- Test plan.
- Rollout and rollback notes.

Recommended approach:

1. Create Phase 1 LLD before implementation starts.
2. Implement Phase 1 fully.
3. Test and verify Phase 1.
4. Mark Phase 1 status in this document.
5. Create Phase 2 LLD only after Phase 1 is stable.

This avoids confusion, keeps the design practical, and prevents later assumptions from polluting the current implementation.

## Key Risks And Mitigations

| Risk | Mitigation |
| --- | --- |
| Wrong model routing lowers answer quality | Start with logging-only routing recommendations, then shadow mode, then limited active routing. |
| Prompt compression removes important context | Add compression only for allowed request types and compare answer quality against uncompressed baselines. |
| Semantic cache returns stale or incorrect answers | Cache only deterministic or low-risk requests first. Include tenant, user scope, data freshness, model, and policy version in cache keys. |
| Gateway adds too much latency | Measure every processing step. Keep v1 proxy path lightweight and asynchronous. |
| Sensitive data leaks into logs or cache | Add redaction, encryption, tenant isolation, retention rules, and opt-out controls early. |
| Vendor outage breaks applications | Add fallback chains after the proxy is stable. |
| Cost saving claims are hard to prove | Build dashboards for baseline cost, optimized cost, token savings, cache savings, and routing savings. |
| Compliance becomes difficult later | Capture audit logs, consent, retention, access control, and regional routing requirements from the beginning. |

## Phase 0: Foundation And Repository Setup

Goal: Prepare the project structure and development conventions.

Build:

- Separate MinTok source folder from unrelated Atradius project folders.
- Backend service skeleton.
- Configuration model for providers, models, API keys, budgets, and feature flags.
- Local development setup.
- Basic test setup.
- Documentation structure.

Suggested stack:

- Backend: Python + FastAPI.
- Database: PostgreSQL.
- Cache/queue: Redis, added only when needed.
- Frontend: React + Tailwind CSS when UI work starts.
- AI provider abstraction: LiteLLM or a thin internal adapter first.

Acceptance criteria:

- The service can start locally.
- Configuration can be loaded from environment variables.
- A health endpoint exists.
- Basic unit tests run successfully.

Status: Implemented locally.

## Phase 1: Transparent AI Proxy

Goal: Build the simplest reliable gateway path before adding intelligence.

Build:

- `/v1/chat/completions` style endpoint or a clearly defined internal request API.
- Provider adapter for one initial provider.
- Request forwarding.
- Streaming support if the selected provider supports it.
- Standard error shape.
- Correlation ID per request.

Do not build yet:

- Automatic routing.
- Compression.
- Semantic caching.
- Complex team features.

Acceptance criteria:

- A client can call MinTok instead of calling the AI provider directly.
- The response matches the provider behavior closely.
- Errors are returned consistently.
- Streaming works or is explicitly marked unsupported for v1.

Implementation notes:

- Implemented FastAPI app with `GET /health`.
- Implemented OpenAI-compatible `POST /v1/chat/completions`.
- Added OpenAI provider adapter using `MINTOK_OPENAI_BASE_URL`, `MINTOK_OPENAI_API_KEY`, and `MINTOK_DEFAULT_MODEL`.
- Added request correlation through `X-Request-ID`.
- Added standard MinTok error responses.
- Streaming is explicitly unsupported in Phase 1 and returns HTTP 501.
- Added local `.venv` setup instructions and tests.

Verification:

- `python -m pytest`: 7 passed.
- `python -m compileall app`: passed.
- Local API boot check on port 8091: `/health` returned `{"status":"ok","service":"mintok-backend"}`.

Pending live check:

- Set `MINTOK_OPENAI_API_KEY` in `backend/.env`.
- Run `uvicorn app.main:app --reload`.
- Call `POST /v1/chat/completions` with a real prompt to verify upstream provider response.

Status: Implemented locally.

## Phase 2: Observability, Usage, And Cost Baseline

Goal: Measure the system before optimizing it.

Build:

- Request log table.
- Token usage capture.
- Estimated cost calculation per model.
- Latency tracking for gateway time and provider time.
- Error tracking.
- Simple dashboard or API endpoint for usage summaries.

Recommended stored fields:

- Request ID.
- Timestamp.
- User or API key ID.
- Tenant or workspace ID, even if single-user initially.
- Provider.
- Model.
- Input token count.
- Output token count.
- Estimated cost.
- Latency.
- Status code.
- Error category.
- Feature flags used.

Acceptance criteria:

- You can answer: how many requests, how many tokens, how much estimated cost, which model, and how much latency.
- Every request has a traceable record.
- Sensitive prompt logging can be disabled by configuration.

Status: Not started.

## Phase 3: Security, API Keys, And Data Controls

Goal: Avoid rebuilding security later.

Build:

- MinTok API keys for clients.
- API key hashing at rest.
- Optional prompt/response storage switch.
- Basic redaction for known sensitive patterns.
- Encryption-ready design for stored prompts and responses.
- Retention policy configuration.
- Request size limits.

Enterprise design decisions to capture now:

- Tenant isolation strategy.
- User/workspace/project model.
- Audit log model.
- Data retention defaults.
- Which data can be cached.
- Which data can be used for evaluation.

Acceptance criteria:

- Calls require a valid MinTok API key.
- Raw prompt storage can be disabled.
- Logs contain enough metadata without forcing sensitive content storage.
- Basic abuse protection exists through request size limits.

Status: Not started.

## Phase 4: Budgets, Rate Limits, And Circuit Breakers

Goal: Provide immediate enterprise value with low model-quality risk.

Build:

- Per-key daily/monthly budget limits.
- Request-per-minute and token-per-minute limits.
- Hard stop behavior when budget is exceeded.
- Warning thresholds.
- Circuit breaker for repeated provider failures.

Acceptance criteria:

- A configured key cannot exceed its budget.
- Clear error messages are returned when limits are hit.
- Admin or developer can see why a request was blocked.

Status: Not started.

## Phase 5: Provider Fallback Chains

Goal: Improve reliability before optimizing intelligence.

Build:

- Configurable fallback chains.
- Error-based fallback rules for rate limits, timeouts, and provider outages.
- Optional model equivalence mapping.
- Audit trail showing original model and fallback model.

Rules:

- Do not fallback silently for requests marked strict-provider.
- Do not fallback to a model with weaker data boundary requirements.
- Preserve user-visible behavior as much as possible.

Acceptance criteria:

- When the primary provider fails with a configured retryable error, MinTok retries with the fallback model.
- The request log shows fallback reason and final provider.
- Non-retryable errors are not retried blindly.

Status: Not started.

## Phase 6: Evaluation Harness

Goal: Create a quality measurement system before semantic routing, caching, or compression.

Build:

- Golden test dataset of prompts and expected quality criteria.
- Baseline model comparison.
- Automated evaluation runner.
- Human review notes field.
- Quality score storage.

Evaluation dimensions:

- Correctness.
- Completeness.
- Format adherence.
- Safety.
- Latency.
- Cost.
- Regression from baseline.

Acceptance criteria:

- You can run the same prompt set against multiple models.
- You can compare cost and quality per model.
- New optimization features can be tested before production use.

Status: Not started.

## Phase 7: Routing Recommendations In Logging Mode

Goal: Introduce routing intelligence without changing live behavior.

Build:

- Complexity classifier.
- Routing policy engine.
- Suggested model decision stored in logs.
- Reason codes for routing suggestion.

Routing inputs:

- Prompt length.
- Task type.
- Required latency.
- Required quality level.
- User or project policy.
- Data sensitivity.
- Historical evaluation scores.
- Model cost.
- Model availability.

Acceptance criteria:

- MinTok logs the model it would have selected.
- Actual provider/model remains unchanged.
- You can compare suggested route against actual result quality and cost.

Status: Not started.

## Phase 8: Active Semantic Routing

Goal: Route selected low-risk traffic to cheaper or faster models.

Build:

- Feature flag for active routing.
- Allowlist request categories.
- Denylist high-risk categories.
- Confidence threshold.
- Automatic escalation to stronger model when confidence is low.
- Routing decision explanation in logs.

Start with:

- Classification.
- Formatting.
- Simple extraction.
- Short summarization.
- Non-critical internal helper tasks.

Avoid at first:

- Legal analysis.
- Security-sensitive analysis.
- Production code generation.
- Financial or medical advice.
- Long multi-document reasoning.

Acceptance criteria:

- Active routing is enabled only for selected traffic.
- Quality regression stays within an agreed threshold.
- Cost savings can be measured against the baseline.

Status: Not started.

## Phase 9: Semantic Prompt Cache

Goal: Reduce repeated work without returning unsafe stale answers.

Build:

- Exact cache first.
- Semantic cache second.
- Embedding generation.
- Similarity threshold configuration.
- Cache scopes by tenant, user, project, model, tool access, and policy version.
- Cache expiration.
- Cache bypass flag.
- Cache hit explanation.

Cache-safe categories:

- Stable documentation explanations.
- Deterministic formatting.
- Repeated template generation.
- Low-risk internal helper prompts.

Cache-unsafe categories:

- Time-sensitive questions.
- User-specific data questions.
- Permission-dependent answers.
- Requests using private tools or live data.
- Anything requiring fresh external state.

Acceptance criteria:

- Exact cache works before semantic cache.
- Semantic cache can be disabled globally or per request.
- Cache hit logs include similarity score and source request ID.
- Cache never crosses tenant or user boundaries unless explicitly configured.

Status: Not started.

## Phase 10: Prompt Compression

Goal: Reduce token usage only where quality remains acceptable.

Build:

- Compression feature flag.
- Compression policy by task type.
- Original prompt token count and compressed prompt token count.
- Compression ratio tracking.
- Quality comparison against uncompressed baseline.
- Bypass option.

Safe starting points:

- Long retrieved context where source chunks are redundant.
- Chat history summarization.
- Internal non-critical summarization tasks.

Avoid at first:

- Short prompts.
- Code patches.
- Compliance text.
- Legal or policy interpretation.
- Any task where exact wording matters.

Acceptance criteria:

- Compression is never applied globally by default.
- Each compressed request logs compression ratio and compressor version.
- Evaluation shows acceptable quality before broader rollout.

Status: Not started.

## Phase 11: Workspace And Collaboration Features

Goal: Turn MinTok from a utility into a managed platform.

Build:

- Workspace/project model.
- Users and roles.
- Shared prompt templates.
- Prompt versioning.
- Spend by user, key, model, project, and workspace.
- Admin controls.

Acceptance criteria:

- Users can manage prompt templates safely.
- Admin can see spend and usage by scope.
- Role permissions are enforced.

Status: Not started.

## Phase 12: Enterprise Readiness

Goal: Prepare for real enterprise deployment.

Build:

- Audit logs.
- Data retention controls.
- Regional routing policy.
- Bring-your-own-provider keys.
- SSO readiness.
- Exportable reports.
- Disaster recovery plan.
- Load testing.
- Security review.

Acceptance criteria:

- System can explain every routing, cache, compression, fallback, and block decision.
- Load tests meet target throughput and latency.
- Sensitive data handling is documented.
- Admin reports are exportable.

Status: Not started.

## Recommended MVP Scope

The MVP should include only:

1. Transparent proxy.
2. One provider integration.
3. Request logging.
4. Token and cost tracking.
5. API key authentication.
6. Basic budget limits.
7. Basic dashboard or usage API.
8. Fallback to one backup model.

The MVP should not include:

1. Semantic cache.
2. Prompt compression.
3. Active automatic routing.
4. Full RBAC.
5. Multi-region compliance.
6. Complex collaboration features.

Reason: the first version must prove reliability, observability, and cost baseline before introducing features that can change answer quality.

## Rollout Strategy

Use this rollout sequence for risky features:

1. Disabled by default.
2. Logging-only mode.
3. Shadow mode.
4. Limited allowlist.
5. User opt-in.
6. Team or workspace opt-in.
7. Default-on only after evaluation and monitoring prove safety.

## Documentation Rules

Whenever a feature is added, update this file with:

- Phase.
- Status.
- Design notes.
- Risk impact.
- Acceptance criteria.
- Test plan.
- Rollout plan.

Status values:

- Not started.
- In design.
- In progress.
- Implemented locally.
- Tested.
- Released.
- Deprecated.

## Current Next Step

Complete the Phase 1 live provider smoke test by setting `MINTOK_OPENAI_API_KEY` in `backend/.env` and sending one real `POST /v1/chat/completions` request.

After the live smoke test succeeds, create the Phase 2 LLD for observability, usage, and cost baseline.
