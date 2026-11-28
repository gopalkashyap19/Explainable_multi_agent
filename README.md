# FinPay SOC

The supplied Sentinel frontend is now integrated. See [frontend integration and local startup](docs/frontend-integration.md) for connected pages and analyst login instructions.

**Explainable Multi-Agent RAG System for FinTech Cybersecurity Threat Detection, Investigation and Response**

A research prototype for a fictional digital-payments company. FinPay SOC connects
authentication, transaction, device and network signals to an investigation timeline,
retrieved security references, deterministic risk factors and analyst recommendations.
It has no operational account, payment, password or firewall execution capability.

## What is implemented

- Seed-42 generator: 30 scenario templates, 400 labeled scenarios and 1,768 events
  at the default repetition setting. Benign anomalies and difficult attacks are included.
- Streaming PaySim and optional CIC-IDS2017 adapters, with label isolation.
- Configurable rules, time-window correlation, transparent risk weights and qualitative confidence.
- Five actual LangGraph nodes with progress traces, bounded retries and visible failures.
- LangChain structured OpenAI output and embeddings, selected through environment variables.
- Qdrant retrieval with source metadata; a clearly labeled offline lexical mode.
- 40 fictional historical references, eight playbooks, seven policies, official MITRE
  STIX import and selected official NIST SP 800-61 Rev. 3 page extraction.
- FastAPI, SQLAlchemy persistence (PostgreSQL deployment; SQLite local convenience),
  analyst token protection, audit history, feedback and polling.
- React/Vite SOC dashboard using actual API records, source expansion, incident
  reports, print layout, JSON download and measured evaluation views.
- Executable rule, single-LLM, RAG-only and multi-agent configurations plus ablations.

**Verification boundary:** the local offline application and tests were exercised.
Docker was unavailable on the implementation machine. Live OpenAI and semantic
retrieval need credentials and a model; their research results are not fabricated.
Human semantic-grounding and response-quality scores remain unscored until reviewed.

## Why FinTech and what is different?

A payment alert rarely explains what preceded it. Authentication failures, new
devices and unusual recipient behavior may jointly warrant review. This project
extends rule alerts into a traceable investigation. Its contribution is the
architecture and evaluation protocol, not a claim of a new fraud-detection model
or proven superiority over existing systems. No GRU, LSTM, GNN or neural detector
is used.

## Architecture

```mermaid
flowchart LR
  A[PaySim / FinPay / optional CIC] --> B[Normalization and persistence]
  B --> C[Detection agent]
  C -->|Review required| D[RAG enrichment agent]
  K[Playbooks / policies / history / MITRE / NIST] --> Q[Qdrant]
  Q --> D
  D --> E[Investigation agent]
  E --> F[Risk and explainability agent]
  F --> G[Response agent]
  G --> H[React SOC dashboard]
  H --> I[Human review and audit]
  C -->|Low signal| J[Monitor / close]
```

LangGraph owns the typed state and routing. LangChain provides document, embedding,
prompt and structured-model interfaces. Risk is computed from YAML weights. An LLM
cannot change it. Model claims with valid citations still require semantic review;
the system does not mistake citation existence for factual support.

## Data roles

| Source | Role | Important boundary |
|---|---|---|
| PaySim | Simulated mobile-money transactions and `isFraud` labels | Not real customers; large CSV not included |
| CIC-IDS2017 | Optional labeled network flow signal | Not joined to financial customers |
| FinPay | Fictional auth/device/transaction/API scenarios | Known injection truth; no personal information |
| MITRE ATT&CK | Behavioral technique knowledge | Not a transaction dataset; mappings are provisional |
| NIST SP 800-61 Rev. 3 | Incident-response guidance | Official source with page/version metadata |
| FinPay documents | Organizational RAG context | Fictional and independent of exact test incidents |

