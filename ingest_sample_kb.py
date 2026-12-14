import argparse
from pathlib import Path

from app.core.config import get_settings
from app.rag.vectorstore import add_documents, reset_collection
from app.services.ingestion import load_file, chunk_documents


def main() -> None:
    parser = argparse.ArgumentParser(description="Index the sample HR knowledge base.")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="drop the Qdrant collection first (clean re-index)",
    )
    args = parser.parse_args()

    settings = get_settings()

    if args.reset:
        reset_collection()
        print("Collection reset.")

    folder = Path(settings.sample_kb_dir)
    files = [p for p in folder.iterdir() if p.is_file()]

    all_docs = []
    for path in files:
        all_docs.extend(load_file(path))
    chunks = chunk_documents(all_docs)
    ids = add_documents(chunks)
    print(
        f"Indexed {len(files)} files -> {len(chunks)} chunks -> "
        f"{len(ids)} Qdrant vectors"
    )


if __name__ == "__main__":
    main()
