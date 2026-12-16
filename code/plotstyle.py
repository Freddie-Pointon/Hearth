"""plotstyle.py - shared figure style for every Double Tap plot
(check scripts, analysis figures, workbook, report).

Change the colours here and every figure follows.
"""
PINK = "#C6168D"        # RGB 198, 22, 141 (user's chosen accent)
CHARCOAL = "#2E2E36"
GREY = "#9A9AA0"
LIGHT_PINK = "#E89BCB"
SLATE = "#5C5C66"

CHANNEL_COLORS = {"A": PINK, "B": CHARCOAL, "C": GREY}
SEQUENCE = [PINK, CHARCOAL, GREY, LIGHT_PINK, SLATE]   # for anything that isn't a channel


def pink_cmap():
    """White -> pink sequential colour map (heatmaps, matrices)."""
    from matplotlib.colors import LinearSegmentedColormap
    return LinearSegmentedColormap.from_list("dt_pink", ["#FFFFFF", LIGHT_PINK, PINK])


def apply():
    """Call once before plotting."""
    import matplotlib as mpl
    from cycler import cycler
    mpl.rcParams.update({
        "axes.prop_cycle": cycler(color=SEQUENCE),
        "axes.edgecolor": SLATE,
        "axes.labelcolor": CHARCOAL,
        "axes.titlecolor": CHARCOAL,
        "axes.titleweight": "bold",
        "xtick.color": SLATE,
        "ytick.color": SLATE,
        "grid.color": "#DADADF",
        "grid.alpha": 1.0,
        "legend.frameon": False,
        "savefig.dpi": 150,
        "savefig.bbox": "tight",
    })
