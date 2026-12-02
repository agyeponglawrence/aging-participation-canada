"""Step 5: draw the four charts, for the write-up and for LinkedIn.

Every number on a chart comes from the CSV files made in steps 1 to 3; nothing is typed in.
The titles state findings, so they are kept together at the top of this file. After a data
refresh, read them again: if a finding changes, change the title here.

Inputs:  output/provinces/chart1_data.csv ... chart4_data.csv, run_info.json,
         province_by_age_by_year.csv (for the "since 2024" footnote)
Outputs: output/provinces/chart1_...png to chart4_...png (write-up, 10 x 8.6 in)
         output/provinces/linkedin/chart1_...png to chart4_...png (LinkedIn, 4:5)
"""
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from common import OUT, START, load_info
from style import (BACKGROUND, BLACK, GOLD, GREY, LIGHT_GREY, MID_GREY, RULE, SHORT_NAMES, Page, dash,
                   nice_period, signed)

# ---- Titles ------------------------------------------------------------------------------
TITLES = {
    1: "Chart 1: Aging pulled every province down, some more than others.",
    2: "Chart 2: Older-worker participation converged. Provinces that started lower tended to rise more.",
    3: "Chart 3: The participation effect held up until 2023, then turned negative, most of all in Ontario.",
    4: "Chart 4: Since 2024, the participation effect has turned negative among people under 55. "
       "Older workers are still adding, more slowly.",
}
FILES = {1: "chart1_aging_and_offset_by_province.png", 2: "chart2_older_worker_convergence.png",
         3: "chart3_offset_by_province_and_period.png", 4: "chart4_offset_by_age_and_period.png"}
PERIOD_COLOURS = [GOLD, MID_GREY, BLACK]   # 2011-19, 2020-23, since 2024


def name(geo, fmt):
    return SHORT_NAMES.get(geo, geo) if fmt == "linkedin" else geo


def highlight_canada(ax, y, labels, fmt):
    """Bold the Canada label and shade its row."""
    for tick in ax.get_yticklabels():
        if tick.get_text() == "Canada":
            tick.set_fontweight("bold")
    ax.axhspan(y - 0.5, y + 0.5, color=RULE, alpha=0.55, zorder=0)


def chart1(info, fmt):
    d = pd.read_csv(OUT / "chart1_data.csv").sort_values("offset")   # largest offset on top
    provinces = d[d.geo != "Canada"]
    top, bottom = provinces.loc[provinces.offset.idxmax()], provinces.loc[provinces.offset.idxmin()]
    title = TITLES[1].format(top=signed(top.offset), top_name=top.geo,
                             bottom=signed(bottom.offset), bottom_name=bottom.geo)
    page = Page(fmt, title,
                f"Contribution to the change in the participation rate, {START} to "
                f"{nice_period(info['last_step'])}, percentage points",
                "Source: Statistics Canada, Table 14-10-0017-01; chained shift-share decomposition, "
                "author's calculations.", legend_rows=1 if fmt == "article" else 2,
                left=0.27 if fmt == "article" else 0.255)
    ax, f = page.ax, page.f
    y, h = np.arange(len(d)), 0.38
    ax.barh(y + h / 2, d.offset, height=h, color=GOLD, edgecolor=BACKGROUND, linewidth=2, zorder=3)
    ax.barh(y - h / 2, d.aging, height=h, color=MID_GREY, edgecolor=BACKGROUND, linewidth=2, zorder=3)
    ax.scatter(d.actual_change, y, marker="D", s=60 if fmt == "article" else 95, color=BLACK,
               edgecolor=BACKGROUND, linewidth=1.6, zorder=5)
    for i, r in enumerate(d.itertuples()):
        out = 0.15 if r.offset >= 0 else -0.15
        ax.text(r.offset + out, i + h / 2, signed(r.offset), va="center", ha="left" if r.offset >= 0 else "right",
                fontsize=f["value"], color=BLACK)
        # aging label sits inside the grey bar; move it to the bar's right end if the diamond is in the way
        crowded = abs(r.actual_change - (r.aging + 0.65)) < 0.9
        ax.text(-0.15 if crowded else r.aging + 0.15, i - h / 2, signed(r.aging), va="center",
                ha="right" if crowded else "left", fontsize=f["value"] - 0.5, color="white",
                fontweight="bold", zorder=6)
    ax.set_yticks(y, [name(g, fmt) for g in d.geo], fontsize=f["axis"], color=BLACK)
    highlight_canada(ax, list(d.geo).index("Canada"), d.geo, fmt)
    lo, hi = np.floor(d.aging.min() / 3) * 3 - 0.6, np.ceil(d.offset.max() / 3) * 3
    ax.axvline(0, color=GREY, lw=1, zorder=4)
    ax.set_xlim(lo, hi)
    ticks = np.arange(lo + 0.6, hi + 0.1, 3)
    ax.set_xticks(ticks, [signed(t, 0) for t in ticks])
    ax.set_ylim(-0.7, len(d) - 0.3)
    page.legend([Patch(color=MID_GREY, label="Aging effect"),
                 Patch(color=GOLD, label="Participation effect (change within age groups)"),
                 Line2D([], [], marker="D", ls="", color=BLACK, markersize=8, label="Actual change")],
                ncol=3 if fmt == "article" else 2)
    return page


