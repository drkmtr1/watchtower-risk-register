# Watchtower · Security risk register

**Which overdue risks changed since the first review, and why?** Watchtower connects a 5×5 risk matrix to individual owners, review deadlines and an evidence checklist. Filter the register for a team meeting and download a report with before-and-after ratings and the reviewer’s rationale.

**[Try the live demo ↗](https://drkmtr1.github.io/watchtower-risk-register/)**  ·  [View source](index.html)  ·  [Inspect tests](test.py)

[![Watchtower with the 20 sample risks and evidence review queue](preview.webp)](https://drkmtr1.github.io/watchtower-risk-register/)

## Try a review in one minute

Download [index.html](index.html) and open the saved file in a modern browser. No install, account, server or network connection is required.

1. Choose **Overdue** and **Mira Cruz** in the register. The sample date of January 24, 2027 leaves one match, **Vendor access beyond contract**.
2. Open the record. Check **Contract schedule**. The score stays at 20 until you change a rating yourself. Set likelihood to **2** to model a hypothetical reassessment. The proposed score is now **10 · High**, ten points below the baseline.
3. Describe your reasoning in **Review rationale** and save. The register clears its filters so you can see the new ranking. The sample count of critical risks falls from three to two.
4. Filter to **Below baseline**, then select **Report**. The text file includes only the matching records, with each review’s rationale and evidence status before and after the change.
5. Select **Export** to back up the entire workspace. Restore the sample and import the backup to confirm that your edits and review history return.

## Reading the register

- **Priority.** Likelihood × impact yields a score from 1 to 25. Sample levels are low (1–4), moderate (5–9), high (10–15) and critical (16–25). The queue displays the first five risks by descending score, then ascending review date and record ID. Matrix cells filter both the queue and register. Owner, date, score change, severity, search and sort controls apply to the register only.
- **Dates.** The editable **As of** date anchors the review schedule. Overdue covers dates before the selected day. Due today covers that day. Upcoming covers the following 30 calendar days, including day 30. Later starts on day 31. **Today** selects the device’s current local date. Changing the reference date recalculates schedule labels only.
- **Change.** The initial rating sets the baseline. Each new review requires a reason, even if the score is unchanged. Open **Review history** to see the recorded transitions and download a single saved risk with its history. Unsaved form changes are excluded. The sample includes three fictional prior reviews. Scores express reviewer judgments. Checking evidence never changes them automatically.

## Data and scope

This AI-assisted demo uses 20 fictional risks. Use synthetic data only. The browser holds changes in memory until you reload or close the tab. Export files are plain text. The app sends no requests for external data and requires no account.

**Export** produces version 2 JSON containing `risks`, the reference date `asOf`, and a `trail` in save order. Each entry has a UTC device timestamp `at`, a `rationale` of up to 500 UTF-16 units and a complete `before` record. The next snapshot for that ID or its current record provides the corresponding after state. **Report** writes both states explicitly to a human-readable text file. The history is editable JSON without signatures, identity verification or tamper protection.

**Import** validates the entire file before asking to replace the current workspace. Version 1 imports begin with the supplied scores as their baselines, no history and the device’s local date. A single-risk JSON import also replaces the entire workspace.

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

Use the fields shown, with no extra keys. Imports accept up to 24 MiB, 250 risks and 500 saved reviews per workspace. IDs must be unique integers from 1 to 99,999,999. Dates use YYYY-MM-DD with years 1000–9999. Text must be nonempty and trimmed. The title, owner and plan allow 90, 60 and 1,000 UTF-16 units respectively. Each risk can have up to 12 evidence references with labels up to 150 units. Within a risk, only the plan supports multiple lines. Review rationales can span multiple lines too.

The checklist records a reviewer’s judgment. It stores no supporting files and performs no scans or automated verification. The sample scoring scheme is illustrative. There is no compliance certification, authentication or multi-user sync.

## Browser tests

From this directory, with Python 3.10 or later, run

```sh
python -m pip install playwright
python -m playwright install chromium
python test.py
```

Set `CHROMIUM_PATH` to use an existing browser executable. The tests cover date boundaries, combined owner filters, two successive reassessments against one baseline, required rationale, evidence snapshots, filtered text reports, version 1 and 2 imports, malformed history, escaped text, and register and editor layouts from 320 to 1400 pixels.
