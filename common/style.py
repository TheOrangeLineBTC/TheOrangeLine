"""The channel's chart look, so every chart in the repo matches the videos."""
import matplotlib.pyplot as plt

BACKGROUND = "#0B0F14"
GRID = "#1E2630"
TEXT = "#E8EDF2"
TEXT_QUIET = "#8B98A8"

PRICE = "#E8EDF2"      # Bitcoin's price: always soft white
FEATURED = "#F7931A"   # the indicator the episode is about: Bitcoin orange
SUPPORT = "#4DA3FF"    # a second line when comparing two
UP = "#2CCFB8"         # price above the indicator
DOWN = "#FF5C7A"       # price below the indicator


def apply():
    """Call once before plotting."""
    plt.rcParams.update({
        "figure.facecolor": BACKGROUND,
        "axes.facecolor": BACKGROUND,
        "axes.edgecolor": GRID,
        "axes.labelcolor": TEXT_QUIET,
        "axes.titlecolor": TEXT,
        "axes.titlesize": 16,
        "axes.titleweight": "bold",
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": TEXT_QUIET,
        "ytick.color": TEXT_QUIET,
        "text.color": TEXT,
        "legend.frameon": False,
        "font.size": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
