"""Run the whole provincial follow-up, start to finish, with one command.

    python provinces/run_all.py             # use the data shipped in data/provinces/
    python provinces/run_all.py --refresh   # first download fresh Statistics Canada data

It runs the steps in order and stops at the first error:

    step 1  each province on its own               -> Chart 1
    step 2  older-worker rates and convergence     -> Chart 2, room left
    step 2b why Chart 1's two bars line up (aging drag vs offset)
    step 3  Canada split by province and age        -> Charts 3 and 4
    step 4  check everything adds up; list every number to quote
    step 5  draw the charts (write-up and LinkedIn)
    step 6  put every table in one Excel workbook

Run it from the repository folder. With --refresh it first downloads both tables (about 60 MB) and runs step 0 to cut them
down. Everything lands in output/provinces/. Takes under a minute without --refresh.
"""
import runpy
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = ["step1_each_province.py", "step2_older_workers.py", "step2b_aging_vs_offset.py", "step3_province_by_age.py",
         "step4_checks_and_key_numbers.py", "step5_charts.py", "step6_workbook.py"]


def main():
    if "--refresh" in sys.argv:
        download = HERE.parent / "analysis" / "download_data.py"
        subprocess.run([sys.executable, str(download), "all"], check=True)
        STEPS.insert(0, "step0_make_extracts.py")
    sys.path.insert(0, str(HERE))
    started = time.time()
    for step in STEPS:
        print(f"\n=== {step} " + "=" * (60 - len(step)))
        runpy.run_path(str(HERE / step), run_name="__main__")
    print(f"\nDone in {time.time() - started:.0f} seconds. Results are in output/provinces/; "
          "start with key_numbers.md.")


if __name__ == "__main__":
    main()
