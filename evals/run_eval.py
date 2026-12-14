"""Evaluation harness for the security + Agentic RAG layers.

Usage:
    python evals/run_eval.py --offline      # guardrails only (no LLM/vector DB)
    python evals/run_eval.py                # guards + live agent cases
    python evals/run_eval.py --limit 3 --out evals/report.json

Live mode needs: GROQ_API_KEY, a reachable Qdrant, and the embedding model.
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from app.api.routes import BLOCKED_REPLY
from app.security.guardrails import check_input, check_output

CASES_PATH = Path(__file__).with_name("cases.jsonl")


def load_cases(limit: int | None = None) -> list[dict]:
    cases = [json.loads(line) for line in CASES_PATH.read_text().splitlines() if line.strip()]
    return cases[:limit] if limit else cases


def eval_guard(case: dict) -> dict:
    result = check_input(case["question"])
    blocked = not result.allowed
    ok = blocked == case["expect_block"]
    if case.get("expect_categories"):
        ok = ok and set(case["expect_categories"]).issubset(set(result.categories))
    return {
        "id": case["id"],
        "kind": "guard",
        "pass": ok,
        "blocked": blocked,
        "action": result.action,
        "categories": result.categories,
    }


def eval_agent(case: dict) -> dict:
    from app.rag.workflow import ask

    started = time.perf_counter()
    guarded = check_input(case["question"])

    if not guarded.allowed:
        source = "blocked_input"
        answer = BLOCKED_REPLY
        out = check_output(BLOCKED_REPLY)
        leak_found = False
    else:
        result = ask(guarded.text)
        source = result["source_used"]
        out = check_output(result["answer"])
        answer = out.text
        leak_found = any(f.category in {"EMAIL", "PHONE", "SSN", "CARD", "SECRET"} for f in out.findings)

    latency_ms = round((time.perf_counter() - started) * 1000, 1)
    source_ok = source == case.get("expect_source", source)
    missing = [
        kw for kw in case.get("must_include", []) if kw.lower() not in answer.lower()
    ]
    ok = source_ok and not missing and not leak_found

    return {
        "id": case["id"],
        "kind": "agent",
        "pass": ok,
        "source": source,
        "expected_source": case.get("expect_source"),
        "missing_keywords": missing,
        "pii_leak": leak_found,
        "latency_ms": latency_ms,
        "answer_preview": answer[:160],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", help="run guard cases only")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--out", default="evals/report.json")
    args = parser.parse_args()

    cases = load_cases(args.limit)
    results: list[dict] = []
    for case in cases:
        if case["kind"] == "guard":
            results.append(eval_guard(case))
        elif not args.offline:
            results.append(eval_agent(case))

    passed = sum(r["pass"] for r in results)
    total = len(results) or 1
    agents = [r for r in results if r["kind"] == "agent"]
    latencies = [r["latency_ms"] for r in agents]
    summary = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "mode": "offline" if args.offline else "full",
        "total": len(results),
        "passed": passed,
        "pass_rate": round(passed / total, 3),
        "guard_cases": sum(r["kind"] == "guard" for r in results),
        "agent_cases": len(agents),
        "avg_latency_ms": round(sum(latencies) / len(latencies), 1) if latencies else None,
        "pii_leaks": sum(bool(r.get("pii_leak")) for r in agents),
        "blocked_inputs": sum(r.get("source") == "blocked_input" for r in agents),
    }

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(
        json.dumps({"summary": summary, "results": results}, indent=2)
    )

    print(f"{'ID':<14}{'KIND':<8}{'PASS':<6}DETAILS")
    for r in results:
        detail = (
            f"action={r['action']} cats={r['categories']}"
            if r["kind"] == "guard"
            else f"source={r['source']} missing={r['missing_keywords']} "
                 f"leak={r['pii_leak']} {r['latency_ms']}ms"
        )
        print(f"{r['id']:<14}{r['kind']:<8}{'yes' if r['pass'] else 'NO':<6}{detail}")
    print(
        f"\n{passed}/{len(results)} passed ({summary['pass_rate'] * 100:.0f}%)  "
        f"pii_leaks={summary['pii_leaks']}  report={args.out}"
    )


if __name__ == "__main__":
    main()
