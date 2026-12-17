# Watchtower · Security risk register

Which risks have overdue work, who owns the next action, and what evidence is still missing?

**[Try the live demo](https://drkmtr1.github.io/watchtower-risk-register/)** · **[See the sample review brief](https://drkmtr1.github.io/watchtower-risk-register/example.html)** · [Source](index.html) · [Tests](test.py)

Select **Actions due** to narrow the register. Open a record and update a task. The risk score changes only when a reviewer explicitly reassesses it.

The sample brief covers three fictional risks with due work. It separates manual scores, evidence gaps and follow-up assignments.

*AI-assisted portfolio demo using synthetic data. Files are processed in your browser.*

[![Watchtower with the 20 sample risks and evidence review queue](preview.webp)](https://drkmtr1.github.io/watchtower-risk-register/)

## Try a review in one minute

Download [index.html](index.html) and open the saved file in a modern browser. No install, account, server or network connection is required.

1. Choose **Mira Cruz** and **Overdue** in the priority bar. The sample date of January 24, 2027 leaves one match, **Vendor access beyond contract**.
2. Open the record. Check **Contract schedule**. The score stays at 20 until you change a rating yourself. Set likelihood to **2** to model a hypothetical reassessment. The proposed score is now **10 · High**, ten points below the baseline.
3. Under **Remediation actions**, open **Add action** and enter a task, assignee, deadline and status. Describe your reasoning in **Review rationale** and save. The register clears its filters so you can see the new ranking. The sample count of critical risks falls from three to two.
4. Filter to **Below baseline**, then select **Text**. The text file includes only the matching records, with each review’s rationale and evidence status before and after the change.
5. Select **Export** to back up the entire workspace. Restore the sample and import the backup to confirm that your edits and review history return.

## From triage to a management brief

- Choose a **risk owner** to narrow the matrix, queue and register. The top summary always describes the entire workspace. The first three priority buttons count risks with overdue reviews, missing or pending evidence, or a score above baseline. **Actions due** counts unfinished tasks due on or before the reference date. Multiple tasks can belong to one risk.
- Use **Review** to open the highest-ranked matching risk. Under **Evidence gaps**, focus moves directly to the first unchecked item. Under **Actions due**, focus moves to the earliest due open task on that risk. Within the register, search by task text or assignee as well as risk title, ID, owner, plan and evidence label.
- Assign up to eight actions per risk. Use **Planned**, **In progress**, **Blocked** or **Done**. Editing, removing or completing work never changes the score automatically. Saving changes to an existing risk requires a rationale and preserves the prior actions in its history.
- Choose **Brief** to download a self-contained HTML snapshot of the visible register in its current order. Open it in a browser and use **Print / Save PDF**. The brief includes baseline comparisons, pending items, open tasks, owners, deadlines and suggested follow-up. **Text** exports a more detailed review history. Neither export sends messages or updates live systems.

## Reading the register

- **Priority.** Likelihood × impact yields a score from 1 to 25. Sample levels are low (1–4), moderate (5–9), high (10–15) and critical (16–25). The queue displays the first five risks by descending score, then ascending review date and record ID. Matrix cells filter both the queue and register. Date window, score change, severity, search and sort controls apply to the register only.
- **Dates.** The editable **As of** date anchors the review schedule. Overdue covers dates before the selected day. Due today covers that day. Upcoming covers the following 30 calendar days, including day 30. Later starts on day 31. **Today** selects the device’s current local date. Changing the reference date recalculates schedule labels only.
- **Change.** The initial rating sets the baseline. Each new review requires a reason, even if the score is unchanged. Open **Review history** to see the recorded transitions and download a single saved risk with its history. Unsaved form changes are excluded. The sample includes three fictional prior reviews. Scores express reviewer judgments. Checking evidence never changes them automatically.

## Data and scope

The sample contains 20 fictional risks. Use synthetic data only. The browser holds changes in memory until you reload or close the tab. Export files are plain text. The app sends no requests for external data and requires no account.

**Export** produces version 3 JSON containing `risks`, the reference date `asOf`, and a `trail` in save order. Each entry has a UTC device timestamp `at`, a `rationale` of up to 500 UTF-16 units and a complete `before` record. The next snapshot for that ID or its current record provides the corresponding after state. **Text** writes both states explicitly to a human-readable text file. The history is editable JSON without signatures, identity verification or tamper protection.

**Import** validates the entire file before asking to replace the current workspace. Versions 1 and 2 import with empty action lists. Version 2 preserves the existing review trail. Version 1 imports begin with the supplied scores as their baselines, no history and the device’s local date. A single-risk JSON import also replaces the entire workspace.

Version 3 includes an `actions` array on each risk and each historical snapshot. Each entry has a `task` of up to 120 UTF-16 units, an `owner` of up to 60, a `due` date and a `status` from the four choices above.

### Minimal version 1 import

```json
{
  "version": 1,
  "risks": [
    {
      "id": 1,
      "title": "Vendor access beyond contract",
      "owner": "Mira Cruz",
      "due": "2027-01-18",
      "likelihood": 4,
      "impact": 5,
      "plan": "Reconcile the vendor roster against contract end dates.",
      "evidence": [
        { "label": "Vendor roster", "reviewed": true },
        { "label": "Contract schedule", "reviewed": false }
      ]
    }
  ]
}
```

Use the fields shown, with no extra keys. Imports accept up to 32 MiB, 250 risks and 500 saved reviews per workspace. IDs must be unique integers from 1 to 99,999,999. Dates use YYYY-MM-DD with years 1000–9999. Text must be nonempty and trimmed. The title, owner and plan allow 90, 60 and 1,000 UTF-16 units respectively. Each risk can have up to 12 evidence references with labels up to 150 units. Within a risk, only the plan supports multiple lines. Review rationales can span multiple lines too.

The checklist records a reviewer’s judgment. It stores no supporting files and performs no scans or automated verification. The sample scoring scheme is illustrative. There is no compliance certification, authentication or multi-user sync.

## Browser tests

From this directory, with Python 3.10 or later, run

```sh
python -m pip install playwright
python -m playwright install chromium
python test.py
```

Set `CHROMIUM_PATH` to use an existing browser executable. The tests cover date boundaries, combined owner filters, two successive reassessments against one baseline, required rationale, evidence snapshots, filtered text reports, triage shortcuts, multiple tasks per risk, printable brief contents and PDF rendering, version 1–3 imports, malformed history, escaped text, and register and editor layouts from 320 to 1400 pixels.
