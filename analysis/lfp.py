"""Load LFS Table 14-10-0017-01 for one geography and run the chained decomposition.

Used by run.py. Kept separate so you can import it in a notebook:

    from analysis.lfp import load, decompose
    monthly = load("data/raw/14100017.csv", geo="Alberta")
    result = decompose(monthly, start=2011)

In small provinces Statistics Canada suppresses a few tiny values. decompose() fills them
(see fill_suppressed) and lists every fill in result.filled.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from shiftshare import shift_share  # noqa: E402

BANDS = ['15 to 19 years', '20 to 24 years', '25 to 29 years', '30 to 34 years', '35 to 39 years',
         '40 to 44 years', '45 to 49 years', '50 to 54 years', '55 to 59 years', '60 to 64 years',
         '65 to 69 years', '70 years and over']
SHORT = dict(zip(BANDS, ['15-19', '20-24', '25-29', '30-34', '35-39', '40-44', '45-49', '50-54',
                         '55-59', '60-64', '65-69', '70+']))
ALL = '15 years and over'
TOTAL = 'Total - Gender'
SEXES = {'Men+': 'Men', 'Women+': 'Women'}


def load(path, geo: str = "Canada") -> pd.DataFrame:
    """Monthly population and labour force (thousands) for one GEO, wide by (measure, gender, age)."""
    d = pd.read_csv(path, low_memory=False, encoding="utf-8-sig",
                    usecols=['REF_DATE', 'GEO', 'Labour force characteristics', 'Gender', 'Age group', 'VALUE'])
    geos = sorted(d['GEO'].dropna().unique())
    if geo not in geos:
        raise SystemExit(f"GEO '{geo}' not in {path}. Available: {', '.join(geos)}\n"
                         "The national file covers Canada only. For a province, use the provincial extract "
                         "(--data data/provinces/lfs_14-10-0017-01_provinces.csv.gz) or the full table "
                         "(python analysis/download_data.py). Check the spelling, e.g. \"British Columbia\".")
    d = d[(d['GEO'] == geo) & d['Labour force characteristics'].isin(['Population', 'Labour force'])
          & d['Gender'].isin([TOTAL, *SEXES]) & d['Age group'].isin([ALL, *BANDS])]
    p = d.pivot_table(index='REF_DATE', columns=['Labour force characteristics', 'Gender', 'Age group'],
                      values='VALUE')
    need = [(m, g, b) for m in ['Population', 'Labour force'] for g in [TOTAL, *SEXES] for b in BANDS]
    absent = [c for c in need if c not in p.columns]
    if absent:
        raise SystemExit(f"{len(absent)} series are missing for {geo}, e.g. {absent[:3]}.")
    p.index = pd.PeriodIndex(p.index, freq='M')
    return p[need + [c for c in p.columns if c not in need]]


@dataclass
class Result:
    geo: str
    annual: pd.DataFrame        # one row per step: aging, participation, actual_change
    by_group: pd.DataFrame      # cumulative effects by sex x age over the whole span
    start_rate: float
    end_rate: float
    last_label: str             # e.g. "2026 YTD (Jan-Oct)" or "2025"
    filled: pd.DataFrame = None  # suppressed values filled in (see fill_suppressed); empty if none
    rounding_gap: float = 0.0   # largest gap in any year between the two effects and the actual change


def _rate(x):
    return 100 * x[('Labour force', TOTAL, ALL)] / x[('Population', TOTAL, ALL)]


def _frame(x, genders):
    cells = [(g, b) for g in genders for b in BANDS]
    idx = pd.MultiIndex.from_tuples([(SEXES.get(g, 'Total'), SHORT[b]) for g, b in cells], names=['sex', 'age'])
    return (pd.Series([x[('Population', g, b)] for g, b in cells], index=idx),
            pd.Series([x[('Labour force', g, b)] for g, b in cells], index=idx))


def fill_suppressed(monthly: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Fill values Statistics Canada suppressed for one sex when it published the total and the other sex.

    In small provinces a few cells are too small to publish. In this table that happens for the
    labour force of women aged 70 and over in Newfoundland and Labrador and Prince Edward Island.
    Because men + women = total, the missing value is simply the total minus the other sex.

    Returns the filled data and a small table listing what was filled, so nothing is hidden.
    """
    monthly = monthly.copy()
    report = []
    for measure in ['Population', 'Labour force']:
        for band in BANDS:
            total = monthly[(measure, TOTAL, band)]
            for sex, other in [('Women+', 'Men+'), ('Men+', 'Women+')]:
                col, oth = (measure, sex, band), (measure, other, band)
                missing = monthly[col].isna() & total.notna() & monthly[oth].notna()
                if missing.any():
                    monthly.loc[missing, col] = total[missing] - monthly.loc[missing, oth]
                    # independent rounding could in theory give a negative or zero value; stop if so
                    if (monthly.loc[missing, col] <= 0).any():
                        raise SystemExit(f"Filling {measure} {SEXES[sex]} {SHORT[band]} gave a value of zero or "
                                         "less; use a wider age group or a later start year.")
                    months = monthly.index[missing]
                    report.append({'measure': measure, 'sex': SEXES[sex], 'age': SHORT[band],
                                   'months_filled': int(missing.sum()),
                                   'first': str(months.min()), 'last': str(months.max())})
    return monthly, pd.DataFrame(report)