def chart2(info, fmt):
    latest = info["latest_annual_year"]
    d = pd.read_csv(OUT / "chart2_data.csv").sort_values(f"rate_{START}", ascending=False)
    first, last = d[f"rate_{START}"], d[f"rate_{latest}"]
    page = Page(fmt, TITLES[2],
                f"Participation rate, ages 55 to 69, standardized to Canada's {START} age mix within 55 to 69, %",
                f"Source: Statistics Canada, Table 14-10-0327-01 (annual); author's calculations. "
                f"Sorted by {START} level. Changes computed before rounding.",
                left=0.27 if fmt == "article" else 0.25, right=0.84 if fmt == "article" else 0.80)
    ax, f = page.ax, page.f
    y = np.arange(len(d))
    for i, (a, b) in enumerate(zip(first, last)):
        ax.plot([a, b], [i, i], color=LIGHT_GREY, lw=2, solid_capstyle="round", zorder=2)
    # hollow ring for the start year, drawn on top, so a 2025 dot underneath stays visible
    ax.scatter(first, y, s=110, facecolor="none", edgecolor=MID_GREY, linewidth=2.4, zorder=6)
    ax.scatter(last, y, s=110, color=GOLD, edgecolor=BACKGROUND, linewidth=2, zorder=5)
    gap = 0.75 if fmt == "article" else 0.95   # distance from a dot to its label
    for i, r in enumerate(d.itertuples()):
        a, b = getattr(r, f"rate_{START}"), getattr(r, f"rate_{latest}")
        up = b >= a
        ax.text(b + (gap if up else -gap), i, f"{b:.1f}", va="center", ha="left" if up else "right",
                fontsize=f["value"], color=BLACK)
        ax.text(a + (-gap if up else gap), i, f"{a:.1f}", va="center", ha="right" if up else "left",
                fontsize=f["value"], color=GREY)
        ax.text(1.04, i, signed(r.change), transform=ax.get_yaxis_transform(), va="center", ha="left",
                fontsize=f["value"] + 1, color=BLACK, fontweight="bold" if r.geo == "Canada" else "normal")
    ax.text(1.04, -0.75, "Change,\npoints" if fmt == "linkedin" else "Change, points",
            transform=ax.get_yaxis_transform(), ha="left", va="bottom", fontsize=f["value"], color=GREY)
    ax.set_yticks(y, [name(g, fmt) for g in d.geo], fontsize=f["axis"], color=BLACK)
    highlight_canada(ax, list(d.geo).index("Canada"), d.geo, fmt)
    # room on the left for the value labels; the right edge just past the highest rate
    lo = 5 * np.floor((min(first.min(), last.min()) - 3) / 5)
    hi = 5 * np.ceil((max(first.max(), last.max()) + 1.5) / 5)
    ax.set_xlim(lo, hi + 1)
    ax.set_xticks(np.arange(lo, hi + 1, 5), [f"{v:.0f}%" for v in np.arange(lo, hi + 1, 5)])
    ax.set_ylim(-0.6, len(d) - 0.4)
    ax.invert_yaxis()
    page.legend([Line2D([], [], marker="o", ls="", markerfacecolor=BACKGROUND, markeredgecolor=MID_GREY,
                        markeredgewidth=2.2, markersize=10, label=str(START)),
                 Line2D([], [], marker="o", ls="", color=GOLD, markersize=10, label=str(latest))], ncol=2)
    return page


