from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException, Header
from langchain_core.documents import Document
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.rag.workflow import ask
from app.rag.vectorstore import add_documents
from app.security.guardrails import check_input, check_output, scan_document
from app.services.audit import write_audit, write_security_event
from app.services.ingestion import load_file, chunk_documents, SUPPORTED

router = APIRouter(prefix="/api")

settings = get_settings()

BLOCKED_REPLY = (
    "I can't help with that request. Please ask an HR policy or employee-support question."
)


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=3000)


@router.get("/health")
def health():
    return {"status": "ok", "service": settings.app_name}


@router.get("/security")
def security_status():
    return {
        "enabled": settings.security_enabled,
        "block_injection": settings.security_block_injection,
        "redact_pii": settings.security_redact_pii,
        "redact_before_llm": settings.security_redact_before_llm,
        "max_input_chars": settings.security_max_input_chars,
    }


@router.post("/chat")
def chat(payload: ChatRequest):
    input_guard = check_input(payload.question)
    if input_guard.action != "allow":
        write_security_event("input", input_guard.summary(), payload.question)

    if not input_guard.allowed:
        trace = ["Security → input blocked", *input_guard.reasons]
        write_audit(payload.question, "blocked_input", trace)
        return {
            "answer": BLOCKED_REPLY,
            "source_used": "blocked_input",
            "trace": trace,
            "citations": [],
            "rewritten_query": payload.question,
            "security": {"input": input_guard.summary()},
        }

    question = input_guard.text
    try:
        result = ask(question)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    output_guard = check_output(result["answer"])
    if output_guard.action != "allow":
        write_security_event("output", output_guard.summary(), payload.question)

    trace = list(result.get("trace", []))
    if output_guard.action == "redact":
        trace.append(
            f"Security → {len(output_guard.findings)} sensitive value(s) redacted from answer"
        )

    write_audit(payload.question, result["source_used"], trace)
    return {
        "answer": output_guard.text,
        "source_used": result["source_used"],
        "trace": trace,
        "citations": result.get("citations", []),
        "rewritten_query": result.get("current_query", question),
        "security": {
            "input": input_guard.summary(),
            "output": output_guard.summary(),
        },
    }


@router.post("/ingest")
async def ingest(file: UploadFile = File(...), x_admin_key: str = Header(default="")):
    if x_admin_key != settings.admin_api_key:
        raise HTTPException(status_code=401, detail="Invalid admin key")
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in SUPPORTED:
        raise HTTPException(
            status_code=400, detail=f"Supported: {', '.join(sorted(SUPPORTED))}"
        )

    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    dest = upload_dir / Path(file.filename).name
    dest.write_bytes(await file.read())

    docs = load_file(dest)

    # Leak layer: never index raw PII/secrets.
    redacted = 0
    categories: set[str] = set()
    if settings.security_enabled:
        safe_docs = []
        for doc in docs:
            guard = scan_document(doc.page_content)
            redacted += len(guard.findings)
            categories.update(guard.categories)
            safe_docs.append(Document(page_content=guard.text, metadata=doc.metadata))
        docs = safe_docs
        if redacted:
            write_security_event(
                "ingest",
                {"action": "redact", "categories": sorted(categories),
                 "reasons": [f"{redacted} sensitive value(s) removed before indexing"]},
                dest.name,
            )

    chunks = chunk_documents(docs)
    ids = add_documents(chunks)
    return {
        "message": "Document indexed",
        "file": dest.name,
        "chunks": len(chunks),
        "ids_created": len(ids),
        "redacted_values": redacted,
        "redacted_categories": sorted(categories),
    }
