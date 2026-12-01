"""Movie of the agent's Atwell et al. (2015) gonad model in the 3D style of Supp. Fig. 4b.

Uses the rendering functions of figures/Supplementary/Supp_Fig_04_Atwell2015/atwell_3d.py unchanged
(smoothed per-cell surfaces from the raw lattice states in the Morpheus checkpoints, orthographic view
onto the plane of the U as in Atwell Fig. 3, class colours of the main figures, DTC as a teal sphere),
for a rerun of the same model.xml whose only change is a denser <SaveInterval> (one checkpoint every
0.25 h). One camera for all frames; each frame gets a time stamp and the colour key.

Usage: python atwell_3d_movie.py <atwell_3d.py dir> <run_dir> <out_dir> [t_max] [fps]
"""
import glob
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, sys.argv[1])
import atwell_3d as A  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

run, out = sys.argv[2], sys.argv[3]
t_max = float(sys.argv[4]) if len(sys.argv) > 4 else np.inf
fps = int(sys.argv[5]) if len(sys.argv) > 5 else 12
os.makedirs(f"{out}/render", exist_ok=True)
os.makedirs(f"{out}/frames", exist_ok=True)

model = ET.parse(f"{run}/model.xml").getroot()
shape = A.lattice_size(model)
states = pd.read_csv(f"{run}/cell_states.csv", sep="\t")
counts = pd.read_csv(f"{run}/cell_counts.csv")
ckpts = []
for f in glob.glob(f"{run}/*.xml.gz"):
    t = float(re.search(r"([0-9.]+)\.xml\.gz$", f).group(1))
    if t <= t_max + 1e-6:
        ckpts.append((t, f))
ckpts.sort()
t0 = float(states.time_hph.min())
frames = [(t0, None)] + ckpts
print(f"{len(frames)} frames, {t0} .. {frames[-1][0]} hph")


def lattice(f):
    return A.initial_lattice(model, shape) if f is None else A.checkpoint_lattice(f, shape)


# common camera: bounds over the union of all lattices and DTC spheres (first pass)
occ = np.zeros(shape, bool)
lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
for t, f in frames:
    lab = lattice(f)
    occ |= lab > 0
    c, r = A.dtc_position(counts, t, lab)
    lo, hi = np.minimum(lo, c - r), np.maximum(hi, c + r)
idx = np.argwhere(occ)
lo = np.minimum(idx.min(0), lo) - 2
hi = np.maximum(idx.max(0), hi) + 2
bounds = (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
print("bounds", np.round(bounds, 1))

# key labels as in the Supp. Fig. 4b legend
LABELS = ["Proliferative + meiotic S", "Meiotic prophase", "Spermatogenic", "Sperm", "Oogenic", "Distal tip cell"]
legend = [Patch(color=c, label=l) for (c, _), l in zip([*A.COLOURS.values(), A.DTC_COLOUR], LABELS)]
for k, (t, f) in enumerate(frames):
    png = f"{out}/frames/frame_{k:04d}.png"
    if os.path.exists(png):
        continue
    lab = lattice(f)
    colours, _ = A.colour_map(states, t)
    _, pts = A.to_image(lab, colours)
    raw = f"{out}/render/atwell_3d_{t:06.2f}hph.png"
    A.render(A.cell_surfaces(pts, colours), raw, bounds, A.small_cell_markers(lab, colours),
             A.dtc_position(counts, t, lab))
    im = plt.imread(raw)
    h, w = im.shape[:2]
    W = 1600  # output width in px; image keeps its aspect, strips above (time) and below (key)
    top, bot = 70, 70
    H = int(round(W * h / w)) + top + bot
    H += H % 2
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes([0, bot / H, 1, 1 - (top + bot) / H])
    ax.imshow(im)
    ax.axis("off")
    n = len(np.unique(lab)) - 1
    fig.text(0.015, 1 - 0.5 * top / H, f"{t:5.1f} hph", fontsize=22, va="center", ha="left",
             family="DejaVu Sans Mono")
    fig.text(0.985, 1 - 0.5 * top / H, f"{n} germ cells", fontsize=18, va="center", ha="right")
    fig.legend(handles=legend, loc="center", bbox_to_anchor=(0.5, 0.5 * bot / H), ncol=6, frameon=False,
               fontsize=14)
    fig.savefig(png, facecolor="white")
    plt.close(fig)
    print(f"{k + 1}/{len(frames)}  {t:.2f} hph  {n} cells", flush=True)

mp4 = f"{out}/atwell_3d_movie.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-i", f"{out}/frames/frame_%04d.png",
                "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4],
               check=True)
print("movie ->", mp4)
