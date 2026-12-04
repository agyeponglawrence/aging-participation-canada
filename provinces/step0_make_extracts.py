"""Step 0 (only when refreshing the data): cut the two big Statistics Canada tables down to small extracts.

You don't need this to reproduce the results: the extracts are already in data/provinces/.
Run it after Statistics Canada publishes new data, like this:

    python analysis/download_data.py all        # fetch both full tables into data/raw/
    python provinces/step0_make_extracts.py     # cut them down
    python provinces/run_all.py                 # redo everything

Or simply: python provinces/run_all.py --refresh

What it keeps
-------------
Table 14-10-0017-01 (monthly): population and labour force, Canada and the ten provinces,
total/men/women, the twelve age bands plus 15 and over, from January 2011.
Table 14-10-0327-01 (annual): population, labour force, participation and unemployment
rates for the same places and sexes, the age groups the analysis uses, from 2011.

The extracts keep Statistics Canada's own column names and labels, so every row can be
matched to the original table.
"""
import pandas as pd

from common import ANNUAL, DATA, MONTHLY, PROVINCES, RAW_ANNUAL, RAW_MONTHLY, START
from lfp import ALL, BANDS, SEXES, TOTAL

COLUMNS = ["REF_DATE", "GEO", "Labour force characteristics", "Gender", "Age group", "VALUE"]
PLACES = ["Canada"] + PROVINCES
GENDERS = [TOTAL, *SEXES]


def cut(path, measures, ages, first_date):
    if not path.exists():
        raise SystemExit(f"{path} not found. Run: python analysis/download_data.py all")
    print(f"Reading {path.name} (this can take a minute) ...")
    d = pd.read_csv(path, usecols=COLUMNS, encoding="utf-8-sig", low_memory=False)
    keep = (d["GEO"].isin(PLACES) & d["Labour force characteristics"].isin(measures)
            & d["Gender"].isin(GENDERS) & d["Age group"].isin(ages)
            & (d["REF_DATE"].astype(str) >= first_date))
    return d[keep]


def main():
    DATA.mkdir(parents=True, exist_ok=True)

    monthly = cut(RAW_MONTHLY, ["Population", "Labour force"], [ALL, *BANDS], f"{START}-01")
    monthly.to_csv(MONTHLY, index=False, compression={"method": "gzip", "mtime": 0})  # mtime 0: same data, same file
    print(f"Saved {MONTHLY.name}: {len(monthly):,} rows, {monthly['REF_DATE'].min()} to {monthly['REF_DATE'].max()}")

    annual_ages = [ALL, "15 to 24 years", "25 to 54 years", "55 to 59 years", "60 to 64 years", "65 to 69 years"]
    annual = cut(RAW_ANNUAL, ["Population", "Labour force", "Participation rate", "Unemployment rate"],
                 annual_ages, str(START))
    annual.to_csv(ANNUAL, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Saved {ANNUAL.name}: {len(annual):,} rows, {annual['REF_DATE'].min()} to {annual['REF_DATE'].max()}")


if __name__ == "__main__":
    main()
