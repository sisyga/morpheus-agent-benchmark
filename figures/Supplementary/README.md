# Supplementary information

One folder per item. Each holds a `README.md`, a `build.py` that rebuilds it into `build/` in that folder, and
everything the item needs except the shared code in `engine/` and the paper PDFs in `benchmark_papers/`.

| Item | Folder |
| --- | --- |
| Supplementary Note 1, agent prompt | [`Supp_Note_1/`](Supp_Note_1/) |
| Supplementary Table 1, scoring criteria and weights | [`Supp_Table_1/`](Supp_Table_1/) |
| Supplementary Fig. 1, Szabó et al. (2010) | [`Supp_Fig_01_Szabo2010/`](Supp_Fig_01_Szabo2010/) |
| Supplementary Fig. 2, Thapa et al. (2024) | [`Supp_Fig_02_Thapa2024/`](Supp_Fig_02_Thapa2024/) |
| Supplementary Fig. 3, Carpenter et al. (2024) | [`Supp_Fig_03_Carpenter2024/`](Supp_Fig_03_Carpenter2024/) |
| Supplementary Fig. 4, Atwell et al. (2015) | [`Supp_Fig_04_Atwell2015/`](Supp_Fig_04_Atwell2015/) |
| Supplementary Fig. 5, Berkemeier et al. (2023) | [`Supp_Fig_05_Berkemeier2023/`](Supp_Fig_05_Berkemeier2023/) |
| Supplementary Fig. 6, Herron et al. (2022) | [`Supp_Fig_06_Herron2022/`](Supp_Fig_06_Herron2022/) |
| Supplementary Fig. 7, Scheel et al. (2021) | [`Supp_Fig_07_Scheel2021/`](Supp_Fig_07_Scheel2021/) |
| Supplementary Fig. 8, Mu et al. (2024) | [`Supp_Fig_08_Mu2024/`](Supp_Fig_08_Mu2024/) |
| Supplementary Fig. 9, Luque et al. (2023) | [`Supp_Fig_09_Luque2023/`](Supp_Fig_09_Luque2023/) |
| Supplementary Fig. 10, Berkhout et al. (2025) | [`Supp_Fig_10_Berkhout2025/`](Supp_Fig_10_Berkhout2025/) |
| Supplementary Fig. 11, Anlaş et al. (2024) | [`Supp_Fig_11_Anlas2024/`](Supp_Fig_11_Anlas2024/) |
| Supplementary Fig. 12, Malkmus et al. (2025) | [`Supp_Fig_12_Malkmus2025/`](Supp_Fig_12_Malkmus2025/) |
| Supplementary Fig. 13, Molè et al. (2026) | [`Supp_Fig_13_Mole2026/`](Supp_Fig_13_Mole2026/) |
| Supplementary Fig. 14, Otsuki et al. (2025) | [`Supp_Fig_14_Otsuki2025/`](Supp_Fig_14_Otsuki2025/) |
| Supplementary Fig. 15, Al Reza et al. (2025) | [`Supp_Fig_15_AlReza2025/`](Supp_Fig_15_AlReza2025/) |
| Supplementary Videos 1-15, one simulation movie per study | [`Supp_Videos/`](Supp_Videos/) |
| Supplementary Data, the 15 shown `model.xml` | `data/<run>/attempts/attempt_001/model.xml` in each figure folder; zipped by `build_supplement.py` into `Supplementary_Data.zip`, with the TIFF inputs of Mu and Luque next to their models (TIFFReader paths changed to the bare file names) |

## Build everything

```bash
uv venv ~/.venvs/morpheus_supp_figs --python 3.12
uv pip install --python ~/.venvs/morpheus_supp_figs -r figures/Supplementary/engine/requirements.txt
~/.venvs/morpheus_supp_figs/bin/python figures/Supplementary/build_supplement.py --out <new folder>
```

(On Windows the interpreter is `~/.venvs/morpheus_supp_figs/Scripts/python.exe`.)

This writes every figure, Supplementary Table 1 (`Supplementary_Table_1.xlsx` and `.csv`), the Supplementary
Videos (`Supplementary_Videos.zip`), Supplementary Data (`Supplementary_Data.zip`: each shown `model.xml` with the TIFF files it reads next to it) and `Supplementary_Information.pdf`, all legends
(`captions.md`) and a style check against the Nature figure guide. The PDF follows the journal's order: the
figures with their legends, then the legends of Supplementary Table 1 (a data file, as it has more than 50 rows)
and of the videos, then Supplementary Note 1.
`--from-scratch` also regenerates every model graph from its `model.xml` with the Morpheus CLI.

Tools used for the published supplement: Ubuntu 26.04, Python 3.12 with the packages pinned in
`engine/requirements.txt`, Graphviz 14.1.2 (`dot` on `PATH`), Morpheus 2.4.1 (only for `--from-scratch`), Arial
and TeX Live 2025 with revtex4-2 for the PDF. Two builds with these tools give the same figures pixel for pixel;
another Graphviz version can lay out the model graphs differently (Graphviz 16.1 cannot lay out the reduced graph
of Berkhout's model), and other systems may differ slightly in fonts and anti-aliasing.

## Text fixes

```bash
~/.venvs/morpheus_supp_figs/bin/python figures/Supplementary/engine/update_text.py --from <existing build> --out <new folder>
```

makes a new supplement folder from an existing build in about a minute, without redrawing a figure or rendering a
movie: it rewrites the figure legends (from the `LEGEND` of each `panel.py` and the `legend_fields.json` the build
saved next to each figure), Supplementary Table 1 and its legend, the video legends (`engine/supp_videos.py`),
Supplementary Note 1 and the PDF, and zips the videos again from `Supp_Videos/data/`. Changes to a figure, a model
graph or the technical notes need a full build.

## Data

Each figure's `data/` holds only the files of the shown benchmark run that the figure reads; `DATA_MANIFEST.csv`
lists every file with its SHA-256. Four kinds of file differ from the run, and the manifest gives both checksums:

- `figure_data/*.csv` in a run's attempt folder: small tables that `panel.py` computes from a large output that is
  not included (Szabo's 131 MB track log, Mu's 40 MB TIFF stack and 22 MB cell log, Otsuki's 11 MB field log);
- Atwell's Morpheus checkpoints, renamed `checkpoint_<time>.xml.gz` and without their field data (the 3D renders
  read only the cell nodes);
- `Supp_Table_1/data/biological_scores/<scorer>/README.md`, which stands in for the scorer folder whose name
  carries the hash of the criteria file.
- the `model.xml` files of Mu and Luque, whose `TIFFReader` paths are changed (see below).

Four shown models refer to files on the machine that ran the benchmark. Thapa and Berkemeier call an analysis
script of the agent at the end of the simulation; it is not included, and Morpheus only reports that the command
failed. Mu and Luque read TIFF inputs that the agent generated (initial chemokine and oxygen fields), included in
`data/<run>/agent_workspace/assets/`. In the run, their `TIFFReader` paths pointed to the benchmark machine; here
they are relative paths to those files, and a comment at the top of each `model.xml` gives the original path.
Morpheus resolves relative paths against its working directory, so run `morpheus -f model.xml` in the attempt
folder. The complete run outputs (agent transcripts, workspaces, all logs) of the eleven CC BY papers are on Zenodo,
[doi:10.5281/zenodo.24535542](https://doi.org/10.5281/zenodo.24535542); those of the other four papers are available on request.

`engine/` holds the shared code (layout, legends, model graphs, the LaTeX document); its `README.md` documents
every input and option.
