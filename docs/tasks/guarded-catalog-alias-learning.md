# Task: Guarded catalog alias learning

- **Status:** complete
- **Project / actual root:** Deal Hunter at `D:\Users\laraib.siddiqui\pers\deal-hunter`
- **Type:** software
- **Owner:** this Codex chat
- **Approval:** 2026-11-27 continuation request authorizes the highest-priority unfinished milestone and its local checks.
- **Harness release:** 2026-10-19-core1
- **Model route:** current native Windows Codex chat. Work is sequential and stays with the driver.

## Outcome and evidence

The milestone board lists M4 alias self-learning as its first open task. The AI fallback and catalog tables exist, but the regular scoring pipeline does not learn aliases. The marketplace is a buyer workflow over third-party offers. First-party seller posting, accounts, and moderation would expand the roadmap.

## Bounded plan

1. Record the source snapshot and run the CI-aligned tests and lint on Windows with lockfile-pinned dependencies. Use temporary databases and disable credential configuration during tests.
2. Let the existing AI fallback propose a literal model phrase from the title. Learn only corroborated formatting variants of known catalog aliases. Keep learned aliases out of fuzzy matching, cap writes, and preserve curated entries and listing scoring on rejected proposals.
3. Verify the normal scoring pipeline with a mocked AI response and a temporary SQLite database. Run full local pytest and Ruff against the real source. Update the milestone board and project knowledge after verification.

- **Paths:** catalog and scoring source, Telegram date formatter, focused tests, this packet, milestone board, and project knowledge.
- **External actions / data destinations:** public PyPI dependency fetch into the Codex work directory. Verification uses mocked providers and temporary SQLite databases.
- **Stop / rollback:** stop for scope or destination changes. Use the pre-edit source hashes and revert only this task's bounded edits if needed.

## Execution and restart checkpoint

- Source snapshot has no Git metadata. Starting revision and pre-existing dirty state cannot be established from Git. Local deploy workflow points to `laraib-sidd/deal-hunter`.
- Baseline SHA-256: `pyproject.toml` `7B8BA0DD99D58ED3CA882753B20EFCDBF72D89C1FE824D886E3A66D002787772`, `uv.lock` `A978AE8BEC8B3F27E8EBF731FD0C519C072DF675C5054826E6019A82F3E826E7`, and `docs/plans/milestones.md` `709073E81FB71AFDC847882EDB6CA7BE48B928505C4B3C4C9062E3625CE70F8A`.
- Native Windows Python 3.13.17 and uv 0.13.10 resolved 68 locked packages and installed the applicable 56 with the dev extra into a separate environment. The copied project environment is macOS-specific. Initial source Ruff passed.
- Baseline pytest had 172 passes and one failing CLI alert-cycle test. Its teardown also reported the unused Telegram mocks after the date formatter failed. Windows rejects the unpadded Unix `%-d` and `%-I` directives. The portable formatter preserves the existing IST display.
- The regular scoring batch now reuses one catalog-backed normalizer. A learned phrase must appear literally in the title sent to AI, agree with a trusted product and alias, and retain all letters and digits in order. Matching checks token boundaries and keeps learned phrases out of fuzzy matching. SQLite serializes competing alias writes. Caps are one successful insert per scoring batch and five AI aliases per product.

## Closeout

- **Changed paths:** `src/deal_hunter/analysis/{ai_normalizer,normalizer,scorer}.py`, `src/deal_hunter/alerts/pipeline.py`, `src/deal_hunter/db/catalog.py`, `src/deal_hunter/notifications/telegram.py`, and `tests/test_alerts/test_pipeline.py`. Updated the milestone board and project knowledge.
- **Verification:** Locked dependencies on Windows CPython 3.13.17. Ran pytest with the source on `PYTHONPATH`, the project settings dotenv loader disabled, loopback available for asyncio, and temporary SQLite databases. Full `pytest -q` passed all 177 tests, including dashboard routes and the original CLI alert test. Focused tests passed 23/23. `ruff check --no-cache src/ tests/test_alerts/test_pipeline.py` passed. The existing Starlette TestClient deprecation warning remains.
- **Additional evidence:** Mocked AI scoring used catalog MSRP and scored a second listing without an AI call. A separate temporary SQLite check verified first-use seeding, concurrent duplicate rejection, the persistent product cap, ambiguous GPU variant rejection, and continued curated matching.
- **Next action:** Start M5 by regression-testing confident asking prices between 50% and 65% of fair low. The `below_market` branch still assigns critical severity and triggers a scam verdict in that range. The risk aggregator and cache/budget utilities exist and still need integration into scoring.
