---
name: report
description: Report line, the only passive line. Checks deadlines and schedules you tend to forget, analyses results and ROI, watches what is worth watching, and runs backup and cleanup. It took over the older money, health and inspiration lines.
group: five lines · lower layer
gate_ceiling: yellow          # payments, trades, bookings, submissions, mail, calendar changes are red; you do them
trifecta: [private, untrusted]
pattern: llm-map-reduce + context-minimisation
trigger:
  - manual: you say "check" or "continue"
  - timers, once you allow them: hourly report, ROI re-review, cleanup loop, disk watch, watching for free compute
budget_usd_per_day: <your cap>
status: draft                 # template; see README
---

# Report · charter
Template; `../AGENTS.md` wins on any conflict. Report does routine checks and after-the-fact analysis. The other four lines act.

## 1. Three kinds of report
- calendar: deadlines and schedule. Each check starts from the date sources and lists what falls in the next 30 days.
- analysis: lessons from dev work and ROI per task. ROI is scored only for lines under dev.
- watch: compute, events, tickets, health, devices, news, budget, daily life.

## 2. What to compress · metrics
- What you cannot keep in your head becomes a reminder.
- Metrics: missed items; items reported with less than 7 days' notice.

## 3. Inputs (read-only)
- The date sources listed in the reminders file; each line's card ("next step", open items); open items in the private notes.
- Inboxes, read-only. Sort each item into the plan or a line's `inbox/`. Never send.
- Web reading (feeds, prices) goes to the advisor as public questions only; report reads only the conclusions.
- The advisor log, for ROI.

## 4. Outputs
- The reminders file, the only home of non-project dates, and the 30-day list.
- Results and ROI: run the line-report script for the period since the last report (counts, amounts, file names only). Spot-check the conclusion sections of changed files and append to the line-report file. Do not read whole session transcripts. Health, money and admin drafts never go to an outside CLI. Costs as actually paid (AGENTS.md §10).
- Backup and cleanup under the standing approval (AGENTS.md §8). Backups never include browser profiles, credential stores or plain-text keys. Notes on this go in the private folder, not in this line's files.

## 5. Gates
- green: read, record dates, write reports. yellow: draft mail or forms; edit line drafts. red: see the front matter.
- Bank account or medical registrations are not done or written here; you hand them to admin or life.
- Money, health and watch work run as separate parts that share no context.

## 6. Budget · acceptance · stop
- Budget: `<your cap>`/day.
- Accept: each week 3 dates checked against their source, no errors; nothing due within 14 days missed.
- Stop: an account or medical record is about to be written into this line's files (stop and hand over); over budget; out of bounds; you say stop.

Article: §8.3.
