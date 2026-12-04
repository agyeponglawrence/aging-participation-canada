# Data

`raw/statcan_14-10-0017-01_canada.csv` is an extract of Statistics Canada Table 14-10-0017-01, *Labour force characteristics by gender and detailed age group, monthly, unadjusted for seasonality* (DOI: https://doi.org/10.25318/1410001701-eng).

- Geography: Canada
- Months: January 2011 to October 2026
- Downloaded: November 2026
- Units: persons, thousands

The analysis uses only the **Population** and **Labour force** rows. Statistics Canada revises the Labour Force Survey from time to time (for example when it rebases to new population estimates), so a fresh download may give slightly different numbers.

For provinces, use the provincial extract described below, or run `python analysis/download_data.py` to fetch the full table (needed only to start before 2011 or for newer data). The full file is large, so it is git-ignored.

## Provincial follow-up

`provinces/` holds two compressed extracts used by the provincial follow-up (pandas reads `.csv.gz` directly; to open one in Excel, unzip it first):

- `lfs_14-10-0017-01_provinces.csv.gz`: Table 14-10-0017-01 (monthly), Canada and the ten provinces, population and labour force, total/men/women, the twelve age bands and 15 and over, January 2011 to October 2026.
- `lfs_14-10-0327-01_provinces.csv.gz`: Table 14-10-0327-01 (annual, DOI: https://doi.org/10.25318/1410032701-eng), the same places and sexes, population, labour force, participation rate and unemployment rate for 15 and over, 15–24, 25–54, 55–59, 60–64 and 65–69, 2011 to 2025.

Both keep Statistics Canada's own column names and labels. They hold the data as of the October 2026 Labour Force Survey (downloaded November 29, 2026). To refresh them: `python provinces/run_all.py --refresh`.

Source: Statistics Canada. Reproduced and distributed on an "as is" basis with the permission of Statistics Canada, under the Statistics Canada Open Licence.
