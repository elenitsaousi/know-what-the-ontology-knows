# benchmark-v2, operational amendment 1: memory-safe verification and resumption

Status: recorded 2026-10-18, during the held-out run, after folder 8 of 10 stopped.
Operational only: no question, prompt, model, setting, verifier rule or metric changes. The
pre-registration (`docs/benchmark_v2_prereg.md`) is unchanged.

## What happened

- **Where:** held-out folder 8 of 10 (phi4:14b-q4_K_M, v2-heldout-natural), during
  verification.
- **What:** macOS reported "out of application memory".
  - All 1,716 answers and all 572 entity-check records had been written.
  - 279 of 572 claim-check records had been written; the last request was waiting on Ollama.
  - The run was stopped by hand (Ctrl+C, `ollama stop`, `pkill`).
- **Checked afterwards** (2026-10-18):
  - every line of the three output files parses;
  - no duplicate or unknown records;
  - the folder was started at the tag `benchmark-v2`, clean, with the pinned phi4 digest;
  - folders 1–7 of the held-out run and all 10 pilot folders are complete and scored.

## Cause

- **Verification is a single process.** The runner never runs verifiers in parallel.
- **The other Python processes** on the machine were unrelated applications (a separate
  project's servers and Streamlit apps) and the Review-tab server.
- **The growth is in the frozen caches.** The claim check keeps one parsed registry snapshot per
  registry it has seen; the entity check and the text-RAG index do the same. A held-out folder
  uses 82 registries:
  - 74 reduced snapshots;
  - 8 knowledge-base copies, including FIBO FBC's.
- **Measured** over the registries of folder 8, claim-check snapshots alone:
  - peak 3.0 GB when all are kept;
  - 0.65 GB when the two most recent are kept.

  This came on top of phi4 (about 9 GB) on an 18 GB machine. Under memory pressure requests slow
  down, and some reach the frozen 300 s timeout.

## Changes (`src/models_local_v2.py`; tagged code unchanged)

1. **Bounded caches.**
   - The claim check, the entity check and the text-RAG index keep at most the 2 most recently
     used registries; others are released.
   - A registry loaded again is the same registry, so every record is the same.
   - Questions are ordered by root, so reloads are rare.
2. **Verification stays one process** (1 worker).
3. **Transport retries for claim-extraction requests:** available, **off by default**
   (`--verify-retries`, default 0).
   - A request that fails at the transport level (connection error, the frozen 300 s timeout)
     would be retried with the same messages. Model output is never retried, and retries are
     logged in `<folder>/retries.jsonl`, not in the records.
   - Off for this run:
     - the pre-registration says failures are not retried;
     - finished held-out folders already contain claim-extraction transport failures that were
       not retried (llama3.1:8b 10 natural and 11 template, gemma3 1 natural);
     - retrying only in the remaining folders would treat models differently.
   - The frozen 300 s timeout was already in force (observed failure latencies of 300.00 s), so
     no request can hang indefinitely.
4. **Resumption under this amendment.**
   - A folder started at `benchmark-v2` may be resumed at a later commit only if:
     - the files changed between the two commits are exactly the files of this amendment
       (`src/models_local_v2.py`, `tests/test_models_local_v2.py`, this document,
       `CHANGES.md`);
     - the model digest, Ollama version and benchmark hash are unchanged.
   - The resume is recorded in the folder's `config.json` (`resumed_under`).
   - Finished answers and verifier records are skipped, as before.
5. **No download for finished models.** A model whose folders are all complete is skipped
   without being pulled.

## Evidence that outputs do not change

Replay test, with no model call. A client returns the claim-extraction responses logged in a
finished folder; the amended verification runs end to end into a copy, and the output files
are compared with the originals.

| folder | entity check | claim check |
|---|---|---|
| v2-heldout-template / phi4:14b-q4_K_M | byte-identical (572 records) | byte-identical (572 records) |
| v2-heldout-natural / llama3.1:8b | byte-identical (572) | byte-identical (572), including its 10 logged transport failures |
| v2-pilot-template / gemma3:12b-it-q4_K_M | byte-identical (80) | byte-identical (80) |

- **With every first extraction attempt forced to fail** with a timeout and retries enabled
  (phi4 template): the files were still byte-identical, with 292 retries logged.
- **Unit test:** `tests/test_models_local_v2.py` repeats the replay on the gemma pilot folder.

## Recommendation for the rest of the run

Close other memory-heavy applications (other projects' servers, Streamlit apps, the Review-tab
server) while the run continues.
