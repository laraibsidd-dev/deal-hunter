# Task 15: Release-readiness audit — kickoff findings

- **Date:** 2026-11-30 · **Owner:** Product Engineer B (kickoff only, no implementation)
- **Inputs:** `docs/tasks/dashboard-steal-deals-ingest.md`, `docs/plans/close-the-loop.md`, local snapshot inspection, one focused-test attempt.
- **Constraints honored:** no `.env`/DB/readings accessed, no scraping, no Telegram, no login/push/deploy, no `git init`, no spend.

## 1. Source-to-release gap list

| # | Gap | Evidence |
|---|---|---|
| G1 | Snapshot has no Git metadata | `Test-Path .git` → `False`. No local commit hash can be produced; do not initialize Git over this snapshot (per brief). |
| G2 | Upstream baseline is documentary only | GitHub `laraib-sidd/deal-hunter` main = `21026bc55b4b45a3f642e25734673483ca9e2a33`; pre-edit snapshot matched 8 upstream files by SHA-256 after line-ending normalization (task doc, "Verified locally"). No machine-verifiable diff of post-edit work vs that commit exists in the workspace. |
| G3 | Post-close-the-loop work unpushed | Slices A–G are present in `src/` and `tests/` (`cli.run`, `score_delta`, `persist_scores`, `alerted_at`, cursor tests) but are unreconciled with upstream main; release revision + registry digest pending. |
| G4 | No runnable locked test environment on this host | `.venv/pyvenv.cfg`: `home = /Users/laraib.siddiqui/.local/share/uv/python/cpython-3.13.5-macos-aarch64-none/bin` (macOS arm64, uv 0.9.9). Windows layout absent; `uv` not on PATH or in common install dirs; system Python 3.13.17 lacks `pytest`/`typer`. |
| G5 | Prior test evidence not reproducible here | 185-passed / Ruff-clean claim (task doc) exists only as prose; no stored command output artifact in the workspace. |
| G6 | Production access untrusted | Contabo SSH endpoint reachable but strict verification reports missing trusted ED25519 host key; live container state, `.release.env`, credentials, and rollback image remain unverified. Reachability ≠ authorization. |
| G7 | Release artifacts undefined | Image digest pin (`DEAL_HUNTER_IMAGE_REF`/`_TAG` in root-owned `.release.env`), prior-state capture, and rollback reference are specified in the rollout checkpoint but none exist yet. |

## 2. Local evidence coverage (freshness · persisted scores · dedup alerts)

All three areas have concrete test files in the snapshot; their pass status rests on the 2026-11-27/29 session evidence until G4 is resolved.

- **Dashboard freshness:** `tests/test_dashboard/test_routes.py` (freshness banner, fresh/stale/failed ingest reporting, shared DB config); `tests/test_cli/test_cycle.py::test_cycle_reports_persisted_counts_and_total_source_failure` asserts `last_run_summary` incl. failed-run state driving the LIVE pill.
- **Persisted scores:** `persist_scores` on `db/ingest.py` (slice D) + `tests/test_db/test_ingest.py`, `test_engine.py`; cycle test asserts `(scraped, new, scored)` persisted to `run_logs`; marketplace newest-`last_confirmed_at` regression covered (task doc).
- **Deduplicated alerts:** `tests/test_cli/test_cycle.py::test_alert_once_then_realert_on_eight_percent_drop` (httpx-mocked Telegram); `tests/test_alerts/test_pipeline.py` + `test_match.py` (cap 5, summary only when non-zero, failed delivery leaves `alerted_at` unset, wtb/other never alert); `(source, source_id)` unique index + fingerprint drop-price in slice D.

## 3. Focused baseline attempt — explicit blocker

Command run (creds shadowed via empty `DEAL_HUNTER_*` env overrides so nothing from `.env` could load; temp DB under `%TEMP%\dh-audit-15`):

```
python -m pytest -q tests/test_cli/test_cycle.py tests/test_db/test_ingest.py tests/test_alerts tests/test_dashboard/test_routes.py
```

Result: `ModuleNotFoundError: No module named 'pytest'` (system Python 3.13.17). `uv` not found; `.venv` is macOS-layout (no `Scripts/`). **Not safe/possible to run tests in the existing environment without a state change.**

**Smallest decision needed:** approve one-time `uv sync --frozen` on this Windows host (installs only dependencies already pinned in `uv.lock` — no new spend, no provider/model change; alternative: run the same suite inside the pinned Docker image).

## 4. Selected next milestone (smallest remaining release-readiness task)

**M-RR-1 — Reproducible fixture-based test baseline.**
Acceptance: after `uv sync --frozen` (or pinned-image run), the exact command in §3 passes 100% with dotenv-credential overrides and temp DBs, output (counts, warnings, exit code) recorded verbatim in this doc with file hashes; `ruff check src/` clean. No production access involved.
**Review assignment:** QA re-runs M-RR-1 from the published commit once G2/G3 reconcile; SRE owns the rollout checkpoint that follows (SSH host-key trust, `.release.env` digests, scheduler cutover, rollback capture) before any deploy.

## 5. External access + rollback evidence a release would require

- **Access:** recorded + verified Contabo ED25519 host fingerprint with strict-key SSH login proven; GitHub push route to `laraib-sidd/deal-hunter` main confirmed; release commit/tag built and registry digest pullable.
- **Pre-change capture (rollback reference):** running web/worker image digests (`docker inspect`), previous Compose file and scheduler state (existing ingest cron entry) copied off-box, application-level SQLite backup (`deploy/contabo/scripts/backup-db.sh`) verified restorable, prior image retained with digest recorded.
- **Post-deploy proof:** `docker compose --env-file .release.env` resolves web+worker to one digest; loopback-only binding (external connect refused); `/health` last-run fresh; dashboard freshness banner shows current; one named ingest run with persisted scanned/new/scored counts; Telegram delivery observed or eligible-offers nil recorded; timer next-run scheduled; rollback command tested against the recorded prior digest.
