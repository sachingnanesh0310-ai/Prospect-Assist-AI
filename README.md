# Prospect Assist AI

An AI copilot for IDBI Bank RMs and digital channels. It mines a customer's
**transaction, UPI, and MSME financial signals** to surface exactly:

- **Who** to approach next (ranked prospect worklist)
- **Why** (an explainable, compliance-friendly reason)
- **What to say** (talking points + a ready-to-use opening line)

Built for **IDBI Innovate**.

## Why this exists

RMs sit on huge volumes of transaction, UPI, and MSME data per customer, but
turning that into a same-day, actionable sales conversation is manual and
slow. Prospect Assist AI automates the mining + ranking step so RMs spend
their time on the conversation, not the analysis.

## How it works

1. **Ingest signals** — transaction behavior, UPI usage patterns, and MSME/GST
   data per customer (`app/models.py`).
2. **Score** — a transparent, rule-weighted scoring engine
   (`app/scoring.py`) evaluates each customer against product fit criteria
   (working capital loans, premium accounts, merchant payment solutions).
   Every score comes with a plain-language reason, so an RM or compliance
   reviewer can see exactly why a customer was flagged.
3. **Serve** — a FastAPI service (`app/main.py`, `app/routers/prospects.py`)
   exposes ranked recommendations over a REST API, ready to plug into an RM
   dashboard or a digital channel.

> The scoring engine is intentionally rule-based and explainable for this
> submission. The same `score_customer()` interface is designed so a trained
> ranking model can be swapped in without changing the API contract.

## Project structure

```
prospect-assist-ai/
├── app/
│   ├── main.py              # FastAPI app entrypoint
│   ├── models.py             # Pydantic schemas (signals + recommendations)
│   ├── scoring.py            # Rule-weighted scoring / recommendation engine
│   ├── routers/
│   │   └── prospects.py      # /prospects API endpoints
│   └── data/
│       └── sample_customers.json  # Mock data for local demo
├── requirements.txt
└── README.md
```

## Running locally

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API is now live at `http://127.0.0.1:8000`, with interactive docs at
`http://127.0.0.1:8000/docs`.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Service health/info |
| GET | `/prospects/` | Ranked list of all sample prospects, highest priority first |
| GET | `/prospects/{customer_id}` | Recommendation for a single customer |
| POST | `/prospects/score` | Score an arbitrary customer profile passed in the request body |

### Example

```bash
curl http://127.0.0.1:8000/prospects/
```

Returns each customer with their top-ranked product recommendation(s),
the reasoning behind each score, ready-to-use talking points, and a
suggested opening line for the RM.

## Compliance by design

Every recommendation carries `compliance_notes` — reminders such as
"confirm current published rates before quoting" or "verify KYC
requirements" — so the tool nudges the RM toward compliant conversations
rather than overpromising.

## Roadmap

- Swap the rule-based scorer for a trained ranking model
- Real-time signal ingestion from core banking, UPI switch, and GST data feeds
- RM-facing dashboard (web UI) on top of this API
- Feedback loop: track which recommendations converted, to retrain scoring weights

## Team / Hackathon

Built for **IDBI Innovate**, in partnership with AWS (Knowledge Partner),
H2S (Powered by), and ACC (Technology Partner).
