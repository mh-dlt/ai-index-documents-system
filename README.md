# Multimodal Agentic AI Platform

AI chat, AI image generation and **context-aware sponsored
advertising** in one FastAPI service, orchestrated with LangGraph.

The platform answers the user and, in parallel, decides whether the
turn carries enough commercial context to show a relevant sponsored
campaign. Advertising is an isolated side branch: it can never change
or break the AI answer, and it returns nothing when nothing is
relevant.

```
            ┌──────────────┐
  request → │ classify     │── chat ──→ ┌───────────────┐
            │ intent       │            │ generate      │
            └──────┬───────┘── image ─→ │ (chat/image)  │
                   │                    └───────┬───────┘
                   │ extract context            │
                   ▼                            │
            ┌──────────────┐                    │
            │ ad context   │                    │
            └──────┬───────┘                    │
                   └──────────┬─────────────────┘
                              ▼
                    ┌──────────────────┐
                    │ decide → retrieve│
                    │ → rank → record  │
                    └──────────────────┘
```

## What it does

- **Chat** — multi-turn conversations with persisted history,
  context-aware answers and a deterministic offline fallback when no
  LLM is configured.
- **Image generation** — OpenAI-compatible `/images/generations`
  provider, with a local deterministic SVG renderer so the feature
  works with no credentials. The original prompt is preserved.
- **Context-aware ads** — semantic retrieval over the campaign
  catalogue with eligibility checks, ranking, frequency caps and
  duplicate suppression. Sponsored content is always returned in a
  separate `ads` field, labelled `sponsored: true`.
- **Campaign management** — authenticated CRUD scoped to the calling
  advertiser, with URL validation and automatic embedding refresh.
- **Observability** — per-request trace (steps, durations, campaign
  ids, similarity/ranking scores, token usage) emitted as structured
  JSON and summarised in the response metadata.

## Requirements

- Python 3.12+
- PostgreSQL 14+ (production) or SQLite (local default)
- Optional: Redis (shared rate limiting), LLM / embedding / image
  provider credentials

## Run locally (no Docker needed)

```bash
uv sync
cp .env.dev .env            # optional: edit credentials
uv run python backend/scripts/seed_campaigns.py
uv run fastapi dev backend/src/main.py
```

Open <http://127.0.0.1:8000/> for the web client and
<http://127.0.0.1:8000/docs> for OpenAPI.

The dev defaults use `data/platform.db` (SQLite), the offline hashing
embedder and the local image renderer, so the full chat → ads and
image → ads flows work without any external service. Configure
`LLM__*`, `EMBEDDING__*` and `IMAGE__*` to use real providers.

### With PostgreSQL and Redis

```bash
docker compose up -d
# set POSTGRES__URL=postgresql+psycopg://admin:adminpassword@localhost:54032/platform
uv run alembic upgrade head
uv run fastapi dev backend/src/main.py
```

`POSTGRES__AUTO_CREATE_TABLES` defaults to `true` for local runs; set
it to `false` in production and let Alembic own the schema.

## API

| Method | Path | Purpose |
| ------ | ---- | ------- |
| POST | `/api/v1/chat` | Answer a message; returns `response`, `ads`, `metadata` |
| GET | `/api/v1/chat/{conversation_id}` | Conversation history |
| POST | `/api/v1/images/generate` | Generate an image; returns `response`, `ads`, `metadata` |
| GET | `/api/v1/ads?query=…` | Retrieve ads for an explicit query |
| POST | `/api/v1/ads/impressions` | Record impressions (idempotent per request) |
| POST | `/api/v1/ads/clicks` | Record a click, resolve the target URL |
| POST | `/api/v1/ads/campaigns` | Create a campaign (auth) |
| GET | `/api/v1/ads/campaigns` | List the caller's campaigns (auth) |
| GET/PATCH/DELETE | `/api/v1/ads/campaigns/{id}` | Manage one campaign (auth) |
| POST | `/api/v1/auth/otp/request`, `/otp/verify` | Dev phone/OTP login → JWT |
| GET | `/api/v1/health`, `/api/v1/metrics` | Health and Prometheus metrics |

