# MinTok Project Architecture

This document defines the target project architecture for MinTok. It does not need to exist fully on day one. Build it phase by phase and create folders only when a phase needs them.

## Architecture Goals

- Keep the implementation clean, modular, and easy to extend.
- Start with a backend-first AI proxy.
- Avoid mixing MinTok code with unrelated Atradius project files.
- Keep provider-specific logic isolated.
- Keep risky intelligence features such as routing, cache, and compression behind clear interfaces and feature flags.
- Make observability, security, configuration, and testing first-class parts of the project.
- Deliver an enterprise-level, user-friendly solution with a polished but lightweight interface.
- Avoid heavy graphics and decorative complexity; prioritize clarity, speed, and useful workflows.
- Keep the codebase modular and avoid large single files with thousands of lines of code.

## Target Repository Structure

```text
MinTok/
  README.md
  guide.md
  implementation-sequence.md
  project-architecture.md
  prompthistory.md

  docs/
    decisions/
      adr-0001-phase-wise-lld.md
    lld/
      phase-01-transparent-proxy.md
      phase-02-observability.md
    diagrams/

  backend/
    README.md
    pyproject.toml
    .env.example
    alembic.ini

    app/
      main.py
      dependencies.py

      api/
        routes/
          health.py
          chat_completions.py
          usage.py
        schemas/
          chat.py
          errors.py
          usage.py

      core/
        config.py
        logging.py
        errors.py
        correlation.py
        feature_flags.py

      domain/
        requests/
          models.py
          service.py
        providers/
          models.py
          service.py
        usage/
          models.py
          service.py
        policy/
          models.py
          service.py

      providers/
        base.py
        openai_provider.py
        azure_openai_provider.py
        anthropic_provider.py
        gemini_provider.py
        local_provider.py

      gateway/
        proxy_service.py
        response_mapper.py
        error_mapper.py
        streaming.py

      observability/
        usage_logger.py
        token_counter.py
        cost_calculator.py
        metrics.py

      security/
        api_keys.py
        redaction.py
        hashing.py

      policy/
        budget_limiter.py
        rate_limiter.py
        data_rules.py

      routing/
        router.py
        classifier.py
        policies.py

      cache/
        exact_cache.py
        semantic_cache.py
        embeddings.py

      compression/
        compressor.py
        policies.py

      evaluation/
        datasets.py
        runner.py
        scoring.py

      db/
        session.py
        base.py
        migrations/
        repositories/
          request_log_repository.py
          usage_repository.py
          api_key_repository.py

      workers/
        tasks.py

    tests/
      unit/
      integration/
      contract/
      fixtures/

  frontend/
    README.md
    package.json
    src/
      app/
      components/
      pages/
      services/
      styles/
      tests/

  infra/
    docker/
      Dockerfile.backend
      Dockerfile.frontend
    compose/
      docker-compose.local.yml
    database/
      init.sql
    deployment/

  scripts/
    dev.ps1
    test.ps1
    lint.ps1
    migrate.ps1

  examples/
    curl/
      chat-completions.http
    python/
      client_example.py
```

## First Implementation Structure

For Phase 0 and Phase 1, create only the minimal backend structure:

```text
MinTok/
  README.md
  guide.md
  implementation-sequence.md
  project-architecture.md
  prompthistory.md

  docs/
    lld/
      phase-01-transparent-proxy.md

  backend/
    pyproject.toml
    .env.example
    app/
      main.py
      api/
        routes/
          health.py
          chat_completions.py
        schemas/
          chat.py
          errors.py
      core/
        config.py
        errors.py
        correlation.py
      providers/
        base.py
        openai_provider.py
      gateway/
        proxy_service.py
        response_mapper.py
        error_mapper.py
    tests/
      unit/
      integration/
```

Do not create empty folders for future modules unless they are needed. The target structure is a roadmap, not a requirement for the first commit.

## Module Responsibilities

| Module | Responsibility | First Phase |
| --- | --- | --- |
| `api` | HTTP routes and request/response schemas. | Phase 1 |
| `core` | Configuration, errors, logging, correlation IDs, and feature flags. | Phase 1 |
| `providers` | Provider-specific clients and response normalization. | Phase 1 |
| `gateway` | Main proxy orchestration, streaming, response mapping, and error mapping. | Phase 1 |
| `observability` | Usage logs, token counts, cost calculation, latency, and metrics. | Phase 2 |
| `security` | API key handling, redaction, hashing, and sensitive-data controls. | Phase 3 |
| `policy` | Budgets, rate limits, data rules, and circuit breakers. | Phase 4 |
| `routing` | Routing recommendations and active semantic routing. | Phase 7 |
| `cache` | Exact cache, semantic cache, embeddings, and cache policies. | Phase 9 |
| `compression` | Prompt compression and compression eligibility rules. | Phase 10 |
| `evaluation` | Golden datasets, regression tests, quality scoring, and model comparison. | Phase 6 |
| `db` | Database sessions, migrations, repositories, and persistence models. | Phase 2 |
| `workers` | Background jobs for evaluation, reporting, cleanup, and future async tasks. | Later |
| `frontend` | Dashboard for usage, costs, configuration, and admin operations. | Later |
| `infra` | Docker, local compose, database setup, and deployment assets. | Phase 0 |
| `docs` | LLDs, architecture decisions, diagrams, and operating notes. | Phase 0 |
| `examples` | Sample requests and small clients for testing MinTok manually. | Phase 1 |

