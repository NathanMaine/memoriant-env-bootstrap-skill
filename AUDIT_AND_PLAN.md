# Audit and plan: memoriant-env-bootstrap-skill

## 1. Platform intent and definition of successful completion

A Markdown-only Claude Code plugin (also declares Codex CLI and Gemini CLI support): one skill and one agent that scan a project and write `bootstrap.sh` and `ONBOARDING.md`.

- **Outcome:** the documented install loads the plugin; the generated `bootstrap.sh` runs in a fresh non-interactive bash shell and sets up the detected stack.
- **Failure semantics:** scripts stop on error (`set -euo pipefail`), can be rerun, and do not overwrite existing files without asking.
- **Boundaries:** `.env` is never read; no secrets in output.
- **Verification:** `claude plugin validate .` and `python3 -m unittest discover -s tests -v`.

## 2. Baseline health

| Check | Result |
|---|---|
| Tests | none existed (0/0/0) |
| `claude plugin validate .` (2.1.207) | failed, 1 error: `agents: Invalid input` |
| Linter / typechecker | none configured; no code to check |

## 3. Findings

| ID | Severity | Status | Category | Location | Gap / failure mode | Proposed fix | Verification |
|---|---|---|---|---|---|---|---|
| F1 | P0 | COMPLETED | Manifest | `.claude-plugin/plugin.json:22` (original) | `"agents": "./agents/"` is rejected, so the plugin fails to load | Remove the key; `agents/` is discovered by default | `test_manifest_is_valid` |
| F2 | P1 | COMPLETED | Install docs | `README.md` Installation, `gemini-extension.json` `install.claude_code` | `claude mcp add <name>` errors; cloning into `~/.claude/plugins/` installs nothing | Clone into `~/.claude/skills/`, or `--plugin-dir` | `tests/test_plugin_install.py` |
| F3 | P1 | COMPLETED | Correctness | `skills/env-bootstrap/SKILL.md:53`, `:250` | `.nvmrc` maps to a bare `nvm use` in the script. nvm is a shell function that a script does not inherit, so it exits 127 and `set -e` stops the whole bootstrap | Source `nvm.sh --no-use`, then `nvm install` | `tests/test_nvm_step.py` |
| F4 | P2 | OPEN | Correctness | `skills/env-bootstrap/SKILL.md:42`, `:44` | `pip install -e .` rows create no virtual environment (the `requirements.txt` row does); this fails on externally managed Python installs | Create and activate `.venv` in those rows | Run a generated script on such a system |
| F5 | P3 | OPEN | Idempotency | `skills/env-bootstrap/SKILL.md:95` | The table shows an unguarded `cp .env.example .env`; only the example script (`:166`) guards it | Put the guard in the table | Rerun a generated script |
| F6 | P3 | OPEN | Logic | `skills/env-bootstrap/SKILL.md:41`, `:42` | A Poetry `pyproject.toml` normally has `[build-system]` too, so both rows match | State that Poetry takes precedence | Review |
| F7 | P3 | OPEN | Completeness | `skills/env-bootstrap/SKILL.md` Step 4 and Output Format | Output is called executable and run as `./bootstrap.sh`, but no step sets the executable bit | Add `chmod +x` | Check file mode after a run |

## 4. Remediation batch, backlog and open decisions

**Batch (executed):** F1, F2, F3.

**Deferred:** F4 to F7.

**Open product decisions / unverified:**
- `codex` and `gemini` commands could not be checked: neither CLI is available here.
- F3 is tested with a stub `nvm.sh`; real nvm was not run.
- The git clone itself was not run (no network). The fixes have to be pushed before a fresh clone gets them.

## 5. Final health

| Check | Baseline | Final |
|---|---|---|
| Tests (pass/fail/error) | 0/0/0 | 4/0/0 (all 4 failed before the fixes) |
| `claude plugin validate` errors | 1 | 0 |
