"""Step 6: put every result table into one Excel workbook, for anyone who'd rather not use Python.

Output: output/provinces/provincial_results.xlsx, one sheet per table, plus a "Read me"
sheet that says what each sheet is and which step made it. The values are the same as in
the CSV files (Python did the arithmetic; the workbook is for looking, filtering and charting).
"""
import re
import zipfile
from datetime import datetime

import pandas as pd

from common import OUT, load_info

SHEETS = [  # (sheet name, file, what it is, made by)
    ("Key numbers", "key_numbers.csv", "Every number quoted in the posts and write-up", "step 4"),
    ("Chart 1", "chart1_data.csv", "Aging, offset and actual change for Canada and each province", "step 1"),
    ("Chart 2", "chart2_data.csv", "Standardized participation rate, ages 55-69", "step 2"),
    ("Chart 3", "chart3_data.csv", "Offset per year by province group and period (national points)", "step 3"),
    ("Chart 4", "chart4_data.csv", "Offset per year by age group and period (national points)", "step 3"),
    ("By province, yearly", "each_province_by_year.csv", "Each province's own decomposition, year by year", "step 1"),
    ("By province, groups", "each_province_by_group.csv", "Each province's own decomposition by sex and age band", "step 1"),
    ("Province x age, yearly", "province_by_age_by_year.csv", "120-group national decomposition, every step", "step 3"),
    ("Province x age, totals", "province_by_age_totals.csv", "Totals of the 120-group decomposition", "step 3"),
    ("Older-worker rates", "older_worker_rates.csv", "Published rates for 55-59, 60-64, 65-69 and the standardized 55-69", "step 2"),
    ("Convergence checks", "convergence_checks.csv", "Correlation between starting level and later rise, several ways", "step 2"),
    ("Aging vs offset", "aging_vs_offset.csv", "Why Chart 1's bars line up: aging drag with Canada's rates, rise in the 55+ share", "step 2b"),
    ("Aging vs offset tests", "aging_vs_offset_tests.csv", "Correlations behind the 'I was wrong' post, with 95% ranges", "step 2b"),
    ("Room left", "room_left.csv", "How much higher Canada's rate could be at best-province rates", "step 2"),
    ("Labour market", "labour_market_context.csv", "Unemployment rate and youth participation rate", "step 2"),
    ("Population shares", "population_shares.csv", "Each province's average share of the 15+ population", "step 3"),
    ("Filled values", "filled_values.csv", "Values Statistics Canada suppressed, and how they were filled", "step 1"),
]


def main():
    info = load_info()
    path = OUT / "provincial_results.xlsx"
    readme = pd.DataFrame([(s, w, m, f) for s, f, w, m in SHEETS], columns=["Sheet", "What it is", "Made by", "File"])
    with pd.ExcelWriter(path, engine="openpyxl") as xl:
        intro = pd.DataFrame({"Provincial follow-up: aging and participation by province": [
            f"Data: Statistics Canada tables 14-10-0017-01 (monthly, to {info['latest_month']}) "
            f"and 14-10-0327-01 (annual, to {info['latest_annual_year']}).",
            "Points are percentage points of the participation rate. 'Offset' = change in participation within age groups.",
            "Made by provinces/step6_workbook.py. The method is in METHOD.md; the steps are in provinces/README.md.", ""]})
        intro.to_excel(xl, sheet_name="Read me", index=False)
        readme.to_excel(xl, sheet_name="Read me", index=False, startrow=len(intro) + 2)
        for sheet, file, _, _ in SHEETS:
            try:
                pd.read_csv(OUT / file).to_excel(xl, sheet_name=sheet, index=False)
            except pd.errors.EmptyDataError:   # e.g. no values needed filling
                pd.DataFrame({"note": ["nothing to show"]}).to_excel(xl, sheet_name=sheet, index=False)
        xl.book.properties.created = datetime(2026, 1, 1)   # fixed, see the note at the end
        for ws in xl.book.worksheets:          # readable column widths
            for col in ws.columns:
                width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
                ws.column_dimensions[col[0].column_letter].width = min(max(10, width + 2), 70)
    # An .xlsx is a zip file that stamps each part with the time it was written. Re-stamp them
    # with a fixed time, so rerunning on the same data gives a byte-identical file in git.
    parts = []
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            data = z.read(info.filename)
            if info.filename == "docProps/core.xml":   # openpyxl writes the save time here
                data = re.sub(rb"(<dcterms:modified[^>]*>)[^<]*", rb"\g<1>2026-01-01T00:00:00Z", data)
            parts.append((info.filename, data))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts:
            z.writestr(zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)
    print(f"Step 6: saved {path.name} ({len(SHEETS)} sheets plus a read-me)")


if __name__ == "__main__":
    main()
