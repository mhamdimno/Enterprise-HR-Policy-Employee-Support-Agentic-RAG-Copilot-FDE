"""Create/update the Hugging Face Space for the ANMG HR Policy Copilot.

Free Docker Space (CPU basic: 2 vCPU, 16 GB RAM). The app runs fully
self-contained: embedded Qdrant at /data/qdrant, sample KB seeded on boot,
embedding model baked into the image.

Usage:
    hf auth login                      # or: huggingface-cli login
    python deploy/deploy_hf.py         # repo id defaults to <you>/anmg-hr-policy-copilot

    python deploy/deploy_hf.py --repo-id mhamdimno/anmg-hr-policy-copilot --private
"""

import argparse
import secrets
import shutil
import sys
import tempfile
from pathlib import Path

from huggingface_hub import HfApi

ROOT = Path(__file__).resolve().parents[1]
CARD = Path(__file__).with_name("huggingface") / "README.md"

IGNORE_DIRS = {
    ".git", ".vscode", ".idea", ".venv", "venv", "env", "__pycache__",
    ".pytest_cache", "docs", "evals", "tests", "uploads", "portfolio_update",
    "build", "dist",
}
IGNORE_FILES = {".env", ".DS_Store"}


def load_env() -> dict[str, str]:
    values: dict[str, str] = {}
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def stage(space_readme: Path) -> Path:
    staging = Path(tempfile.mkdtemp(prefix="hf-space-"))

    def ignore(directory: str, names: list[str]):
        skipped = []
        for name in names:
            if name in IGNORE_DIRS or name in IGNORE_FILES:
                skipped.append(name)
            elif name.endswith((".pyc", ".pyo", ".log")):
                skipped.append(name)
        return skipped

    shutil.copytree(ROOT, staging, dirs_exist_ok=True, ignore=ignore)

    # HF renders the card from README.md, so swap in the Space card.
    shutil.copyfile(space_readme, staging / "README.md")

    # Never ship local runtime state.
    for relative in ("data/audit.db", "data/qdrant"):
        target = staging / relative
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()

    return staging


def main() -> int:
    parser = argparse.ArgumentParser(description="Deploy to a Hugging Face Docker Space.")
    parser.add_argument("--repo-id", help="e.g. mhamdimno/anmg-hr-policy-copilot")
    parser.add_argument("--private", action="store_true", help="create a private Space")
    parser.add_argument("--skip-secrets", action="store_true", help="do not push API keys")
    args = parser.parse_args()

    api = HfApi()
    try:
        username = api.whoami()["name"]
    except Exception:
        print("Not authenticated. Run:  hf auth login", file=sys.stderr)
        return 1

    repo_id = args.repo_id or f"{username}/anmg-hr-policy-copilot"
    print(f"Target Space: {repo_id}")

    api.create_repo(
        repo_id=repo_id,
        repo_type="space",
        space_sdk="docker",
        private=args.private,
        exist_ok=True,
    )

    staging = stage(CARD)
    print(f"Uploading {sum(1 for p in staging.rglob('*') if p.is_file())} files ...")
    api.upload_folder(
        repo_id=repo_id,
        repo_type="space",
        folder_path=str(staging),
        commit_message="Deploy ANMG HR Policy Copilot",
    )

    if not args.skip_secrets:
        env = load_env()
        groq_key = env.get("GROQ_API_KEY", "")
        tavily_key = env.get("TAVILY_API_KEY", "")
        admin_key = env.get("ADMIN_API_KEY") or secrets.token_urlsafe(24)

        if groq_key:
            api.add_space_secret(repo_id, "GROQ_API_KEY", groq_key)
            print("Set secret GROQ_API_KEY")
        else:
            print("WARNING: GROQ_API_KEY missing; the Space cannot answer questions.")

        if tavily_key:
            api.add_space_secret(repo_id, "TAVILY_API_KEY", tavily_key)
            print("Set secret TAVILY_API_KEY")

        api.add_space_secret(repo_id, "ADMIN_API_KEY", admin_key)
        print("Set secret ADMIN_API_KEY (generated)" if not env.get("ADMIN_API_KEY")
              else "Set secret ADMIN_API_KEY")

    api.add_space_variable(repo_id, "APP_ENV", "production")
    api.add_space_variable(repo_id, "QDRANT_LOCAL_PATH", "/data/qdrant")
    api.add_space_variable(repo_id, "RATE_LIMIT_PER_HOUR", "40")

    print("\nDone. Build logs: https://huggingface.co/spaces/%s" % repo_id)
    print("App URL (after the build finishes): https://%s.hf.space" % repo_id.replace("/", "-"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
