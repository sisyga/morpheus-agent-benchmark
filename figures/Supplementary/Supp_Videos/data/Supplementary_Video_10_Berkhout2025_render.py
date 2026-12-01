"""Supplementary Video 10 from a rerun of Berkhout's scored model.xml with only the Gnuplotter time-step changed
(3000 -> 60 MCS; Supplementary_Video_10_Berkhout2025_model.xml, Morpheus 2.4.1, --num-threads 1, RandomSeed 42).

Each frame is the cell-fate sub-plot of the Gnuplotter output, cropped exactly as panel b of Supplementary Fig. 10
(config.FRAME_CROP_PX, so the colours are the run's own), enlarged 4x without interpolation and stamped with the
time in hours (240 MCS per hour); the frames are joined with ffmpeg (libx264, CRF 18, yuv420p).

Usage: python Supplementary_Video_10_Berkhout2025_render.py <rerun output folder> <out.mp4> [fps]
"""
import glob
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import config  # noqa: E402

KEY, SCALE, MCS_PER_H = "10_Berkhout2025", 4, 240.0


def font(size):
    for name in ("Arial.ttf", "arial.ttf", "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def main():
    run, mp4 = sys.argv[1], sys.argv[2]
    fps = int(sys.argv[3]) if len(sys.argv) > 3 else 15
    x0, x1, y0, y1 = config.FRAME_CROP_PX[KEY]
    plots = sorted(glob.glob(os.path.join(run, "plot_*.png")), key=lambda p: float(re.search(r"plot_([0-9.]+)\.png", p).group(1)))
    f = font(13 * SCALE // 2)
    with tempfile.TemporaryDirectory() as tmp:
        for i, p in enumerate(plots):
            t = float(re.search(r"plot_([0-9.]+)\.png", p).group(1))
            im = Image.open(p).convert("RGB").crop((x0, y0, x1, y1))
            im = im.resize((im.width * SCALE, im.height * SCALE), Image.NEAREST)
            d = ImageDraw.Draw(im)
            d.text((8, 6), f"{t / MCS_PER_H:.1f} h", fill="black", font=f)
            im.save(os.path.join(tmp, f"frame_{i:04d}.png"))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-i", os.path.join(tmp, "frame_%04d.png"),
                        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4], check=True)
    print(f"{mp4}: {len(plots)} frames at {fps} fps")


if __name__ == "__main__":
    main()
