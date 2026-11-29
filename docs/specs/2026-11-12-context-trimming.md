# Context selection and approximate budgets

The normal brain retains full AgentState history and trims only the model-facing
view. This maintenance refactor replaces the custom counter and eviction loop;
that refactor added neither checkpoints nor summarization. Default chat now uses
[checkpointed conversations](2026-11-24-checkpointed-chat.md); summarization remains disabled.

## Counter

As revised on 2026-11-14, configure the library's
`langchain_core.messages.utils.count_tokens_approximately` with
`chars_per_token=3`. Keep its other defaults, including three extra tokens per
message and name counting. A shared `DEFAULT_TOKEN_COUNTER` uses `functools.partial`
to bind this option without reimplementing counting. Core's `estimate_tokens` and
`TokenCounter` alias remain removed; callable injection remains available for tests.
Optional compaction and memory helpers use the same configured counter; their
policies and default activation do not change.

The three-character ratio preserves the earlier character-based margin rather
than adopting the library's four-character default. Counts are not identical to
the old implementation: the library includes more message fields and uses three
overhead tokens rather than four. A 300-character unnamed human message now
estimates 105 tokens (including the role), versus 79 with library defaults.
This is a cautious policy choice, not measured tokenizer accuracy or a guaranteed
upper bound. Exact model limits and representative English, French, code and tool
requests need separate calibration before claiming accuracy.

Tool schemas are not included unless supplied; this refactor does not add schema
budgeting. The plugin chunker's independent `ceil(chars / 3)` estimate is unchanged.
It sizes plain text; chat counts assembled messages including retrieved chunks.
These stages do not require identical counting formulas.

## Selection policy

- Require `0 <= soft_cap <= hard_cap`. Defaults remain 24,000 and 30,720.
- Return a copy unchanged at or below the estimated hard cap.
- Required context is a leading system message plus the latest human message and
  everything after it. Without a human message, the entire input is required.
- Reject required context above the hard cap with `ContextWindowExceededError`,
  a `ValueError` subclass reporting counts and cap without transcript content.
- Above the hard cap, delegate to `trim_messages`: last strategy, leading system
  retained, start on human, no end restriction, no partial messages.
- Try the soft target, then the hard cap when necessary to retain required context.
  If neither selection retains it, return the required context, already checked.
- Preserve object identity, order, IDs and contents. Assume valid incoming tool
  history; this selector prevents boundary damage, not arbitrary malformed history.

Starting at human boundaries may discard more older context than message-by-message
eviction. Retaining the current human turn avoids losing the request behind active
tool exchanges. Explicit overflow is preferred to silent loss or oversized model
requests. No historical fact ranking or automatic content truncation is introduced.

## Failure handling and validation

The wrapper raises before calling the model. English/French REPL failure
rendering reports the exception and retains checkpointed progress. Context overflow
blocks that conversation; unchanged retries are not offered. Other conversations remain usable.
Tools already executed during a failed turn are not undone or automatically retried.

Validate thresholds, complete multi-call exchanges, system/current-turn overflow,
input immutability, model-call suppression, and REPL recovery with deterministic
counters. Run compatibility tests for optional helpers and the Python CI checks.
These checks do not establish exact served-model token accuracy or answer quality.
