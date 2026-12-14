# LinkedIn post — ANMG HR Policy Copilot

## Post (copy-paste)

I built a second Saudi healthcare FDE project: an **Agentic RAG HR copilot for a fictional hospital network** — and this one is about making AI *safe* for enterprise data, not just smart.

The setting: **Al Noor Medical Group (ANMG)**, a fictional three-branch Saudi hospital group. HR is buried in policy documents — annual/sick/Hajj leave, Eid holidays, GOSI, end-of-service benefits, Iqama, Nitaqat, PDPL — and employees keep asking the same questions.

What I built:
🔎 A **LangGraph agent** that routes each question, retrieves from a private **Qdrant** knowledge base of Saudi HR policy, **grades its own evidence**, and only falls back to **Tavily** web search when the internal KB is weak.
🇸🇦 **Saudi-first identity** — Saudi Labor Law context, SAR payroll, GOSI, Nitaqat, Eid and Hajj leave — not a generic template.
🛡️ A **security & leak-prevention layer**: blocks prompt injection and secret extraction, masks PII/secrets *before* anything reaches the LLM, screens uploaded documents at ingestion, and audits every decision.
📊 An **evaluation harness** (guardrail + live agent cases) and a guardrail test suite — latest synthetic run: 14/14, zero PII leaks.

The client and data are synthetic. The engineering — integration, retrieval, evaluation, security and audit — is real.

This sits alongside **Tawseem**, my Saudi healthcare insurance-claims reconciliation project:
👉 https://github.com/mhamdimno/tawseem

Code + case study for the HR copilot:
👉 https://github.com/mhamdimno/Enterprise-HR-Policy-Employee-Support-Agentic-RAG-Copilot-FDE
👉 Case study: https://mhamdimno.github.io/mywebsite/projects/anmg-hr-copilot/

More of my work on my site:
👉 https://github.com/mhamdimno/mywebsite

*(Attach `docs/anmg-hr-copilot-demo.mp4` — an 18-second walkthrough of a grounded answer and a blocked prompt-injection attempt.)*

#FDE #ForwardDeployedEngineering #AppliedAI #AgenticRAG #LangGraph #Healthcare #SaudiArabia #AIsecurity #RAG

---

## Shorter variant

Another Saudi healthcare FDE build: an **Agentic RAG HR copilot for a fictional hospital network** (Al Noor Medical Group). LangGraph + Qdrant retrieval, evidence grading, web fallback, and — the part I care most about — a **security layer** that blocks prompt injection, masks PII before the LLM, and audits every decision. Synthetic data, real engineering.

Part of a portfolio with **Tawseem** (Saudi insurance-claims reconciliation):
https://github.com/mhamdimno/tawseem

HR copilot code: https://github.com/mhamdimno/Enterprise-HR-Policy-Employee-Support-Agentic-RAG-Copilot-FDE
Case study: https://mhamdimno.github.io/mywebsite/projects/anmg-hr-copilot/

Full portfolio: https://github.com/mhamdimno/mywebsite

#FDE #AppliedAI #AgenticRAG #Saudi #Healthcare #AIsecurity

---

## Suggested first comment (links, keeps the post clean)

- HR copilot repo: https://github.com/mhamdimno/Enterprise-HR-Policy-Employee-Support-Agentic-RAG-Copilot-FDE
- HR copilot case study (live): https://mhamdimno.github.io/mywebsite/projects/anmg-hr-copilot/
- Tawseem: https://github.com/mhamdimno/tawseem
- Website / CV: https://github.com/mhamdimno/mywebsite
- Demo video to attach: `docs/anmg-hr-copilot-demo.mp4`
- Social image: `docs/anmg-hr-copilot-social.png`
