# DeClaw code map

Read [status](project-status.md) first. This is a navigation map, not proof that
every component is wired into the product. Start from a user-facing entry point,
then follow dependencies and tests for the task at hand.

| Task / boundary | Start reading | Relevant tests |
| --- | --- | --- |
| CLI session and assembly | `declaw/main.py`, `declaw/brain/repl.py` | `tests/unit/test_repl.py`, `tests/unit/test_chat_conversations.py`, `tests/integration/test_chat_repl.py` |
| Model, state, execution loop | `declaw/brain/loop.py`, `state.py`, `chat_model.py` | `tests/unit/test_loop.py`, `test_state.py`, `test_chat_model.py` |
| Context selection, budget overflow and optional memory | `declaw/brain/context.py`, `compaction.py`, `repair.py`, `memory_context.py` | `tests/unit/test_context.py`, `test_compaction.py`, `test_repair.py`, `test_memory_context.py` |
| Tool contracts and approval | `declaw/tools/base.py`, `registry.py`, `confirmation.py` | `tests/unit/test_tools_base.py`, `test_tools_registry.py`, `test_tools_confirmation.py` |
| Workspace filesystem | `declaw/tools/builtin/filesystem.py`, `_paths.py` | `tests/unit/test_tools_filesystem.py`, `test_path_traversal.py` |
| Documents: indexing and storage | `declaw/documents/session.py`, `indexer.py`, `catalog.py`, `store.py` | `tests/unit/test_documents_indexer.py`, `test_documents_store.py`, `test_documents_catalog.py` |
| Documents: search and actions | `declaw/documents/tools.py`, `search.py`, `citations.py`, `actions.py` | `tests/unit/test_documents_search.py`, `test_documents_actions.py`, `tests/integration/test_document_actions_e2e.py` |
| Parse in a plugin subprocess | `plugins/builtin/doc-intel/main.py`, `parsers/`, `chunker.py` | `tests/unit/doc_intel/`, `tests/integration/test_doc_intel_plugin.py` |
| Plugin lifecycle and permissions | `declaw/plugin_host/host.py`, `process.py`, `supervisor.py`, `permissions.py`, `signing.py` | `tests/integration/test_plugin_host.py`, `test_plugin_supervision.py`, `tests/security/test_plugin_isolation.py` |
| Plugin IPC contract | `declaw_plugin_sdk/protocol.py`, `runtime.py`, `declaw/plugin_host/ipc.py` | `tests/unit/test_plugin_protocol.py`, `test_plugin_runtime.py`, `test_plugin_ipc.py` |
| Untrusted text | `declaw/sanitizer/pipeline.py`, `sanitizer.py`, `classifier.py`, `quarantine.py` | `tests/unit/test_sanitizer_pipeline.py`, `test_sanitizer.py`, `tests/security/test_documents_isolation.py` |
| Async SQLite startup and DB singleton initialization | `declaw/db/engine.py:ensure_schema`, `get_engine`, `get_sessionmaker`; `pyproject.toml` declares `sqlalchemy[asyncio]` | `tests/unit/test_db.py` (schema, cold factory-first and concurrent initialization tests) |
| State, encryption and credentials | `declaw/db/`, `declaw/memory/`, `declaw/credentials/`, `alembic/` | `tests/unit/test_db.py`, `test_memory_crypto.py`, `test_credentials_store.py`, `test_credentials_fallback.py` |
| Audit and network observation | `declaw/audit/tooling.py`, `logger.py`, `egress.py`, `report.py` | `tests/unit/test_audit_events.py`, `test_audit_logger.py`, `test_audit_egress.py` |
| Configuration and defaults | `declaw/config.py`, `declaw/settings_file.py`, `.env.example`, `pyproject.toml`, `uv.lock` | `tests/unit/test_config.py` |
| Application lifecycle (gateway/CLI shared) | `declaw/app.py` | `tests/unit/test_app_lifecycle.py` |
| Settings persistence and snapshots | `declaw/settings_service.py`, `declaw/settings_file.py` | `tests/unit/test_settings_service.py` |
| Gateway launcher and contract | `declaw/gateway/app.py`, `declaw/main.py:start` | `tests/gateway/test_launch.py` |
| Gateway auth and security middleware | `declaw/gateway/auth.py`, `middleware.py` | `tests/gateway/test_auth.py`, `test_auth_flow.py`, `test_host_origin.py`, `test_limits.py` |
| Gateway sessions, turns and approvals | `declaw/gateway/session.py`, `ws.py`, `approval.py` | `tests/gateway/test_chat_flow.py` |
| Streaming and retrieval-source context | `declaw/gateway/session.py`, `declaw/documents/sources.py` | `tests/gateway/test_streaming.py`, `tests/unit/test_documents_sources.py` |
| Gateway REST surface | `declaw/gateway/routes/` | `tests/gateway/test_rest.py` |
| Event stream (`/ws/events`) | `declaw/gateway/events.py` | `tests/gateway/test_events_ws.py` |
| Watcher handoff and indexing worker | `declaw/documents/worker.py`, `watcher.py` | `tests/gateway/test_documents_gateway.py` |
| Web UI (vanilla JS, EN/FR) | `ui/index.html`, `ui/js/app.js` (entry), `ui/js/core.js` (shared state), `ui/locales/` | `tests/gateway/test_ui_security.py`, `tests/gateway/ui-behavior.test.cjs`, [manual checklist](phase-9-review.md) |
| Desktop child: private IPC and owned listener | `declaw/desktop/__main__.py`, `channel.py`, `protocol.py`, `runtime.py`, `notifications.py` | `tests/unit/test_desktop_*.py`, `tests/integration/test_desktop_lifecycle.py` |
| Windows shell: ownership and native privilege | `tauri/src-tauri/src/lib.rs`, `supervisor.rs`, `windows_job.rs`, `boundary.rs`, `control.rs`, `capabilities/` | `tauri/src-tauri/tests/`, Windows helper unit test in `windows_job.rs`, [desktop checklist](phase-10-review.md) |
| Desktop bootstrap/tray/picker | `tauri/bootstrap/`, `tauri/src-tauri/src/bootstrap.rs`, `gateway_view.rs`, `tray.rs`, `picker.rs`, `ui/js/desktop.js` | Native boundary/actor/view-failure tests, Node UI tests, [source run guide](../tauri/README.md) |