## Backend Layering

Use this dependency direction:

```text
api -> gateway -> domain/services -> providers/db/policy
```

Rules:

- `api` should not call external AI providers directly.
- `providers` should not know about FastAPI routes.
- `gateway` coordinates request flow but should not contain provider-specific API details.
- `domain` and service modules should hold reusable business logic.
- `db/repositories` should hide database queries from route handlers.
- Later intelligence modules should plug into the gateway through interfaces, not hard-coded branches.
- Files should stay focused on one responsibility. Split modules before they become difficult to scan, test, or maintain.

## Request Flow By Phase

### Phase 1: Transparent Proxy

```text
Client
  -> API route
  -> correlation ID
  -> gateway proxy service
  -> provider adapter
  -> AI provider
  -> response mapper
  -> client
```

### Phase 2-5: Governed Proxy

```text
Client
  -> API route
  -> auth
  -> policy checks
  -> observability start
  -> gateway proxy service
  -> provider adapter
  -> fallback controller
  -> observability complete
  -> client
```

### Phase 7+: Intelligent Gateway

```text
Client
  -> auth and policy
  -> pre-processing
  -> routing recommendation or active routing
  -> cache eligibility
  -> compression eligibility
  -> provider adapter
  -> fallback controller
  -> observability
  -> client
```

## Configuration Strategy

Use environment variables for local and deployment configuration. Keep secrets out of source control.

Suggested first variables:

```text
MINTOK_ENV=local
MINTOK_LOG_LEVEL=INFO
MINTOK_PROVIDER=openai
MINTOK_DEFAULT_MODEL=
MINTOK_OPENAI_API_KEY=
MINTOK_REQUEST_TIMEOUT_SECONDS=60
MINTOK_STORE_PROMPTS=false
```

Later variables:

```text
MINTOK_DATABASE_URL=
MINTOK_REDIS_URL=
MINTOK_ENABLE_AUTH=true
MINTOK_ENABLE_BUDGETS=true
MINTOK_ENABLE_ROUTING=false
MINTOK_ENABLE_CACHE=false
MINTOK_ENABLE_COMPRESSION=false
```

## API Design Direction

Start with a provider-compatible endpoint where practical:

```text
POST /v1/chat/completions
GET  /health
```

Add MinTok-specific endpoints later:

```text
GET  /v1/usage/summary
GET  /v1/requests/{request_id}
POST /v1/admin/api-keys
GET  /v1/admin/budgets
POST /v1/evaluations/run
```

## Data Model Direction

Do not build the full data model in Phase 1. The first persistent tables should appear in Phase 2 or Phase 3.

Likely future tables:

- `request_logs`
- `usage_records`
- `api_keys`
- `providers`
- `models`
- `budgets`
- `rate_limit_rules`
- `fallback_rules`
- `prompt_cache_entries`
- `evaluation_runs`
- `evaluation_results`
- `workspaces`
- `users`
- `audit_logs`

## Testing Strategy

Use test levels deliberately:

- Unit tests for mappers, config, provider abstractions, policy logic, and cost calculation.
- Integration tests for API routes and provider stubs.
- Contract tests for OpenAI-compatible request and response behavior.
- Evaluation tests for routing, compression, and cache quality after Phase 6.

Minimum Phase 1 tests:

- Health endpoint returns success.
- Chat completion endpoint validates request shape.
- Gateway calls provider adapter.
- Provider errors are mapped to standard API errors.
- Correlation ID is returned or logged.

## Documentation Strategy

Use these documents:

- `guide.md`: original product idea.
- `implementation-sequence.md`: living implementation roadmap.
- `project-architecture.md`: target folder and module architecture.
- `prompthistory.md`: running conversation and decision history.
- `docs/lld/phase-XX-name.md`: phase-specific low-level design.
- `docs/decisions/adr-XXXX-title.md`: major architecture decisions.

## Frontend Experience Direction

When the frontend phase starts, build MinTok as an operational enterprise tool, not a marketing-style website.

Principles:

- Make the first screen useful for real work.
- Focus on usage, cost, latency, errors, routing decisions, budgets, and provider status.
- Use clean layouts, restrained colors, clear tables, compact cards, filters, and charts only where they improve understanding.
- Keep graphics lightweight and purposeful.
- Avoid heavy illustrations, large decorative visuals, slow animations, and visual noise.
- Make common workflows simple: inspect usage, understand cost, configure providers, set budgets, view failures, and trace request decisions.
- Use friendly labels and helpful empty/error states.

## Growth Rules

1. Create a module only when a phase needs it.
2. Keep provider integrations behind `providers/base.py`.
3. Keep experimental features behind feature flags.
4. Add tests with every phase.
5. Update `implementation-sequence.md` after each phase status changes.
6. Update this file only when the intended architecture changes.
7. Update `prompthistory.md` for major project discussions and decisions.

## Recommended Next Architecture Step

Before implementing Phase 1, create:

```text
MinTok/docs/lld/phase-01-transparent-proxy.md
```

That LLD should define:

- Exact endpoint contract.
- First provider choice.
- Request and response models.
- Error format.
- Timeout behavior.
- Streaming decision.
- Configuration keys.
- Test cases.

After the Phase 1 LLD is accepted, create the minimal backend structure and implement only the transparent proxy.
