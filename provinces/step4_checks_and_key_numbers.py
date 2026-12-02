"""Step 4: check that everything adds up, then list every number quoted in the posts and write-up.

Part 1, checks. The script stops with an error if any of these fail:
  - Canada from the provincial data matches the national package exactly (when both files end
    in the same month; after a refresh the national file is older, so this check is skipped).
  - Each place's aging + offset equals its actual change (within published rounding).
  - The province x age version adds up: provinces sum to the total, age groups sum to the total.
  - Canada's standardized 55-69 rate in the base year equals its plain 55-69 rate (it should,
    because the weights are Canada's own base-year population).

Part 2, key numbers. One table, key_numbers.md, with every figure the posts and the write-up
quote, where it comes from, and how it was worked out. After a data refresh, compare it with
the published text before reposting anything.

Inputs:  everything steps 1 to 3 wrote in output/provinces/, and data/raw/ (national file)
Outputs: output/provinces/key_numbers.md and key_numbers.csv
"""
import pandas as pd

from common import ABBR, AGE_GROUPS, OUT, PROVINCE_GROUPS, PROVINCES, ROOT, START, load_info
from lfp import decompose, load

info = load_info()
LATEST = info["latest_annual_year"]
rows = []


def add(section, what, value, decimals=2, unit="points", source=""):
    rows.append({"section": section, "number": what, "value": round(float(value), decimals),
                 "decimals": decimals, "unit": unit, "from": source})


def read(name, **kw):
    return pd.read_csv(OUT / name, **kw)


# ============================== Part 1: checks ==============================================
chart1 = read("chart1_data.csv").set_index("geo")
national_monthly = load(ROOT / "data" / "raw" / "statcan_14-10-0017-01_canada.csv", "Canada")
if str(national_monthly.index.max()) == info["latest_month"]:
    national = decompose(national_monthly, "Canada", START)
    for col, nat in [("aging", national.annual.aging.sum()), ("offset", national.annual.participation.sum())]:
        assert abs(chart1.loc["Canada", col] - nat) < 1e-6, f"Canada {col}: provincial data and national file differ"
else:
    print(f"  (Skipped the national comparison: the national file ends {national_monthly.index.max()}, "
          f"the provincial data {info['latest_month']}.)")
assert (chart1.aging + chart1.offset - chart1.actual_change).abs().max() < 0.1, "aging + offset != actual"

cells = read("province_by_age_by_year.csv")
c3, c4 = read("chart3_data.csv", index_col=0), read("chart4_data.csv", index_col=0)
# every province and every age band belongs to exactly one chart group
assert sorted(sum(PROVINCE_GROUPS.values(), [])) == sorted(PROVINCES), "Chart 3 groups don't cover the ten provinces"
assert sorted(sum(AGE_GROUPS.values(), [])) == sorted(cells.age.unique()), "Chart 4 groups don't cover the age bands"
# each chart's Canada row equals the per-year total worked out straight from the 120 groups
n_steps = cells.drop_duplicates("step").groupby("period").size()
direct = cells.groupby("period").offset.sum() / n_steps
for t in (c3, c4):
    assert (t.drop(index="Canada (ten provinces)").sum() - t.loc["Canada (ten provinces)"]).abs().max() < 1e-5
    assert (t.loc["Canada (ten provinces)"] - direct[t.columns]).abs().max() < 1e-5, "chart total != 120-group total"
totals = read("province_by_age_totals.csv", index_col=[0, 1])
span = f"{START} to latest"
# (the CSVs are rounded to 6 decimals, hence the small tolerances; step 3 checks exactness in memory)
assert abs(totals.loc["province", span].sum() - totals.loc["age group", span].sum()) < 1e-5
assert abs(totals.loc["province", span].sum() - cells.offset.sum()) < 1e-3

rates = read("older_worker_rates.csv")
std = rates[rates.age == "55 to 69, standardized"]
ca_std_start = std[(std.geo == "Canada") & (std.sex == "Total") & (std.year == START)].rate.iloc[0]
annual = pd.read_csv(ROOT / "data" / "provinces" / "lfs_14-10-0327-01_provinces.csv.gz")
pick = annual[(annual.GEO == "Canada") & (annual.Gender == "Total - Gender") & (annual.REF_DATE == START)
              & annual["Age group"].isin(["55 to 59 years", "60 to 64 years", "65 to 69 years"])]
lf = pick[pick["Labour force characteristics"] == "Labour force"].VALUE.sum()
pop = pick[pick["Labour force characteristics"] == "Population"].VALUE.sum()
assert abs(ca_std_start - 100 * lf / pop) < 0.05, "standardized rate check failed"
print("Step 4: all checks passed.")

