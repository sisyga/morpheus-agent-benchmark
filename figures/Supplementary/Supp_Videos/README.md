# Supplementary Videos 1-15

One simulation movie of the shown model of every study (the run of Supplementary Fig. N is the model of
Supplementary Video N). Each movie reruns the scored `model.xml` of that run with denser image output and joins the
frames into an H.264 MP4 (yuv420p). The movies are kept as made (sizes 640 x 480 to 1600 x 900 pixels, not 16:9).

## Build

```bash
python figures/Supplementary/Supp_Videos/build.py
```

writes `build/Supplementary_Videos.zip` (the MP4s as submitted) and `build/video_legends.md`; `build_supplement.py`
also puts the legends into the supplementary PDF. Legends, frame counts and frame rates: `../engine/supp_videos.py`
(`VIDEOS`).

## Contents of `data/`

- `Supplementary_Video_NN_<Paper><year>.mp4`: the movie.
- `Supplementary_Video_NN_<Paper><year>_model.xml`: the model that made the frames. Each differs from the scored
  `model.xml` of its figure folder only in its `Analysis` section: the Gnuplotter (Scheel: the Logger plot) writes a
  frame at every movie step, some plots and loggers are changed or removed, and Atwell's `SaveInterval` writes a
  lattice checkpoint every 0.25 h. Thapa's movie model also lacks a function that only its logger read. Berkhout's
  differs only in the Gnuplotter time-step (60 instead of 3000 MCS); its frames at the run's own output times are
  byte-identical to the run's. The TIFFReader paths of Mu and Luque point to the inputs in
  `../Supp_Fig_08_Mu2024/data/` and `../Supp_Fig_09_Luque2023/data/` (comment at the top of each file); run
  `morpheus -f <file>` in this folder.
- `Supplementary_Video_10_Berkhout2025_render.py`: makes Berkhout's movie from the rerun's Gnuplotter PNGs (Morpheus
  2.4.1, `--num-threads 1`): the cell-fate sub-plot cropped as panel b of Supplementary Fig. 10, enlarged 4x, with
  the time in hours.
- `Supplementary_Video_04_Atwell2025_render.py`: renders Atwell's movie from the checkpoints of that rerun with the
  functions of `../Supp_Fig_04_Atwell2015/atwell_3d.py` (as panel b of Supplementary Fig. 4) and joins the frames
  with ffmpeg (libx264, CRF 18). The rerun's checkpoints are not included.

To remake a movie, run the movie's model with Morpheus 2.4.1 in this folder and join the Gnuplotter PNGs at the
frame rate in `VIDEOS`, e.g. `ffmpeg -framerate 10 -pattern_type glob -i 'plot_*.png' -c:v libx264 -crf 18 -pix_fmt
yuv420p movie.mp4`. All models except Thapa's and Scheel's fix their `RandomSeed` (Scheel's PDE model is deterministic); frames can
still differ in detail with another Morpheus version or thread count.
