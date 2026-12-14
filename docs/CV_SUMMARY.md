# CV Summary — Al Noor Medical Group HR Policy Copilot

## One-line

Agentic RAG HR policy copilot for a fictional Saudi hospital network — LangGraph, Qdrant, Groq and a layered PII leak-prevention/security design.

## Short bullet (for a compact CV)

- **ANMG HR Policy Copilot** *(independent FDE portfolio project, Saudi healthcare simulation, 2026)* — Built an Agentic RAG copilot for a fictional three-branch Saudi hospital network using LangGraph, Qdrant and Groq; private-KB-first retrieval, evidence grading, web fallback, and a security layer that blocks prompt injection, masks PII before the LLM, and audits every decision. 14/14 synthetic evaluation cases, 0 PII leaks.

## Full CV entry

**ANMG HR Policy Copilot — Agentic RAG for a Saudi Hospital Network**
*Independent FDE portfolio project · Saudi healthcare HR simulation · 2026*

Built an end-to-end Agentic RAG copilot for the HR function of a simulated three-branch Saudi hospital network. The LangGraph agent routes employee questions, retrieves from a private Qdrant knowledge base of Saudi HR policy (annual/sick/Hajj/maternity leave, Eid and public holidays, GOSI, end-of-service benefits, Iqama, Nitaqat, PDPL), grades its own evidence, falls back to Tavily web search only when internal knowledge is weak, rewrites weak queries, and returns grounded answers with a visible, audited decision trace.

**Security:** a dependency-free guardrail layer blocks prompt injection and secret extraction, redacts PII/secrets before data reaches a third-party LLM, screens documents at ingestion, blocks system-prompt leakage, and writes every decision to a security audit table.

**Evaluation:** mixed guardrail + live agent harness — 14/14 synthetic cases with zero PII leaks, plus an 8/8 guardrail unit test suite.

**Stack:** Python, LangGraph, FastAPI, Qdrant, Groq (gpt-oss-20b), HuggingFace all-MiniLM-L6-v2, Tavily, SQLite, HTML/CSS/JS, Docker.

**Skills:** Forward Deployed Engineering · Agentic RAG · healthcare HR domain (Saudi Labor Law, GOSI, Nitaqat context) · retrieval evaluation · AI security & data-leak prevention · audit and human-in-the-loop design.

## Skills tags

Agentic RAG · LangGraph · Qdrant · FastAPI · Groq · HuggingFace embeddings · Prompt-injection defense · PII redaction/DLP · RAG evaluation · SQLite audit · Docker · Saudi healthcare domain

## Links

- Tawseem — AI insurance-claims reconciliation: https://github.com/mhamdimno/tawseem
- Portfolio / website: https://github.com/mhamdimno/mywebsite
