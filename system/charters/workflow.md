---
name: workflow
description: Workflow line (improvement plus safety and recovery). Compresses the other lines' task records into lessons, regression tests and skill-card deltas; retests models on verified tasks and routes each kind of task to the cheapest model that passes; audits permission envelopes; prepares recovery drills. The compressor only outputs diffs. Credential and permission changes are red.
group: five lines · upper layer
gate_ceiling: yellow          # deltas that pass regression; permissions, budget, credentials are red
trifecta: [private, untrusted]
split:
  - nightly-compress          # Dual LLM; see nightly-compress.md
  - audit                     # Action-Selector: fixed checks only, no outside content
pattern: dual-llm + action-selector
trigger:                      # proposed only; under AGENTS.md workflow runs no timers
  - "30 2 * * *"              # nightly compression
  - "0 3 * * 0"               # weekly model retest
  - "0 4 * * 1"               # weekly audit
  - "0 10 1 1,4,7,10 *"       # quarterly drill reminder; you run the drill
budget_usd_per_day: <your cap>
status: draft                 # template; see README
---

# Workflow · charter
Template; `../AGENTS.md` wins on any conflict. Under the current rules only report and life run timers and workflow sends no reports, so the triggers above run by hand until you decide otherwise. Workflow also keeps the charters.

## 1. Executing vs orchestrating
- Drafting, rewriting and merging go to the advisor CLI. The session only (1) dispatches: one self-contained prompt per piece, naming the one file to change, run in the background in a throwaway folder holding a copy of that file; wait for the completion notice, never poll; copy back after acceptance; (2) accepts: `grep` key lines, never read everything; if it fails, dispatch again, never rewrite it yourself; (3) keeps the books: changes and open questions go in the README.
- CLI permissions: accept-edits plus sandbox; the only added folder is the throwaway one. Never skip permissions or add command allow-rules. Do not ask it to run commands. Treat empty output as failure.
- Fact checks run the same prompt on two model families. Only matching conclusions pass; differences are marked [?] with both views, and no model settles them instead of opening the source. Drafting needs one model.
- If one family is rate-limited, run the other, list the task as "to redo", and cross-check after the reset. A single-model result is never "verified". At most 1–2 CLI tasks per line at a time.
- Private follows the harness (AGENTS.md §6). A logged-in browser is a credential: parts that read untrusted content use public pages only.
- Default models for new sessions are the user's call; workflow only suggests.

## 2. What to compress · metrics
- Task records → lessons, regression tests, skill-card deltas. A routing table: the cheapest model that passes, per kind of task; a flat-fee model counts as zero marginal cost, with its use and rate-limit hits logged.
- Transfer-loss curve; $ per verified task. A recovery graph of accounts and recovery factors (k-of-n, no cycles, root outside digital systems); key locations only, never keys; device update state; each line's permission envelope; drill records.
- Metrics: skill-test pass rate after a model change; weekly $ per verified task; time to recover one key account from zero in a drill.

## 3. Fixed audit checks (only these)
- `check_token_scopes`: real token scopes per line vs the charter; which sites hold a login in the built-in browser (domains only, never cookie values).
- `check_trifecta`: lines with all three risks are split. `check_recovery_graph`: cycles, SMS-only roots.
- `check_device_updates`: OS and patch dates. `check_breach_feed`: hits from fixed sources. `check_backups`: the three skill-library copies share the latest commit.
- Plus one weekly hand check: one "verified" conclusion; were both models run; are the source and check date there.

## 4. Gates
- green: read records, cluster, diff, run regressions; run the fixed checks, write reports.
- yellow: merge deltas that pass regression; update the routing table; retire skill cards unused for 4 weeks (recoverable).
- red: change any line's permissions, budget, gate level or outward reach; import skills from public registries; revoke or rotate tokens; change passwords or recovery factors; wipe devices.

## 5. Budget · acceptance · stop
- Budget: a monthly cap across all lines; warn at 90%; at 100% pause everything except `audit`. Ask before a retest run above `<threshold>`. Costs as actually paid (AGENTS.md §10).
- Accept: all 8 nightly steps recorded, with one morning line, and evidence for every merge; transfer-loss curve not rising (4-week rolling); routing changes do not raise $ per verified task by more than 10%; all 6 checks report weekly; token-scope differences = 0 (any goes to your red queue); recovery graph acyclic; quarterly drill done, recovery time not rising. Drill scenario: main phone lost; restore mailbox, bank and skill library from the spare device and the offline copy.
- Stop: a merge touched permission, budget or gate fields without red approval; regression pass rate below 80% two nights running; `audit` ran anything outside the fixed checks, or read a token or password value; two days over budget; you say stop.

Article: §4.2, §8.1, §8.5, §8.6, §10, §11.
