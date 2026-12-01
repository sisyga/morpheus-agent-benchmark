"""Supplementary Videos 1-15: one simulation movie of the shown model of every study, from
figures/Supplementary/Supp_Videos/data/. build() zips them (Supplementary_Videos.zip, the MP4s as submitted) and
returns the LaTeX of their legends for the supplementary PDF.

Each movie was made by rerunning the scored model.xml of the shown run with denser image output (the movie's
model.xml, next to the MP4, differs from the scored one only in its Analysis section, i.e. output, unless VIDEOS
says otherwise) and joining the frames into an H.264 MP4 at the frame rate given below. The movies are kept as
made: their aspect ratios differ from 16:9 and the video platform pads them.
"""
import os
import zipfile

import config
import legend

VIDEO_DIR = os.path.join(config.SUPP, "Supp_Videos", "data")
ZIP_NAME = "Supplementary_Videos.zip"

# key: (what the frames show, time span and interval, frames, frames per second)
VIDEOS = {
    "01_Szabo2010": ("Left, cells colored by identity; right, cells colored by polarity direction, with arrows "
                     "along the polarity vector.", "0–1440 MCS (0–24 h; 1 MCS = 1 min), a frame every 10 MCS", 145, 12),
    "02_Thapa2024": ("Cells colored by cell type.", "0–120 h, a frame every hour", 121, 10),
    "03_Carpenter2024": ("Colony growth from a single cell; cells colored, from left to right, by their area growth "
                         "relative to G₀, by cell-cycle state (G1, S–G2–M, apoptosis) and by their area relative to "
                         "the size threshold A<sub>S</sub>.", "from 0 MCS, a frame every 45 MCS (τ₀ = 225 MCS)", 168, 14),
    "04_Atwell2025": ("3D renders of the gonad, rendered as in Supplementary Fig. 4b, with germ cells colored by "
                      "class and the distal tip cell drawn as a sphere.",
                      "18.5–53.25 h post-hatching, a frame every 0.25 h (lattice checkpoints of a rerun)", 140, 12),
    "05_Berkemeier2023": ("Delta activity of every cell.", "0–100 τ<sub>N</sub>, a frame every τ<sub>N</sub>", 101, 10),
    "06_Herron2022": ("Active GTPase concentration u on the cell surface.", "0–40 s, a frame every 0.5 s", 81, 10),
    "07_Scheel2021": ("Profiles of the six model variables along the fragment.",
                      "0–10 model time units, a frame every 0.1", 101, 10),
    "08_Mu2024": ("Cells colored by cell type in a slice through the germinal center (z = 5 µm).",
                  "0–400 h, a frame every 2 h", 201, 20),
    "09_Luque2023": ("Left to right: hepatocytes (pink) and cancer cells (blue), the oxygen field and the active "
                     "portal oxygen sources.", "0–60 days, a frame every day", 61, 5),
    "10_Berkhout2025": ("Cells colored by tissue.", "0–12,000 MCS (0–50 h), a frame every 60 MCS", 201, 15),
    "11_Anlas2024": ("Cells colored by Bra/T, Sox2 and N-cadherin expression (left to right).",
                     "0–72 h, a frame every hour", 73, 8),
    "12_Malkmus2025": ("The six fields of the gene regulatory network: Sfrp2, WNT2, β-catenin, BMP2, SULF1 and Sox9.",
                       "0–36 h, a frame every 0.5 h", 73, 8),
    "13_Mole2026": ("Cells colored by cell type.", "0–72 h, a frame every hour", 73, 6),
    "14_Otsuki2025": ("Hand2 per cell, the Shh field and the stable Hand2 memory (top to bottom).",
                      "0–39 days, a frame every 0.5 days", 79, 8),
    "15_Reza2025": ("Cells colored by initial lineage (Z1, Z3, lumen), intermediate state, GST and GS capacity and "
                    "glutamine production.", "0–8640 MCS (days 1–7; 1 MCS = 2 min), a frame every 60 MCS", 145, 15),
}
# movies whose model differs from the scored one in more than output (said in the legend)
MODEL_CHANGES = {
    "10_Berkhout2025": ("The movie's model differs from the scored model.xml in the CPM surface energy "
                        "(ShapeSurface scaling \"norm\" instead of \"compat-cc3d\")."),
}


def files(n, key):
    """(movie, its model.xml) in VIDEO_DIR."""
    base = os.path.join(VIDEO_DIR, f"Supplementary_Video_{key}")  # key starts with the number
    return base + ".mp4", base + "_model.xml"


def legend_md(n, key, sep=" |"):
    """Legend of one video, in the legend markup (legend.py); sep follows the number ("." in the PDF, as the
    figure and table legends there)."""
    import build_all
    title = build_all.panel_module(key).LEGEND["title"]
    shows, span, frames, fps = VIDEOS[key]
    text = (f"Simulation of the model of Supplementary Fig. {n}, built by {config.MODEL_NAME}, rerun with denser "
            f"image output. {shows} Time {span}; {frames} frames at {fps} frames per second.")
    if key in MODEL_CHANGES:
        text += " " + MODEL_CHANGES[key]
    return f"**Supplementary Video {n}{sep} {title}** {text}"


def legends_tex(keys):
    n_of = {k: i for i, k in enumerate(config.RUNS, start=1)}
    parts = [r"\section*{Supplementary Videos}",
             legend._tex("Each video is a separate MP4 file (H.264) in Supplementary_Videos.zip. The movie's "
                         "model.xml is the scored model.xml of the run shown in the Supplementary Figure with only "
                         "its output settings changed, unless stated otherwise; both are in the repository "
                         "(figures/Supplementary/Supp_Videos).") + r"\par"]
    for k in keys:
        parts.append(r"\medskip\noindent{\small " + legend._tex(legend_md(n_of[k], k, ".")) + r"\par}")
    return "\n".join(parts + [""])


def build(out, keys):
    """Zip the videos of keys into <out>/ZIP_NAME; returns (legend LaTeX, notes for the log)."""
    n_of = {k: i for i, k in enumerate(config.RUNS, start=1)}
    have = [k for k in keys if os.path.exists(files(n_of[k], k)[0])]
    log = [f"Supplementary Video missing: {files(n_of[k], k)[0]}" for k in keys if k not in have]
    if not have:
        return None, log + ["Supplementary Videos skipped: none found"]
    with zipfile.ZipFile(os.path.join(out, ZIP_NAME), "w", zipfile.ZIP_STORED) as z:  # MP4s do not compress
        for k in have:
            mp4 = files(n_of[k], k)[0]
            z.write(mp4, os.path.basename(mp4))
    with open(os.path.join(out, "video_legends.md"), "w", encoding="utf-8") as f:
        f.write("# Legends: Supplementary Videos\n\n" + "\n\n".join(legend_md(n_of[k], k) for k in have) + "\n")
    return legends_tex(have), log + [f"Supplementary Videos: {os.path.join(out, ZIP_NAME)} ({len(have)} videos)"]
