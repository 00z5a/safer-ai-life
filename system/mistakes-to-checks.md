# Turning mistakes into checks

Article: §8.9. A template drawn from the author's setup. The scripts and hooks it names are not included.

## Method
- When the same kind of mistake happens twice, make it a check. Once is not enough.
- Pick the highest layer that works:
  1. change structure or configuration so the mistake cannot be made;
  2. a lint whose error message says what to do instead;
  3. a test;
  4. a written rule, only for things that need judgement.
- A new check must catch real past mistakes in your history (for example, scan the last 10 days of session logs). Look over its hits for false positives.
- When the user corrects you: fix the mistake first, then add a row to the table.
- If a rule that exists only as text is broken again, turn it into a check on the spot.
- When the mistake can no longer be made, delete its row.
- Exceptions go on the offending line: `# lint-allow: <rule> <reason>`. This works only for shell commands. Rules marked "no exception" accept none.

## Rules from the author's setup
"Status" is how far each check got in the author's setup. It is not a claim that the check works for you.

| Rule | Mistake | How it is stopped | Status |
| --- | --- | --- | --- |
| deep-ask | a session at the third or fourth level asks the user to approve something | pre-tool lint | wired |
| send-user-down | a session tells the user to go to a lower session to say or approve something | stop-hook lint | wired |
| browser-resize | resizing the user's own browser window | pre-tool lint | wired |
| pr-cap | more than 2 open PRs to one upstream repository | gate script run before every PR, plus pre-tool lint; a short per-repository allowlist; PRs already over the limit are left alone; no exception | wired |
| pr-verify | opening a PR without a real-hardware e2e pass | pre-tool lint: the PR-create command needs an e2e PASS recorded for the current branch head; only a fresh sub-agent may run the e2e; no exception | wired |
| review-level / pr-lint | code review below the highest effort, or a PR without lint | pre-tool lint blocks low-effort review calls; PR-create needs a lint PASS recorded for the branch head | wired |
| self-send | a session sends mail itself | pre-tool lint blocks every send and signing path; the mail script also requires the system terminal; no exception | wired |
| tool-quota | going over a tool's PR and task quotas | lint in that tool's hook config; the user writes an override word in a message to allow it | installed; not yet run with the real tool |
| rent | a session starts a paid machine itself | pre-tool lint blocks the rental command and the providers' create commands; the rental script accepts only the user's system terminal. These words inside code strings cause false blocks; put such code in a script file | wired |
| pr-dup | a prepared PR collides with someone else's open PR | the queue script checks at queue time and before opening (same issue, same lines); if it cannot check, it does not pass; a per-PR override needs a fresh approval | wired, with tests |
| blocklist-open | a repository is on your blocklist but your PR there is still open and unattended | gate script check; the summary page asks whether to withdraw it | wired |
| dry-check | fake records written into the posting ledger just to query the blocklist | a check-only command that records nothing | wired |
| orphan-ssh | a wrapper script is killed and its ssh child keeps holding a connection | the wrapper starts a watchdog that terminates the child when the wrapper dies | wired; checked locally with a stand-in process; cause not confirmed |

## Wiring
- Two hooks in the agent tool's global settings run the lint script: one before each tool call, one when a turn stops. If the script is missing, they let everything through.
- Back up the settings file before editing it. To turn the checks off, remove the hooks section.
- New and already-running sessions both pick them up. In the author's setup, the session that installed them was blocked by them.
