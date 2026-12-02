"""Step 1: run the national decomposition separately for Canada and each province (Chart 1).

This is exactly what `python analysis/run.py --geo <province>` does, run eleven times.
Each place gets its own split of the change in its participation rate since 2011:

    aging   = the part that came from the population moving into older age groups
    offset  = the part that came from participation changing within age groups
              (called the "participation effect" in the national files)
    aging + offset = the actual change

Inputs:  data/provinces/lfs_14-10-0017-01_provinces.csv.gz
Outputs (in output/provinces/):
    chart1_data.csv              one row per place: aging, offset and actual change, 2011 to latest
    each_province_by_year.csv    the same, year by year
    each_province_by_group.csv   offset and aging by sex and age band, whole span
    filled_values.csv            values Statistics Canada suppressed, and how they were filled
    run_info.json                latest month of data and labels, used by later steps
"""
import pandas as pd

from common import ABBR, MONTHLY, OUT, PROVINCES, START, save_info
from lfp import decompose, load


def main():
    totals, by_year, by_group, filled = [], [], [], []
    for geo in ["Canada"] + PROVINCES:
        r = decompose(load(MONTHLY, geo), geo=geo, start=START)
        a = r.annual.rename(columns={"participation": "offset"})
        totals.append({"geo": geo, "abbr": ABBR[geo],
                       f"rate_{START}": r.start_rate,
                       "aging": a["aging"].sum(), "offset": a["offset"].sum(),
                       "actual_change": a["actual_change"].sum(),
                       "largest_rounding_gap": r.rounding_gap})
        by_year.append(a.assign(geo=geo))
        by_group.append(r.by_group.rename(columns={"participation": "offset"}).assign(geo=geo))
        if len(r.filled):
            filled.append(r.filled.assign(geo=geo))

    chart1 = pd.DataFrame(totals)
    chart1.to_csv(OUT / "chart1_data.csv", index=False, float_format="%.6f")
    pd.concat(by_year)[["geo", "step", "aging", "offset", "actual_change"]].to_csv(
        OUT / "each_province_by_year.csv", index=False, float_format="%.6f")
    pd.concat(by_group)[["geo", "sex", "age", "aging", "offset"]].to_csv(
        OUT / "each_province_by_group.csv", index=False, float_format="%.6f")
    (pd.concat(filled) if filled else pd.DataFrame()).to_csv(OUT / "filled_values.csv", index=False, float_format="%.6f")

    save_info(start=START, last_step=r.last_label,
              latest_month=str(load(MONTHLY, "Canada").index.max()))

    show = chart1.set_index("abbr")[["aging", "offset", "actual_change"]].round(2)
    print(f"Step 1: change in each participation rate, {START} to {r.last_label} (percentage points)")
    print(show.to_string())
    for f in filled:
        print(f"  {f.geo.iloc[0]}: filled {f.months_filled.sum()} suppressed monthly values (see filled_values.csv)")


if __name__ == "__main__":
    main()
