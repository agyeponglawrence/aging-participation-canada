"""The look of the charts: colours, fonts, number formatting and page layout.

Kept apart from the chart code so the charts themselves read as "what to draw", not "how".
Two formats:
    article   10 x 8.6 inches, for the write-up
    linkedin  8 x 10 inches (4:5, portrait), bigger text for phone screens
"""
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

# ---- Colours (checked for colour-blind readers: gold and mid-grey stay distinct) -----------
GOLD = "#D09D3D"      # first period / the offset
DARK_GOLD = "#835D1C" # credit line
BLACK = "#17181C"
GREY = "#4B4D54"      # secondary text
MID_GREY = "#6E7078"  # aging bars / middle period
LIGHT_GREY = "#A3A4A8"
RULE = "#DFDDD7"      # grid lines and the Canada highlight band
BACKGROUND = "#F7F6F2"
CREDIT = "Charted by @agyeponglawrence"

# ---- Font: Inter if it's installed, otherwise matplotlib's default -----------------------
_installed = {f.name for f in font_manager.fontManager.ttflist}
FONT = "Inter" if "Inter" in _installed else "DejaVu Sans"
plt.rcParams.update({"font.family": FONT, "axes.edgecolor": RULE, "axes.linewidth": 1})

# ---- Sizes for each format ----------------------------------------------------------------
FORMATS = {
    "article": dict(size=(10, 8.6), dpi=200, title=18, subtitle=13, axis=13, value=11.5,
                    legend=12, note=10.5, title_chars=62, subtitle_chars=95, note_chars=125),
    "linkedin": dict(size=(8, 10), dpi=270, title=21, subtitle=13, axis=15, value=13.5,
                     legend=14, note=11.5, title_chars=40, subtitle_chars=70, note_chars=95),
}

# Short names for the narrow LinkedIn layout
SHORT_NAMES = {"Newfoundland and Labrador": "Nfld. & Labrador", "Prince Edward Island": "PEI"}


def signed(value, decimals=1):
    """+1.2 / −0.7 with a true minus sign, and 0.0 instead of −0.0."""
    text = f"{value:+.{decimals}f}"
    if float(text) == 0:
        return f"{0:.{decimals}f}"
    return text.replace("-", "−")


def nice_period(label):
    """'2026 YTD (Jan-Oct)' -> '2026 (Jan–Oct)'."""
    return label.replace(" YTD", "").replace("-", "–")


def dash(text):
    """Age ranges with an en dash: 'Ages 15-24' -> 'Ages 15–24'."""
    return text.replace("-", "–")


class Page:
    """A figure laid out top to bottom: title, subtitle, legend row, chart, source note, credit.

    Positions are worked out in inches from the text sizes, so a longer title simply pushes
    the chart down instead of overlapping it.
    """

    def __init__(self, fmt, title, subtitle, source, legend_rows=1, left=0.27, right=0.96):
        self.f = FORMATS[fmt]
        self.fmt = fmt
        w, h = self.f["size"]
        self.fig = plt.figure(figsize=(w, h), dpi=self.f["dpi"])
        self.fig.patch.set_facecolor(BACKGROUND)
        x = 0.04
        y = 0.32  # inches from the top

        def lines(text, chars):
            return "\n".join(textwrap.fill(p, chars) for p in text.split("\n"))

        def put(text, size, chars, color, weight="normal", spacing=1.25):
            nonlocal y
            text = lines(text, chars)
            self.fig.text(x, 1 - y / h, text, fontsize=size, color=color, fontweight=weight,
                          va="top", linespacing=spacing)
            # a line of text is about 1.2 x the font size tall, times the line spacing
            y += (text.count("\n") + 1) * size * 1.2 * spacing / 72

        put(title, self.f["title"], self.f["title_chars"], BLACK, "bold")
        y += 0.02
        put(subtitle, self.f["subtitle"], self.f["subtitle_chars"], GREY)
        y += 0.06
        self.legend_y = 1 - y / h
        y += legend_rows * self.f["legend"] * 1.7 / 72 + 0.12

        # bottom: credit, then the source note above it
        note = lines(source, self.f["note_chars"])
        bottom = 0.18
        self.fig.text(x, bottom / h, CREDIT, fontsize=self.f["note"], color=DARK_GOLD,
                      fontweight="bold", va="bottom")
        bottom += self.f["note"] * 1.6 / 72
        self.fig.text(x, bottom / h, note, fontsize=self.f["note"], color=GREY, va="bottom", linespacing=1.4)
        bottom += (note.count("\n") + 1) * self.f["note"] * 1.4 / 72 + self.f["axis"] * 2.4 / 72

        self.ax = self.fig.add_axes([left, bottom / h, right - left, (h - y - bottom) / h])
        ax = self.ax
        ax.set_facecolor(BACKGROUND)
        for side in ["top", "right", "left"]:
            ax.spines[side].set_visible(False)
        ax.tick_params(colors=GREY, length=0, labelsize=self.f["axis"] - 1)
        ax.xaxis.grid(True, color=RULE, lw=1)
        ax.set_axisbelow(True)

    def legend(self, handles, ncol):
        self.fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.03, self.legend_y),
                        ncol=ncol, frameon=False, fontsize=self.f["legend"], handlelength=1.2,
                        columnspacing=1.2, labelspacing=0.5, handletextpad=0.5)

    def save(self, path):
        self.fig.savefig(path, facecolor=BACKGROUND)
        plt.close(self.fig)