# ============================== Part 2: key numbers =========================================
P = chart1.loc[PROVINCES]
S1 = "Chart 1: each province's own decomposition"
src1 = "chart1_data.csv"
add(S1, "Canada: aging", chart1.loc["Canada", "aging"], source=src1)
add(S1, "Canada: offset", chart1.loc["Canada", "offset"], source=src1)
add(S1, "Canada: actual change", chart1.loc["Canada", "actual_change"], source=src1)
for g in PROVINCES:
    for col in ["aging", "offset", "actual_change"]:
        add(S1, f"{g}: {col.replace('_', ' ')}", P.loc[g, col], source=src1)
add(S1, f"Smallest aging drag ({P.aging.idxmax()})", P.aging.max(), source=src1)
add(S1, f"Largest aging drag ({P.aging.idxmin()})", P.aging.min(), source=src1)
add(S1, f"Largest offset ({P.offset.idxmax()})", P.offset.max(), source=src1)
add(S1, f"Smallest offset ({P.offset.idxmin()})", P.offset.min(), source=src1)

S2 = f"Chart 2: older workers (standardized 55-69 rate, {START} vs {LATEST})"
src2 = "chart2_data.csv"
c2 = read("chart2_data.csv").set_index("geo")
p2 = c2.loc[PROVINCES]
first, last = f"rate_{START}", f"rate_{LATEST}"
add(S2, f"Lowest in {START} ({p2[first].idxmin()})", p2[first].min(), 1, "%", src2)
add(S2, f"Highest in {START} ({p2[first].idxmax()})", p2[first].max(), 1, "%", src2)
add(S2, f"Lowest in {LATEST} ({p2[last].idxmin()})", p2[last].min(), 1, "%", src2)
add(S2, f"Highest in {LATEST} ({p2[last].idxmax()})", p2[last].max(), 1, "%", src2)
for g in ["Canada"] + PROVINCES:
    add(S2, f"{g}: {START} rate", c2.loc[g, first], 1, "%", src2)
    add(S2, f"{g}: {LATEST} rate", c2.loc[g, last], 1, "%", src2)
    add(S2, f"{g}: change", c2.loc[g, "change"], 1, "points", src2)
for g in ["Quebec", "Newfoundland and Labrador", "New Brunswick", "Nova Scotia"]:
    closed = 1 - c2.loc[g, "gap_to_canada_latest"] / c2.loc[g, "gap_to_canada_start"]
    add(S2, f"{g}: share of its {START} gap to Canada closed by {LATEST}", 100 * closed, 0, "%", src2)
sk = std[(std.sex == "Total")].pivot(index="year", columns="geo", values="rate")
for y in [START, 2019, LATEST]:
    add(S2, f"Saskatchewan's lead over Canada, {y}", sk.loc[y, "Saskatchewan"] - sk.loc[y, "Canada"], 1, "points",
        "older_worker_rates.csv")
for y in [LATEST - 2, LATEST - 1, LATEST]:
    for g in ["Canada", "Ontario", "Quebec"]:
        add(S2, f"{g}: standardized rate, {y}", sk.loc[y, g], 1, "%", "older_worker_rates.csv")
conv = read("convergence_checks.csv")
for r in conv.itertuples():
    add(S2, f"Correlation: {r.check}", r.correlation, 2, "", "convergence_checks.csv")


def rate(geo, sex, age, year):
    t = rates[(rates.geo == geo) & (rates.sex == sex) & (rates.age == age) & (rates.year == year)]
    return t.rate.iloc[0]


for sex, age in [("Women", "55 to 59 years"), ("Men", "60 to 64 years"), ("Total", "65 to 69 years")]:
    for geo, y in [("Quebec", START), ("Quebec", LATEST), ("Canada", LATEST)]:
        add(S2, f"{geo}: {sex.lower()} {age}, {y}", rate(geo, sex, age, y), 1, "%", "older_worker_rates.csv")
w = rates[(rates.sex == "Women") & (rates.age == "55 to 59 years") & (rates.year == LATEST) & rates.geo.isin(PROVINCES)]
add(S2, f"Province with the highest rate for women 55-59 in {LATEST}: {w.loc[w.rate.idxmax(), 'geo']}",
    w.rate.max(), 1, "%", "older_worker_rates.csv")

