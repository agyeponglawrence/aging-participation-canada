"""Download full Statistics Canada tables (Canada and all provinces).

The repo ships small extracts in data/ (Canada, and the provinces from 2011), so you only need
this to start a province before 2011, to use data newer than the extracts, or to refresh the
provincial follow-up.

    python analysis/download_data.py              # Table 14-10-0017-01 (monthly), the main table
    python analysis/download_data.py 14100327     # Table 14-10-0327-01 (annual), used by provinces/
    python analysis/download_data.py all          # both

Each table is saved as data/raw/<table>.csv (git-ignored; 14-10-0017-01 is about 55 MB to
download and 750 MB unzipped). Then run, for example:

    python analysis/run.py --geo Saskatchewan --data data/raw/14100017.csv

If the script fails (StatCan's site is sometimes down for maintenance), download the CSV
by hand from the table page ("Download options" -> "Download entire table"), unzip it,
and put the CSV in data/raw/:
    14-10-0017-01: https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1410001701
    14-10-0327-01: https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1410032701
"""
import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data" / "raw"
# StatCan refuses requests with no client name, so the script names itself
HEADERS = {"User-Agent": "aging-participation-canada/1.0 (+https://github.com/agyeponglawrence/aging-participation-canada)"}
TABLES = {
    "14100017": "Labour force characteristics by gender and detailed age group, monthly, unadjusted",
    "14100327": "Labour force characteristics by gender and detailed age group, annual",
}


def zip_url(table):
    """Ask StatCan's web data service for the current link; fall back to the fixed one."""
    wds = f"https://www150.statcan.gc.ca/t1/wds/rest/getFullTableDownloadCSV/{table}/en"
    try:
        with urllib.request.urlopen(urllib.request.Request(wds, headers=HEADERS), timeout=60) as r:
            info = json.load(r)
        if info.get("status") == "SUCCESS":
            return info["object"]
    except Exception:
        pass
    return f"https://www150.statcan.gc.ca/n1/tbl/csv/{table}-eng.zip"


def download(table):
    url = zip_url(table)
    print(f"Downloading {table} ({TABLES[table]}) from {url} ...")
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=600) as r:
        data = r.read()
    DEST.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        z.extract(f"{table}.csv", DEST)
    print(f"Saved {DEST / (table + '.csv')}")


def manual(table):
    pid = table + "01"
    return ("Download failed. Get the table by hand instead:\n"
            f"  1. Open https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid={pid}\n"
            "  2. Choose Download options -> Download entire table\n"
            f"  3. Unzip it and put {table}.csv in data/raw/")


def main(args):
    wanted = list(TABLES) if args == ["all"] else (args or ["14100017"])
    for table in wanted:
        table = table.replace("-", "")[:8]
        if table not in TABLES:
            sys.exit(f"Unknown table {table}. Choose from: {', '.join(TABLES)} or 'all'.")
        try:
            download(table)
        except Exception as e:  # network errors, site maintenance, unexpected response
            sys.exit(f"{type(e).__name__}: {e}\n\n{manual(table)}")


if __name__ == "__main__":
    main(sys.argv[1:])
