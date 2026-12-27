#!/usr/bin/env bash
# mini-harness one-shot setup
# Idempotent: safe to re-run.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

bold() { printf "\033[1m%s\033[0m\n" "$*"; }
ok()   { printf "  \033[32m✓\033[0m %s\n" "$*"; }
fail() { printf "  %s\n" "$*" >&2; exit 1; }

bold "[1/4] Checking tools"
for cmd in uv git python3; do
  command -v "$cmd" >/dev/null || fail "missing: $cmd"
  ok "$cmd: $(command -v "$cmd")"
done

bold "[2/4] Checking local files"
# uv sync can replace an incompatible environment. Leave that choice to the user.
if [[ -e .venv || -L .venv ]]; then
  if [[ -L .venv || ! -f .venv/pyvenv.cfg || ! -x .venv/bin/python ]] ||
     ! .venv/bin/python -I -c 'import os, sys
sys.exit(sys.version_info[:2] != (3, 12) or not os.path.samefile(sys.prefix, ".venv"))'; then
    fail "Expected a local Python 3.12 virtual environment at .venv. Inspect it before retrying."
  fi
fi

if [[ -f .env ]]; then
  ok "keeping existing .env"
elif [[ -e .env || -L .env ]]; then
  fail "Expected a regular file at .env. Inspect it before retrying."
else
  (umask 077; set -C; cat < .env.example > .env)
  ok "created .env from .env.example"
fi

bold "[3/4] Syncing Python 3.12 and development dependencies"
UV_PROJECT_ENVIRONMENT="$ROOT/.venv" uv sync --python 3.12 --locked --inexact --extra dev --quiet
ok ".venv ready ($(.venv/bin/python --version))"

bold "[4/4] Smoke test"
.venv/bin/python - <<'PY'
import anthropic, openai, httpx, pydantic, structlog, rich
print(f"  anthropic={anthropic.__version__}  openai={openai.__version__}  pydantic={pydantic.VERSION}")
PY
ok "imports OK"

echo
bold "Next steps:"
cat <<'EOF'
  1. Activate the environment from the project root: source .venv/bin/activate
  2. Run the offline setup tests: pytest -q scripts/tests
  3. Read docs/daily/day01.md before writing your own ReAct experiment.
     Local vLLM needs no cloud API keys. Edit .env only if using cloud providers.
EOF
