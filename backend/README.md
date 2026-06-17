# MinTok Backend

Backend service for the MinTok AI gateway.

## Phase 1 Scope

- Health endpoint.
- OpenAI-compatible `POST /v1/chat/completions` endpoint.
- OpenAI provider adapter.
- Standard error response shape.
- Request correlation ID.
- Streaming explicitly disabled for Phase 1.

## Local Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

Set `MINTOK_OPENAI_API_KEY` in `.env`, then run:

```powershell
uvicorn app.main:app --reload
```

Health check:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Chat completion smoke test:

```powershell
Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8000/v1/chat/completions `
  -ContentType "application/json" `
  -Body '{"messages":[{"role":"user","content":"Say hello from MinTok"}]}'
```

Stop background server when started by Codex:

```powershell
$pidValue = Get-Content .uvicorn.pid
Stop-Process -Id $pidValue -Force
```
