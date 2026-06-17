# Phase 1 LLD: Transparent AI Proxy

Status: Implemented locally

## Goal

Build the simplest reliable gateway path that accepts a chat request, forwards it to one configured provider, and returns the provider response.

## Endpoint Contract

```text
GET  /health
POST /v1/chat/completions
```

`POST /v1/chat/completions` accepts an OpenAI-compatible subset:

```json
{
  "model": "gpt-4o-mini",
  "messages": [
    {
      "role": "user",
      "content": "Hello"
    }
  ],
  "stream": false
}
```

Extra provider-specific fields are allowed and proxied.

## First Provider

Phase 1 supports OpenAI-compatible chat completions through:

```text
MINTOK_PROVIDER=openai
MINTOK_OPENAI_BASE_URL=https://api.openai.com/v1
MINTOK_OPENAI_API_KEY=
```

## Response Model

MinTok wraps the provider response:

```json
{
  "request_id": "generated-or-client-provided-id",
  "provider": "openai",
  "model": "gpt-4o-mini",
  "response": {}
}
```

## Error Format

```json
{
  "error": {
    "code": "provider_request_error",
    "message": "The upstream provider returned an error.",
    "details": {}
  },
  "request_id": "generated-or-client-provided-id"
}
```

## Timeout Behavior

`MINTOK_REQUEST_TIMEOUT_SECONDS` controls upstream provider timeout. Timeout errors map to HTTP 504.

## Streaming Decision

Streaming is explicitly unsupported in Phase 1. Requests with `stream: true` return HTTP 501.

## Test Cases

- Health endpoint returns success.
- Chat completion endpoint validates request shape.
- Gateway calls provider adapter.
- Missing provider API key returns a standard MinTok error.
- Provider errors are mapped to a standard MinTok error.
- `X-Request-ID` is returned.
