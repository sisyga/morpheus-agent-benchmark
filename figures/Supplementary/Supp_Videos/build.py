"""Build Supplementary Videos 1-15 into build/ here (or --out <folder>): Supplementary_Videos.zip (the MP4s in
data/, as submitted) and video_legends.md.

Usage (repository root): python figures/Supplementary/Supp_Videos/build.py [--out <folder>]
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import config  # noqa: E402
import supp_videos  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--out", default=os.path.join(HERE, "build"))
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
_, log = supp_videos.build(a.out, list(config.RUNS))
print("\n".join(log))
