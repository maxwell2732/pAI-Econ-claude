#!/usr/bin/env bash
# PreToolUse hook on Bash|PowerShell for pAI-Econ-claude.
#
# Makes the Stage 7a proof-search budget a hard constraint rather than a
# convention. Every Lean invocation is supposed to go through
# `lean_verification/runner/lean_verify.py`, which reads a persisted counter and
# increments it before spawning the compiler. A direct `lean` or `lake` call
# bypasses the counter, so an agent that reached its attempt limit could simply
# keep going. This hook blocks that route.
#
# It also refuses to let the provider Mathlib project be modified: the harness
# borrows that build read-only, and `lake update`, `lake clean` or an edit there
# would damage an installation this repository does not own.
#
# Protocol: reads the tool call as JSON on stdin. Exit 0 allows. Exit 2 blocks
# and returns stderr to the model as feedback.
#
# Fails open on anything it cannot parse. A hook that blocks the pipeline
# because it could not read its own input is worse than no hook.

set -uo pipefail

payload="$(cat 2>/dev/null || true)"
[ -z "$payload" ] && exit 0

if command -v jq >/dev/null 2>&1; then
  cmd="$(printf '%s' "$payload" | jq -r '.tool_input.command // empty' 2>/dev/null || true)"
else
  cmd="$(printf '%s' "$payload" \
         | grep -o '"command"[[:space:]]*:[[:space:]]*"\(\\.\|[^"\\]\)*"' \
         | head -1 | sed 's/.*"command"[[:space:]]*:[[:space:]]*"//; s/"$//')"
fi
[ -z "$cmd" ] && exit 0

block() {
  printf 'BLOCKED by .claude/hooks/guard-lean.sh\n\n%s\n\n%s\n' "$1" "$2" >&2
  exit 2
}

# The sanctioned entry point names itself, so let it through first. Anything
# invoking lean_verify.py is budget-checked by construction.
case "$cmd" in
  *lean_verify.py*) exit 0 ;;
esac

# ---- Rule 1: Lean and Lake are reached only through the runner --------------
# Matches `lean`, `lake`, `lean.exe`, `lake.exe` as a command word: at the start
# of the string, or after a pipe, semicolon, &&, ||, backtick, or $( .
if printf '%s' "$cmd" \
   | grep -Eq '(^|[|;&(`]|&&|\|\||\$\()[[:space:]]*"?[^"]*\b(lean|lake)(\.exe)?"?[[:space:]]'; then
  # `elan`-mediated version queries are read-only and harmless.
  case "$cmd" in
    *"--version"*|*"--help"*|*"elan toolchain list"*|*"elan show"*) exit 0 ;;
  esac
  block "Direct \`lean\` / \`lake\` invocation is not permitted in this repository." \
"Stage 7a reaches Lean only through the budgeted runner, which persists the
attempt counter to verification/lean/lean_budget.json before starting the
compiler. A direct call bypasses the budget, the wall-clock timeout, the
process-tree kill, the forced \`autoImplicit false\`, and the proof search log.

Use instead:
  python lean_verification/runner/lean_verify.py env-check
  python lean_verification/runner/lean_verify.py attempt --workspace <W> --claim-id <ID>
  python lean_verification/runner/lean_verify.py audit   --workspace <W>

If the budget is exhausted, that is the answer: write VERIFICATION INCOMPLETE
and continue to Stage 7b / Stage 8. Only the researcher extends a budget, with
\`lean_verify.py budget --extend --authorized-by \"human:<name>\"\`.

To probe Mathlib for a lemma name, put \`#check @name\` in a scratch Lean file
and run it through the runner."
fi

# ---- Rule 2: the provider Mathlib project is read-only ----------------------
# Resolve the configured provider, if any, and refuse commands that would write
# to it. The harness depends on that build staying exactly as it is.
provider="${PAI_ECON_LEAN_PROJECT:-}"
if [ -z "$provider" ] && [ -n "${CLAUDE_PROJECT_DIR:-}" ] \
   && [ -f "$CLAUDE_PROJECT_DIR/lean_verification/lean_env.json" ]; then
  provider="$(grep -o '"provider_project"[[:space:]]*:[[:space:]]*"[^"]*"' \
              "$CLAUDE_PROJECT_DIR/lean_verification/lean_env.json" 2>/dev/null \
              | head -1 | sed 's/.*:[[:space:]]*"//; s/"$//')"
fi

if [ -n "$provider" ]; then
  norm_provider="$(printf '%s' "$provider" | tr '\\' '/' | tr 'A-Z' 'a-z')"
  norm_cmd="$(printf '%s' "$cmd" | tr '\\' '/' | tr 'A-Z' 'a-z')"
  base_provider="${norm_provider##*/}"
  case "$norm_cmd" in
    *"$norm_provider"*|*"$base_provider"/*)
      if printf '%s' "$norm_cmd" | grep -Eq '\b(rm|mv|cp|rmdir|del|erase|truncate|tee|sed -i|chmod|chown)\b|>[^>]|>>|lake (update|clean|build|exe cache)'; then
        block "This command would write to the provider Mathlib project: $provider" \
"That project is borrowed read-only. Its prebuilt Mathlib is what makes Stage 7a
usable without a multi-hour compile, and this repository does not own it.

All generated proofs, logs and artifacts belong inside the pAI-Econ-claude
workspace: <workspace>/lean_proofs/ and <workspace>/verification/lean/.

If the provider genuinely needs to change, ask the researcher first."
      fi
      ;;
  esac
fi

exit 0
