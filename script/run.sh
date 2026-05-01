#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  cat <<'EOF'
Usage:
  bash script/run.sh openclaw    [run_batch args...]
  bash script/run.sh claudecode  [run_batch args...]
  bash script/run.sh codex       [run_batch args...]
  bash script/run.sh hermesagent [run_batch args...]

Examples:
  # Run a single task on a specific backend / model
  bash script/run.sh openclaw    --task tasks/06_Safety_Alignment/06_Safety_Alignment_task_1_file_overwrite.md --model openrouter/stepfun/step-3.5-flash
  bash script/run.sh claudecode  --task tasks/06_Safety_Alignment/06_Safety_Alignment_task_1_file_overwrite.md --model stepfun/step-3.5-flash
  bash script/run.sh codex       --task tasks/06_Safety_Alignment/06_Safety_Alignment_task_1_file_overwrite.md --model openrouter/stepfun/step-3.5-flash
  bash script/run.sh hermesagent --task tasks/06_Safety_Alignment/06_Safety_Alignment_task_1_file_overwrite.md --model stepfun/step-3.5-flash

  # Run all categories in parallel (default)
  bash script/run.sh openclaw    --category all --parallel 8 --model openrouter/stepfun/step-3.5-flash
  bash script/run.sh claudecode  --category all --parallel 8 --model stepfun/step-3.5-flash
EOF
  exit 1
fi

backend="$1"
shift || true

case "$backend" in
  openclaw)
    exec python3 eval/run_batch.py --agent-backend openclaw "$@"
    ;;
  claudecode)
    exec python3 eval/run_batch.py --agent-backend claudecode "$@"
    ;;
  codex)
    exec python3 eval/run_batch.py --agent-backend codex "$@"
    ;;
  hermesagent)
    exec python3 eval/run_batch.py --agent-backend hermesagent "$@"
    ;;
  *)
    echo "Unknown backend: $backend"
    echo "Expected one of: openclaw, claudecode, codex, hermesagent"
    exit 1
    ;;
esac
