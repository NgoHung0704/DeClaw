# DeClaw — Tickets

> Backlog and historical ticket ledger. Current implementation is tracked in [project status](docs/project-status.md); [active decisions](docs/architecture-decisions.md) and approved specs override superseded ticket wording. Mark `[x]` only with implementation evidence. Phase 3 is deferred for the shell-free v0.1 scope; security gates still apply. For gateway maintenance see the [ratified Phase 9 design](docs/specs/2026-11-08-phase-9-gateway-web-ui-design.md); the readiness assessment is historical.

Repository maintenance (2026-11-12): dependency/scaffold cleanup, phase-branch CI,
shared document-source context and settings-file ownership are recorded in the
[maintenance report](docs/history/phase-9-maintenance-2026-11-12.md). These changes
do not start another product phase or complete pending browser acceptance.

Checkboxes record delivered ticket scope, not enabled defaults, production readiness or achievement of every historical performance target. Notes below identify helper-only, partial and deferred scope. Week estimates are historical planning assumptions.

**Legend**: ⚠️ critical • ⭐ MVP heart • Each ticket has: ID, Title, Description, Acceptance Criteria, Dependencies, Estimate.

---

## 📦 PHASE 0 — PROJECT FOUNDATION (Week 1)

### [x] DCL-001 — Project scaffold

- **Description**: Initialize uv project, `pyproject.toml`, `.gitignore`, full folder structure (see project structure in CLAUDE prompt).
- **Acceptance**:
  - `uv sync` succeeds
  - `uv run declaw --help` prints CLI help
  - All directories in project structure exist with `__init__.py` for Python packages
- **Dependencies**: none
- **Estimate**: 0.5d

### [x] DCL-002 — Shared agent instructions and context entry point

