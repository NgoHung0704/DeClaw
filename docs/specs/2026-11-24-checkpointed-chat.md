# Checkpointed CLI conversations

The CLI uses one graph and one `InMemorySaver` per assembled brain. Checkpoints
and conversation metadata disappear on process exit. No database or persistent
conversation catalog is introduced.

## Commands and ownership

`/new` creates and selects a numbered conversation; `/threads` lists numbers,
status and the active marker; `/switch <number>` selects an existing conversation.
`/exit` and `/quit` stop the REPL.
Commands and invalid slash inputs never enter model context. Invalid selection
leaves the active conversation unchanged. Messages and errors support English
and French.

The REPL owns stable number-to-UUID mappings, status and a short last error.
The checkpointer owns graph messages and pending execution. Each new turn submits
only fresh input; an explicitly supplied system instruction is seeded once per
empty thread. Trimming changes only the model-facing view. System prompts,
compaction and episodic-memory wrappers are not enabled by this change.

## Failure and recovery

Successful execution clears the last error and marks the conversation ready.
A recognized temporary model failure leaves the conversation interrupted and
preserves the checkpointed request, tool calls and results. The CLI invites the
user to send a message to continue or change direction. The model interprets
that message as new input on the same thread, with prior messages subject to the
usual context window. LangGraph retains the failed task metadata separately
from the transcript.

An interrupted conversation requires a failed agent task with exactly `agent`
pending and no interrupts. The escaping exception must be `ConnectionError`,
an HTTPX timeout or network failure, or an Ollama `ResponseError` with status
429, 502, 503 or 504. The REPL rechecks the saved task before accepting a
follow-up. Other failures and state inspection errors leave the conversation
blocked. Blocked conversations reject new input, while other chats and local
commands remain available.

A follow-up submits one new human message using the existing thread ID.
Previously completed tools are not replayed by the graph. The model may propose
new tool calls, which go through the usual confirmation and audit checks. The
REPL classifies a follow-up failure using the same rules.

Completed checkpointed tool steps remain recorded, but checkpoints cannot undo
external effects or guarantee exactly-once execution. Tool refusals and approval
denials keep their existing observation path. Confirmation, sanitizer and audit
wrappers remain in place. A blocked thread can be left using `/new` or `/switch`;
repair, abandonment and branching commands are outside this version.

## Validation contract

Use scripted models and harmless tools for isolation, command validation,
first-turn/system-message handling, repeated failures, classifier decisions,
snapshot failures, debug boundaries and post-tool model recovery. Both finishing
the interrupted request and changing direction must keep one original request
and one saved tool result, and execute the tool only once. Legacy direct graph
callers can compile without a checkpointer. `run_chat` requires one. Live Ollama
tests are separate from deterministic proof.