def grouped_bars(page, table, labels):
    """Three bars per row, one for each period, with the value printed at the end of each bar."""
    ax, f = page.ax, page.f
    y, h = np.arange(len(table))[::-1], 0.26
    for j, (period, colour) in enumerate(zip(table.columns, PERIOD_COLOURS)):
        yy = y + h * (1 - j)
        ax.barh(yy, table[period], height=h, color=colour, edgecolor=BACKGROUND, linewidth=2, zorder=3)
        for yi, v in zip(yy, table[period]):
            label = "\u22480" if abs(v) < 0.005 else signed(v, 2)   # don't print 0.00 on a non-zero bar
            ax.text(v + (0.006 if v >= 0 else -0.006), yi, label, va="center",
                    ha="left" if v >= 0 else "right", fontsize=f["value"] - 0.5,
                    color=GREY if colour == MID_GREY else BLACK)
    ax.set_yticks(y, labels, fontsize=f["axis"], color=BLACK)
    ax.axvline(0, color=GREY, lw=1, zorder=4)
    # leave room beyond the longest bars for their value labels
    lo = np.floor((table.values.min() - 0.03) / 0.025) * 0.025
    hi = np.ceil((table.values.max() + 0.04) / 0.025) * 0.025
    ax.set_xlim(lo, hi)
    ticks = np.round(np.arange(np.ceil(lo / 0.05) * 0.05, hi + 1e-9, 0.05), 2)
    ax.set_xticks(ticks, [signed(t, 2) if t else "0" for t in ticks])
    ax.set_ylim(-0.6, len(table) - 0.4)


def period_note(info):
    """Footnote for 'Since 2024': which yearly changes it averages, and how much came in 2024."""
    last = nice_period(info["last_step"]).split(" ")
    year = int(last[0])
    months = last[1].strip("()") if len(last) > 1 else ""
    ytd = f" and {months} {year} vs {months} {year - 1}" if months else f" and {year}"
    years = ", ".join(str(y) for y in range(2024, year))
    note = f"*Average of the yearly changes in {years}{ytd}."
    cells = pd.read_csv(OUT / "province_by_age_by_year.csv")
    since = cells[cells.period == "Since 2024"]
    first_year = since[since.step.astype(str) == "2024"].offset.sum() / since.offset.sum()
    if first_year > 0.5:
        note += f" About {100 * first_year:.0f}% of the drop came in 2024."
    return note


def legend_for_periods(page, totals, who):
    names = [f"2011–2019 ({who} {signed(totals.iloc[0], 2)} a year)",
             f"2020–2023 ({signed(totals.iloc[1], 2)})", f"Since 2024* ({signed(totals.iloc[2], 2)})"]
    page.legend([Patch(color=c, label=n) for c, n in zip(PERIOD_COLOURS, names)],
                ncol=3 if page.fmt == "article" else 1)


def chart3(info, fmt):
    t = pd.read_csv(OUT / "chart3_data.csv", index_col=0)
    groups = t.drop(index="Canada (ten provinces)")
    page = Page(fmt, TITLES[3],
                "Average yearly contribution to Canada's participation effect (change within age groups), points",
                f"{period_note(info)} Atlantic: NL, PE, NS, NB. Prairies: MB, SK, AB.\n"
                "Source: Statistics Canada, Table 14-10-0017-01; author's calculations.",
                legend_rows=1 if fmt == "article" else 3, left=0.24 if fmt == "article" else 0.27, right=0.94)
    labels = [g if fmt == "article" else {"Atlantic provinces": "Atlantic", "Prairie provinces": "Prairies"}.get(g, g)
              for g in groups.index]
    grouped_bars(page, groups, labels)
    legend_for_periods(page, t.loc["Canada (ten provinces)"], "Canada")
    return page


def chart4(info, fmt):
    t = pd.read_csv(OUT / "chart4_data.csv", index_col=0)
    groups = t.drop(index="Canada (ten provinces)")
    page = Page(fmt, TITLES[4], "Average yearly contribution to Canada's participation effect by age group, points",
                f"{period_note(info)} Ten provinces, province × age decomposition.\n"
                "Source: Statistics Canada, Table 14-10-0017-01; author's calculations.",
                legend_rows=1 if fmt == "article" else 3, left=0.20 if fmt == "article" else 0.24, right=0.94)
    grouped_bars(page, groups, [dash(g) for g in groups.index])
    legend_for_periods(page, t.loc["Canada (ten provinces)"], "total")
    return page


def main():
    info = load_info()
    (OUT / "linkedin").mkdir(exist_ok=True)
    for fmt, folder in [("article", OUT), ("linkedin", OUT / "linkedin")]:
        for number, draw in [(1, chart1), (2, chart2), (3, chart3), (4, chart4)]:
            draw(info, fmt).save(folder / FILES[number])
    print("Step 5: saved four charts in output/provinces/ and four LinkedIn versions in output/provinces/linkedin/")


if __name__ == "__main__":
    main()