S3 = "Charts 3 and 4: Canada's offset split by province and age group"
src3 = "province_by_age_totals.csv"
prov, ages = totals.loc["province"], totals.loc["age group"]
total = prov[span].sum()
since = prov["Since 2024"].sum()
add(S3, "National offset, province x age version", total, source=src3)
add(S3, "National offset since 2024, province x age version", since, source=src3)
add(S3, "National offset, national-only version (for comparison)", chart1.loc["Canada", "offset"], source=src1)
for g in ["Quebec", "Ontario", "British Columbia"]:
    add(S3, f"{g}: contribution, whole span", prov.loc[g, span], source=src3)
    add(S3, f"{g}: share of the national offset", 100 * prov.loc[g, span] / total, 0, "%", src3)
share = read("population_shares.csv", index_col=0).iloc[:, 0]
for g in ["Quebec", "Ontario", "British Columbia"]:
    add(S3, f"{g}: average share of the 15+ population", 100 * share[g], 0, "%", "population_shares.csv")
qc55 = cells[(cells.province == "Quebec") & cells.age.isin(AGE_GROUPS["Ages 55-69"])].offset.sum()
add(S3, "Quebec: contribution from ages 55-69", qc55, source="province_by_age_by_year.csv")
add(S3, "Ages 55-69: contribution, whole span", ages.loc["Ages 55-69", span], source=src3)
add(S3, "Ages 55-69: share of the national offset", 100 * ages.loc["Ages 55-69", span] / total, 0, "%", src3)
low = c2.loc[PROVINCES][c2.loc[PROVINCES, first] < c2.loc["Canada", first]].index
add(S3, f"Provinces below Canada in {START} ({', '.join(ABBR[g] for g in low)}): share of the offset",
    100 * prov.loc[low, span].sum() / total, 0, "%", src3)
qcbc = prov.loc[["Quebec", "British Columbia"], "2011-19"].sum() / prov["2011-19"].sum()
add(S3, "Quebec + British Columbia: share of the 2011-19 offset", 100 * qcbc, 0, "%", src3)
add(S3, "Ontario: contribution since 2024", prov.loc["Ontario", "Since 2024"], source=src3)
add(S3, "Ontario: share of the offset since 2024", 100 * prov.loc["Ontario", "Since 2024"] / since, 0, "%", src3)

canada = c3.loc["Canada (ten provinces)"]
for period in c3.columns:
    add(S3, f"National offset per year, {period}", canada[period], source="chart3_data.csv")
slow = c3["2011-19"] - c3["Since 2024"]
for g in ["Quebec", "Ontario", "British Columbia", "Atlantic provinces", "Prairie provinces"]:
    add(S3, f"Share of the slowdown: {g}", 100 * slow[g] / slow["Canada (ten provinces)"], 0, "%", "chart3_data.csv")
slow4 = c4["2011-19"] - c4["Since 2024"]
for g in AGE_GROUPS:
    add(S3, f"Share of the slowdown: {g}", 100 * slow4[g] / slow4["Canada (ten provinces)"], 0, "%", "chart4_data.csv")
under55 = slow4[["Ages 15-24", "Ages 25-54"]].sum() / slow4["Canada (ten provinces)"]
add(S3, "Share of the slowdown: under 55", 100 * under55, 0, "%", "chart4_data.csv")
for g in AGE_GROUPS:
    for period in c4.columns:
        add(S3, f"{g}: offset per year, {period}", c4.loc[g, period], source="chart4_data.csv")

first_step = cells[cells.step.astype(str) == "2024"]
add(S3, "2024 alone: national offset", first_step.offset.sum(), source="province_by_age_by_year.csv")
young = first_step[first_step.age.isin(AGE_GROUPS["Ages 15-24"])]
add(S3, "2024 alone: ages 15-24", young.offset.sum(), source="province_by_age_by_year.csv")
add(S3, "2024 alone: ages 15-24 in Ontario", young[young.province == "Ontario"].offset.sum(),
    source="province_by_age_by_year.csv")

per = cells.assign(old=cells.age.isin(AGE_GROUPS["Ages 55-69"] + AGE_GROUPS["Ages 70+"]))
n = cells.drop_duplicates("step").groupby("period").size()
by = per.groupby(["province", "old", "period"]).offset.sum().unstack("period")
by = by["2011-19"] / n["2011-19"] - by["Since 2024"] / n["Since 2024"]
for g in ["Quebec", "Ontario", "British Columbia"]:
    add(S3, f"{g}: share of its own slowdown from people under 55",
        100 * by.loc[(g, False)] / by.loc[g].sum(), 0, "%", "province_by_age_by_year.csv")
