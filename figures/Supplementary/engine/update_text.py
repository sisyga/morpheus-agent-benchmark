"""Text fixes without a full build: make a new supplement folder from an existing one, with the figures as they are
and every text rewritten from the repository.

    python figures/Supplementary/engine/update_text.py --from <existing build> --out <new folder> [--runs <benchmark dir>]

Copies the existing build (a full build of build_all.py, all 15 figures) except its intermediate folder, the LaTeX
auxiliary files and the videos zip, then rewrites from the current repository: each figure's legend (caption.md,
caption.tex) from its legend_fields.json and the LEGEND of its panel.py, captions.md, Supplementary Table 1
(.xlsx/.csv and its legend), the video legends (supp_videos.py) and Supplementary_Videos.zip (zipped again from
Supp_Videos/data, nothing is rendered), Supplementary Note 1, and Supplementary_Figures.tex/.pdf. The figures,
the model graphs, technical_notes.md, sources.csv, best_models.csv and style_check.md are kept from the existing
build (they only change with a full build), and README.md records the update. Takes about a minute.
"""
import argparse
import datetime
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_all  # noqa: E402
import config  # noqa: E402
import consistency  # noqa: E402
import supp_document  # noqa: E402
import supp_videos  # noqa: E402
import sync_bib  # noqa: E402

# made again by update_text (or by latexmk); not copied
SKIP_DIRS = {"_intermediate"}
OLD_TEX_NAME = "Supplementary_Information"  # the combined PDF of builds before the rename; not copied
SKIP_EXT = (".aux", ".bbl", ".blg", ".fdb_latexmk", ".fls", ".log", ".out", ".synctex.gz")


def rename_old(out, keys):
    """A build made before the published names (config.name) has its study folders and files named by the key
    (04_Atwell2025/04_Atwell2025.svg); rename them."""
    for key in keys:
        old, new = os.path.join(out, key), os.path.join(out, config.name(key))
        if key == config.name(key) or not os.path.isdir(old):
            continue
        os.rename(old, new)
        for f in os.listdir(new):
            if f.startswith(key):
                os.rename(os.path.join(new, f), os.path.join(new, config.name(key) + f[len(key):]))
        print(f"renamed {key}/ to {config.name(key)}/")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="src", required=True, help="existing build folder (build_all.py, all figures)")
    ap.add_argument("--out", required=True, help="new output folder")
    ap.add_argument("--runs", help="benchmark directory, if the existing build used one (default: the data/ folders)")
    ap.add_argument("--repo", default=os.path.dirname(os.path.dirname(os.path.dirname(HERE))), help="repository root")
    ap.add_argument("--paper-bib", help="the paper's .bib: rewrite morpheusai_supp.bib from it first (sync_bib.py)")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.paper_bib:
        sync_bib.sync(a.paper_bib)
    consistency.check()  # names and years of the studies, before anything is written
    keys = list(config.RUNS)
    lost = [k for k in keys if not any(os.path.exists(os.path.join(a.src, d, build_all.LEGEND_FIELDS))
                                       for d in (config.name(k), k))]
    if not os.path.exists(os.path.join(a.src, build_all.MARKER)) or lost:
        raise SystemExit(f"{a.src} is not a full build with legend fields (missing for: {', '.join(lost) or '-'}); "
                         "run build_all.py instead.")
    if os.path.exists(a.out):
        raise SystemExit(f"{a.out} exists; choose a new folder.")
    commit = build_all.build_commit(a.repo)
    print(f"text update at commit {commit}, figures from {a.src}")

    def ignore(folder, names):
        top = os.path.abspath(folder) == os.path.abspath(a.src)
        return [n for n in names if (top and (n in SKIP_DIRS or n == supp_videos.ZIP_NAME
                                              or n.startswith(supp_document.TEX_NAME) and n.endswith(SKIP_EXT)
                                              or n.startswith(OLD_TEX_NAME)))]
    shutil.copytree(a.src, a.out, ignore=ignore)
    rename_old(a.out, keys)

    legends, texs = [], []
    for n, key in enumerate(keys, start=1):
        kdir = os.path.join(a.out, config.name(key))
        with open(os.path.join(kdir, build_all.LEGEND_FIELDS), encoding="utf-8") as f:
            lf = json.load(f)
        md, tex = build_all.write_legend(kdir, n, key, lf)
        legends.append(md)
        texs.append((n, key, tex))
    build_all.write_captions(a.out, legends)
    build_all.write_document(a.out, a.repo, keys, texs, runs=a.runs)
    with open(os.path.join(a.out, "README.md"), "a", encoding="utf-8") as f:
        f.write(f"\nText updated {datetime.date.today().isoformat()} by `figures/Supplementary/engine/update_text.py` "
                f"at commit `{commit}`, from the build `{os.path.basename(os.path.normpath(a.src))}`: legends, "
                "Supplementary Table 1, video legends and zip, Supplementary Note 1 and the PDF rewritten; figures, "
                "model graphs, technical notes, sources and style check as built above.\n")


if __name__ == "__main__":
    main()
