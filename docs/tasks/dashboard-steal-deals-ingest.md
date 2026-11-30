# Task: Dashboard, steal-deal alerts, and scheduled ingest

- **Status:** verified locally. Production access pending.
- **Project:** `D:\Users\laraib.siddiqui\pers\deal-hunter`
- **Approval:** 2026-11-27 follow-up asks for a better dashboard, Telegram alerts for steal deals, a VPS ingest job, and VPS deployment.
- **Owner:** current Codex chat. Native Windows Python and PowerShell for local work.

## Scope and acceptance

- Dashboard shows whether a verified ingest is current, delayed, failed, or absent. A successful run records scanned, new, and scored counts. Marketplace and deal details remain accessible.
- A steal deal is a positive-price active seller offer scoring at least 8/10 with a BUY verdict and seen within three days. The shortlist and scheduled Telegram alerts use the same rule. Existing individual alerts retain their deduplication and price-drop behavior. Telegram delivery errors leave the alert timestamp unset.
- The web service and one-shot worker use the same SQLite volume and pinned image. The documented Contabo target stays private on loopback. Use a systemd timer every two hours with a host lock and remove only the superseded ingest cron entry when switching.
- Verify the local pytest and Ruff checks, the dashboard and shortlist in a browser, and the deployment definitions. Release only a checked immutable image, with the existing deployment state and a rollback image recorded. Real scrape and Telegram actions are part of the named ingest run, separate from web deployment checks.

## Current evidence

- Local source is the original non-Git Windows snapshot. The prior checkpoint recorded 177 passing tests with the locked Windows environment. Pre-edit file hashes were verified before applying this task's changes.
- Local Dockerfile uses `ENTRYPOINT ["deal-hunter"]`. The old Compose worker repeats `deal-hunter` in its arguments. The dashboard builds its engine without the mounted database setting. Both defects can prevent fresh data appearing on the VPS dashboard.
- GitHub confirms `laraib-sidd/deal-hunter` on `main`. The installed connector allows reads. The historical `jarvis` alias is unavailable. The Windows Contabo alias reaches an SSH endpoint, but strict verification reports a missing trusted ED25519 host key. Live container state, credentials, and rollback image remain unverified.

## Verified locally

- Full Windows pytest passed with 185 tests and one existing Starlette TestClient deprecation warning. Ruff passed on application source and all edited test files. The tests used locked dependencies, temporary databases, mocked providers, and disabled dotenv loading.
- The dashboard displayed its snapshot freshness banner. The Steal deals link opened the filtered page, which excluded old snapshot rows, and the browser returned to the overview. Tests covered recent offers, purchase requests or discussions, stale and risky listings, failed Telegram delivery, shared database configuration, and fresh, stale, and failed ingest reporting.
- Marketplace sorts on the most recent confirmation before applying its row limit. A regression test confirmed a recent unscored listing appears above a full page of older scored rows.
- Native Compose v2.36.0 with a verified vendor checksum rendered both digest-pin and legacy-tag configurations using dummy environment data. Both services resolved to the same pinned digest and volume, web exposed loopback only, and the worker command resolved to run --ai --notify --steals-only under the image entry point. The systemd unit fields and non-overlap wrapper were checked statically. Docker and systemd service activation remain pending on the VPS.
- Public GitHub main was 21026bc55b4b45a3f642e25734673483ca9e2a33. The pre-edit Windows snapshot matched eight upstream files by SHA-256 after accounting for line endings, including the dashboard route/template, CLI, Reddit scraper, Dockerfile, Compose, job wrapper, and uv.lock. A new release revision and registry digest are pending.

## Production rollout checkpoint

1. Establish strict SSH trust with the verified Contabo host fingerprint and confirm GitHub publishing access. Recheck main and reconcile the verified local source with it, including the preceding guarded alias milestone. Retain the existing Windows source folder.
2. Inspect the app directory, current image digest, Compose project and SQLite mount, current schedule, and runtime setting presence using SSH. Capture the previous image and scheduler state. Keep credentials on the VPS and take an application-level SQLite backup before switching.
3. Use the image from the GitHub-tested release. Store its digest as DEAL_HUNTER_IMAGE_REF and its commit tag as DEAL_HUNTER_IMAGE_TAG in a root-owned .release.env under /opt/deal-hunter. Stage the Compose and scheduler files. Use docker compose --env-file .release.env for activation so web and worker resolve to one digest.
4. Start web and verify its loopback overview and mounted database. Install the systemd service and timer after verifying the current job is idle. Replace only the existing Deal Hunter ingest cron entry as part of the scheduler cutover.
5. Run the named ingest service once under the user's request. Confirm persisted counts, fresh /health, dashboard freshness, next timer run, and Telegram delivery for any eligible offers. Keep the prior Compose, digest, and scheduler state as the rollback reference.

The verified SSH host fingerprint and a GitHub publishing route are the next blockers. Live deployment, ingest, and Telegram delivery remain pending.
