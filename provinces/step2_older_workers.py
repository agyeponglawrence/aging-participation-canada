"""Step 2: older-worker participation by province, and whether it converged (Chart 2).

Why a separate measure?
-----------------------
A province's participation rate at ages 55 to 69 can fall just because more of its 55-to-69
year-olds are in their late 60s, when fewer people work. To compare provinces fairly, I
"age-standardize": take each province's rates for 55-59, 60-64 and 65-69 and average them
with the same weights everywhere, Canada's 2011 population in each band. Then a difference
between provinces is a difference in behaviour, not in age mix.

This uses Statistics Canada's published annual table (14-10-0327-01), so the rates match
what anyone can look up.

Also in this step
-----------------
- Convergence: did provinces that started lower rise more? (correlation, plus checks)
- Room left: how much higher Canada's rate would be if older workers everywhere matched
  the best provinces, and if the provinces still below the national rate caught up.
- Labour market context: unemployment and youth participation, 2019 on.

Inputs:  data/provinces/lfs_14-10-0327-01_provinces.csv.gz
Outputs (in output/provinces/):
    chart2_data.csv                standardized 55-69 rate in 2011, 2019 and the latest year
    older_worker_rates.csv         every rate used, by place, sex, age group and year
    convergence_checks.csv         correlation between 2011 level and later rise, several ways
    room_left.csv                  the two "room left" calculations, with the provinces used
    labour_market_context.csv      unemployment rate and youth participation rate
"""
import numpy as np
import pandas as pd

from common import ABBR, ANNUAL, OUT, PROVINCES, START, save_info

BANDS = ["55 to 59 years", "60 to 64 years", "65 to 69 years"]
SEX = {"Total - Gender": "Total", "Men+": "Men", "Women+": "Women"}

# The provinces that started below Canada's older-worker rate in 2011, and the bands where
# they're still below it. Used for the "remaining gaps" calculation. Quebec is level with
# Canada at 55-64 by 2025, so only its 65-69 gap counts. (Manitoba is also slightly below
# Canada in 2025, 57.8% vs 58.7%; adding it would add about 0.01 point.)
REMAINING_GAPS = {
    "Newfoundland and Labrador": BANDS,
    "New Brunswick": BANDS,
    "Nova Scotia": BANDS,
    "Quebec": ["65 to 69 years"],
}


def short(band):
    return band.replace(" years", "").replace(" to ", "-")


def read():
    d = pd.read_csv(ANNUAL)
    d["sex"] = d["Gender"].map(SEX)
    return d


def table(d, measure):
    """One measure as a table indexed by (place, sex, age group, year)."""
    t = d[d["Labour force characteristics"] == measure]
    return t.set_index(["GEO", "sex", "Age group", "REF_DATE"])["VALUE"].sort_index()


def standardized(rate, pop, sex="Total"):
    """Age-standardized 55-69 rate for every place and year, using Canada's START-year weights."""
    w = pd.Series({band: pop.loc[("Canada", sex, band, START)] for band in BANDS})
    w = w / w.sum()
    r = rate.xs(sex, level="sex").unstack("Age group")[BANDS]
    return (r * w[BANDS].values).sum(axis=1).unstack("REF_DATE")   # rows: places, columns: years


def corr(x, y):
    return float(np.corrcoef(x, y)[0, 1])


