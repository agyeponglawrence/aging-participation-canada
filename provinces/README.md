# Provincial follow-up: where Canada's offset to aging came from

My [national piece](https://ajaypong.substack.com/p/canadas-aging-drag-is-back-and-nothing) found that aging took about 4.1 points off Canada's participation rate between 2011 and 2026, and rising participation within age groups gave about 2.2 back. I call that second part **the offset**. It's arithmetic: the part of the change that came from participation within age groups. It isn't a claim that aging caused it.

This folder asks the next question: **where did the offset come from, and what changed when it stopped?** It runs the same decomposition for every province, then splits Canada's offset by province and age group at the same time.

Everything here runs from data shipped in the repo, with one command, in under a minute.

```bash
pip install -r requirements.txt      # once
python provinces/run_all.py
```

Results go to `output/provinces/`. Start with [`key_numbers.md`](../output/provinces/key_numbers.md): every number in the posts and the write-up, and the file it comes from.

---

## The four charts

All numbers are percentage points of the participation rate unless the chart says otherwise. The 2026 figures cover January to October.

**1. Aging pulled every province down, but the offset varied about as much, in both directions.**

![Chart 1](../output/provinces/chart1_aging_and_offset_by_province.png)

**2. Older-worker participation converged.** Provinces that started lower tended to rise more (correlation −0.90). Quebec closed almost all of its gap with Canada; the Prairies stopped rising.

![Chart 2](../output/provinces/chart2_older_worker_convergence.png)

**3. The offset held its pace through 2023, then turned negative in 2024.** Quebec supplied about half of Canada's offset; Ontario's swing since 2024 is the largest.

![Chart 3](../output/provinces/chart3_offset_by_province_and_period.png)

**4. Since 2024 the offset has been negative among people under 55.** Older workers are still adding, at about a third of their 2011–19 pace.

![Chart 4](../output/provinces/chart4_offset_by_age_and_period.png)

LinkedIn versions (4:5, bigger text) are in `output/provinces/linkedin/`.

---

## What each step does

Each step is a short script you can read top to bottom. `run_all.py` runs them in order; you can also run any one on its own (for example `python provinces/step2_older_workers.py`) once step 1 has run.

| Step | Question it answers | Main output |
|---|---|---|
| `step0_make_extracts.py` | *(only when refreshing)* Cut the big Statistics Canada tables down to the rows used here | `data/provinces/*.csv.gz` |
| `step1_each_province.py` | How much did aging pull each province down, and how big was each province's own offset? | Chart 1 data |
| `step2_older_workers.py` | Did older-worker participation converge? How much room is left? | Chart 2 data, room left |
| `step3_province_by_age.py` | Which provinces and age groups supplied Canada's offset, and which account for the stall since 2024? | Charts 3 and 4 data |
| `step4_charts.py` | Draw the four charts, for the write-up and for LinkedIn | PNG files |
| `step5_checks_and_key_numbers.py` | Does everything add up? What are the numbers to quote? | `key_numbers.md` |
| `step6_workbook.py` | Put every table in one Excel file | `provincial_results.xlsx` |

Two small helper files hold the settings and the look of the charts:

- `common.py`: file paths, province names, the start year, the periods and the Chart 3 groups. **Change a setting here, nowhere else.**
- `style.py`: colours, fonts and layout.

The decomposition itself is the same code the national piece uses (`shiftshare/core.py` and `analysis/lfp.py`).

---

## Two versions of the decomposition, and why the totals differ slightly

- **Each province on its own (step 1, Chart 1).** Each province's change in its *own* participation rate, split into aging and offset. Good for comparing provinces. Canada's offset here is **2.20** points, the same as the national piece.
- **Canada split by province and age (step 3, Charts 3 and 4).** One national decomposition with 120 groups (ten provinces × twelve age bands). Each group's offset is its contribution to *Canada's* offset, so the groups add up to the national total. Good for "how much came from Quebec?" Canada's offset here is **2.17** points.

The 0.03 difference: with provinces as groups, people moving between provinces count as a change in the population mix (aging part), not in participation. The national-only version can't see those moves.

---

## Small provinces: suppressed values

Statistics Canada doesn't publish a few very small numbers. In this table that's the labour force of women aged 70 and over in some months: 17 months in Newfoundland and Labrador and 4 in Prince Edward Island since 2011. Because men + women = total, each missing value is filled as the total minus men. Every fill is listed in `output/provinces/filled_values.csv`, and `analysis/run.py` now does the same when you run a single province.

Published figures are also rounded to the nearest 100 people, so in small provinces the two parts can miss the actual change by a few hundredths of a point in a given year (up to 0.08 in Prince Edward Island). The code checks that the gap stays under 0.1.

---

## Refreshing with new data

When Statistics Canada releases a new month (the Labour Force Survey comes out early each month):

```bash
python provinces/run_all.py --refresh
```

That downloads both tables (about 60 MB), cuts them down (step 0) and reruns everything. The latest year-to-date step and every label update automatically.

Then:

1. Open `output/provinces/key_numbers.md` and compare it with anything already published.
2. Re-read the chart titles at the top of `step4_charts.py`. Chart 1's title fills itself in from the data; the others state findings in words, so check they still hold.

---

## Where the numbers in the text come from

A few figures in the write-up don't come from this package because they're single lookups from other Statistics Canada tables. They're cited directly to those tables:

- Saskatchewan's farm labour force aged 55 and over (Table 14-10-0023-01).
- Net interprovincial migration for Newfoundland and Labrador (Table 17-10-0015-01).

Everything else, including the unemployment and youth participation rates, is in `key_numbers.md`.

---

## Limits

- **Contributions, not causes.** The decomposition says where the change shows up, not why.
- **The offset also picks up who is in each age group.** The 2022–24 population surge changed that mix, especially among young adults.
- **Small samples.** Single years are noisy in small provinces; lean on cumulative changes and period averages.
- **One partial year.** The latest step compares the same months of two years and will be revised.

See [METHOD.md](../METHOD.md) for the formulas and [DECISIONS.md](../DECISIONS.md) for the judgment calls.