### Example: chat

```bash
curl -s localhost:8000/api/v1/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"I am planning a trip to Italy and need a good travel camera."}'
```

```json
{
  "response": {"type": "chat", "content": "…"},
  "ads": [
    {
      "id": 1,
      "title": "Voyager X100 Travel Camera",
      "description": "…",
      "image_url": "…",
      "target_url": "https://example.com/voyager-x100",
      "category": "photography",
      "sponsored": true
    }
  ],
  "metadata": {
    "request_id": "…",
    "conversation_id": "…",
    "interaction_type": "chat",
    "ad_count": 1,
    "ad_decision": "retrieved",
    "latency_ms": 812,
    "trace_id": "…",
    "model": "llm"
  }
}
```

`ad_decision` is one of `retrieved`, `no_campaigns`,
`skipped_no_intent`, `skipped_opt_out`, `skipped_unsupported`,
`failed`.

### Example: image generation

```bash
curl -s localhost:8000/api/v1/images/generate \
  -H 'Content-Type: application/json' \
  -d '{"prompt":"Generate an image of a modern minimalist living room."}'
```

### Example: create a campaign

```bash
TOKEN=$(curl -s localhost:8000/api/v1/auth/otp/request \
  -H 'Content-Type: application/json' -d '{"phone":"+15550001111"}' \
  | python -c 'import json,sys;print(json.load(sys.stdin)["development_code"])')
ACCESS=$(curl -s localhost:8000/api/v1/auth/otp/verify \
  -H 'Content-Type: application/json' \
  -d "{\"phone\":\"+15550001111\",\"code\":\"$TOKEN\"}" \
  | python -c 'import json,sys;print(json.load(sys.stdin)["access_token"])')

curl -s localhost:8000/api/v1/ads/campaigns \
  -H "Authorization: Bearer $ACCESS" \
  -H 'Content-Type: application/json' \
  -d '{
    "title":"Voyager X100 Travel Camera",
    "description":"Compact mirrorless travel camera.",
    "target_url":"https://example.com/voyager-x100",
    "category":"photography",
    "keywords":["travel camera","mirrorless"]
  }'
```

## Architecture

The layout follows the `boyern-api` conventions: domain models in
`dto/schemas`, request bodies in `schemas`, interfaces plus PostgreSQL
implementations in `repo`, orchestration in `usecases`, thin routers in
`routes/api_v1` with repo dependencies in `routes/depends/repo`, and the
agent graph under `agents`.

```
backend/src/
├── agents/
│   ├── agents/              # ChatAgent, ImageAgent
│   ├── context/manager.py   # AgentContext from state
│   ├── graph/               # init_state, workflow (classify -> ...)
│   ├── llm/                 # provider + factory
│   ├── nodes/               # classify, chat, image, context, ads
│   ├── prompts/             # chat + context prompts
│   ├── schemas/             # AgentContext, ad context schemas
│   ├── tools/events.py      # TraceEvents callback handler
│   └── state.py             # AgentState
├── dto/
│   ├── enums.py
│   └── schemas/
│       ├── ads/             # AdCampaignModel, AdCandidate
│       ├── chat/            # ChatConversationModel, ChatMessageModel
│       └── user/            # UserModel
├── gateway/interface/       # reserved external gateways
├── infra/
│   ├── database/postgresql/ # connection + *_db_model.py
│   ├── embeddings/          # provider + factory
│   ├── imagegen/            # provider + local renderer + storage
│   ├── observability/       # request tracing
│   ├── security/urls.py     # campaign URL validation
│   ├── vector/similarity.py # cosine scoring
│   └── ...                  # auth, bootstrap, cache, context, settings
├── repo/
│   ├── interface/{ads,chat}/
│   ├── postgresql/          # AdCampaignPgRepo, AdEventPgRepo, ChatPgRepo
│   └── redis/
├── routes/
│   ├── api_v1/{chat,images,ads}/{_router.py,<action>.py}
│   └── depends/repo/        # *_repo_depend.py
├── schemas/                 # ChatInput, GenerateImageInput, *CampaignInput
├── usecases/
│   ├── ads/                 # ad, campaign, click, context, decision,
│   │                        # embedding, impression, ranking, retrieval
│   ├── chat/                # chat, conversation
│   └── image/               # image
└── web/                     # static client
```

