# Agent pipelines

How campaigns and their documents are processed by the agent service,
and how the chat assistant answers a turn. Two separate LangGraph
graphs, one shared vector store.

```
backend  ──NATS──►  agent_service            backend
register_ad ──────► campaign graph            chat graph
                    (process a campaign)      (answer a turn)
```

## 1. Starting a campaign run

Every change that needs processing is published by the backend as one
NATS message on `agent_service.campaign.register-campaign`:

```json
{ "campaign_id": "...", "pipeline": "full" }
```

`pipeline` selects how much of the graph runs. Messages published
before the field existed default to `full`.

| Trigger | Pipeline | What runs |
| ------- | -------- | --------- |
| Campaign created (`POST /campaigns`) | `full` | everything: info + all documents |
| Campaign fields changed (`PATCH /campaigns/{id}`, only when a field really changed) | `info` | enhancer + campaign vector only |
| File added or replaced (`POST`/`PUT /campaigns/file/`) | `documents` | only the changed file(s) + their chunks |
| File deleted | (no run) | its vectors are removed by the delete endpoint directly |

The consumer builds `RunAgent` and invokes the graph with
`init_state(campaign, pipeline)`, which picks the entry node.

## 2. Campaign graph (agent_service)

Shared state (`AgentState`):

| Field | Meaning |
| ----- | ------- |
| `campaign_id` | the campaign being processed |
| `pipeline` | `full` / `info` / `documents` |
| `agent` | the node the event router will jump to |
| `event` | `agent_started` / `agent_completed` / `agent_failed` |
| `next_agent` | where the finished node wants to go next |
| `file_id`, `file_name` | the document being processed |
| `file_chunks`, `chunk_index` | extracted text, chunked and indexed one by one |

Every node returns to the event node; the event node records what just
happened and routes to `next_agent`. The run ends when `next_agent`
is `None`.

### The three pipelines

```
full       event ─► enhancer ─► vector(campaign point) ─► documents ─┐
                                                                    ▼
                      ┌────────────── vector(chunk i) ◄─────────────┘
                      └─► next chunk / next file / END

info       event ─► enhancer ─► vector(campaign point) ─► END

documents  event ─► documents ─► vector(chunk i) ─► documents ─► END
                    (loops until no unprocessed file is left)
```

### Nodes

| Node | Responsibility |
| ---- | -------------- |
| `event-message` | One plain sentence per transition, written by the LLM and stored in the events collection (this is the dashboard's live feed). Always present in every pipeline. |
| `keyword-enhancer` | Structured LLM call that expands the campaign keywords; the result is saved as `enhanced_keywords` on the campaign. |
| `vector-data` | Builds the searchable text and indexes it: with file chunks it works chunk by chunk, without them it indexes the campaign-level point. In the `info` pipeline it is the last step. |
| `documents` | Takes the next unprocessed file, extracts its text, chunks it, and hands the chunks to the vector node. |

### How a document is processed

1. The node asks the file table for records with `is_proccessed=False`.
   Only new or replaced files are ever in that state, so a `documents`
   run touches exactly the changed file(s).
2. That file's old vector points are removed first, so the vector store
   never describes content that is gone (a shorter re-index leaves
   nothing stale behind).
3. Text is extracted with the tool that matches the format:
   `.txt/.md/.csv/.json/.xml/.yaml/.html` read as text, `.pdf` via
   PyMuPDF, `.doc/.docx` via python-docx, images through the vision LLM.
4. The record is marked `is_proccessed=True` after the attempt, success
   or failure — a broken file is tried once, never blocks the run.
5. The extracted text is chunked (≈4000 characters) and returned in
   `file_chunks`; the vector node indexes them one by one.

### Vector storage and cleanup

One campaign owns one campaign-level point plus one point per document
chunk, all in collection `ad_campaigns`:

| Point | Id | Payload |
| ----- | -- | ------- |
| Campaign point | `uuid5(campaign_id)` | campaign fields, no `file_id` |
| Chunk point | `uuid5("campaign_id:file_id:chunk_index")` | campaign fields + `file_id` + `file_name` |

Cleanup follows the change, never a blanket wipe:

| Change | Vector effect |
| ------ | ------------- |
| Campaign fields changed | the campaign point is upserted in place (same id); document chunks are untouched |
| File replaced | that file's points are deleted (matched by `file_id`), then its new chunks are indexed |
| File deleted | its points are deleted by the delete endpoint |
| Campaign deleted | all of its points are deleted |

## 3. Chat graph (backend)

`POST /chat` with `{conversation_id?, user_prompt}` runs a two-node
graph:

```
START ─► conversation ─► chat ─► END
```

| Node | Responsibility |
| ---- | -------------- |
| `conversation` | Creates a conversation when none was passed, flags it as `new_conversation`. |
| `chat` | Loads the conversation history, answers the turn, persists both messages, finds matching campaigns, titles new conversations. |

Inside the chat node:

1. History is loaded from the message collection for context.
2. The LLM returns a structured result: `title`, `answer`,
   `search_text`.
3. The user prompt and the answer are stored as messages.
4. If the answer produced a `search_text`, the vector store is queried
   for the top 5 campaigns (similarity above `min_score`, best chunk per
   campaign, duplicates removed).
5. A conversation the graph created itself gets its AI title; the
   dashboard can still rename any conversation.

`RunService` then resolves the matched campaign ids into full campaign
models and returns:

```json
{ "conversation_id": "...", "title": "...", "answer": "...", "ads": [ ... ] }
```

Campaign content only enters the chat through this retrieval — the
vector store is the single source of what the assistant can advertise.

## 4. Where the code lives

| Piece | Path |
| ----- | ---- |
| Pipeline enum, message input | `shared/dto/enums.py`, `agent_service/src/schemas/campaign/register_campaign_input.py` |
| Graph, nodes, state | `agent_service/src/agents/graph/`, `agent_service/src/agents/nodes/`, `agent_service/src/agents/state.py` |
| Publishing side | `backend/src/gateway/internal/nats/agent_service.py` |
| Vector service / repo | `shared/usecases/campaign/vector.py`, `shared/repo/qdrant/vector_repo.py` |
| Campaign run consumer | `agent_service/src/worker/consumer/nats/campaign/register.py` |
| Chat graph | `backend/src/agents/graph/workflow.py`, `backend/src/agents/nodes/chat.py` |
| Chat entry | `backend/src/usecases/chat/run.py`, `backend/src/routes/api_v1/chat/create.py` |