def main():
    d = read()
    rate, pop = table(d, "Participation rate"), table(d, "Population")
    latest = int(d["REF_DATE"].max())

    # ---- Chart 2: standardized rate, 2011 / 2019 / latest -----------------------------------
    std = standardized(rate, pop)                      # places x years
    chart2 = std[[START, 2019, latest]].copy()
    chart2.columns = [f"rate_{c}" for c in chart2.columns]
    chart2["change"] = std[latest] - std[START]        # computed before any rounding
    chart2["gap_to_canada_start"] = std[START] - std.loc["Canada", START]
    chart2["gap_to_canada_latest"] = std[latest] - std.loc["Canada", latest]
    chart2.insert(0, "abbr", chart2.index.map(ABBR))
    chart2.rename_axis("geo").to_csv(OUT / "chart2_data.csv", float_format="%.6f")

    # every rate used, in one long table (standardized rows included)
    rows = [rate.xs(a, level="Age group", drop_level=False) for a in BANDS]
    long = pd.concat(rows).rename("rate").reset_index()
    for sex in SEX.values():
        s = standardized(rate, pop, sex).stack().rename("rate").reset_index()
        long = pd.concat([long, s.assign(sex=sex, **{"Age group": "55 to 69, standardized"})])
    long = long.rename(columns={"GEO": "geo", "Age group": "age", "REF_DATE": "year"})
    long[["geo", "sex", "age", "year", "rate"]].to_csv(OUT / "older_worker_rates.csv", index=False, float_format="%.6f")

    # ---- Convergence: lower start -> bigger rise? (ten provinces) ---------------------------
    p = std.loc[PROVINCES]
    checks = [("Standardized 55-69, total (main result)", corr(p[START], p[latest] - p[START]))]
    for sex in ["Men", "Women"]:
        s = standardized(rate, pop, sex).loc[PROVINCES]
        checks.append((f"Standardized 55-69, {sex.lower()}", corr(s[START], s[latest] - s[START])))
    for band in BANDS:
        b = rate.xs(("Total", band), level=["sex", "Age group"]).unstack("REF_DATE").loc[PROVINCES]
        checks.append((f"{band}, total", corr(b[START], b[latest] - b[START])))
    first3 = p[[START, START + 1, START + 2]].mean(axis=1)
    last3 = p[[latest - 2, latest - 1, latest]].mean(axis=1)
    checks.append((f"Three-year averages ({START}-{START + 2} vs {latest - 2}-{latest})", corr(first3, last3 - first3)))
    # level and change measured over different years, so one noisy year can't drive both
    checks.append((f"Level in {START + 1}, change from {START + 2} to {latest}",
                   corr(p[START + 1], p[latest] - p[START + 2])))
    conv = pd.DataFrame(checks, columns=["check", "correlation"])
    conv.to_csv(OUT / "convergence_checks.csv", index=False, float_format="%.6f")

    # ---- Room left -------------------------------------------------------------------------
    pop15 = pop.loc[("Canada", "Total", "15 years and over", latest)]
    cells = [(sex, band) for sex in ["Men", "Women"] for band in BANDS]
    room = []
    for rank, label in [(1, "Best province"), (2, "Second-best province")]:
        gain, used = 0.0, []
        for sex, band in cells:
            r = rate.xs((sex, band, latest), level=["sex", "Age group", "REF_DATE"]).loc[PROVINCES]
            target = r.sort_values(ascending=False).iloc[rank - 1]
            ca = rate.loc[("Canada", sex, band, latest)]
            gain += pop.loc[("Canada", sex, band, latest)] * (target - ca) / 100
            used.append(f"{sex} {short(band)}: {ABBR[r.sort_values(ascending=False).index[rank - 1]]}")
        room.append({"calculation": f"{label} rate in each sex and age group, applied to Canada",
                     "points_added_to_canada_rate": 100 * gain / pop15, "detail": "; ".join(used)})
    gain, used = 0.0, []
    for geo, bands in REMAINING_GAPS.items():
        for sex in ["Men", "Women"]:
            for band in bands:
                shortfall = rate.loc[("Canada", sex, band, latest)] - rate.loc[(geo, sex, band, latest)]
                gain += pop.loc[(geo, sex, band, latest)] * max(shortfall, 0) / 100
        used.append(f"{ABBR[geo]} {', '.join(short(b) for b in bands)}")
    below = [g for g in PROVINCES if std.loc[g, latest] < std.loc["Canada", latest] and g not in REMAINING_GAPS]
    if below:   # flag, so the list above gets a second look after a data refresh
        print(f"  Note: also below Canada's standardized 55-69 rate in {latest} but not in REMAINING_GAPS: "
              + ", ".join(f"{g} ({std.loc[g, latest]:.1f})" for g in below))
    room.append({"calculation": "Remaining gaps: NL, NB and NS (55-69) and Quebec (65-69) raised to Canada's rate",
                 "points_added_to_canada_rate": 100 * gain / pop15, "detail": "; ".join(used)})
    pd.DataFrame(room).to_csv(OUT / "room_left.csv", index=False, float_format="%.6f")

    # ---- Labour market context --------------------------------------------------------------
    ctx = pd.DataFrame({
        "unemployment_rate": table(d, "Unemployment rate").xs(("Total", "15 years and over"), level=["sex", "Age group"]),
        "youth_participation_rate": rate.xs(("Total", "15 to 24 years"), level=["sex", "Age group"]),
    }).reset_index().rename(columns={"GEO": "geo", "REF_DATE": "year"})
    ctx[ctx["year"] >= 2019].to_csv(OUT / "labour_market_context.csv", index=False, float_format="%.6f")

    save_info(latest_annual_year=latest)
    print(f"Step 2: standardized participation rate, ages 55-69 (%), {START} and {latest}")
    print(chart2.set_index("abbr")[[f"rate_{START}", f"rate_{latest}", "change"]].round(1).to_string())
    print(f"  Convergence: correlation between {START} level and rise = {checks[0][1]:.2f}")
    print("  Room left (points added to Canada's overall rate): " + "; ".join(
        f"{r['calculation'].split(' rate in')[0].split(':')[0]} +{r['points_added_to_canada_rate']:.2f}" for r in room))


if __name__ == "__main__":
    main()