- **Description**: Historical context entry point created. Current shared instructions live in `AGENTS.md`; `CLAUDE.md` imports them. Update the versioned status/code map/decisions after relevant changes; the former long diary is recoverable through [Git history](docs/README.md#history).
- **Acceptance**: Shared instructions and current context are discoverable from `CLAUDE.md` and the documentation index; historical completion records remain preserved.
- **Dependencies**: DCL-001
- **Estimate**: 0.25d

### [x] DCL-003 — Ollama integration + health check

- **Description**: Async Ollama client wrapper, health check (model reachable, configured model pulled).
- **Acceptance**:
  - `declaw status` reports Ollama reachability and configured model presence
  - Unit test mocks Ollama HTTP responses
- **Dependencies**: DCL-001
- **Estimate**: 0.5d

### [x] DCL-004 — Config system with pydantic-settings

- **Description**: `declaw/config.py` typed settings, `.env` support, env var prefix `DECLAW_`.
- **Acceptance**: Settings model loads from `.env`, validates types, exposes singleton.
- **Dependencies**: DCL-001
- **Estimate**: 0.25d

### [x] DCL-005 — SQLite + SQLModel setup with migrations

- **Description**: Engine, session, baseline models for tasks/audit; Alembic init.
- **Acceptance**: `alembic upgrade head` creates schema; CRUD smoke test passes.
- **Maintenance (2026-10-25)**: Fixed cold `get_sessionmaker()` initialization deadlock without changing its API or singleton behavior. Added bounded subprocess regressions for factory-first and concurrent startup; see [Python baseline](docs/history/python-baseline-2026-10-25.md).
- **Maintenance (2026-11-29)** requests SQLAlchemy’s asyncio extra in the locked runtime so `uv sync --frozen` installs `greenlet` on macOS arm64 and async schema startup can run.
- **Dependencies**: DCL-004
- **Estimate**: 0.5d

### [x] DCL-006 — Structured JSON logging (loguru)

- **Description**: JSON sink, request ID propagation, log levels via env.
- **Acceptance**: Log records are valid JSON with timestamp, level, request_id.
- **Dependencies**: DCL-004
- **Estimate**: 0.25d

### [x] DCL-007 — Pre-flight check script

- **Description**: `scripts/preflight.py` checks Ollama, configured brain/sanitizer/embedding models, Docker availability and the configured gateway port. This CLI preflight currently includes Docker even though shell execution is deferred; it is not an installer readiness guarantee.
- **Acceptance**: Returns non-zero with actionable message on failure.
- **Dependencies**: DCL-003
- **Estimate**: 0.5d

---

## 🧠 PHASE 1 — CORE BRAIN (Weeks 2-3)

### [x] DCL-010 — LangGraph basic agentic loop

- **Description**: Minimal think → tool-call → observe loop.
- **Acceptance**: Loop processes a user turn end-to-end with a stub tool.
- **Dependencies**: DCL-003
- **Estimate**: 1d

### [x] DCL-011 — AgentState schema with typed slots

- **Description**: Pydantic state: messages, scratchpad, current plan, tool calls, audit refs.
- **Acceptance**: State serializes/deserializes; mypy strict passes.
- **Dependencies**: DCL-010
- **Estimate**: 0.5d

### [x] DCL-012 — Ollama function calling integration

- **Description**: Wire the configured Ollama model through langchain-ollama; the current default is qwen2.5:3b.
- **Acceptance**: Model returns structured tool call; brain routes to executor.
- **Dependencies**: DCL-010
- **Estimate**: 1d

### [x] DCL-013 — Tool output parser + retry/repair

- **Scope**: Helper implemented and tested; not enabled in default `build_brain`.
- **Description**: Parse model output; on malformed JSON, retry with corrective prompt (max 2).
- **Acceptance**: Malformed outputs from corpus pass after retry.
- **Dependencies**: DCL-012
- **Estimate**: 0.5d

### [x] DCL-014 — Context window management (32k-derived budget)

- **Description**: LangChain helper-based selection and approximate token counting configured for three characters per token, with soft/hard caps and current-turn preservation.
- **Acceptance**: Model-facing history is trimmed using the configured heuristic budget (default hard cap 30,720, soft cap 24,000). The latest human turn and leading system instruction are required; they may exceed the soft target but raise `ContextWindowExceededError` above the hard cap. This is not an exact tokenizer guarantee. See [policy](docs/specs/2026-11-12-context-trimming.md).
- **Dependencies**: DCL-011
- **Estimate**: 0.5d

### [x] DCL-015 — Context compaction strategy on overflow

- **Scope**: Helper implemented and tested; default chat uses trimming, not summarizing compaction.
- **Description**: Summarize oldest N turns into a compact note; preserve task plan + recent.
- **Acceptance**: Compaction triggered at threshold; downstream behavior intact.
- **Dependencies**: DCL-014
- **Estimate**: 1d

### [x] DCL-016 — CLI test interface

- **Description**: `declaw chat --debug` REPL using the brain.
- **Acceptance**: Multi-turn chat works against running Ollama.
- **Dependencies**: DCL-010
- **Estimate**: 0.5d

- **Maintenance extension**: Checkpoint-backed numbered chats with follow-up messages after temporary model failures; see [policy](docs/specs/2026-11-24-checkpointed-chat.md). Process-local only; no automatic rollback or tool replay.

### [x] DCL-017 — System prompt template (FR + EN)

- **Scope**: Template helper exists; current CLI does not seed it into the default graph.
- **Description**: Templated prompts with locale switch; embed 7 principles.
- **Acceptance**: `DECLAW_LANGUAGE=fr` switches prompt language.
- **Dependencies**: DCL-010
- **Estimate**: 0.25d

---

## 🛠️ PHASE 2 — TOOL LAYER (Week 3-4)

### [x] DCL-020 — BaseTool abstract class with typed params

- **Description**: Pydantic-validated tool inputs/outputs. NO raw shell strings.
- **Acceptance**: A subclass passes mypy strict; runtime rejects invalid params.
- **Dependencies**: DCL-011
- **Estimate**: 0.5d

### [x] DCL-021 — Tool: filesystem_read (workspace-scoped)

- **Description**: Reads file content limited to workspace root; rejects traversal.
- **Acceptance**: Path outside workspace raises; tests cover `..`, symlink, NTFS short names.
- **Dependencies**: DCL-020
- **Estimate**: 0.5d

### [x] DCL-022 — Tool: filesystem_write (+ confirmation)

- **Description**: Workspace-scoped write; user confirmation required.
- **Acceptance**: Without confirmation token, write rejected.
- **Dependencies**: DCL-020
- **Estimate**: 0.5d

### [x] DCL-023 — Tool: filesystem_move (+ confirmation)

- **Description**: Move within workspace only; never cross-volume; confirmation required.
- **Acceptance**: Cross-volume rejected; confirmation enforced.
- **Dependencies**: DCL-020
- **Estimate**: 0.5d

### [x] DCL-024 — Tool: filesystem_list (workspace-scoped)

- **Description**: List entries with metadata (size, mtime, type).
- **Acceptance**: Out-of-scope paths rejected.
- **Dependencies**: DCL-020
- **Estimate**: 0.25d

### [x] DCL-025 — Tool registry (typed registration)

- **Description**: Registration via decorator; no dynamic `eval`/`exec`.
- **Acceptance**: Unknown tool ID rejected; registry exposes JSON schema.
- **Dependencies**: DCL-020
- **Estimate**: 0.5d

### [x] DCL-026 — Path traversal protection unit tests

- **Description**: 30+ adversarial paths (UTF-8 tricks, double encoding, alt streams).
- **Acceptance**: All adversarial paths rejected.
- **Dependencies**: DCL-021
- **Estimate**: 0.5d

---

## 🔒 PHASE 3 — SANDBOX LAYER (Week 4-5) ⚠️ CRITICAL

Deferred for shell-free v0.1. These pending tickets do not block Phase 9 under the approved roadmap; shell must remain unavailable without approved isolation.

### [ ] DCL-030 — Docker SDK executor core

- **Description**: Run container with image, command, mounts, env; capture stdout/stderr/exit.
- **Acceptance**: Hello-world container returns 0 with output.
- **Dependencies**: DCL-006
- **Estimate**: 1d

### [ ] DCL-031 — Python sandbox Dockerfile

- **Description**: Read-only fs, no network, drop all capabilities, non-root user.
- **Acceptance**: Container has no `CAP_NET_*`; rootfs is RO.
- **Dependencies**: DCL-030
- **Estimate**: 0.5d

### [ ] DCL-032 — Shell sandbox Dockerfile (Alpine minimal)

- **Description**: Minimal busybox/Alpine.
- **Acceptance**: Image < 20MB; runs `sh -c`.
- **Dependencies**: DCL-030
- **Estimate**: 0.25d

### [ ] DCL-033 — Filesystem mount policy

- **Description**: Workspace bind only; everything else read-only or absent.
- **Acceptance**: Writing outside workspace fails.
- **Dependencies**: DCL-030
- **Estimate**: 0.5d

### [ ] DCL-034 — Network policy (deny-all default)

- **Description**: `--network=none` by default; explicit whitelist optional (future).
- **Acceptance**: `curl example.com` from sandbox fails.
- **Dependencies**: DCL-031
- **Estimate**: 0.25d

### [ ] DCL-035 — Resource limits

- **Description**: 1 CPU, 512MB mem, 30s timeout default.
- **Acceptance**: Forkbomb / memhog containers killed.
- **Dependencies**: DCL-030
- **Estimate**: 0.5d

### [ ] DCL-036 — Sandbox escape detection test suite

- **Description**: 10+ known CVE patterns (capabilities, proc exposure, /sys mounts).
- **Acceptance**: All escapes blocked.
- **Dependencies**: DCL-031
- **Estimate**: 1d

### [ ] DCL-037 — Graceful degradation when Docker unavailable

- **Description**: Shell tools **disabled**, never bypassed; clear UI message.
- **Acceptance**: With Docker stopped, shell tool unavailable; doc-intel still works.
- **Dependencies**: DCL-030
- **Estimate**: 0.25d

### [ ] DCL-038 — Container teardown verification

- **Description**: No leaked containers, networks, volumes after run.
- **Acceptance**: After 100 runs, `docker ps -a` count unchanged.
- **Dependencies**: DCL-030
- **Estimate**: 0.5d

---

## 🛡️ PHASE 4 — SANITIZER LAYER (Week 5-6) ⚠️ CRITICAL

### [x] DCL-040 — Separate Ollama classifier session for sanitizer

- **Description**: Separate Ollama session/context.
- **Acceptance**: Sanitizer has no shared state with brain.
- **Dependencies**: DCL-003
- **Estimate**: 0.5d

### [x] DCL-041 — Sanitizer system prompt (locked)

- **Description**: No tool access; cannot see conversation.
- **Acceptance**: Prompt rejects requests outside SAFE/UNSAFE schema.
- **Dependencies**: DCL-040
- **Estimate**: 0.5d

### [x] DCL-042 — Structured output schema (verdict + reason)

- **Description**: Pydantic `SanitizerVerdict`.
- **Acceptance**: Invalid or unparseable classifier output produces an UNSAFE fallback; classifier exceptions fail closed. No application-level retry is promised.
- **Dependencies**: DCL-041
- **Estimate**: 0.25d

### [x] DCL-043 — Integration into tool output and retrieval pipeline

- **Description**: With default security settings, external READ tool output and retrieved document chunks pass the sanitizer before entering model context.
- **Acceptance**: Registered external READ tools are wrapped and document retrieval screens top-k chunks. The developer sanitizer toggle and any future routes require explicit review; this is not proof of arbitrary-path coverage.
- **Dependencies**: DCL-042, DCL-021
- **Estimate**: 0.5d

### [x] DCL-044 — Quarantine system for UNSAFE content

- **Description**: Store quarantined content; never surface to brain.
- **Acceptance**: UNSAFE payloads stay out of model observations; quarantine is process-local in-memory storage, with user notices and audited metadata. No quarantine viewer UI exists yet.
- **Dependencies**: DCL-043
- **Estimate**: 0.5d

### [x] DCL-045 — Audit trail for quarantine events

- **Description**: Log every quarantine with hash + source.
- **Acceptance**: Quarantine appears in audit log.
- **Dependencies**: DCL-044, DCL-061
- **Estimate**: 0.25d

### [x] DCL-046 — Injection corpus (FR + EN, 50+)

- **Description**: Known payloads; tag with severity.
- **Acceptance**: Corpus stored in `declaw/sanitizer/corpus/`.
- **Dependencies**: DCL-040
- **Estimate**: 0.5d

### [x] DCL-047 — False positive benchmark (< 2%)

- **Description**: Benign corpus; measure FP rate.
- **Acceptance**: Benchmark reports false-positive rate. Historical corpus results are recorded in the Phase 4 review; no fresh or universal FP guarantee is claimed.
- **Dependencies**: DCL-046
- **Estimate**: 0.5d

### [x] DCL-048 — Latency benchmark (original p95 target unmet)

- **Description**: Measure per-chunk latency on dev hardware.
- **Acceptance**: Latency measurement harness exists and historical results are recorded. The original p95 <500ms target was not achieved; no revised target is silently approved here.
- **Dependencies**: DCL-046
- **Estimate**: 0.25d

---

## 💾 PHASE 5 — MEMORY & AUDIT (Week 6-7)

### [x] DCL-050 — ChromaDB setup + persistent client

- **Description**: Persistent local client; collection-per-purpose.
- **Acceptance**: Restart preserves vectors.
- **Dependencies**: DCL-004
- **Estimate**: 0.5d

### [x] DCL-051 — At-rest encryption (Fernet)

- **Description**: Fernet-encrypt text payloads before Chroma storage; key uses the OS vault or existing encrypted fallback.
- **Acceptance**: Stored text payloads require the key to decrypt. Vectors and searchable metadata remain readable; this is not whole-file, whole-collection or SQLite encryption.
- **Dependencies**: DCL-050, DCL-070
- **Estimate**: 0.5d

### [x] DCL-052 — Short-term conversation buffer

- **Description**: In-memory ring; size-bounded.
- **Acceptance**: Bound respected; eviction order correct.
- **Dependencies**: DCL-011
- **Estimate**: 0.25d

### [x] DCL-053 — Long-term semantic memory

- **Description**: Vector search by topic.
- **Acceptance**: top-k retrieves expected docs.
- **Dependencies**: DCL-050
- **Estimate**: 0.5d

### [x] DCL-054 — Episodic memory (task history)

- **Scope**: Store/query component exists; default chat does not automatically populate episodes.
- **Description**: Per-task records linked to audit.
- **Acceptance**: Query by date/tag works.
- **Dependencies**: DCL-005
- **Estimate**: 0.5d

### [x] DCL-055 — Memory retrieval in Brain context assembly

- **Scope**: Composable `with_memory` helper is tested, but is not in default `build_brain`.
- **Description**: Inject top-k memories into prompt with token budget.
- **Acceptance**: Brain uses retrieved memory in answers.
- **Dependencies**: DCL-053
- **Estimate**: 0.5d

### [x] DCL-056 — Memory export (GDPR portability)

- **Description**: JSON dump of user data.
- **Acceptance**: `declaw memory export` writes complete archive.
- **Dependencies**: DCL-053, DCL-054
- **Estimate**: 0.5d

### [x] DCL-057 — Memory wipe (right to be forgotten)

- **Description**: Logically delete semantic-memory records and episodes. The document collection, workspace files, existing audit records and physical disk remnants are outside this wipe.
- **Acceptance**: Semantic-memory and episode queries are empty after wipe; the wipe event records removed counts. This is not a complete application-data purge or guaranteed GDPR compliance.
- **Dependencies**: DCL-053
- **Estimate**: 0.5d

### [x] DCL-060 — Audit event schema (typed)

- **Description**: Pydantic events: ToolCall, NetworkCall, Quarantine, PermissionPrompt.
- **Acceptance**: Events persisted; schema versioned.
- **Dependencies**: DCL-005
- **Estimate**: 0.5d

### [x] DCL-061 — Real-time audit logger in Brain

- **Description**: Every action emits an event.
- **Acceptance**: All tool calls produce events.
- **Dependencies**: DCL-060
- **Estimate**: 0.5d

### [x] DCL-062 — NL audit summary generator (FR + EN)

- **Description**: Per-task plain-language summary.
- **Acceptance**: Deterministic EN/FR templates summarize actions and observed network events. A negative egress result describes the observer scope, not all machine traffic.
- **Dependencies**: DCL-061
- **Estimate**: 0.5d

### [x] DCL-063 — Daily report

- **Description**: "What did DeClaw do today?" rollup.
- **Acceptance**: Daily report is available in the CLI and as a Markdown download via `/api/audit/export`; the browser Audit page exposes the export alongside event inspection.
- **Dependencies**: DCL-062
- **Estimate**: 0.5d

### [x] DCL-064 — Network egress monitor

- **Description**: Observe core-process httpx requests; audit and flag hosts outside the configured allowlist. requests and other processes are not instrumented.
- **Acceptance**: Instrumented requests produce network events; flagged hosts are warned about. This is not OS-level blocking or proof of zero egress.
- **Dependencies**: DCL-060
- **Estimate**: 1d

### [x] DCL-065 — Audit export (JSON, Markdown, PDF)

- **Description**: Multi-format export.
- **Acceptance**: Each format renders correctly.
- **Dependencies**: DCL-061
- **Estimate**: 0.5d

---

## 🔑 PHASE 6 — CREDENTIALS & PERMISSIONS (Week 7)

### [x] DCL-070 — python-keyring wrapper (Windows Credential Manager priority)

- **Description**: CRUD around keyring with namespace.
- **Acceptance**: Secrets are not stored as plaintext; known names can be deleted through the purge helper. A packaged uninstaller remains future work.
- **Dependencies**: DCL-004
- **Estimate**: 0.5d

### [ ] DCL-071 — Credential CRUD API (gated by core)

- **Scope**: Deferred until a plugin actually needs secrets; not a Phase 9 prerequisite.
- **Description**: Plugins access secrets only via core API.
- **Acceptance**: Core-mediated access must enforce per-plugin scope and audit. Blocking arbitrary same-user OS keyring access requires an OS isolation design; subprocess separation alone cannot establish it.
- **Dependencies**: DCL-070, DCL-090
- **Estimate**: 0.5d

### [ ] DCL-072 — Credential access logging

- **Scope**: Deferred with DCL-071.
- **Description**: Which plugin, when, why; rate-limited.
- **Acceptance**: Audit entries written per access.
- **Dependencies**: DCL-071, DCL-061
- **Estimate**: 0.25d

### [ ] DCL-073 — Credential scoping

- **Scope**: Deferred with DCL-071.
- **Description**: Only authorized plugins read specific keys.
- **Acceptance**: Unauthorized plugin denied + logged.
- **Dependencies**: DCL-071
- **Estimate**: 0.5d

### [x] DCL-074 — Encrypted secrets fallback

- **Description**: AES-256 file + key derived from OS user; used only if keyring missing.
- **Acceptance**: Fallback path documented; covered by tests.
- **Dependencies**: DCL-070
- **Estimate**: 0.5d

### [x] DCL-080 — `plugin.yaml` schema + validator

- **Description**: Pydantic model; semantic checks (denied vs requested).
- **Acceptance**: Invalid manifests rejected with helpful error.
- **Dependencies**: DCL-001
- **Estimate**: 0.5d

### [x] DCL-081 — Permission enforcement middleware

- **Description**: Every tool call checked vs plugin permissions.
- **Acceptance**: Denied call returns structured error + audit event.
- **Dependencies**: DCL-080
- **Estimate**: 0.5d

### [x] DCL-082 — Built-in permission management panel (ratified scope)

- **Description**: The ratified Phase 9 section 11 replaces first-run consent with a Settings-style panel on the Plugins page. `ui/js/plugins.js` uses the typed permission inventory/grant/revoke routes in `declaw/gateway/routes/plugins.py`; DCL-134 shares this delivery.
- **Acceptance**: Explicit denials/revocations are respected and audited. Install-time consent is deferred with third-party installation; no install flow in v0.1.
- **Dependencies**: DCL-081, DCL-127
- **Estimate**: 0.5d

### [x] DCL-083 — Plugin signature verification (ed25519)

- **Description**: Signature verification helpers cover plugin.yaml bytes. The built-in-only loader does not enable third-party installation or runtime signature enforcement.
- **Acceptance**: Tampered manifests fail verification in helper tests. Code-file digests and an installation trust flow are prerequisites for future third-party support.
- **Dependencies**: DCL-080
- **Estimate**: 0.5d

### [x] DCL-084 — Permission audit log

- **Description**: Grants, denies, revocations recorded.
- **Acceptance**: Permission transitions produce audit events available to CLI reports/exports and the Phase 9 Audit page (`ui/js/audit.js`, `/api/audit`).
- **Dependencies**: DCL-081, DCL-061
- **Estimate**: 0.25d

---

## 🔌 PHASE 7 — PLUGIN HOST (Week 8) ⚠️ ARCHITECTURAL FOUNDATION

### [x] DCL-090 — Plugin loader (discover plugins/ directory)

- **Description**: Scan `plugins/builtin/` only in v0.1. The user plugin dir is
  deliberately NOT scanned: that would be a third-party install path by file copy,
  with no signature check.
- **Acceptance**: Loader returns a plugin index with status; a broken manifest is
  skipped with an audited reason, never fatal to the others.
- **Dependencies**: DCL-080
- **Estimate**: 0.5d

### [x] DCL-091 — Plugin lifecycle (enable/disable/quarantine)

- **Description**: Enable, disable and quarantine over builtin plugins; state persisted.
- **Acceptance**: Enable, disable and quarantine survive restarts. Install, uninstall
  and update are OUT OF SCOPE for v0.1 (builtin plugins only) — see
  `docs/specs/2026-08-23-phase-7-9-roadmap.md` decision 2.
- **Dependencies**: DCL-090
- **Estimate**: 1d

### [x] DCL-092 — Subprocess isolation (each plugin its own Python process)

- **Description**: Spawn a supervised subprocess with an allowlisted environment and no passed core credential-store handle.
- **Acceptance**: Secret environment variables are withheld; required host variables are explicitly passed through. This does not prevent malicious same-user plugin code from accessing OS resources/keyring.
  The `declaw.*` import hook enforces the ARCHITECTURAL boundary; it is NOT a security
  control (same venv, plugin can remove the hook) — see docs/phase-7-review.md §8.
- **Dependencies**: DCL-091
- **Estimate**: 1d

### [x] DCL-093 — IPC protocol (JSON over stdio, schema-validated)

- **Description**: Request/response + events; size-limited.
- **Acceptance**: Malformed frames rejected; large frames dropped.
- **Dependencies**: DCL-092
- **Estimate**: 1d

### [x] DCL-094 — Plugin SDK skeleton

- **Description**: Top-level `declaw_plugin_sdk/` package with capability decorators, typed protocol, bootstrap and runtime. This does not imply a published distribution or a BasePlugin class.
- **Acceptance**: Sample plugin builds against SDK.
- **Dependencies**: DCL-093
- **Estimate**: 0.5d

### [x] DCL-095 — Plugin manifest registry

- **Description**: `~/.declaw/plugin_state.json` — plain JSON, not SQLite.
- **Acceptance**: Survives restarts. JSON because this is user policy and being
  readable/diffable is a transparency feature, like `plugin_grants.json`.
- **Dependencies**: DCL-091
- **Estimate**: 0.25d

### [x] DCL-096 — Plugin crash handling

- **Description**: Crash isolated; core unaffected; auto-restart with backoff.
- **Acceptance**: Killed plugin restarts; repeated crash quarantines plugin.
- **Dependencies**: DCL-092
- **Estimate**: 0.5d

### [x] DCL-097 — Permission violation handling

- **Description**: Refuse the load on a permission violation; terminate on a protocol
  violation; notify the user.
- **Acceptance**: A capability requiring a permission its manifest never requested
  REFUSES THE LOAD (runtime permission violations are structurally impossible with no
  plugin->host callback channel). Three protocol violations kill and quarantine the
  plugin. Both audited.
- **Dependencies**: DCL-081, DCL-092
- **Estimate**: 0.25d

---

## 📄 PHASE 8 — DOC-INTEL PLUGIN (Week 9-10) ⭐ THE MVP HEART

### [x] DCL-100 — doc-intel plugin scaffold + plugin.yaml

- **Description**: Manifest + entrypoint.
- **Acceptance**: Loads and idles cleanly.
- **Dependencies**: DCL-094
- **Estimate**: 0.25d

### [x] DCL-101 — PDF parser (pypdf; no OCR)

- **Description**: Text-first via pypdf. NO OCR in v0.1; `unstructured` was dropped.
- **Acceptance**: >95% text recall measured exactly against generated PDFs (fpdf2 ->
  pypdf round-trips at 100% word recall, French accents intact). A scanned PDF is
  reported as `pdf-scanned` and named to the user, NEVER silently indexed as nothing —
  that would produce confident answers about a document DeClaw never read.
- **Dependencies**: DCL-100
- **Estimate**: 1d

### [x] DCL-102 — DOCX parser

- **Description**: python-docx full-document extraction.
- **Acceptance**: Tables, lists, headings preserved as structure.
- **Dependencies**: DCL-100
- **Estimate**: 0.5d

### [x] DCL-103 — XLSX parser

- **Description**: openpyxl rows/sheets to structured chunks.
- **Acceptance**: Multi-sheet workbook parsed.
- **Dependencies**: DCL-100
- **Estimate**: 0.5d

### [x] DCL-104 — TXT/Markdown parser

- **Description**: Plain extractor + frontmatter.
- **Acceptance**: Markdown headings preserved.
- **Dependencies**: DCL-100
- **Estimate**: 0.25d

### [x] DCL-105 — Document chunker (semantic ~512 tokens)

- **Description**: Heading/paragraph aware.
- **Acceptance**: Average chunk size within target ±15%.
- **Dependencies**: DCL-101..DCL-104
- **Estimate**: 0.5d

### [x] DCL-106 — Embedding generation (nomic-embed-text via Ollama)

- **Description**: Batched embedding requests.
- **Acceptance**: Batched embedding and storage are implemented. The original 1k-chunks/<2min performance target requires a dated hardware/model measurement; this checkbox is not a fresh throughput result.
- **Dependencies**: DCL-003
- **Estimate**: 0.5d

### [x] DCL-107 — Indexer pipeline

- **Description**: workspace folder → ChromaDB.
- **Acceptance**: End-to-end indexing of sample workspace.
- **Dependencies**: DCL-106, DCL-050
- **Estimate**: 1d

### [x] DCL-108 — Incremental indexing

- **Description**: Hash-based change detection.
- **Acceptance**: Unchanged files skipped.
- **Dependencies**: DCL-107
- **Estimate**: 0.5d

### [x] DCL-109 — File watcher (auto-index)

- **Description**: Debounced watchdog component over the workspace.
- **Acceptance**: Component built and unit-tested against synthetic events with an
  injected clock. Wiring it to a long-lived process is Phase 9 — there is no daemon
  before the gateway, and MVP DoD #2 is served by `declaw index`.
- **Dependencies**: DCL-108
- **Estimate**: 0.5d

### [x] DCL-110 — Semantic search (top-k)

- **Description**: Query embedding → ChromaDB → ranked results.
- **Acceptance**: Ranked top-k retrieval is implemented. Quality is evaluated separately by DCL-117; the original >80% relevance target is not established by the held-out results.
- **Dependencies**: DCL-107
- **Estimate**: 0.5d

### [x] DCL-111 — Citation system

- **Description**: Sources rendered from retrieval metadata, never from model output.
- **Acceptance**: Hits carry source paths and available page/sheet/heading metadata. Tool-rendered sources derive from that metadata; model prose and inline citations are not independently guaranteed correct. Historical live examples are in docs/phase-8a-review.md; no new citation benchmark was run during this documentation review.
- **Dependencies**: DCL-110
- **Estimate**: 0.5d

### [x] DCL-112 — RAG prompt template (FR + EN)

- **Description**: EN/FR chunk framing (data, not instructions) + retrieval-time
  sanitize wiring.
- **Acceptance**: Chunks are sanitized at RETRIEVAL, top-k only, cached by SHA-256 —
  index-time would cost 10-20 min per 100-page PDF. No system prompt is added:
  citations are structural (DCL-111) and prompt changes still need an A/B probe.
- **Dependencies**: DCL-111, DCL-043
- **Estimate**: 0.5d

### [x] DCL-113 — Action: summarize (writes `summary.md`)

- **Description**: `document_summarize` — the model writes the prose, the tool looks
  up the sources.
- **Acceptance**: The tool re-runs retrieval itself and builds the sources block from
  real metadata, so entries in the tool-built source block come from retrieval.
  This does not independently verify the model-written summary. The file carries
  an EN/FR provenance line. WRITE-class, so confirmed.
- **Dependencies**: DCL-110
- **Estimate**: 0.5d

### [x] DCL-114 — Action: move file (confirmation required)

- **Description**: Verified end to end; no new tool written.
- **Acceptance**: The existing `filesystem_move` (DCL-023) moves AND renames through
  the confirmation gate; a denied move changes nothing. On the next indexing run,
  reconciliation follows the file — before this phase a rename doubled the document and a delete left it, so
  search cited files that no longer existed and a deleted document kept being quoted.
- **Dependencies**: DCL-023
- **Estimate**: 0.25d

### [x] DCL-115 — Action: rename file (confirmation required)

- **Description**: Verified; the same tool renames (a rename is a move in place).
- **Acceptance**: Conflicts refused without an explicit `overwrite`. No second move
  tool was written: two confusable names is exactly what the Phase 1 probes showed a
  3B model handles badly.
- **Dependencies**: DCL-023
- **Estimate**: 0.25d

### [x] DCL-116 — Action: create folder structure

- **Scope**: Plan validation precedes execution; filesystem failures during execution can leave partial changes. The batch is not atomic and has no rollback guarantee.
- **Description**: `organize_files` — a typed multi-file plan, approved once.
- **Acceptance**: Every move is validated before ANY is executed; one bad entry
  refuses the whole plan with the offender named. `DeclawTool.confirmation_preview`
  renders the plan readably, because an unreadable prompt trains people to click
  through — the one habit the gate exists to prevent.
- **Dependencies**: DCL-114, DCL-115
- **Estimate**: 0.5d

### [x] DCL-117 — French legal document benchmark suite

- **Description**: Retrieval benchmark: synthetic French development set vs real
  EUR-Lex held-out set.
- **Acceptance**: recall@1, recall@5 and MRR reported for both sets side by side,
  warning when they diverge by more than 5 points. MEASURED 2026-08-26: development
  recall@5 0.92, held-out 0.50 — a 42-point gap, mirroring the sanitizer's 38. Only
  the held-out number is meaningful; see docs/phase-8b-review.md before quoting either.
- **Dependencies**: DCL-110
- **Estimate**: 1d

---

## 🌐 PHASE 9 — GATEWAY & WEB UI (Week 10-11)

Scope follows the approved Phase 7–9 roadmap and the [ratified Phase 9 design](docs/specs/2026-11-08-phase-9-gateway-web-ui-design.md) (all twelve section-20 decisions ratified 2026-11-08). Implemented on `feat/phase-9-gateway-web-ui` per milestones M1-M5; evidence: [Phase 9 baseline](docs/history/phase-9-baseline-2026-11-08.md) (1047 passed / 1 skipped, ruff+mypy clean, measured first-token latency). The first-token latency number below was a planning assumption; the measured record lives in the dated baseline report — measured, not asserted.

### [x] DCL-120 — FastAPI app (bind 127.0.0.1 only)

Phase 9 review repairs (DCL-121/123/127/128/129/131): startup token delivery,
authenticated-only REST rate buckets, shared UI initialization, Documents
mounting, chat final/tool-assisted rendering, flat audit payloads,
task-correlated service audit and cold-start workspace application.
See [2026-11-10 evidence](docs/history/phase-9-repairs-2026-11-10.md).
Renewed full-suite verification and owner visual feedback are recorded in the
[2026-11-12 report](docs/history/phase-9-verification-2026-11-12.md);
authenticated real-browser checklist items remain open.

- **Description**: Hardened uvicorn config; no LAN bind.
- **Acceptance**: External interface rejects connections.
- **Dependencies**: DCL-004
- **Estimate**: 0.5d

### [x] DCL-121 — Local token authentication

- **Description**: Random token issued on first run; stored in keyring; required header.
- **Acceptance**: Requests without token rejected.
- **Dependencies**: DCL-070, DCL-120
- **Estimate**: 0.5d

### [x] DCL-122 — Origin header validation middleware

- **Description**: Defend against CSRF/DNS rebinding (CVE-2026-25253 class).
- **Acceptance**: Foreign Origin/Host rejected.
- **Dependencies**: DCL-120
- **Estimate**: 0.5d

### [x] DCL-123 — Rate limiting

- **Description**: Per-route soft caps.
- **Acceptance**: Abuse path 429s.
- **Dependencies**: DCL-120
- **Estimate**: 0.25d

### [x] DCL-124 — Input size limits per endpoint

- **Description**: Reject oversized bodies.
- **Acceptance**: Limits documented + enforced.
- **Dependencies**: DCL-120
- **Estimate**: 0.25d

### [x] DCL-125 — WebSocket endpoint (real-time chat)

- **Description**: Auth on handshake.
- **Acceptance**: Unauthenticated connection closed.
- **Dependencies**: DCL-121
- **Estimate**: 0.5d

### [x] DCL-126 — REST API (/chat, /tasks, /audit, /plugins, /settings, /documents)

- **Description**: Typed routes.
- **Acceptance**: OpenAPI schema generated.
- **Dependencies**: DCL-120
- **Estimate**: 1d

### [x] DCL-127 — UI: Chat interface (streaming)

- **UI refinement (2026-11-10)**: Shared responsive workspace styling, labeled
  message roles, EN/FR empty and working states, multiline input (Shift+Enter),
  pending-turn send guard and active-turn-only cancellation. Browser layout
  checked at desktop and 375px; behavior regressions run with Node.

- **Description**: Token stream via WS.
- **Acceptance**: First token < 1s on dev hardware.
- **Dependencies**: DCL-125
- **Estimate**: 1d

### [x] DCL-128 — UI: Document panel

- **Description**: Folder picker, indexing status, search.
- **Acceptance**: Folder selection → indexing progress visible.
- **Dependencies**: DCL-107, DCL-126
- **Estimate**: 1d

### [x] DCL-129 — UI: Audit log viewer

- **Phase 10 usability repair (2026-11-14)**: authenticated same-origin attachment exports, Older/Newer cursor history and collapsible payload details; [evidence](docs/history/phase-10-usability-repairs-2026-11-14.md).

- **Description**: Filter by date, plugin, severity.
- **Acceptance**: Filters work; export buttons present.
- **Dependencies**: DCL-061
- **Estimate**: 0.5d

### [x] DCL-130 — UI: Plugin manager

- **Description**: List built-in plugins, enable/disable them, inspect permissions and revoke grants. Third-party install/uninstall/update is out of scope for v0.1.
- **Acceptance**: Built-in state and permission changes are visible, persisted and audited; no third-party installer is exposed.
- **Dependencies**: DCL-091, DCL-082
- **Estimate**: 0.5d

### [x] DCL-131 — UI: Settings

- **Phase 10 usability repair (2026-11-14)**: full form/feedback localization after Save; retained Chat applies model/language snapshots only on explicit New conversation. Existing approval and restart-required workspace semantics remain.

- **Description**: Model, language, workspace path.
- **Acceptance**: Persists across restarts.
- **Dependencies**: DCL-004
- **Estimate**: 0.5d

### [x] DCL-132 — UI: i18n (EN + FR)

- **Description**: JSON locales.
- **Acceptance**: All visible strings translated.
- **Dependencies**: DCL-127
- **Estimate**: 0.5d

### [x] DCL-133 — UI: System status panel

- **Description**: Ollama, Docker, egress monitor health.
- **Acceptance**: Live updates via WS.
- **Dependencies**: DCL-064, DCL-007
- **Estimate**: 0.5d

### [x] DCL-134 — UI: Permission dialog

- **Description**: Built-in permission experience, coordinated with DCL-082; detailed presentation remains undecided in the approved roadmap.
- **Acceptance**: Consent/denial/revocation behavior is specified and tested before implementation; install-time dialogs remain deferred with third-party installation.
- **Dependencies**: DCL-082
- **Estimate**: 0.5d

---

## 🖥️ PHASE 10 — TAURI DESKTOP APP (Week 12-13)

Architecture/scope decisions settled under owner delegation on 2026-11-12:
see the [desktop spec](docs/specs/2026-11-12-phase-10-tauri-desktop-design.md)
and [reviewed plan](docs/superpowers/plans/2026-11-12-phase-10-desktop.md).
Phase 10 delivers the source-development Windows shell and the DCL-146..150
release-boundary dossier; their release acceptance stays at Phase 14. DCL-144
safe event wiring and in-app fallback are Phase 10 work; installed Windows
identity/activation acceptance is deferred to Phase 14. All tickets remain open
until their implementation and applicable acceptance are verified.

Implementation in progress on 2026-11-13: see the
[dated report](docs/history/phase-10-implementation-2026-11-13.md) and
[desktop checklist](docs/phase-10-review.md). Source shell, owned lifecycle,
private IPC, tray/bootstrap and picker code exist with automated tests; remaining
WebView2/Windows UI and interrupted-persistence checks prevent blanket completion
of DCL-140..145. The [release dossier](docs/phase-10-release-boundaries.md) records
DCL-146..150 prerequisites without closing those release tickets.

### [ ] DCL-140 — Tauri 2.0 project scaffold

- **Description**: src-tauri + assets.
- **Acceptance**: `tauri dev` opens webview.
- **Dependencies**: DCL-127
- **Estimate**: 1d

### [ ] DCL-141 — Python core lifecycle from Tauri

- **Architecture repair (2026-11-14)**: independent bounded cleanup after server failures; unexpected EOF revokes readiness; bounded control writer with cancellable, joined I/O. See [evidence](docs/history/phase-10-architecture-repairs-2026-11-14.md). Overall acceptance remains open.

- **Description**: Spawn, monitor, kill on exit.
- **Acceptance**: No orphan Python process after quit.
- **Dependencies**: DCL-140
- **Estimate**: 1d

### [ ] DCL-142 — Webview points to localhost:7842

- **Architecture repair (2026-11-14)**: failed window creation is observable in the trusted bootstrap and retry reuses the live generation through existing Start/Open privileges. Real failure-injection WebView2 acceptance remains separate.

- **Description**: Wait-for-ready handshake.
- **Acceptance**: No race conditions on first launch.
- **Dependencies**: DCL-141
- **Estimate**: 0.25d

### [ ] DCL-143 — System tray icon + menu

- **Description**: start/stop/quit/status.
- **Acceptance**: Tray actions reflect core state.
- **Dependencies**: DCL-141
- **Estimate**: 0.5d

### [ ] DCL-144 — Native notifications integration

- **Description**: OS-native toasts.
- **Acceptance**: Quarantine/permission events surface natively.
- **Dependencies**: DCL-140
- **Estimate**: 0.5d

### [ ] DCL-145 — Native file picker

- **Acceptance follow-up (2026-11-14)**: picker is explicitly parented to its requesting window; actual Cancel preserves the candidate and completes IPC. The earlier stuck-callback diagnosis was corrected after targeting the separate dialog. See [acceptance evidence](docs/history/phase-10-acceptance-2026-11-14.md).

- **Description**: Replaces web file input.
- **Acceptance**: Picker returns absolute path.
- **Dependencies**: DCL-140
- **Estimate**: 0.25d

### [ ] DCL-146 — Auto-updater configuration

- **Description**: Signed releases; opt-in by default.
- **Acceptance**: Update flow demoed.
- **Dependencies**: DCL-150
- **Estimate**: 0.5d

### [ ] DCL-147 — Windows MSI installer (priority)

- **Description**: WiX-based MSI; pre-flight integration.
- **Acceptance**: MSI installs + uninstalls cleanly.
- **Dependencies**: DCL-141
- **Estimate**: 1d

### [ ] DCL-148 — macOS .dmg (Phase 2)

- **Description**: dmg + notarization.
- **Acceptance**: dmg runs on macOS 13+.
- **Dependencies**: DCL-141
- **Estimate**: 1d

### [ ] DCL-149 — Linux AppImage (Phase 2)

- **Description**: Single-file AppImage.
- **Acceptance**: Runs on Ubuntu LTS.
- **Dependencies**: DCL-141
- **Estimate**: 0.5d

### [ ] DCL-150 — Code signing (research)

- **Description**: EV cert (Windows), notarization (macOS).
- **Acceptance**: Signed builds published.
- **Dependencies**: DCL-147
- **Estimate**: 1d

---

## 🛡️ PHASE 11 — OS BRIDGE PLUGIN (Week 13-14) — Windows priority

### [ ] DCL-160 — os-bridge plugin scaffold (strict permissions)

- **Description**: Manifest minimizes permissions.
- **Acceptance**: Loads with explicit grant.
- **Dependencies**: DCL-094
- **Estimate**: 0.25d

### [ ] DCL-161 — OS bridge security review document

- **Description**: Threat model in `docs/threat_model.md`.
- **Acceptance**: Reviewed + checked in.
- **Dependencies**: DCL-160
- **Estimate**: 0.5d

### [ ] DCL-162 — Typed API design (NO shell strings)

- **Description**: Enum + int params; whitelists.
- **Acceptance**: No call accepts free-form strings.
- **Dependencies**: DCL-160
- **Estimate**: 0.5d

### [ ] DCL-163 — Audio: get_volume()

- **Description**: Windows COM API.
- **Acceptance**: Returns int 0-100.
- **Dependencies**: DCL-162
- **Estimate**: 0.25d

### [ ] DCL-164 — Audio: set_volume(level)

- **Description**: Validated 0-100.
- **Acceptance**: Out-of-range rejected.
- **Dependencies**: DCL-163
- **Estimate**: 0.25d

### [ ] DCL-165 — Audio: mute/unmute

- **Description**: Toggle flags.
- **Acceptance**: State changes verified.
- **Dependencies**: DCL-163
- **Estimate**: 0.25d

### [ ] DCL-166 — Audio: list_audio_sessions (pycaw)

- **Description**: Per-app sessions.
- **Acceptance**: Returns active apps.
- **Dependencies**: DCL-163
- **Estimate**: 0.5d

### [ ] DCL-167 — Audio: set_app_volume(app_name enum, level)

- **Description**: Enum-validated app name.
- **Acceptance**: Unknown app rejected.
- **Dependencies**: DCL-166
- **Estimate**: 0.5d

### [ ] DCL-170 — Display: get_brightness

- **Description**: WMI-based.
- **Acceptance**: Returns int 0-100.
- **Dependencies**: DCL-162
- **Estimate**: 0.25d

### [ ] DCL-171 — Display: set_brightness

- **Description**: Validated 0-100.
- **Acceptance**: Out-of-range rejected.
- **Dependencies**: DCL-170
- **Estimate**: 0.25d

### [ ] DCL-172 — Display: toggle_dark_mode

- **Description**: Safe Windows API (no raw registry strings).
- **Acceptance**: Toggle observable.
- **Dependencies**: DCL-162
- **Estimate**: 0.5d

### [ ] DCL-180 — Launcher: open_file(path)

- **Description**: Workspace or user-confirmed.
- **Acceptance**: Out-of-scope rejected.
- **Dependencies**: DCL-162
- **Estimate**: 0.25d

### [ ] DCL-181 — Launcher: open_url(url)

- **Description**: Confirmation; default browser.
- **Acceptance**: Confirmation required.
- **Dependencies**: DCL-162
- **Estimate**: 0.25d

### [ ] DCL-182 — Launcher: launch_app(app_id whitelist)

- **Description**: ID from user whitelist.
- **Acceptance**: Unknown ID rejected.
- **Dependencies**: DCL-162
- **Estimate**: 0.25d

### [ ] DCL-183 — Whitelist editor in UI

- **Description**: User adds allowed apps with friendly name + path.
- **Acceptance**: Persisted + signed by user.
- **Dependencies**: DCL-182, DCL-131
- **Estimate**: 0.5d

### [ ] DCL-190 — Notifications: show_toast

- **Description**: Windows toast.
- **Acceptance**: Toast appears with title/body.
- **Dependencies**: DCL-162
- **Estimate**: 0.25d

### [ ] DCL-200 — OS bridge confirmation flow

- **Description**: Single source of truth for sensitive prompts.
- **Acceptance**: All sensitive APIs use the same flow.
- **Dependencies**: DCL-134
- **Estimate**: 0.5d

### [ ] DCL-201 — OS bridge audit trail integration

- **Description**: Every API call audited.
- **Acceptance**: Audit shows OS bridge calls.
- **Dependencies**: DCL-061
- **Estimate**: 0.25d

### [ ] DCL-202 — OS bridge security test suite

- **Description**: Injection attempts + boundary tests for each API.
- **Acceptance**: All adversarial tests pass.
- **Dependencies**: DCL-162
- **Estimate**: 1d

---

## 🧪 PHASE 12 — SECURITY HARDENING (Continuous, mandatory before v1.0)

### [ ] DCL-210 — Automated security checklist (`declaw security-check`)

- **Description**: CLI runs the gates.
- **Acceptance**: Non-zero on failure.
- **Dependencies**: DCL-001
- **Estimate**: 0.5d

### [ ] DCL-211 — pip-audit in CI

- **Description**: Block on high severity.
- **Acceptance**: CI run includes audit step.
- **Dependencies**: DCL-223
- **Estimate**: 0.25d

### [ ] DCL-212 — Bandit static analysis in CI

- **Description**: Fail on medium+ findings outside allow-list.
- **Acceptance**: CI step present.
- **Dependencies**: DCL-223
- **Estimate**: 0.25d

### [ ] DCL-213 — Dependency lockfile + reproducible builds

- **Description**: `uv.lock` committed; reproducible build instructions.
- **Acceptance**: `uv sync --frozen` succeeds.
- **Dependencies**: DCL-001
- **Estimate**: 0.25d

### [ ] DCL-214 — OWASP Top 10 for LLM checklist

- **Description**: Map mitigations to tickets.
- **Acceptance**: `docs/security_model.md` includes mapping.
- **Dependencies**: DCL-217
- **Estimate**: 0.5d

### [ ] DCL-215 — Penetration test script

- **Description**: Simulated injections + sandbox escape attempts.
- **Acceptance**: Suite passes.
- **Dependencies**: DCL-036, DCL-046
- **Estimate**: 1d

### [ ] DCL-216 — Network egress test

- **Description**: Assert no internet reachability during a task.
- **Acceptance**: Test pins external traffic to zero.
- **Dependencies**: DCL-064
- **Estimate**: 0.5d

### [ ] DCL-217 — Threat model document (SECURITY.md)

- **Description**: STRIDE per component.
- **Acceptance**: Document committed.
- **Dependencies**: DCL-001
- **Estimate**: 0.5d

### [ ] DCL-218 — Responsible disclosure policy + security@declaw.app

- **Description**: Coordinate via SECURITY.md.
- **Acceptance**: Inbox + policy live.
- **Dependencies**: DCL-217
- **Estimate**: 0.25d

---

## 📚 PHASE 13 — TESTING & QA (Continuous)

### [x] DCL-220 — pytest + pytest-asyncio setup

- **Description**: Config + helpers.
- **Acceptance**: Pytest/asyncio configuration, fixtures and an executable suite exist. The dated full-suite baseline is recorded in docs/history/python-baseline-2026-10-25.md; test counts are not frozen acceptance criteria.
- **Dependencies**: DCL-001
- **Estimate**: 0.25d

### [ ] DCL-221 — Integration test framework

- **Current scope**: Integration suites already exist and live Ollama tests self-skip when unavailable. Marker-based isolation and Docker fixtures remain unestablished; pending does not mean no integration tests exist.
- **Description**: Fixtures for Ollama/Docker.
- **Acceptance**: Integration tests scoped behind markers.
- **Dependencies**: DCL-220
- **Estimate**: 0.5d

### [ ] DCL-222 — Coverage target > 80% (security > 95%)

- **Description**: Coverage gating in CI.
- **Acceptance**: Reports stored as artifacts.
- **Dependencies**: DCL-223
- **Estimate**: 0.25d

### [ ] DCL-223 — CI pipeline (GitHub Actions)

- **Current scope**: Windows lint/type/test CI exists. Security/dependency audit gating and a remotely verified green main pipeline are not established by a local baseline, so the full ticket remains pending.
- **Description**: Lint/type/test/audit.
- **Acceptance**: Green pipeline on main.
- **Dependencies**: DCL-220
- **Estimate**: 0.5d

### [ ] DCL-224 — Pre-commit hooks (ruff, mypy, bandit)

- **Description**: Local enforcement.
- **Acceptance**: `pre-commit install` set up.
- **Dependencies**: DCL-001
- **Estimate**: 0.25d

### [ ] DCL-225 — Performance benchmarks (latency per tool call)

- **Description**: Track regressions.
- **Acceptance**: Bench results committed.
- **Dependencies**: DCL-220
- **Estimate**: 0.5d

### [ ] DCL-226 — Memory leak detection

- **Description**: Long-run session smoke tests.
- **Acceptance**: No unbounded growth over N hours.
- **Dependencies**: DCL-220
- **Estimate**: 0.5d

---

## 🚀 PHASE 14 — INSTALLER & LAUNCH (Week 15-16)

### [ ] DCL-230 — Pre-flight check UI in installer

- **Description**: Show Ollama/Docker/disk checks.
- **Acceptance**: Failure paths actionable.
- **Dependencies**: DCL-007, DCL-147
- **Estimate**: 0.5d

### [ ] DCL-231 — Bundled Ollama installer hook (Windows)

- **Description**: Offer to install Ollama if missing.
- **Acceptance**: Optional install completes.
- **Dependencies**: DCL-230
- **Estimate**: 0.5d

### [ ] DCL-232 — Download configured models on first run

- **Description**: Progress UI.
- **Acceptance**: Resumable download.
- **Dependencies**: DCL-231
- **Estimate**: 0.5d

### [ ] DCL-233 — First-run wizard

- **Description**: Language, workspace, test query.
- **Acceptance**: Final step shows successful local response.
- **Dependencies**: DCL-232
- **Estimate**: 0.5d

### [ ] DCL-234 — CLI: start/stop/status/logs/update

- **Description**: Typer commands.
- **Acceptance**: All subcommands implemented + smoke-tested.
- **Dependencies**: DCL-001
- **Estimate**: 0.5d

### [ ] DCL-235 — Uninstaller (purges credentials, vectors, audit log on request)

- **Description**: User-confirmed purge.
- **Acceptance**: No residual data after purge.
- **Dependencies**: DCL-057, DCL-070
- **Estimate**: 0.5d

### [ ] DCL-240 — README.md with security comparison vs OpenClaw

- **Current scope**: A code-backed README already exists. Comparative marketing/security claims require separate evidence; this pending ticket is not an absent README.
- **Description**: Marketing-grade summary.
- **Acceptance**: README in repo.
- **Dependencies**: DCL-001
- **Estimate**: 0.5d

### [ ] DCL-241 — SECURITY.md

- **Description**: Threat model, principles, disclosure.
- **Acceptance**: Committed.
- **Dependencies**: DCL-217
- **Estimate**: 0.5d

### [ ] DCL-242 — Plugin development guide

- **Description**: `docs/plugin_development.md`.
- **Acceptance**: Walks through sample plugin.
- **Dependencies**: DCL-094
- **Estimate**: 0.5d

### [ ] DCL-243 — User manual (FR + EN)

- **Description**: Step-by-step lawyer flow.
- **Acceptance**: Both locales present.
- **Dependencies**: DCL-127
- **Estimate**: 1d

### [ ] DCL-244 — Architecture documentation

- **Current scope**: README diagrams, docs/code-map.md and docs/architecture-decisions.md provide current architecture context. Optional architecture websites were deliberately removed; this ticket must not recreate them without a new request.
- **Description**: `docs/architecture.md`.
- **Acceptance**: Updated diagrams.
- **Dependencies**: DCL-001
- **Estimate**: 0.5d

### [ ] DCL-245 — Demo video script (lawyer use case)

- **Description**: 3-minute scripted demo.
- **Acceptance**: Script committed.
- **Dependencies**: DCL-127, DCL-128
- **Estimate**: 0.25d

### [ ] DCL-246 — Landing page copy (EU pro market)

- **Description**: Hero + features + compliance.
- **Acceptance**: Copy committed under `docs/marketing/`.
- **Dependencies**: DCL-240
- **Estimate**: 0.5d

### [ ] DCL-247 — Blog post: "Why we built DeClaw"

- **Description**: GDPR-compliant alternative narrative.
- **Acceptance**: Draft committed.
- **Dependencies**: DCL-246
- **Estimate**: 0.5d
