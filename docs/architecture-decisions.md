# Active architecture decisions

This index separates current direction from historical discussion. Source
initial inspection date: 2026-10-25; Phase 9 maintenance review: 2026-11-12.
A planned decision does not imply implementation.

| Decision | State and rationale / evidence |
| --- | --- |
| Python 3.12+, uv, LangGraph, Ollama | Current core stack; see `pyproject.toml`, `uv.lock`, `declaw/brain/`. Defaults live in `declaw/config.py`, not in old benchmark notes. |
| Local core with subprocess plugins | Current CLI is one Python application with a process per loaded plugin. Built-in filesystem tools and core document services are not all subprocess plugins. See `declaw/main.py` and `declaw/plugin_host/host.py`. |
| Thin doc-intel plugin | Plugin parses; core owns embeddings, encryption, vector storage, search and citations. Approved [Phase 7–9 roadmap](specs/2026-08-23-phase-7-9-roadmap.md). |
| Retrieval-time sanitization | Screen top-k retrieved chunks and cache verdicts by hash; do not classify every indexed chunk. Same roadmap; `declaw/documents/search.py`. |
| Typed tools, containment, confirmation and audit | Preserve the invariants in [AGENTS.md](../AGENTS.md); see registry, filesystem paths and audit wrappers. |
| Subprocess trust | Allowlisted environment and crash/lifecycle supervision are not OS sandboxing or a barrier to same-user resources/keyring. See `declaw/plugin_host/process.py` and the Phase 7 spec. |
| Credential storage | OS keyring with encrypted fallback; see `declaw/credentials/`. Do not claim keyring is the only implemented backend. |
| Shell execution | Dropped from v0.1: typed document/file actions need no shell, while Docker setup adds end-user burden. If shell returns, approved Docker isolation is required; never add an unsandboxed fallback. See [AGENTS.md](../AGENTS.md#invariants). |
| Gateway and desktop | Phase 9 gateway implemented: loopback-only FastAPI (`declaw/gateway/`) with paste-once token auth, Host/Origin fail-closed policy, rate/body caps, WS chat with validate-before-prompt approvals and default deny, streaming with typed citation side channel, `/ws/events` and a CSP-locked vanilla-JS EN/FR UI. REST supports settings, plugin permissions and reindex requests; document write actions remain chat-only. Windows source desktop implementation exists with open WebView2/recovery acceptance; see the Phase 10 record below. Packaging is the Phase 14 gate. |
| Repository documentation | Markdown status, code map, decisions and dated history are retained. Optional architecture viewers and their site-specific CI were removed by owner request on 2026-10-25; this does not alter the planned product UI. See [documentation index](README.md). |
| Frontend assets | Vanilla JS modules + hand-written local CSS (no frontend build), EN/FR JSON locales with identical key sets, untrusted text via `textContent` only, no Markdown rendering in v0.1. Node's built-in runner executes UI behavior regressions in CI; real-browser checks remain in `phase-9-review.md`. |
| Third-party installation and plugin secrets | v0.1 uses built-ins with enable/disable and one-time audited auto-grants; revocations persist. Third-party installation requires code digests in the signed manifest and removal of built-in auto-grant assumptions. Current signatures cover manifest bytes only. Defer plugin credential APIs until a real plugin needs secrets; see roadmap and host tests. |
| Source attribution and evaluation | Sources derive from retrieval metadata, not model-authored citations. Benchmarks separate development and externally sourced held-out sets; no private client documents in committed fixtures. See `declaw/documents/citations.py`, `declaw/documents/corpus/heldout.py` and the Phase 8b spec. |
| License | Project metadata declares AGPL-3.0-or-later; see `pyproject.toml`. A possible future commercial license is not an implemented distribution/licensing flow. |
| Context budgets | LangChain helper selection and approximate counting configured for three characters per token; preserve the current human turn, reject required-context overflow. [Policy](specs/2026-11-12-context-trimming.md). No exact tokenizer guarantee. |
| Checkpointed CLI conversations | In-memory, per-thread graph history; process-local numbered metadata. A follow-up message can continue a conversation after a recognized temporary model failure. Failed progress is retained; external effects are not rolled back. [Policy](specs/2026-11-24-checkpointed-chat.md). |
| Brain wrappers and prompts | Repair, compaction, memory retrieval and system-prompt activation require measured validation before default wiring. See `declaw/brain/repl.py` and `declaw/main.py`; old Mistral findings are historical, not proof about current Qwen behavior. |

| Phase 9 section-20 decisions | All twelve ratified 2026-11-08 with the design: strict `127.0.0.1` launch (settings stay wider, launcher refuses), paste-once token + HttpOnly cookie, no REST document writes (chat approvals only), permission panel (no first-run consent), hand-written CSS, no Markdown in v0.1, workspace restart-required + model/language new-session, cancelled turns FAILED (no CANCELLED migration), `declaw stop` deferred (DCL-234), validate-before-prompt, plugin enable at next start/disable immediate, one turn per connection. See [the design](specs/2026-11-08-phase-9-gateway-web-ui-design.md) section 20 and [versioned baseline](history/phase-9-baseline-2026-11-08.md). |
| Shared module ownership | Retrieval-source context belongs to `declaw/documents/sources.py`; core document tools do not depend on gateway transport. `declaw/settings_file.py` owns file parsing and workspace composition for both config bootstrap and SettingsService. This maintenance preserves existing precedence, fail-closed path checks, confirmation and audit behavior; see [maintenance design](specs/2026-11-12-phase-9-maintenance-design.md). |

Phase 10 decisions were settled on 2026-11-12 by agent selection explicitly
delegated by the owner. Use the [desktop spec, section 10](specs/2026-11-12-phase-10-tauri-desktop-design.md#10-settled-decisions--2026-11-12): thin Tauri shell on the exact loopback gateway;
owned core with conflict on occupied port; Job Object and private typed IPC;
paste-once bootstrap login; close-to-tray and explicit Quit; source-development
delivery with release acceptance at Phase 14; installed Windows notification
identity/activation deferred to Phase 14 with in-app fallback retained. DCL-144
and release tickets remain open. Phase 9 maintenance integration is complete;
implementation and open M1 acceptance are recorded in the
[dated progress report](history/phase-10-implementation-2026-11-13.md).
The desktop uses the existing gateway policies with an additional
`frame-src 'none'` restriction to prohibit embedded child frames. This does not
widen script/connect/origin grants; future iframe features require review.

Phase 9 depends on the completed sanitizer work. The old requirement that Phase 3
must precede Phase 9 is superseded for the shell-free v0.1 scope. This does not
waive isolation for any future shell feature. Security hardening remains a release
gate; component completion is not production certification.

When changing a decision, record the trigger, chosen behavior, alternatives and
evidence in a dated spec/ADR under `docs/`, then update this index. Keep concise
dated validation reports under `history/`; completed long logs may remain in Git
history instead of the working tree. Ask the user when a security or architecture
choice remains unresolved rather than treating a historical idea as approved.
