"""Settings shared by every script in provinces/: file paths, province names and the periods.

Nothing here does any analysis. If you want to change a setting (the start year, the
periods, how provinces are grouped in Chart 3), this is the one place to do it.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))               # so `from shiftshare import ...` works
sys.path.insert(0, str(ROOT / "analysis"))  # so `from lfp import ...` works

# ---- Files -------------------------------------------------------------------------------
DATA = ROOT / "data" / "provinces"
# Small extracts of the two Statistics Canada tables, shipped with the repo (made by step0).
MONTHLY = DATA / "lfs_14-10-0017-01_provinces.csv.gz"   # monthly population and labour force
ANNUAL = DATA / "lfs_14-10-0327-01_provinces.csv.gz"    # annual rates (for Chart 2 and context)
# Full tables, only needed to refresh the extracts (python analysis/download_data.py all).
RAW_MONTHLY = ROOT / "data" / "raw" / "14100017.csv"
RAW_ANNUAL = ROOT / "data" / "raw" / "14100327.csv"

OUT = ROOT / "output" / "provinces"
OUT.mkdir(parents=True, exist_ok=True)
INFO = OUT / "run_info.json"   # start year, latest data month, labels: written by step1

# ---- Places ------------------------------------------------------------------------------
# East to west, spelled exactly as Statistics Canada spells them.
PROVINCES = ["Newfoundland and Labrador", "Prince Edward Island", "Nova Scotia", "New Brunswick",
             "Quebec", "Ontario", "Manitoba", "Saskatchewan", "Alberta", "British Columbia"]
ABBR = dict(zip(["Canada"] + PROVINCES, ["CA", "NL", "PE", "NS", "NB", "QC", "ON", "MB", "SK", "AB", "BC"]))

# Chart 3 groups the small provinces together so the chart stays readable.
PROVINCE_GROUPS = {
    "Quebec": ["Quebec"],
    "Ontario": ["Ontario"],
    "British Columbia": ["British Columbia"],
    "Atlantic provinces": ["Newfoundland and Labrador", "Prince Edward Island", "Nova Scotia", "New Brunswick"],
    "Prairie provinces": ["Manitoba", "Saskatchewan", "Alberta"],
}

# Chart 4 groups the twelve five-year age bands into four.
AGE_GROUPS = {
    "Ages 15-24": ["15-19", "20-24"],
    "Ages 25-54": ["25-29", "30-34", "35-39", "40-44", "45-49", "50-54"],
    "Ages 55-69": ["55-59", "60-64", "65-69"],
    "Ages 70+": ["70+"],
}

# ---- Time --------------------------------------------------------------------------------
START = 2011   # base year: the year the first baby boomers turned 65 (see DECISIONS.md)
if START != 2011:
    raise SystemExit("The periods below, the chart legends and some numbers in step 4 are built around a "
                     "2011 start. To use another start year, edit PERIODS here and those labels first.")

# Each yearly step is named by its later year: step "2020" is the change from 2019 to 2020.
# So "2011-19" covers the 8 steps 2012..2019 (the change from 2011 to 2019), "2020-23" the 4
# steps 2020..2023, and "Since 2024" every step from 2024 on, including the year-to-date one.
PERIODS = {"2011-19": (2012, 2019), "2020-23": (2020, 2023), "Since 2024": (2024, 9999)}


def period_of(step_label: str) -> str:
    """Which period a step belongs to, e.g. '2026 YTD (Jan-Oct)' -> 'Since 2024'."""
    year = int(str(step_label)[:4])
    for name, (first, last) in PERIODS.items():
        if first <= year <= last:
            return name
    raise ValueError(f"step {step_label} is outside every period")


def save_info(**values):
    """Remember facts about the data (latest month etc.) for the later steps."""
    info = json.loads(INFO.read_text()) if INFO.exists() else {}
    info.update(values)
    INFO.write_text(json.dumps(info, indent=2))


def load_info() -> dict:
    if not INFO.exists():
        raise SystemExit("Run step1_each_province.py first (or run_all.py).")
    return json.loads(INFO.read_text())
