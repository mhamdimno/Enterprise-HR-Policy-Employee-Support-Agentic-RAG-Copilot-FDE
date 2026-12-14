# Case Study — Al Noor Medical Group HR Policy Copilot

> **Synthetic portfolio project.** Al Noor Medical Group (ANMG) is a fictional three-branch Saudi hospital network. Every policy, employee, branch and figure is synthetic. This is a self-initiated Forward Deployed Engineering (FDE) demo — not a real client, not production, and not connected to any real HR system.

## 1. Context

ANMG operates three hospital branches: **Riyadh Main**, **Jeddah** and **Dammam**. Its HR function maintains policy documents covering annual, sick, Hajj and maternity leave; Eid and public holidays; payroll and **GOSI**; end-of-service benefits (**EOSB**); onboarding and **Iqama**; Saudization (**Nitaqat**); benefits; conduct; expenses; and data protection under the **PDPL**.

## 2. Problem

Employees repeatedly ask HR the same questions because:

- the correct policy is hard to find across many documents and branches;
- keyword search returns too many, or the wrong, documents;
- generic chatbots invent policy details;
- internal documents may not cover current Saudi regulations;
- some questions need fresh external information.

The business needs an HR copilot that answers from **trusted private knowledge first**, knows when its evidence is **weak**, falls back to the **web** only then, and **never leaks sensitive data**.

## 3. Users and jobs to be done

| User | Job |
|---|---|
| Employee | Get a grounded answer to a leave, benefit or payroll question |
| HR staff | Reduce repetitive questions; add and update policy documents safely |
| HR leadership | Trust that answers are policy-grounded, auditable and leak-safe |

## 4. Solution overview

A **LangGraph Agentic RAG** copilot behind a FastAPI service and a small web UI:

![ANMG HR Policy Copilot architecture](architecture.png)

```text
Question → security input guard → router
  ├─ casual chat → direct answer
  └─ HR/policy → Qdrant retrieval → evidence grade
        ├─ GOOD → grounded answer from private KB
        └─ WEAK → Tavily web search → grade → answer or rewrite/retry
→ security output guard → audited response
```

Key behaviours:

- **Private-first retrieval** from a Qdrant knowledge base.
- **Evidence grading** before answering; no blind generation.
- **Web fallback** only when internal evidence is weak, clearly labelled external.
- **Query rewriting and bounded retries**; honest "insufficient evidence" instead of hallucination.
- **Visible decision trace** for transparency and debugging.

## 5. Security and leak prevention

Enterprise HR data makes safety the point of the project. A dependency-free guardrail layer (`app/security/guardrails.py`) covers the whole request lifecycle:

| Stage | Control |
|---|---|
| Input | Blocks prompt-injection / jailbreak and secret-extraction; enforces length limits; detects PII |
| Before LLM | Masks PII/secrets in retrieved KB and web context so nothing sensitive reaches a third-party model |
| Output | Redacts PII/secrets; blocks system-prompt leakage |
| Ingestion | Scans uploaded documents and removes PII/secrets before indexing |
| Audit | Writes every guardrail decision to `security_events` in SQLite |

PII categories: email, phone, SSN, IBAN, payment cards (validated with Luhn), and API-key patterns. `/api/security` exposes the active controls.

## 6. Evaluation

`evals/run_eval.py` mixes guardrail and live agent cases (`evals/cases.jsonl`):

- Guardrails: injection, secret extraction, benign questions, PII redaction.
- Agent: routing, private-KB source, groundedness keywords, PII-leak detection, latency.

Latest synthetic run: **14/14 passed, 0 PII leaks** (`evals/report.json`). Guardrail unit tests: **8/8** (`tests/test_guardrails.py`).

These are reproducible checks on synthetic data — they prove the logic and the safety behaviour, not real-world field accuracy.

## 7. Deployment

The app ships as a production-shaped container (`Dockerfile`):

- CPU-only torch, embedding model baked in, non-root user, healthcheck
- embedded Qdrant with the sample KB seeded on first boot (no external DB needed)
- per-IP rate limiting on `/api/chat`; ingestion disabled unless a strong `ADMIN_API_KEY` is set

Free hosting used: **Hugging Face Spaces (Docker)** — 2 vCPU / 16 GB RAM, public URL.
`deploy/deploy_hf.py` creates the Space and sets the API keys as secrets; a Render
blueprint (`deploy/render.yaml`) is included as an alternative. Vercel is not
suitable: serverless functions cannot run `torch`/`sentence-transformers` or hold
an embedded vector index.

## 8. Technology

Python · LangGraph · FastAPI · Qdrant · Groq (`openai/gpt-oss-20b`) · HuggingFace `all-MiniLM-L6-v2` (local embeddings) · Tavily · SQLite · HTML/CSS/JS · Docker.

## 9. What is simulated vs. genuinely built

| Simulated / synthetic | Genuinely implemented |
|---|---|
| ANMG, branches, employees, policies | FastAPI service, LangGraph agent, Qdrant retrieval |
| Illustrative Saudi HR figures | Groq LLM calls, local HF embeddings, web fallback |
| Synthetic KB documents | Guardrails, audit trail, evaluation harness, tests |

Saudi Labor Law, GOSI, Nitaqat and PDPL are described for realism; this is **not** legal or HR advice.

## 10. Limitations and next steps

- Policies are synthetic and illustrative; a real deployment needs legal/HR sign-off.
- Guardrails are regex/heuristic based; production would add a classifier and a policy engine.
- Add authentication, rate limiting and per-role access.
- Add retrieval metrics (precision@k, groundedness scoring) and a larger eval set.
- Consider Arabic-language retrieval and answer generation.

## 11. Lessons learned

- In regulated domains, **evidence grading and refusal** matter more than fluent answers.
- Security must be **layered** — input, context, output and ingestion — not just a prompt.
- A **visible trace** and audit trail build trust with HR and compliance.
- Synthetic data keeps a portfolio project safe to share while still exercising the full engineering surface.

## 12. Links

- Tawseem — AI insurance-claims reconciliation (Saudi healthcare): https://github.com/mhamdimno/tawseem
- Portfolio / website: https://github.com/mhamdimno/mywebsite