## Database and migrations

Five tables: `ad_campaign`, `ad_impression`, `ad_click`,
`chat_conversation`, `chat_message`. Campaigns are identified by their
integer primary key (`id`), like `user` and the agent projects in the
reference project. Campaign data and event data are kept separate;
impressions/clicks cascade with their campaign.

Two revisions: `0001_initial` creates the tables, `0002_model_alignment`
removes the unused `public_id`/`meta` columns. Both are reversible.

```bash
uv run alembic upgrade head     # apply
uv run alembic downgrade base   # revert (non-destructive, new tables only)
```

## Tests and evaluation

```bash
uv run pytest -q                       # 64 tests, no external services
uv run python backend/eval/ads_eval.py # precision@k, recall@k, MRR, latency
```

The evaluation reports CTR only when real impression/click data
exists; it never claims validated business performance.

## Environment variables

| Variable | Default | Purpose |
| -------- | ------- | ------- |
| `POSTGRES__URL` | SQLite file | Database URL; wins over discrete fields |
| `POSTGRES__AUTO_CREATE_TABLES` | `true` | Create tables on startup (dev) |
| `REDIS__HOST/PORT/PASSWORD` | unset | Shared rate limiting |
| `AUTH__SECRET_KEY` | dev value | JWT signing key |
| `LLM__BASE_URL/API_KEY/MODEL` | unset | Chat model |
| `EMBEDDING__BASE_URL/API_KEY/MODEL` | unset | Embeddings (else hashing fallback) |
| `EMBEDDING__DIMENSIONS` | `512` | Vector size |
| `IMAGE__BASE_URL/API_KEY/MODEL` | unset | Image provider (else local renderer) |
| `IMAGE__STORAGE_DIR` | `data/generated` | Generated image directory |
| `ADS__MAX_ADS_PER_RESPONSE` | `3` | Ads per response |
| `ADS__MIN_SIMILARITY` | `0.28` | Relevance floor |
| `ADS__FREQUENCY_CAP` | `6` | Impressions per conversation per hour |
| `ADS__PERSONALIZED_ADS_DEFAULT` | `true` | Default consent |
| `LANGCHAIN_TRACING_V2` + `LANGCHAIN_API_KEY` | unset | Optional LangSmith tracing |

## Privacy and security

- Advertising context is derived from the current user turn only; the
  conversation history is never sent to the retrieval system.
- Emails, phone numbers and URLs are redacted before context
  extraction, and summaries are derived rather than copied.
- Sensitive topics disable advertising for that turn.
- Opt-out is honoured per conversation and returned as
  `skipped_opt_out`.
- Campaign URLs are restricted to public `http(s)` targets; private
  and loopback hosts are rejected.
- Impression/click endpoints are rate-limited and clicks resolve
  server-side (no open redirect).
- Traces never contain message text, tokens or credentials.

## Known limitations

- Vector search is exact cosine over eligible campaigns (fine for
  thousands of rows). `docs/ADVERTISING.md` documents the pgvector
  upgrade path for larger catalogues.
- The offline hashing embedder captures lexical, not semantic,
  similarity. Configure `EMBEDDING__*` for real semantic matching.
- The local image renderer produces stylised SVG posters, not
  photorealistic images; it exists so the flow is testable offline.
- No billing/budget pacing: `budget`/`spent` are enforced as an
  eligibility gate but nothing increments `spent` yet.
- CTR is computed from recorded events only and has not been
  validated against real traffic.