def steps(monthly: pd.DataFrame, start: int = 2011) -> tuple[list, str]:
    """Build the year-to-year comparisons that the decomposition is chained over.

    Full calendar years use annual averages of the monthly data. If the latest year is
    incomplete, its step compares the same months with the year before (the detailed data are
    not seasonally adjusted, so different months can't be compared).

    Returns a list of (label, earlier, later) pairs and the label of the last step,
    e.g. "2026 YTD (Jan-Oct)".
    """
    years = monthly.index.year
    last_year = int(years.max())
    last_month = int(monthly.index[years == last_year].month.max())
    full_last = last_year if last_month == 12 else last_year - 1
    if start < int(years.min()):
        raise SystemExit(f"start year {start} is before the data begin ({years.min()}); "
                         "use a later --start or the full table from analysis/download_data.py")
    if start >= full_last:
        raise SystemExit(f"start year must be before {full_last}")
    in_span = (years >= start) & (years <= full_last)
    ann = monthly[in_span].groupby(years[in_span]).mean()

    pairs = [(str(y + 1), ann.loc[y], ann.loc[y + 1]) for y in range(start, full_last)]
    last_label = str(full_last)
    if last_month < 12:
        mon = monthly.index.month
        ytd = monthly[(mon <= last_month) & (years >= last_year - 1)]
        ytd = ytd.groupby(ytd.index.year).mean()
        months = "Jan" if last_month == 1 else f"Jan-{pd.Timestamp(2000, last_month, 1):%b}"
        last_label = f"{last_year} YTD ({months})"
        pairs.append((last_label, ytd.loc[last_year - 1], ytd.loc[last_year]))
    return pairs, last_label


def decompose(monthly: pd.DataFrame, geo: str = "", start: int = 2011) -> Result:
    """Chain the midpoint shift-share year by year from `start`.

    Full calendar years use annual averages. If the latest year is incomplete, its step
    compares the same months with the year before (see `steps`).
    """
    # only the period analysed matters (the table starts in 1976, with more suppression early on)
    monthly = monthly[monthly.index.year >= start]
    monthly, filled = fill_suppressed(monthly)
    gaps = monthly.columns[monthly.isna().any()].tolist()
    if gaps:
        months = monthly.index[monthly.isna().any(axis=1)]
        raise SystemExit(f"{len(gaps)} series have suppressed values for {geo} between {months.min()} and "
                         f"{months.max()}, e.g. {gaps[:3]}.\nTry a later --start year or a larger geography.")
    pairs, last_label = steps(monthly, start)

    annual, groups, worst_gap = [], [], 0.0
    for label, a, b in pairs:
        t0, t1 = a[('Population', TOTAL, ALL)], b[('Population', TOTAL, ALL)]
        age = shift_share(*_frame(a, [TOTAL]), *_frame(b, [TOTAL]), t0, t1)
        sex = shift_share(*_frame(a, list(SEXES)), *_frame(b, list(SEXES)), t0, t1)
        actual = _rate(b) - _rate(a)
        # The two effects must add up to the actual change. Statistics Canada rounds every
        # published figure to the nearest 100 people, independently, so the groups don't add up
        # exactly to the published total. That leaves a small gap: under 0.02 points for Canada
        # and the large provinces, up to about 0.08 in Prince Edward Island. A coding error would
        # be far bigger. The limit is 0.02 for places with over a million people aged 15+ (as
        # before) and 0.1 for the small provinces.
        gap = max(abs(age['total'].sum() - actual), abs(sex['total'].sum() - actual))
        limit = 0.02 if t0 > 1000 else 0.1   # populations are in thousands
        assert gap < limit, f"{geo} {label}: effects miss the actual change by {gap:.3f} points"
        worst_gap = max(worst_gap, gap)
        annual.append({'step': label, 'aging': age['aging'].sum(),
                       'participation': age['participation'].sum(), 'actual_change': actual})
        groups.append(sex[['aging', 'participation']])

    annual = pd.DataFrame(annual)
    start_rate = _rate(monthly[monthly.index.year == start].mean())
    return Result(geo=geo, annual=annual, by_group=sum(groups).reset_index(),
                  start_rate=start_rate, end_rate=start_rate + annual['actual_change'].sum(),
                  last_label=last_label, filled=filled, rounding_gap=worst_gap)
