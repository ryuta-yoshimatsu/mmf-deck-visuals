"""Synthetic-data charts for the Many Model Forecasting pitch deck.

All data is generated here with a fixed seed. Nothing comes from real customers.
Run:  python make_charts.py   ->  writes PNGs to ./img
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

OUT = Path(__file__).parent / "img"
OUT.mkdir(exist_ok=True)
FONT = Path(__file__).parent / "fonts" / "DMSans.ttf"
if FONT.exists():
    font_manager.fontManager.addfont(str(FONT))
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=str(FONT)).get_name()

# Databricks 2025 brand palette
NAVY, LAVA, CORAL, TEAL, GREEN = "#1B3139", "#FF3621", "#FF5F46", "#618793", "#00B379"
MUTED, LIGHT, GRID, OAT = "#5A6F77", "#B8C2C6", "#E4E8EA", "#F4F4F3"
plt.rcParams.update({
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.edgecolor": LIGHT, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "font.size": 13, "savefig.transparent": True, "savefig.dpi": 200,
})
rng = np.random.default_rng(7)


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


# ---------- synthetic series ----------
def seasonal(n=104):
    t = np.arange(n)
    return 100 + 0.25 * t + 22 * np.sin(2 * np.pi * t / 52) + rng.normal(0, 4, n)

def new_item(n=104, start=78):
    y = np.full(n, np.nan); k = n - start
    y[start:] = 40 * (1 - np.exp(-np.arange(k) / 6)) + rng.normal(0, 3, k)
    return y

def promo(n=104):
    y = 60 + rng.normal(0, 4, n); promos = [10, 23, 37, 50, 64, 77, 90, 99]
    for p in promos: y[p:p + 2] += [45, 20]
    return y, promos

def intermittent(n=104):
    y = np.zeros(n); hit = rng.random(n) < 0.18
    y[hit] = rng.integers(1, 6, hit.sum()); return y


# ---------- A. no silver bullet ----------
def chart_a():
    models = ["ARIMA", "Chronos-3", "LightGBM", "Croston"]
    rows = [
        ("Seasonal fast mover", seasonal(), 0, [0.08, 0.13, 0.15, 0.31]),
        ("New item, short history", new_item(), 1, [0.42, 0.12, 0.33, 0.38]),
        ("Promotion-driven", promo()[0], 2, [0.29, 0.24, 0.09, 0.35]),
        ("Intermittent spare part", intermittent(), 3, [0.95, 0.71, 0.82, 0.48]),
    ]
    colors = [TEAL, LAVA, NAVY, GREEN]
    fig = plt.figure(figsize=(11.7, 4.6))
    gs = fig.add_gridspec(4, 2, width_ratios=[2.2, 1], hspace=0.55, wspace=0.32)
    H = 13
    for i, (label, y, win, err) in enumerate(rows):
        ax = fig.add_subplot(gs[i, 0]); n = len(y)
        ax.axvspan(n - H, n, color=OAT, zorder=0)
        ax.plot(np.arange(n - H), y[: n - H], color=MUTED, lw=1.3)
        fc = y[n - H:] + rng.normal(0, np.nanstd(y) * 0.05, H)
        if win == 3: fc = np.full(H, np.nanmean(y[y > 0]) * 0.18)
        ax.plot(np.arange(n - H, n), y[n - H:], color=LIGHT, lw=1.3)
        ax.plot(np.arange(n - H, n), fc, color=colors[win], lw=2.6)
        ax.set_xlim(0, n); ax.set_yticks([]); ax.set_xticks([]); ax.spines["bottom"].set_visible(True)
        ax.set_title(label, loc="left", fontsize=13, color=NAVY, fontweight="bold", pad=3)
        bx = fig.add_subplot(gs[i, 1])
        for j, m in enumerate(models):
            best = j == win
            bx.hlines(j, 0, 1, color=GRID, lw=1)
            bx.scatter(err[j], j, s=110 if best else 45, color=colors[win] if best else LIGHT, zorder=3)
            bx.text(-0.03, j, m, ha="right", va="center", fontsize=11,
                    color=NAVY if best else MUTED, fontweight="bold" if best else "normal")
        bx.set_xlim(0, 1); bx.set_ylim(3.6, -0.6); bx.axis("off")
    fig.text(0.98, 0.0, "backtest error →  lower is better", ha="right", fontsize=10, color=MUTED)
    save(fig, "A_no_silver_bullet")


# ---------- B. wall of series ----------
def chart_b():
    n = 60; t = np.arange(n)
    pats = {
        "Seasonal":       (TEAL,  lambda: 50 + 20 * np.sin(2 * np.pi * (t + rng.integers(0, 52)) / 26) + rng.normal(0, 3, n)),
        "Trending":       ("#E0A100", lambda: 20 + rng.uniform(0.5, 1.2) * t + rng.normal(0, 4, n)),
        "Promotions":     (NAVY, lambda: 40 + rng.normal(0, 2, n) + 40 * (rng.random(n) < 0.08)),
        "Intermittent":   (GREEN, lambda: rng.integers(1, 6, n) * (rng.random(n) < 0.2)),
        "New launch":     (LAVA,  lambda: np.where(t < (k := rng.integers(25, 45)), np.nan, 40 * (1 - np.exp(-(t - k) / 4)) + rng.normal(0, 2, n))),
        "End of life":    ("#A0ACBE", lambda: 60 * np.exp(-t / rng.uniform(12, 25)) + rng.normal(0, 2, n)),
        "Level shift":    ("#9B7FC4", lambda: 30 + 25 * (t > rng.integers(15, 45)) + rng.normal(0, 3, n)),
    }
    names = list(pats)
    R, C = 8, 18
    fig = plt.figure(figsize=(11.7, 4.2))
    gs = fig.add_gridspec(R + 1, C, height_ratios=[1] * R + [0.9], wspace=0.18, hspace=0.35)
    for r in range(R):
        for c in range(C):
            name = names[rng.integers(len(names))]; col, gen = pats[name]
            ax = fig.add_subplot(gs[r, c]); ax.plot(t, gen(), color=col, lw=0.9); ax.axis("off")
    lg = fig.add_subplot(gs[R, :]); lg.axis("off")
    for i, name in enumerate(names):
        x = i / len(names)
        lg.plot([x, x + 0.025], [0.3, 0.3], color=pats[name][0], lw=3, transform=lg.transAxes)
        lg.text(x + 0.032, 0.3, name, va="center", fontsize=11, color=NAVY, transform=lg.transAxes)
    save(fig, "B_wall_of_series")


# ---------- C. backtest diagram ----------
def chart_c():
    models = ["ARIMA", "ETS", "LightGBM", "Chronos-3", "Croston"]
    W = 4
    err = np.array([[.14, .12, .15, .13], [.16, .17, .15, .18], [.11, .10, .12, .09],
                    [.13, .14, .11, .12], [.30, .28, .33, .31]])
    fig = plt.figure(figsize=(11.7, 4.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.5, 1], wspace=0.3)
    ax = fig.add_subplot(gs[0])
    xs = np.linspace(0, 12, 241)
    # demand-like series: trend with a level shift, yearly + quarterly seasonality,
    # promo spikes, a stock-out dip and autocorrelated noise
    yr = 2 * np.pi * xs / 4
    sig = (0.45 + 0.04 * xs + 0.10 * (xs > 5.2)
           + 0.20 * np.sin(yr) + 0.08 * np.sin(2 * yr + 1.0) + 0.05 * np.cos(3 * yr))
    ar = np.zeros(xs.size)
    for i in range(1, xs.size): ar[i] = 0.75 * ar[i - 1] + rng.normal(0, 0.035)
    obs = sig + ar
    for p in [1.3, 3.1, 4.6, 6.9, 8.4, 9.6, 11.2]:
        k = int(p * 20); obs[k:k + 3] += [0.32, 0.18, 0.06]
    obs[int(7.6 * 20):int(7.6 * 20) + 5] -= 0.22
    lo, hi = obs.min(), obs.max(); nrm = lambda v: (v - lo) / (hi - lo)
    H = 0.7  # row height used by the line
    for w in range(W):
        y = W - 1 - w; tr_end = 6 + w * 1.5; te_end = tr_end + 1.5; y0 = y - H / 2
        ax.add_patch(plt.Rectangle((0, y0 - 0.05), tr_end, H + 0.1, color=OAT, lw=0, zorder=0))
        ax.add_patch(plt.Rectangle((tr_end, y0 - 0.05), 1.5, H + 0.1, color=LAVA, alpha=0.12, lw=0, zorder=0))
        tr = xs <= te_end; fut = xs >= te_end; te = (xs >= tr_end) & (xs <= te_end)
        ax.plot(xs[tr], y0 + H * nrm(obs[tr]), color=NAVY, lw=1.6)
        ax.plot(xs[fut], y0 + H * nrm(obs[fut]), color=LIGHT, lw=1.2)
        bias = [0.05, -0.04, 0.03, -0.05][w]  # forecasts are smooth and a bit off
        ax.plot(xs[te], y0 + H * nrm(sig[te] + bias), color=LAVA, lw=2.2, ls=(0, (3, 1.5)))
        ax.text(-0.3, y, f"Window {w + 1}", ha="right", va="center", color=NAVY, fontsize=12)
    ax.text(3, W - 0.38, "train", color=MUTED, ha="center", fontsize=11)
    ax.text(6.75, W - 0.38, "test", color=LAVA, ha="center", fontsize=11)
    ax.set_xlim(0, 12.5); ax.set_ylim(-1.15, W - 0.2); ax.axis("off")
    ax.annotate("", xy=(12.4, -0.6), xytext=(0, -0.6), arrowprops=dict(arrowstyle="->", color=MUTED))
    ax.text(12.4, -0.55, "time", color=MUTED, ha="right", va="bottom", fontsize=11)
    from matplotlib.lines import Line2D
    ax.legend([Line2D([], [], color=NAVY, lw=1.6), Line2D([], [], color=LAVA, lw=2.2, ls=(0, (3, 1.5))), Line2D([], [], color=LIGHT, lw=1.2)],
              ["actual", "forecast", "not used yet"], loc="lower left", bbox_to_anchor=(0.0, -0.02), ncol=3, frameon=False, fontsize=11, handlelength=1.8)
    bx = fig.add_subplot(gs[1]); m = err.mean(1); order = np.argsort(m)[::-1]
    cols = [LAVA if i == m.argmin() else LIGHT for i in order]
    bx.barh(range(len(models)), m[order], color=cols, height=0.6)
    for k, i in enumerate(order):
        bx.text(-0.005, k, models[i], ha="right", va="center", fontsize=12,
                color=NAVY if i == m.argmin() else MUTED, fontweight="bold" if i == m.argmin() else "normal")
        bx.text(m[i] + 0.005, k, f"{m[i]:.2f}", va="center", fontsize=11, color=MUTED)
    bx.set_yticks([]); bx.set_xticks([]); bx.spines["bottom"].set_visible(False)
    bx.set_title("Average error across windows", loc="left", color=NAVY, fontsize=13, fontweight="bold")
    bx.text(0, -1.0, "Champion: LightGBM", color=LAVA, fontsize=13, fontweight="bold")
    save(fig, "C_backtest")


# ---------- D. winner changes over time ----------
def chart_d():
    n = 156; t = np.arange(n)
    y = 80 + 18 * np.sin(2 * np.pi * t / 52) + rng.normal(0, 4, n)
    y[60:] += np.where((t[60:] % 9) < 2, 35, 0)       # promotions start
    y[110:] = y[110:] * 0.6 + 25 + rng.normal(0, 6, n - 110)  # regime shift
    eras = [(0, 60, "ETS", TEAL), (60, 110, "LightGBM", NAVY), (110, n, "Chronos-3", LAVA)]
    fig, ax = plt.subplots(figsize=(11.7, 3.8))
    for a, b, name, c in eras:
        ax.axvspan(a, b, color=c, alpha=0.08, lw=0)
        ax.plot(t[a:b], y[a:b], color=c, lw=1.6)
        ax.text((a + b) / 2, y.max() + 12, name, ha="center", color=c, fontsize=15, fontweight="bold")
    for x, txt in [(60, "Promotions start"), (110, "Demand shift")]:
        ax.axvline(x, color=MUTED, ls=":", lw=1)
        ax.text(x + 1.5, y.min() - 6, txt, color=MUTED, fontsize=11)
    ax.set_ylim(y.min() - 12, y.max() + 22); ax.set_yticks([])
    ax.set_xticks([0, 52, 104, 156], ["Year 1", "Year 2", "Year 3", ""])
    save(fig, "D_winner_changes")


# ---------- E. share of series won ----------
def chart_e():
    fam = ["LightGBM", "Chronos-3", "ARIMA", "ETS", "N-HiTS", "Croston", "TimesFM", "Theta", "Other"]
    share = np.array([0.21, 0.18, 0.14, 0.11, 0.09, 0.08, 0.07, 0.05, 0.07])
    o = [8] + list(np.argsort(share[:8]))
    fig, ax = plt.subplots(figsize=(11.7, 4.2))
    ax.barh(np.arange(len(fam)), share[o], color=[LAVA if fam[i] != "Other" else LIGHT for i in o], height=0.62)
    for k, i in enumerate(o):
        ax.text(share[i] + 0.004, k, f"{share[i]:.0%}", va="center", color=NAVY, fontsize=12)
    ax.set_yticks(range(len(fam)), [fam[i] for i in o], fontsize=13, color=NAVY)
    ax.tick_params(left=False); ax.set_xticks([]); ax.spines["bottom"].set_visible(False)
    ax.set_title("Share of 10,000 series where each model is the champion",
                 loc="left", color=MUTED, fontsize=13)
    save(fig, "E_share_of_wins")


# ---------- F. intervals + hierarchy ----------
def chart_f():
    fig = plt.figure(figsize=(11.7, 4.2))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.7, 1], wspace=0.15)
    ax = fig.add_subplot(gs[0]); n, H = 80, 16
    y = seasonal(n + H); t = np.arange(n + H)
    fc = y[n:] + rng.normal(0, 2, H); s = np.linspace(5, 11, H)
    ax.fill_between(t[n:], fc - 1.96 * s, fc + 1.96 * s, color=LAVA, alpha=0.12, lw=0, label="95%")
    ax.fill_between(t[n:], fc - 1.28 * s, fc + 1.28 * s, color=LAVA, alpha=0.25, lw=0, label="80%")
    ax.plot(t[:n], y[:n], color=MUTED, lw=1.4); ax.plot(t[n:], fc, color=LAVA, lw=2.4)
    ax.axvline(n, color=LIGHT, lw=1, ls=":")
    ax.set_yticks([]); ax.set_xticks([])
    ax.legend(frameon=False, loc="upper left", fontsize=11)
    ax.set_title("Forecast with calibrated ranges", loc="left", color=NAVY, fontweight="bold")
    bx = fig.add_subplot(gs[1]); bx.axis("off"); bx.set_xlim(0, 1); bx.set_ylim(0, 1)
    nodes = {"Total": (0.5, 0.85), "North": (0.25, 0.5), "South": (0.75, 0.5),
             "S1": (0.1, 0.15), "S2": (0.4, 0.15), "S3": (0.6, 0.15), "S4": (0.9, 0.15)}
    vals = {"S1": 120, "S2": 80, "S3": 95, "S4": 105}
    vals["North"] = vals["S1"] + vals["S2"]; vals["South"] = vals["S3"] + vals["S4"]
    vals["Total"] = vals["North"] + vals["South"]
    for p, cs in [("Total", ["North", "South"]), ("North", ["S1", "S2"]), ("South", ["S3", "S4"])]:
        for c in cs:
            bx.plot([nodes[p][0], nodes[c][0]], [nodes[p][1] - 0.07, nodes[c][1] + 0.07], color=LIGHT, lw=1.2)
    for k, (x, yy) in nodes.items():
        col = NAVY if k == "Total" else (TEAL if k in ("North", "South") else MUTED)
        bx.text(x, yy, f"{k}\n{vals[k]}", ha="center", va="center", color="white", fontsize=11,
                fontweight="bold", bbox=dict(boxstyle="round,pad=0.45", fc=col, ec="none"))
    bx.set_title("Store → region → total, always adds up", loc="left", color=NAVY, fontweight="bold")
    save(fig, "F_intervals_hierarchy")


# ---------- G. accuracy vs one-size-fits-all ----------
def chart_g():
    n = np.array([10, 100, 1_000, 10_000, 100_000])
    single = np.array([0.22, 0.26, 0.30, 0.33, 0.35])
    champ = np.array([0.19, 0.20, 0.21, 0.215, 0.22])
    fig, ax = plt.subplots(figsize=(11.7, 3.9))
    ax.plot(n, single, color=LIGHT, lw=3, marker="o", ms=8)
    ax.plot(n, champ, color=LAVA, lw=3, marker="o", ms=8)
    ax.fill_between(n, champ, single, color=LAVA, alpha=0.08)
    ax.text(n[-1] * 1.25, single[-1], "One model for all", va="center", color=MUTED, fontsize=13)
    ax.text(n[-1] * 1.25, champ[-1], "Champion per series", va="center", color=LAVA, fontsize=13, fontweight="bold")
    ax.set_xscale("log"); ax.set_xlim(7, 1e6); ax.minorticks_off()
    ax.set_xticks(n, ["10", "100", "1K", "10K", "100K"]); ax.set_xlabel("Number of series")
    ax.set_ylabel("Forecast error (WAPE)"); ax.set_ylim(0.1, 0.4)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.grid(axis="y", color=GRID); ax.spines["left"].set_visible(False)
    save(fig, "G_accuracy_gap")


# ---------- H. coverage calibration ----------
def chart_h():
    nominal = np.array([0.5, 0.6, 0.7, 0.8, 0.9, 0.95])
    raw = nominal - np.array([0.12, 0.14, 0.15, 0.16, 0.14, 0.11])
    cal = nominal + rng.normal(0, 0.008, len(nominal))
    fig, ax = plt.subplots(figsize=(6.5, 4.4))
    ax.plot([0.45, 1], [0.45, 1], color=LIGHT, ls="--", lw=1.2)
    ax.plot(nominal, raw, color=MUTED, marker="o", lw=2, label="Before calibration")
    ax.plot(nominal, cal, color=LAVA, marker="o", lw=2.6, label="After conformal calibration")
    ax.set_xlabel("Target coverage"); ax.set_ylabel("Actual coverage")
    pf = matplotlib.ticker.PercentFormatter(1.0, decimals=0)
    ax.xaxis.set_major_formatter(pf); ax.yaxis.set_major_formatter(pf)
    ax.set_xlim(0.45, 1); ax.set_ylim(0.3, 1); ax.grid(color=GRID); ax.spines["left"].set_visible(False)
    ax.legend(frameon=False, loc="upper left", fontsize=11)
    save(fig, "H_coverage")


if __name__ == "__main__":
    for f in [chart_a, chart_b, chart_c, chart_d, chart_e, chart_f, chart_g, chart_h]:
        f(); print("ok", f.__name__)
