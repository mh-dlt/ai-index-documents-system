# Context-aware advertising

How sponsored content is selected, ranked, and kept separate from the
assistant's answer.

## 1. Pipeline

```
user turn ──► AdContextService ──► DecisionService
                                          │ (opt-out / intent / safety)
                                          ▼
                          RetrievalService (eligibility + similarity)
                                          ▼
                          RankingService (weights, caps, duplicates)
                                          ▼
                          impressions recorded, ads returned
```

Each stage is a separate service so it can be tested and tuned in
isolation:

| Service | Responsibility |
| ------- | -------------- |
| `AdContextService` | Minimal, non-personal context from the current turn |
| `DecisionService` | Whether advertising is appropriate at all |
| `RetrievalService` | Eligibility filtering + semantic candidate generation |
| `RankingService` | Scoring, frequency caps, duplicate suppression |
| `ImpressionService` | Idempotent impression recording |
| `ClickService` | Click recording + server-side target resolution |
| `CampaignService` | Authenticated campaign CRUD + embedding refresh |
| `EmbeddingService` | Vector generation with content-hash caching |

## 2. Context extraction

Only the current message is used. The extractor returns
`summary`, `topics`, `keywords`, `categories`, `commercial_intent`
and `safe_for_ads`.

- With an LLM configured, a structured-output call produces the
  context; the deterministic lexicon extractor runs in parallel and
  the two are merged (intent = max, safety = logical AND).
- Without an LLM (or on failure) the lexicon extractor is used alone.
- Emails, phone numbers and URLs are redacted before any text is
  embedded or sent to a model. The summary is derived from categories
  and keywords, never copied from the message.
- Sensitive vocabulary (medical, crisis, political, immigration)
  forces `safe_for_ads = false`, which disables advertising.

## 3. Eligibility

`AdCampaignPgRepo.list_eligible` filters on:

- `campaign_status = active` (paused, draft and expired are excluded);
- `start_date <= now` and `end_date >= now` when set;
- `budget` not exhausted (`spent < budget`), when a budget is set;
- optional `targeting_metadata` constraints applied in the retrieval
  service: `excluded_categories`, `required_categories`,
  `min_commercial_intent`, `blocked_keywords`.

The date/budget comparisons run in Python so behaviour is identical on
SQLite and PostgreSQL (SQLite has no timezone-aware timestamps).

## 4. Vector search

Embeddings are stored as a JSON array in `ad_campaign.embedding` with
`embedding_hash` and `embedding_model`. A campaign is re-embedded only
when the text that produces the vector changes (title, description,
category, keywords); status/date/budget edits reuse the vector.

Scoring is exact cosine similarity over the eligible set
(`infra/vector/similarity.py`), with a configurable floor
(`ADS__MIN_SIMILARITY`, default `0.28`). Campaigns below the floor are
dropped - the system returns zero ads rather than a weak match.

**Why not a vector database?** The project already uses PostgreSQL;
adding Qdrant/pgvector would be new infrastructure for a catalogue
that is small by advertising standards. Exact scoring over a few
thousand rows costs a few milliseconds and keeps the deployment
simple.

**Upgrade path to pgvector** (when the catalogue outgrows exact
scoring):

1. `CREATE EXTENSION vector;`
2. Add `embedding_vec vector(512)` to `ad_campaign` and backfill from
   the JSON column.
3. Create an HNSW index:
   `CREATE INDEX ON ad_campaign USING hnsw (embedding_vec vector_cosine_ops);`
4. Swap the scoring call in `RetrievalService` for an `ORDER BY
   embedding_vec <=> :query LIMIT :pool` query.

No other service changes: ranking, decisions and API contracts are
independent of the similarity backend.

## 5. Ranking

`score = (semantic·w_s + keyword·w_k + quality·w_q + freshness·w_f) / Σw`

Defaults: `0.62 / 0.16 / 0.12 / 0.10`.

- **semantic** - cosine similarity from retrieval.
- **keyword** - overlap between context keywords and campaign
  keywords/title.
- **quality** - smoothed CTR `(clicks + prior·confidence) /
  (impressions + confidence)`, normalised. A brand-new campaign scores
  at the prior, so it is neither promoted nor buried. This is a
  quality signal, not a revenue signal.
- **freshness** - `exp(-age_days / 90)`.

Then, in order:

1. **Frequency cap** - if the conversation already received
   `ADS__FREQUENCY_CAP` impressions in the last hour, no ads.
2. **Duplicate suppression** - campaigns shown in the last
   `duplicate_window_messages` messages (and within
   `duplicate_window_minutes`) are skipped, as are repeated target
   URLs.
3. **Per-ad cap** - an individual campaign is shown at most
   `per_ad_frequency_cap` times per hour.
4. **Top-K** - at most `ADS__MAX_ADS_PER_RESPONSE`.

## 6. Separation from the assistant

The response contract keeps the two apart:

```json
{"response": {...}, "ads": [...], "metadata": {...}}
```

The chat prompt explicitly forbids mentioning advertising, and the
advertising branch runs after the answer is generated (the graph joins
both branches, but the answer is never regenerated based on ads).
Tests assert that ad titles never appear in the answer text.

## 7. Measurement

`backend/eval/ads_eval.py` computes precision@K, recall@K, MRR,
average latency, impression rate and irrelevant-query rejection rate
against a labelled dataset. CTR is reported only from recorded
impressions and clicks; without real traffic it is reported as
unavailable rather than estimated.
