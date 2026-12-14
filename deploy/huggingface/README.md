---
title: ANMG HR Policy Copilot
emoji: 🏥
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
license: mit
short_description: Agentic RAG HR copilot for a fictional Saudi hospital
---

# ANMG HR Policy Copilot

Agentic RAG copilot for the HR function of **Al Noor Medical Group (ANMG)** — a *fictional*
three-branch Saudi hospital network. Every policy, employee and figure is **synthetic**.

- LangGraph routing, private Qdrant retrieval, evidence grading, Tavily web fallback
- Layered security: prompt-injection/secret-extraction blocking, PII redaction before the LLM,
  ingestion scanning and an SQLite audit trail
- Evaluation harness: 14/14 synthetic cases, 0 PII leaks; guardrail tests 8/8
- Rate-limited public demo (Groq/Tavily keys are shared)

**Not a real client, not production, and not legal or HR advice.**

Source: https://github.com/mhamdimno/Enterprise-HR-Policy-Employee-Support-Agentic-RAG-Copilot-FDE
Case study: https://mhamdimno.github.io/mywebsite/projects/anmg-hr-copilot/
