# FarmSense AI 🌾
> Multilingual Gen AI Agricultural Assistant for APAC Smallholder Farmers  
> Built on **Google ADK · MCP · AlloyDB AI · Gemini**

---

## Problem
500M+ smallholder farmers across APAC lose 20–40% of crops annually to preventable
issues — with no access to expert advice in their local language.

## Solution
FarmSense AI is a voice/image/text agricultural assistant that:
- Diagnoses crop diseases from photos using Gemini Vision
- Gives weather-aware planting and irrigation advice
- Tracks commodity prices and recommends sell/hold decisions
- Explains government subsidies and schemes in the farmer's language
- Supports **15+ APAC languages** (Hindi, Tamil, Bahasa, Tagalog, Vietnamese, Thai…)

---

## Architecture

```
Farmer Input (voice / image / text)
          │
          ▼
┌─────────────────────────────────┐
│   FastAPI REST API              │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  ADK Root Orchestrator Agent    │  ← Gemini 2.0 Flash
│  (FarmSenseRootAgent)           │
└──┬──────┬──────┬──────┬─────────┘
   │      │      │      │
   ▼      ▼      ▼      ▼
Disease  Crop  Market  Scheme      ← ADK Sub-Agents
Agent  Advisory  Agent  Agent
   │      │      │      │
   └──────┴──────┴──────┘
               │
          MCP Servers
   ┌───────────┼───────────┐
   ▼           ▼           ▼
Weather   Market Price   AlloyDB
MCP        MCP           MCP
Server     Server        Server
               │
               ▼
        AlloyDB AI (pgvector)
        Crop Knowledge Base
        Govt Scheme Docs
        Interaction Logs
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| LLM / Vision | Gemini 2.0 Flash (multimodal) |
| Agent Framework | Google ADK (multi-agent + tools) |
| Tool Protocol | MCP (Model Context Protocol) |
| Vector Database | AlloyDB AI (pgvector + ScaNN) |
| Embeddings | Vertex AI text-embedding-004 (built into AlloyDB) |
| Translation | Google Cloud Translation API v3 |
| Weather | OpenWeatherMap API + NASA POWER API |
| Backend | FastAPI + Uvicorn |
| Auth | Google Cloud IAM + AlloyDB Connector |

---

## Project Structure

```
farmsense-ai/
├── main.py                    # Entry point
├── config.py                  # Settings (pydantic-settings)
├── requirements.txt
├── .env.example
│
├── agents/                    # ADK Agents
│   ├── root_agent.py          # Orchestrator
│   ├── disease_detection_agent.py
│   ├── crop_advisory_agent.py
│   ├── market_price_agent.py
│   ├── scheme_navigator_agent.py
│   └── translation_agent.py
│
├── mcp_servers/               # MCP Servers
│   ├── weather_mcp_server.py
│   ├── market_price_mcp_server.py
│   ├── alloydb_mcp_server.py
│   └── govt_scheme_mcp_server.py
│
├── tools/                     # ADK FunctionTools
│   ├── vision_tool.py         # Gemini Vision crop diagnosis
│   ├── weather_tool.py        # Weather + soil conditions
│   ├── translation_tool.py    # Multilingual I/O
│   ├── rag_tool.py            # AlloyDB vector search
│   └── market_tool.py        # Commodity prices + trends
│
├── database/                  # AlloyDB AI
│   ├── schema.sql             # Tables + pgvector + auto-embed triggers
│   ├── alloydb_client.py      # Async client with vector search
│   └── seed_data.py           # Initial knowledge base seeding
│
└── api/
    └── app.py                 # FastAPI endpoints
```

---

## Setup

### 1. Prerequisites
- Python 3.11+
- Google Cloud project with AlloyDB, Vertex AI, Cloud Translation APIs enabled
- OpenWeatherMap API key

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment
```bash
cp .env.example .env
# Edit .env with your credentials
```

### 4. Apply AlloyDB schema
```bash
psql -h <ALLOYDB_HOST> -U farmsense_user -d farmsense -f database/schema.sql
```

### 5. Seed the knowledge base
```bash
python main.py --seed-db
```

### 6. Run the API server
```bash
python main.py
# API available at http://localhost:8000
# Docs at http://localhost:8000/docs
```

### 7. Test with ADK Developer UI
```bash
python main.py --adk-web
# Opens at http://localhost:8080
```

---

## API Usage

### Text query
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "मेरे धान के पत्तों पर पीले धब्बे हैं, क्या करूँ?",
    "location": {"lat": 20.5, "lon": 78.9, "country_code": "IN"}
  }'
```

### Image diagnosis
```bash
curl -X POST http://localhost:8000/analyse-image \
  -F "image=@/path/to/crop_photo.jpg" \
  -F "message=What disease is affecting my tomato plant?"
```

---

## Key Design Decisions

**Why ADK?** Multi-agent delegation lets each specialist agent have focused
instructions, its own tool set, and independent reasoning — improving accuracy
vs. a single monolithic prompt.

**Why MCP?** Tool servers are decoupled from agent code. Adding a new country's
data source = deploying a new MCP server, no agent changes needed.

**Why AlloyDB AI?** pgvector + ScaNN index gives millisecond vector search at
scale. The `google_ml.embedding()` SQL function auto-embeds knowledge documents
at insert time — no separate embedding pipeline needed.