old = per[per.age.isin(AGE_GROUPS["Ages 55-69"])].groupby(["province", "period"]).offset.sum().unstack()
old = old["2011-19"] / n["2011-19"] - old["Since 2024"] / n["Since 2024"]
for g in ["Quebec", "Ontario"]:
    add(S3, f"{g}: share of the ages 55-69 slowdown", 100 * old[g] / old.sum(), 0, "%", "province_by_age_by_year.csv")

S4 = "Own-province offsets (each province's own rate, from step 1)"
yr = read("each_province_by_year.csv")
yr["year"] = yr.step.astype(str).str[:4].astype(int)
for g in ["Ontario", "Quebec", "British Columbia", "Canada"]:
    t = yr[yr.geo == g].set_index("year")
    add(S4, f"{g}: offset per year, 2011-19", t.loc[2012:2019, "offset"].mean(), source="each_province_by_year.csv")
    add(S4, f"{g}: offset since 2024 (sum)", t.loc[2024:, "offset"].sum(), source="each_province_by_year.csv")
for y in [2022, 2023]:
    add(S4, f"Ontario: offset in {y}", yr[(yr.geo == "Ontario") & (yr.year == y)].offset.iloc[0],
        source="each_province_by_year.csv")
ca = yr[yr.geo == "Canada"].set_index("year")
add(S4, "Canada: aging drag per year, 2012-2023 average", ca.loc[2012:2023, "aging"].mean(), source="each_province_by_year.csv")
add(S4, f"Canada: aging drag in the latest step ({info['last_step']})", ca.aging.iloc[-1], source="each_province_by_year.csv")
for y in [2024, 2025]:
    add(S4, f"Canada: offset in {y}", ca.loc[y, "offset"], source="each_province_by_year.csv")
add(S4, f"Canada: offset in {info['last_step']}", ca.offset.iloc[-1], source="each_province_by_year.csv")

S6 = "Why Chart 1's bars line up (step 2b)"
avo = read("aging_vs_offset.csv").set_index("geo")
for r in read("aging_vs_offset_tests.csv").itertuples():
    add(S6, f"Correlation: {r.test} (95% range {r.low_95:.2f} to {r.high_95:.2f})", r.correlation, 2, "",
        "aging_vs_offset_tests.csv")
rise = [c for c in avo.columns if c.startswith("rise_in_55plus")][0]
for g in PROVINCES:
    add(S6, f"{g}: aging drag with Canada's participation rates", avo.loc[g, "aging_with_canada_rates"],
        source="aging_vs_offset.csv")
    add(S6, f"{g}: rise in the 55+ share of the 15+ population ({rise[-9:].replace('_', ' to ')})",
        avo.loc[g, rise], 1, "points", "aging_vs_offset.csv")

S5 = "Room left and labour market context"
for r in read("room_left.csv").itertuples():
    add(S5, r.calculation, r.points_added_to_canada_rate, source="room_left.csv")
ctx = read("labour_market_context.csv")
for y in sorted(ctx.year.unique()):
    c = ctx[(ctx.geo == "Canada") & (ctx.year == y)].iloc[0]
    add(S5, f"Canada: unemployment rate, {y}", c.unemployment_rate, 1, "%", "labour_market_context.csv")
    add(S5, f"Canada: participation rate ages 15-24, {y}", c.youth_participation_rate, 1, "%", "labour_market_context.csv")

# ---- write ------------------------------------------------------------------------------
key = pd.DataFrame(rows)
key.drop(columns="decimals").to_csv(OUT / "key_numbers.csv", index=False, float_format="%.6f")


def show(value, decimals):
    text = f"{value:.{decimals}f}"
    return text[1:] if text.startswith("-") and float(text) == 0 else text

lines = ["# Numbers to quote", "",
         f"Every figure quoted in the provincial posts and write-up. Data: monthly to {info['latest_month']}, "
         f"annual to {LATEST}. Made by `provinces/step4_checks_and_key_numbers.py`; don't edit by hand.", "",
         "Points are percentage points of the participation rate. Shares are of the total named in the row.", ""]
for section, t in key.groupby("section", sort=False):
    lines += [f"## {section}", "", "| Number | Value | Unit | File |", "|---|---:|---|---|"]
    lines += [f"| {r.number} | {show(r.value, r.decimals)} | {r.unit} | `{r._6}` |" for r in t.itertuples()]
    lines.append("")
(OUT / "key_numbers.md").write_text("\n".join(lines))
print(f"  Wrote {len(key)} key numbers to key_numbers.md and key_numbers.csv")