Shared visual tokens and responsive layouts live in `ui/css/main.css`.
`ui/js/chat.js` owns multiline keyboard submission, pending-turn controls and
connection/working feedback and a retained in-memory conversation with explicit
New conversation. `ui/js/audit.js` owns cursor history and attachment actions;
`ui/js/api.js` preflights download authentication. Both locales supply visible
labels; Node regressions exercise routing, auth-loss cleanup, downloads and
language changes. See the [repair evidence](history/phase-10-usability-repairs-2026-11-14.md).

Filenames after the first path in a cell are relative to the same directory.

## Flows to trace before changing behavior

**Chat:** `main.chat` assembles audit, sanitizer, plugin host and registry;
`build_brain` binds the same tools to the model and graph; the graph alternates
model and tool execution. Non-READ tools pass confirmation, external READ text
passes sanitization, and audit wraps execution.

**Index:** `main.index` → shared document stack → catalog/hash comparison → host
IPC → doc-intel parser → core embeddings and encrypted text storage → catalog
update. Inspect failure ordering and subtree reconciliation before modifying it.

**Retrieve:** document search → query embedding → top-k chunks → per-chunk
sanitizer with hash-based cache → source metadata/citations → model observation.
Indexing does not pre-classify every chunk.

**Change documents:** registry confirmation → workspace-contained typed action
→ execution/audit. Summarization also retrieves screened content; trace both the
read and write boundaries rather than assuming approval alone makes content safe.

## Before proposing / after changing

Describe the current path and affected callers, reference the relevant code and
tests, and distinguish a requested feature from an already wired helper. Check
failure/denial paths for security-sensitive work. Run checks appropriate to the
change and update status/decisions with supporting evidence. Use the historical
log only to recover the reason for a choice.

## Gateway maintenance

The gateway and UI are implemented. Read the [ratified design](specs/2026-11-08-phase-9-gateway-web-ui-design.md),
[verification](history/phase-9-verification-2026-11-12.md) and
[manual checklist](phase-9-review.md) before changing their contracts.
`Application` owns shared chat/gateway services; CLI indexing retains a smaller
stack through `build_document_stack`. Document tools record sources through the
documents layer, never by importing gateway code. Component tests alone do not
establish real-browser acceptance. The [readiness assessment](phase-9-readiness.md)
is the historical pre-implementation analysis.
