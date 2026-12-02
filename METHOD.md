# Method and data

The full method behind **"Canada's aging drag is back, and nothing is offsetting it"** (Lawrence Agyepong, November 2026). The article keeps only a short note; the details, checks and caveats are here.

## The question

How much of a change in the overall participation rate comes from the population's **mix** changing (aging), and how much from **behaviour within groups** changing (people in each age group working or looking for work more or less)?

## The decomposition

The overall participation rate is a weighted average of group rates, $P = \sum_g S_g P_g$, where $S_g$ is group $g$'s share of the 15+ population and $P_g$ its participation rate. For each pair of years and each age-sex group:

$$
\Delta P = \underbrace{\sum_g \Delta S_g \, \bar{P}_g}_{\text{aging effect}} + \underbrace{\sum_g \Delta P_g \, \bar{S}_g}_{\text{participation effect}}
$$

The barred terms are averages of the two years (midpoint, or Shapley, weights), so the two terms add up exactly to the change in the overall rate, with no leftover interaction term.

I use 5-year age groups for men and women, compute the split year by year from 2011 and add the years up, so any period can be compared with any other.

## Data

- **Source:** Statistics Canada, [Table 14-10-0017-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1410001701), Labour force characteristics by gender and detailed age group, monthly, not seasonally adjusted. Canada.
- **Groups:** 12 age groups (15–19 to 65–69, plus 70 and over) by sex, 24 cells in all. An age-only version (12 cells) is also reported.
- **Periods:** annual averages for 2011–2025. 2026 compares January–October with January–October 2025, and that change is added to the 2025 annual figure. Same months are compared because the detailed age data isn't seasonally adjusted.
- **Units:** percentage points of the overall participation rate.

## Checks

- **Exactness:** each year, the aging and participation effects add up to the actual change in the rate. The code asserts this.
- **Benchmark:** holding September 2019 age shares fixed, the method gives a September 2026 rate of 66.1%, the same as Statistics Canada's own estimate in its September 2026 release.
- **Age vs age × sex:** the age-only version puts the cumulative aging effect at −4.11 points; the age-by-sex version in Figure 1 gives −4.07, because it also picks up small shifts in the sex mix within age groups.
- **Weights:** base-year weights give aging −4.11 and participation +2.14, with a +0.16 interaction term left over; end-year weights give −3.95 and +2.30. Midpoint weights sit between the two and leave no interaction.
- **Excel vs Python:** the workbook and the code give the same results.

## Caveats

- **An accounting split, not causes.** The decomposition says where the change shows up, not why. Participation within an age group can respond to the age structure itself (scarce young workers can keep older ones on longer), and immigration changes who is in each group.
- **People, not hours.** The participation rate counts people. Older workers tend to work shorter weeks, so the past decade's offset likely added less labour than the headcount suggests.
- **One partial year.** 2026 is ten months of one year: a first clear reading, not yet a trend. The year-to-date step will be revised when the full year is in.
- **Group choice matters.** Finer groups move a little more of the change into the aging effect. A wider top group (65+) would understate aging because participation keeps falling after 70.
- **Revisions.** Statistics Canada revises the Labour Force Survey from time to time (for example when it rebases to new population estimates), so a fresh download may give slightly different numbers.
- **Immigration is not tested directly.** The 2023–24 pause in the aging effect lines up with the immigration surge, but the decomposition doesn't isolate immigration's role.

## When not to use it

- When you need a causal answer (why participation rose), you need a behavioural model or a cohort analysis.
- When the groups don't cover the total, the two effects won't add up to the actual change.
- With small geographies, suppressed or noisy cells can dominate the result. Use wider groups or a longer averaging window.
- With seasonally unadjusted data, never compare different months of the year.

## Provincial follow-up

The [`provinces/`](provinces/) folder extends the analysis to the provinces. Same monthly data and decomposition, plus Statistics Canada's annual table for older-worker rates. Four additions.

**1. Each province on its own.** The decomposition above, run separately for each province (12 age groups, and 24 age-sex cells for the split by sex). Each province's aging part and offset add up to the change in its own participation rate. Here "offset" is the participation effect: the part of the change that came from participation within age groups.

**2. Canada split by province and age at the same time.** One national decomposition with 120 groups $g = (\text{province}, \text{age band})$:

$$
\Delta P_{\text{Canada}} = \sum_{p}\sum_{a} \Delta S_{pa}\,\bar{P}_{pa} + \sum_{p}\sum_{a} \Delta P_{pa}\,\bar{S}_{pa}
$$

where $S_{pa}$ is the group's share of the ten-province 15+ population. Each group's second term is its contribution to Canada's offset, in points of Canada's rate, so contributions add up across provinces, across ages, or both. Two differences from the national version:

- Canada's offset comes to **2.17** points instead of 2.20, because shifts in where people live (moves between provinces, where newcomers settle, births and deaths) now count as a change in the population mix.
- The total is the sum of the 120 groups, so there's no rounding gap: the parts add up to the change exactly.

**3. Age-standardized older-worker rates.** A province's participation rate at 55 to 69 falls when more of its 55-to-69-year-olds are in their late 60s. To compare behaviour, not age mix, each province's published rates for 55–59, 60–64 and 65–69 (Table 14-10-0327-01, annual) are averaged with Canada's 2011 population weights:

$$
P^{\text{std}}_{55\text{–}69} = \sum_{b \in \{55\text{–}59,\,60\text{–}64,\,65\text{–}69\}} w_b\,P_b, \qquad w_b = \frac{\text{Canada's 2011 population in } b}{\text{Canada's 2011 population aged 55–69}}
$$

Convergence is the correlation, across the ten provinces, between the 2011 standardized rate and its change to 2025.

**Periods.** Each yearly step is named by its later year. "2011–19" is the eight steps 2012 to 2019, "2020–23" the four steps 2020 to 2023, and "since 2024" the steps 2024, 2025 and the year to date. Charts 3 and 4 show the average per step, so periods of different lengths can be compared. The slowdown is the 2011–19 average minus the since-2024 average.

**Room left.** Two benchmarks, both applied to Canada's 2025 population:
- *Best provinces:* the highest provincial rate in 2025 for each sex and band from 55 to 69 (second-highest for the low end), with all other ages at their actual rates.
- *Remaining gaps:* the four provinces that started below Canada in 2011, where they're still below it: Newfoundland and Labrador, New Brunswick and Nova Scotia at 55 to 69, and Quebec at 65 to 69, raised to Canada's 2025 rate. (Manitoba is now slightly below Canada too; adding it changes the result by about 0.01 point.)

**4. Why Chart 1's bars line up** (`step2b_aging_vs_offset.py`). Provinces with a bigger aging drag tended to have a bigger offset (correlation 0.78). Two tests:
- Each province's aging drag recomputed with Canada's participation rates barely changes (correlation 1.00 with the actual drag). So the drag reflects how fast each province's population aged, not how few of its older people work.
- Accounting for each province's 2011 older-worker rate, the correlation between the two bars falls to about 0 (95% range −0.68 to 0.65). The provinces that aged fastest (Atlantic Canada and Quebec) also happen to be the ones whose older workers started furthest behind, so they had the most room to catch up.

**Small provinces.** A few monthly values are suppressed (the labour force of women 70 and over: 17 months in Newfoundland and Labrador and 4 in Prince Edward Island since 2011). Each is filled as the total minus men. Because published figures are rounded to the nearest 100 people, the two parts can miss a small province's actual change by a few hundredths of a point in a year (at most 0.08, in Prince Edward Island).

**Checks** (`provinces/step4_checks_and_key_numbers.py`, which stops if any fails):
- Canada from the provincial extract matches the national file exactly.
- Each province's two parts add up to its actual change, within rounding.
- The 120-group contributions add up across provinces and across ages to the same total.
- Canada's standardized 55–69 rate in 2011 equals its plain 55–69 rate, as it must, because the weights are Canada's own 2011 population.

**Checks on convergence.** The correlation stays between −0.84 and −0.95 for each five-year band separately, for men and for women, with three-year averages at each end, and when the starting level (2012) and the change (2013 onward) don't share a year.

**Caveats specific to the provinces.** Survey samples are small in the Atlantic provinces, so single years are noisy. The offset also picks up changes in who is in each age group: the 2022–24 population surge changed that mix, especially among young adults.

## Replicate it

Everything needed is in this repository: the data, an Excel workbook with live formulas, and Python code that runs for Canada or any province, from any base year. The provincial follow-up runs with `python provinces/run_all.py`. See the [README](README.md) for how to run it, and [DECISIONS.md](DECISIONS.md) for the judgment calls behind each choice.