Official references: [PaySim simulator](https://github.com/EdgarLopezPhD/PaySim),
[CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html),
[MITRE STIX](https://github.com/mitre/cti),
[NIST publication](https://csrc.nist.gov/pubs/sp/800/61/r3/final),
[OpenAI structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs),
[Qdrant quickstart](https://qdrant.tech/documentation/quickstart/).

## Local installation

Requirements: Python 3.12 and Node 22 or newer supported by Vite. Run from the repo root.
PowerShell commands (use `.venv/bin/python` on Linux/macOS):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.lock
Copy-Item .env.example .env
cd frontend
npm ci
cd ..
```

The lockfile records the tested Python environment and marks pywin32 Windows-only.
`backend/requirements.txt` gives maintainable version ranges. Review lock updates
deliberately rather than silently upgrading reproducibility-critical dependencies.

Default mode makes **no paid API calls**. Local token `finpay-local-demo` is only for
loopback demo use. It is not a production identity system.

## Generate data, ingest knowledge, and seed persistence

```powershell
.\.venv\Scripts\python.exe -m scripts.generate_finpay_data
.\.venv\Scripts\python.exe -m scripts.generate_playbooks
.\.venv\Scripts\python.exe -m scripts.generate_incidents
.\.venv\Scripts\python.exe -m scripts.import_mitre_attack --download
.\.venv\Scripts\python.exe -m scripts.prepare_nist --download
.\.venv\Scripts\python.exe -m scripts.seed_database
```

The checked-in extracted MITRE/NIST JSONL enables offline startup. Download commands
refresh it from the official sources and record source hashes. Preserve a corpus
snapshot for each experiment. `python -m scripts.ingest_rag` indexes without seeding.
Stop the backend before opening the same embedded Qdrant path in a separate process.
Qdrant server mode supports separate clients.

For external CSVs, follow `data/raw/paysim/README.md` and
`data/raw/cicids2017/README.md`. Adapters output normalized JSONL and statistics;
they do not fabricate missing benchmarks. No benchmark claim has been evaluated
without its actual CSV.

## Start the backend and frontend

Terminal 1, from the root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Terminal 2:

```powershell
cd frontend
npm run dev -- --port 5175 --strictPort
```

Open [FinPay SOC](http://127.0.0.1:5175). Vite proxies `/api` to the backend.
The API schema is at [Swagger UI](http://127.0.0.1:8000/docs).
API requests require `Authorization: Bearer <ANALYST_TOKEN>` except health checks.
Settings lets a browser tab supply its analyst token. API keys stay server-side.

## Gemini from Google AI Studio

Gemini is supported through Google's OpenAI-compatible endpoint, using the existing
LangChain integration. The key is sent to Google, not OpenAI. Configuration:

```dotenv
APP_MODE=demo
LLM_PROVIDER=gemini
GEMINI_API_KEY=your-private-key
GEMINI_MODEL=gemini-2.5-flash
GEMINI_EMBEDDING_MODEL=gemini-embedding-2
EMBEDDING_PROVIDER=local
ANALYST_TOKEN=your-private-analyst-token
```

Keep demo mode while configuring. The first `scripts.smoke_workflow --live` run
uses Gemini generation with local lexical retrieval, minimizing API requests.
Set `EMBEDDING_PROVIDER=gemini` to test semantic retrieval afterward; corpus indexing
and retrieval then consume Gemini embedding quota. Change `APP_MODE=live` only when
ready to use the provider in the dashboard. A private analyst token must also be
entered in the dashboard Settings after token rotation.

Google lists these models on its [pricing page](https://ai.google.dev/gemini-api/docs/pricing).
Free-tier eligibility and quotas depend on the account/project and can change.
The application does not enable billing, guarantee a free quota, or fall back to
another paid provider. Quota/authentication errors are failed runs. Keep the Google
project on Free tier if paid usage is not intended. Free-tier content may be used
to improve Google products; use the included fictional events and public documents.
See [Google compatibility documentation](https://ai.google.dev/gemini-api/docs/openai).

Never share screenshots of `.env`. Revoke exposed provider keys in AI Studio and
replace them locally. `.env` is excluded from version control.

## Enable live LLM and semantic retrieval

Start with one integration check before the full comparison suite. Configure the
key, model and a private analyst token in `.env`, then run:

```powershell
.\.venv\Scripts\python.exe -m scripts.smoke_workflow --live
```

This enables the configured provider's generation and selected embedding mode for one
fictional account-takeover incident; provider charges or quotas may apply. It indexes the corpus in an isolated in-memory
Qdrant instance and writes `research/results/live_smoke.json`, preserving existing
dashboard evaluation results and incident records. It does not change `.env` mode.
It checks all five agents and human-review requirements, not semantic correctness.
Without `--live`, the same command runs entirely offline. Configuration errors are
reported without printing credentials. A failed provider call is not a passing test.

Set in your private `.env`:

```dotenv
APP_MODE=live
OPENAI_API_KEY=your-private-key
OPENAI_MODEL=your-available-structured-output-model
EMBEDDING_PROVIDER=openai
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
ANALYST_TOKEN=your-private-analyst-token
```

Restart/reindex. Model names are not hard-coded in the workflow. The selected model
must support structured outputs and the configured low-temperature setting. Provider
failures are recorded as failed runs; demo output is never substituted silently.
Semantic indexing and live experiments can incur API charges. The default lexical
embedding uses hashed token counts; it is explicitly **not semantic retrieval**.

## Docker

```powershell
docker compose up --build
```

Open [Docker dashboard](http://localhost:8080). Compose supplies PostgreSQL, Qdrant,
FastAPI and nginx-served React, health checks and named volumes. It binds published
ports to loopback. On first start the backend seeds fictional events and indexes
the included corpus. See `docs/deployment.md` for environment and verification steps.
Docker configuration is provided but was not runtime-tested on the implementation host.

## Tests and experiments

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m scripts.evaluate
.\.venv\Scripts\python.exe -m scripts.plot_results
cd frontend
npm run build
```

Results go to `research/results/` and figures to `research/figures/`. The UI reads the
JSON files, not constants. `predictions.json` retains per-case outputs and provenance.
The evaluator uses 128 held-out cases by default. Detection, classification, evidence,
retrieval and measured latency are executable. Failed live cases are retained with
coverage rather than disappearing from denominators without disclosure.

After configuring live mode, explicitly run:

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate --live
```

This runs four architectures and five ablations on the same test cases. For a smoke
run use `--max-scenarios 3 --output research/results/live-smoke`; it is a prefix sample,
not a representative paper result. Offline runs mark LLM architectures `not_run` and
label deterministic ablations as offline demos. See `docs/evaluation.md` for rubrics.

## Panel demo

1. Open Overview and explain that all records are fictional or imported research data.
2. Select a critical account-takeover alert in the priority queue.
3. Inspect the actual failed logins, successful session and transfers.
4. Click **Investigate**. The five steps reflect actual backend execution; offline
   nodes can complete too quickly to observe every intermediate state.
5. Expand retrieved sources and risk factors. Distinguish hypothesis, risk and confidence.
6. Record **Needs review**; this saves feedback without changing any real account.
7. Open Reports, print/download a report, then show measured Evaluation results.

Screenshots are captured from the running application during browser QA and stored
under `docs/screenshots/` when available; no mock screenshot should be presented as
execution evidence.

## Research paper and limitations

Research question: does multi-agent RAG improve investigation accuracy, grounding,
explainability and response quality relative to rule-only, single-LLM and RAG-only?
Report model/version, corpus hash, config hashes, split, seed, failures, token usage
and latency. Negative results are valid. Do not claim superiority from the offline demo.

This is a small, hand-designed synthetic benchmark with shared signal primitives.
It does not validate real bank safety. Risk/confidence are uncalibrated heuristics;
test labels can represent malicious intent that is not observable. The API uses one
shared analyst token, in-process background tasks, bounded local-volume data and
schema creation rather than a production migration/queue/identity stack. Semantic
entailment needs human review. Only conservative T1110 mapping is automatically
validated; other LLM mappings are withheld. No reranking or hybrid semantic retrieval
claim is made. Network rules are illustrative, not complete IDS coverage.

Future work: independently authored test scenarios, calibrated confidence, dedicated
job queue, migrations, analyst roles, verified claim entailment, broader evidence-backed
MITRE validation, benchmark experiments and measured hybrid retrieval.

Detailed guides: `docs/architecture.md`, `dataset.md`, `detection.md`, `rag.md`,
`agents.md`, `evaluation.md`, `deployment.md` and `implementation-status.md`.
