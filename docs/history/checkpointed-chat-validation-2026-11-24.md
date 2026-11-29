# Checkpointed chat validation — 2026-11-24

Scope: process-local numbered conversations and explicit recovery of recognized
temporary agent failures. See [policy](../specs/2026-11-24-checkpointed-chat.md).

## Results

- `uv sync --frozen`: passed; 157 packages checked, no dependency changes.
- `uv run ruff check .`: passed.
- `uv run mypy declaw declaw_plugin_sdk`: passed; 100 source files checked.
- `uv run pytest -q -rs`: 796 passed, 14 skipped in 28.99 seconds.
  All reported skips concern Windows path, NTFS stream or short-name semantics
  on this macOS environment.
- Relative Markdown file-link checks on the changed documentation: no missing targets.
- `git diff --check`: passed.

New regression tests first failed because graph assembly did not accept an
injected checkpointer. The malformed large-number switch case also failed before
argument conversion was guarded. Deterministic coverage exercises isolated A/B/A
continuation, command rejection, failure status isolation, system seeding, stale
retry state, repeated failures, classifier decisions, snapshot inspection errors,
and debug boundaries. Post-tool model recovery executes the successful tool once.

An additional offline check used the actual context-window wrapper with a
one-token hard cap: overflow blocked recovery, retained the original checkpointed
human message and prevented model invocation.

Independent review found no blocking correctness or recovery-safety issue.
Its lint/comment findings were corrected; suggested stale-retry and debug-boundary
coverage was added before the final suite run.

## Limits

No manual interactive chat session or model-quality benchmark was performed.
The saver and conversation catalog are in-memory only. Explicit retry covers the
approved temporary agent failures; unknown failures and uncertain tool effects
remain blocked. Checkpoints do not undo external actions or guarantee exactly-once
effects. No automatic retry, historical replay UI, disk persistence or approval
interrupt workflow was added.

## Follow-up validation

The next change replaced the explicit retry command with ordinary follow-up
messages. Scripted tests verified that both finishing the original request and
changing direction preserve the saved tool result and execute the tool once.
The tests also exercised first-call failure, failure isolation, a blocked
follow-up, a stale checkpoint and an unreadable checkpoint.

Frozen sync, Ruff, mypy and local documentation links passed. The full
`uv run pytest -q -rs` run passed with 798 tests and 14 Windows-only skips.
The full run used localhost and keychain access after the sandboxed run
reported permission errors.
