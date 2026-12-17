# Watchtower · Security risk register

**Which security risks need attention first, and what evidence is missing?** Watchtower gives a reviewer a sortable register, a 5×5 risk matrix and an editable evidence checklist in one offline workspace.

**[Try the live demo ↗](https://drkmtr1.github.io/watchtower-risk-register/)**  ·  [View source](index.html)  ·  [Inspect tests](test.py)

[![Watchtower with the 20 sample risks and evidence review queue](preview.webp)](https://drkmtr1.github.io/watchtower-risk-register/)

## Try a review in one minute

Download [index.html](index.html) and open the saved file in a modern browser. No install, account, server or network connection is required.

1. Select likelihood **4** and impact **5** in the matrix. The queue narrows to **Vendor access beyond contract**.
2. Open the risk. Check **Contract schedule** and change likelihood to **2** to model a hypothetical reassessment. The score changes from **20 · Critical** to **10 · High**. The evidence checklist and the risk rating are independent.
3. Save the record. The matrix and queue update, and the sample portfolio drops from three critical risks to two.
4. Choose **Export**, restore the sample and import the JSON file to recover the change.

## How the queue works

Each rating runs from 1 to 5. The app multiplies likelihood by impact to assign a sample priority band. Low covers 1–4, moderate 5–9, high 10–15 and critical 16–25. The queue shows up to five records ordered by descending score, then ascending review date and numeric ID. A matrix selection limits both the queue and the register. Search, severity and sort controls affect only the register.

## Data and scope

The AI-assisted demo starts with 20 fictional records. Use synthetic data only. Each change stays in the current browser tab until you close or reload it. Export writes **all records**, including those hidden by filters, as plain JSON. Import validates the entire file and asks before replacing the workspace.

An example of a complete import follows.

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

Use the fields shown, with no extra keys. Imports accept up to 5 MiB and 250 risks. IDs must be unique integers from 1 to 99,999,999. Dates use YYYY-MM-DD with years 1000–9999. Text must be nonempty and trimmed. The title, owner and plan allow 90, 60 and 1,000 UTF-16 units respectively. Each risk can have up to 12 evidence references with labels up to 150 units. Only the plan supports multiple lines.

The checklist records a reviewer’s judgment. It stores no supporting files and performs no scans or automated verification. The sample scoring scheme is illustrative. There is no compliance certification, authentication, audit history or multi-user sync.

## Browser tests

From this directory, with Python 3.10 or later, run

```sh
python -m pip install playwright
python -m playwright install chromium
python test.py
```

Set `CHROMIUM_PATH` to use an existing browser executable. The test exercises filtering, score changes, evidence status, record creation, escaped text, JSON round trips, malformed imports and viewport widths from 320 to 1400 pixels.
