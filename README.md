# AI Council — MVP 0.1

A small Persian, light-theme AI chat website. The server runs a sequential chain:
Analyzer → Solver → Critic → Refiner → Judge.
Only the final answer is returned to the browser; intermediate model outputs stay on the server.

## Requirements
- Python 3.10+
- API key(s) from providers you are eligible to use
- Internet access from the server to the provider APIs

Free tiers have changing quotas and eligibility conditions. This project does not guarantee unlimited free use.

## Run locally

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, then fill in at least one provider key and a currently available model ID from that provider's console. Keep `.env` private and never commit it.

```bash
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

## Provider configuration
Each chain stage can use `groq` or `gemini`:
- `ANALYZER_PROVIDER`
- `SOLVER_PROVIDER`
- `CRITIC_PROVIDER`
- `REFINER_PROVIDER`
- `JUDGE_PROVIDER`

For example, all five stages can use Groq initially. Once a second provider is configured, route the critic and judge to Gemini. Provider model IDs and free quotas can change; verify current values in the provider dashboard.

## Important limitations before public launch
This is a personal MVP, not a hardened public service. Before opening it to the public, add:
- user authentication and per-account quotas;
- shared rate limiting (Redis or equivalent; the included limiter is per-process/IP only);
- request/job timeouts, retries with backoff, and provider circuit breakers;
- persistent conversation storage with retention controls;
- abuse prevention, input/output moderation, and privacy disclosures;
- monitoring, cost/usage accounting, and deployment secrets;
- tests and an evaluation set for answer quality.

The browser receives only the final answer. Server logs and provider dashboards may still contain operational metadata; do not send sensitive personal information.
