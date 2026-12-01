"""Regenerate the committed model graphs from the scored model.xml of each shown run with the Morpheus CLI
(tested with Morpheus 2.4.1): model_graph/<key>.dot (ModelGraph reduced="false") and model_graph/<key>_reduced.dot
(reduced="true", with the symbols in config.GRAPH_EXCLUDE hidden) in each figure folder.

    python figures/Supplementary/engine/make_model_graphs.py [--runs <benchmark dir>] [--only 04_Atwell2025 ...]

Without --runs, the model.xml in each figure folder's data/ is read. Morpheus writes the graph's lines in a
non-deterministic order, so a committed file is replaced only if the regenerated graph differs from it (lines
compared as a set, as in build_all.py --from-scratch); the figures are built from the committed files.
"""
import argparse
import os
import shutil
import tempfile

import config
from graphs import _canonical, find_morpheus, generate_dot


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", help="benchmark directory holding the run folders (default: each figure's data/)")
    ap.add_argument("--only", nargs="*", default=None, help="paper keys to regenerate")
    a = ap.parse_args()
    morpheus = find_morpheus()
    if not morpheus:
        raise SystemExit("Morpheus CLI not found; the committed model_graph/*.dot are used instead.")
    for key, (run, *_rest) in config.RUNS.items():
        if a.only and key not in a.only:
            continue
        xml = os.path.join(a.runs or os.path.join(config.fig_dir(key), "data"), run, config.ATTEMPT, "model.xml")
        gdir = os.path.join(config.fig_dir(key), "model_graph")
        os.makedirs(gdir, exist_ok=True)
        for reduced in (False, True):
            name = f"{key}_reduced.dot" if reduced else f"{key}.dot"
            dst = os.path.join(gdir, name)
            with tempfile.TemporaryDirectory() as tmp:
                new = os.path.join(tmp, name)
                generate_dot(xml, new, morpheus, reduced=reduced,
                             exclude=config.GRAPH_EXCLUDE.get(key, []) if reduced else ())
                same = os.path.exists(dst) and _canonical(new) == _canonical(dst)
                if not same:
                    shutil.copyfile(new, dst)
            print(f"{name}: {'unchanged (same graph)' if same else 'written'}")


if __name__ == "__main__":
    main()
