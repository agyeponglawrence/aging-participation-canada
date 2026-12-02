"""Step 3: split Canada's offset by province and age group at the same time (Charts 3 and 4).

Step 1 ran the decomposition separately for each province. That tells you each province's
own story, but not how much each province contributed to Canada's number, because the
provinces are different sizes.

So here I run the national decomposition once, with 120 groups instead of 12: ten provinces
times twelve age bands. Each group's offset is then its contribution to Canada's offset, in
points of Canada's participation rate, and the groups add up exactly to the national total.
That lets you ask "how much of Canada's offset came from Quebec?" or "from people under 55?"

Why the national total differs a little from step 1 (2.17 vs 2.20)
---------------------------------------------------------------------
With provinces as groups, a shift in where people live (moves between provinces, where
newcomers settle, and differences in births and deaths) counts as a change in the population
mix, not in participation. The national-only version can't see those shifts. The difference
is small.

Inputs:  data/provinces/lfs_14-10-0017-01_provinces.csv.gz (ten provinces, total of both sexes)
Outputs (in output/provinces/):
    province_by_age_by_year.csv   every step x province x age band: aging and offset
    chart3_data.csv               offset per year, by province group and period
    chart4_data.csv               offset per year, by age group and period
    province_by_age_totals.csv    totals by province and by age group, whole span and each period
    population_shares.csv         each province's average share of the 15+ population
"""
import pandas as pd

from common import AGE_GROUPS, MONTHLY, OUT, PERIODS, PROVINCE_GROUPS, PROVINCES, START, period_of
from lfp import BANDS, SHORT, TOTAL, load, steps
from shiftshare import shift_share


def all_provinces():
    """Monthly population and labour force for 120 groups: columns (measure, province, age band)."""
    parts = {}
    for geo in PROVINCES:
        m = load(MONTHLY, geo)
        for measure in ["Population", "Labour force"]:
            for band in BANDS:
                parts[(measure, geo, SHORT[band])] = m[(measure, TOTAL, band)]
    monthly = pd.DataFrame(parts)
    monthly = monthly[monthly.index.year >= START]
    if monthly.isna().any().any():
        raise SystemExit("Some province-by-age values are suppressed; this step needs complete data.")
    return monthly


def main():
    monthly = all_provinces()
    pairs, last_label = steps(monthly, START)

    rows = []
    for label, a, b in pairs:
        res = shift_share(a["Population"], a["Labour force"],
                          b["Population"], b["Labour force"])
        # Check: with the groups covering the whole population, the parts add up exactly to the
        # change in the ten-province rate (no rounding gap here, because the total is the sum).
        rate = lambda x: 100 * x["Labour force"].values.sum() / x["Population"].values.sum()
        assert abs(res["total"].sum() - (rate(b) - rate(a))) < 1e-9, label
        res = res[["aging", "participation"]].rename(columns={"participation": "offset"})
        res.index.names = ["province", "age"]
        rows.append(res.reset_index().assign(step=label, period=period_of(label)))
    cells = pd.concat(rows)[["step", "period", "province", "age", "aging", "offset"]]
    cells.to_csv(OUT / "province_by_age_by_year.csv", index=False, float_format="%.6f")

    # how many yearly steps each period has (the last period includes the year-to-date step)
    n_steps = cells.drop_duplicates("step").groupby("period").size()

    def per_year(group_col, groups):
        """Offset summed over each group, divided by the number of steps in each period."""
        tagged = cells.assign(group=cells[group_col].map({m: g for g, ms in groups.items() for m in ms}))
        t = tagged.pivot_table(index="group", columns="period", values="offset", aggfunc="sum")
        t = (t / n_steps)[list(PERIODS)].loc[list(groups)]
        t.loc["Canada (ten provinces)"] = t.sum()
        return t

    per_year("province", PROVINCE_GROUPS).to_csv(OUT / "chart3_data.csv", float_format="%.6f")
    per_year("age", AGE_GROUPS).to_csv(OUT / "chart4_data.csv", float_format="%.6f")

    # totals (not per year), whole span and by period, for provinces and for age groups
    by_prov = cells.pivot_table(index="province", columns="period", values="offset", aggfunc="sum")[list(PERIODS)]
    by_prov[f"{START} to latest"] = by_prov.sum(axis=1)
    age_map = {band: g for g, bands in AGE_GROUPS.items() for band in bands}
    by_age = cells.assign(group=cells.age.map(age_map)).pivot_table(
        index="group", columns="period", values="offset", aggfunc="sum")[list(PERIODS)]
    by_age[f"{START} to latest"] = by_age.sum(axis=1)
    totals = pd.concat([by_prov.loc[PROVINCES], by_age.loc[list(AGE_GROUPS)]], keys=["province", "age group"])
    totals.loc[("total", "Canada (ten provinces)"), :] = by_prov.sum()
    totals.rename_axis(["split", "name"]).to_csv(OUT / "province_by_age_totals.csv", float_format="%.6f")

    # population shares, averaged over the annual averages START..last full year
    pop = monthly["Population"].T.groupby(level=0).sum().T
    annual = pop.groupby(pop.index.year).mean()
    full_years = annual.loc[START:int(pairs[-2][0]) if "YTD" in last_label else None]
    shares = full_years.div(full_years.sum(axis=1), axis=0).mean()[PROVINCES]
    shares.rename("average_share_of_15plus_population").to_csv(OUT / "population_shares.csv", float_format="%.6f")

    print(f"Step 3: Canada's offset by province, points ({START} to {last_label})")
    print(totals.loc["province"].round(2).to_string())
    print("  ...and by age group")
    print(totals.loc["age group"].round(2).to_string())
    print(f"  Total: {by_prov[f'{START} to latest'].sum():.2f}")


if __name__ == "__main__":
    main()
