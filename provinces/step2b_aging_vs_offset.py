"""Step 2b: why do Chart 1's two bars line up across provinces?

On Chart 1, provinces with a bigger aging drag tended to have a bigger offset. Does aging
itself pull older people into work (a labour shortage), or is something else going on?
Two tests:

1. What makes a province's aging drag big? I recompute each province's aging drag using
   Canada's participation rates instead of its own. If the drag barely changes, it comes from
   how fast the province's population aged, not from how few of its older people work.
2. Does the link between the two bars survive once you account for where older-worker
   participation started in 2011? (A partial correlation: the correlation that's left after
   taking out what the 2011 starting point explains in each bar.)

With ten provinces these are rough tests, so the output gives ranges, not just point estimates.

Inputs:  data/provinces/lfs_14-10-0017-01_provinces.csv.gz, chart1_data.csv (step 1),
         chart2_data.csv (step 2)
Outputs (in output/provinces/):
    aging_vs_offset.csv         per province: aging drag with its own and with Canada's rates,
                                rise in the 55+ share of the population, 2011 older-worker rate
    aging_vs_offset_tests.csv   the correlations, with 95% ranges
"""
import math

import numpy as np
import pandas as pd

from common import MONTHLY, OUT, PROVINCES, START, load_info
from lfp import BANDS, TOTAL, load, steps

OLDER = BANDS[8:]   # 55-59, 60-64, 65-69, 70+


def frame(x):
    """Population shares and participation rates by age band, from one period's values."""
    pop = pd.Series({b: x[("Population", TOTAL, b)] for b in BANDS})
    lf = pd.Series({b: x[("Labour force", TOTAL, b)] for b in BANDS})
    return pop / x[("Population", TOTAL, "15 years and over")], lf / pop


def partial(x, y, z):
    """Correlation of x and y after removing the straight-line effect of z from both."""
    Z = np.column_stack([np.ones(len(z)), z])
    ex = x - Z @ np.linalg.lstsq(Z, x, rcond=None)[0]
    ey = y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]
    return float(np.corrcoef(ex, ey)[0, 1])


def range95(r, n, controls=0):
    """Approximate 95% range for a correlation from n places (Fisher's z)."""
    z, se = math.atanh(r), 1 / math.sqrt(n - 3 - controls)
    return math.tanh(z - 1.96 * se), math.tanh(z + 1.96 * se)


def main():
    info = load_info()
    canada_pairs, _ = steps(load(MONTHLY, "Canada"), START)
    canada_rates = [((frame(a)[1] + frame(b)[1]) / 2) for _, a, b in canada_pairs]

    rows = []
    for geo in PROVINCES:
        monthly = load(MONTHLY, geo)
        pairs, _ = steps(monthly, START)
        with_canada_rates = 0.0
        for (label, a, b), rate_ca in zip(pairs, canada_rates):
            share_a, share_b = frame(a)[0], frame(b)[0]
            with_canada_rates += 100 * ((share_b - share_a) * rate_ca).sum()
        annual = monthly.groupby(monthly.index.year).mean()
        last_full = int(pairs[-2][0]) if "YTD" in info["last_step"] else int(pairs[-1][0])
        older_share = lambda y: frame(annual.loc[y])[0][OLDER].sum()
        rows.append({"geo": geo, "aging_with_canada_rates": with_canada_rates,
                     f"rise_in_55plus_share_{START}_{last_full}": 100 * (older_share(last_full) - older_share(START))})
    t = pd.DataFrame(rows).set_index("geo")
    c1 = pd.read_csv(OUT / "chart1_data.csv").set_index("geo")
    c2 = pd.read_csv(OUT / "chart2_data.csv").set_index("geo")
    t.insert(0, "aging", c1.loc[PROVINCES, "aging"])
    t.insert(1, "offset", c1.loc[PROVINCES, "offset"])
    t[f"older_worker_rate_{START}"] = c2.loc[PROVINCES, f"rate_{START}"]
    t[f"overall_rate_{START}"] = c1.loc[PROVINCES, f"rate_{START}"]
    t.to_csv(OUT / "aging_vs_offset.csv", float_format="%.6f")

    n = len(t)
    drag, off = -t["aging"], t["offset"]
    start55, start_all = t[f"older_worker_rate_{START}"], t[f"overall_rate_{START}"]
    share_col = [c for c in t.columns if c.startswith("rise_in_55plus")][0]
    tests = [
        ("Aging drag vs offset (the pattern on Chart 1)", float(np.corrcoef(drag, off)[0, 1]), 0),
        (f"Aging drag vs offset, after accounting for the {START} older-worker (55-69) rate",
         partial(drag, off, start55), 1),
        (f"Aging drag vs offset, after accounting for the {START} overall participation rate",
         partial(drag, off, start_all), 1),
        (f"Offset vs {START} older-worker rate, after accounting for the aging drag",
         partial(off, start55, drag), 1),
        ("Aging drag with own rates vs with Canada's rates", float(np.corrcoef(t["aging"], t["aging_with_canada_rates"])[0, 1]), 0),
        (f"Rise in the 55+ population share vs {START} older-worker rate", float(np.corrcoef(t[share_col], start55)[0, 1]), 0),
    ]
    out = pd.DataFrame([(name, r, *range95(r, n, k)) for name, r, k in tests],
                       columns=["test", "correlation", "low_95", "high_95"])
    out.to_csv(OUT / "aging_vs_offset_tests.csv", index=False, float_format="%.6f")

    print("Step 2b: why Chart 1's bars line up")
    print(t[["aging", "aging_with_canada_rates", share_col]].round(2).to_string())
    print(out.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
