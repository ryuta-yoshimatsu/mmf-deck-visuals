"""Monoline icons for the 'Every plan starts with a forecast' tiles (slide 2).
Style: uniform stroke, square caps, rounded frames, open paths, small circle nodes."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Arc, Polygon
from pathlib import Path

NAVY = "#1B3139"; LW = 8.6  # ~2% of icon size
OUT = Path(__file__).parent / "img" / "icons"; OUT.mkdir(parents=True, exist_ok=True)

def canvas():
    fig = plt.figure(figsize=(6, 6), dpi=100); ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off"); ax.set_aspect("equal")
    return fig, ax

def line(ax, pts, **k):
    x, y = zip(*pts)
    ax.plot(x, y, color=NAVY, lw=LW, solid_capstyle="projecting", solid_joinstyle="miter", **k)

def circ(ax, c, r):
    ax.add_patch(Circle(c, r, fill=False, ec=NAVY, lw=LW))

def rbox(ax, x, y, w, h, r=3):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fill=False, ec=NAVY, lw=LW))

def save(fig, name):
    fig.savefig(OUT / f"{name}.png", transparent=True); plt.close(fig); print("ok", name)

def demand():  # shopping bag with rising trend
    fig, ax = canvas()
    line(ax, [(22, 72), (18, 16), (82, 16), (78, 72), (22, 72)])
    ax.add_patch(Arc((50, 72), 28, 30, theta1=0, theta2=180, ec=NAVY, lw=LW))
    line(ax, [(30, 30), (44, 44), (54, 36), (70, 54)]); line(ax, [(60, 54), (70, 54), (70, 44)])
    save(fig, "demand")

def production():  # factory with chimney + gear dot
    fig, ax = canvas()
    line(ax, [(14, 16), (14, 58), (34, 46), (34, 58), (54, 46), (54, 58), (66, 50), (66, 84), (78, 84), (78, 50), (86, 46), (86, 16), (14, 16)])
    for x in (28, 48, 68): line(ax, [(x, 28), (x + 8, 28)])
    save(fig, "production")

def patients():  # heart with pulse line
    fig, ax = canvas()
    t = np.linspace(0, 2*np.pi, 300); x = 16*np.sin(t)**3; y = 13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)
    m = ~((t > 1.35) & (t < 1.75))  # gap on right side for pulse
    xs, ys = 50 + 2.3*x, 50 + 2.3*y
    ax.plot(xs[t <= 1.35], ys[t <= 1.35], color=NAVY, lw=LW, solid_capstyle="projecting")
    ax.plot(xs[t >= 1.75], ys[t >= 1.75], color=NAVY, lw=LW, solid_capstyle="projecting")
    line(ax, [(6, 54), (30, 54), (38, 68), (48, 36), (56, 60), (62, 54), (92, 54)])
    save(fig, "patients")

def energy():  # lightning bolt in open circle
    fig, ax = canvas()
    ax.add_patch(Arc((50, 50), 80, 80, theta1=110, theta2=430-40, ec=NAVY, lw=LW))
    line(ax, [(56, 80), (36, 46), (52, 46), (44, 20), (66, 56), (50, 56), (56, 80)])
    circ(ax, (80, 76), 4)
    save(fig, "energy")

def mobility():  # truck
    fig, ax = canvas()
    line(ax, [(12, 30), (12, 72), (60, 72), (60, 30)]); line(ax, [(60, 60), (76, 60), (88, 44), (88, 30), (84, 30)])
    line(ax, [(40, 30), (64, 30)]); line(ax, [(12, 30), (20, 30)])
    circ(ax, (30, 28), 8); circ(ax, (74, 28), 8)
    line(ax, [(66, 54), (66, 44), (80, 44)])
    save(fig, "mobility")

def finance():  # banknote with coin + inflow arrow
    fig, ax = canvas()
    rbox(ax, 10, 22, 80, 44, r=6)
    circ(ax, (50, 44), 11)
    circ(ax, (24, 44), 2.5); circ(ax, (76, 44), 2.5)
    line(ax, [(30, 80), (70, 80)]); line(ax, [(62, 88), (70, 80), (62, 72)])
    save(fig, "finance")

if __name__ == "__main__":
    for f in (demand, production, patients, energy, mobility, finance): f()
