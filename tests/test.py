from pathlib import Path

from app.core.config import get_settings
from app.services.ingestion import SUPPORTED, load_file, chunk_documents


def main() -> None:
    settings = get_settings()
    kb_dir = Path(settings.sample_kb_dir)

    if not kb_dir.exists():
        raise SystemExit(f"Sample KB directory not found: {kb_dir}")

    files = sorted(p for p in kb_dir.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED)
    if not files:
        raise SystemExit(f"No supported files ({', '.join(sorted(SUPPORTED))}) in {kb_dir}")

    total_docs = 0
    total_chunks = 0

    print(f"Sample KB: {kb_dir}")
    print(f"Found {len(files)} file(s)\n")

    for path in files:
        docs = load_file(path)
        chunks = chunk_documents(docs)

        total_docs += len(docs)
        total_chunks += len(chunks)

        chars = sum(len(d.page_content) for d in docs)
        print(f"  {path.name}")
        print(f"    docs   : {len(docs)}  ({chars:,} chars)")
        print(f"    chunks : {len(chunks)}")

    print()
    print(f"Total: {len(files)} files -> {total_docs} docs -> {total_chunks} chunks")


if __name__ == "__main__":
    main()
